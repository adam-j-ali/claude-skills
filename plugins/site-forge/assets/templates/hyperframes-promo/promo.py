"""Build a HyperFrames promo from a brief: voiceover, captions, pooled media, strict render.

    python3 promo.py BRIEF.json build     # write the HyperFrames project(s)
    python3 promo.py BRIEF.json render    # lint + strict render (slow: run it in the background)
    python3 promo.py BRIEF.json finish    # loudness, poster as frame 0, verify, contact sheet, ledger
    python3 promo.py BRIEF.json all       # all three in order

Flags: --format promo|social|both (default: the brief's "formats"), --draft (fast, lower quality).

Pipeline, in brag's shape (runbook: site-forge references/hyperframes-video.md):
  1. Voice and music come from ~/money/video/pools (pools.json), rotated through ledger.jsonl so
     no two clients get the same film; a brief can pin either.
  2. Each scene's line is voiced separately with edge-tts, keeping exact word timings.
  3. Scene lengths follow the voice; captions are built from the real word timings.
  4. A strong measured beat of the music lands on the closing scene (brag's method).
  5. The composition is plain HTML + one paused GSAP timeline, per HyperFrames' contract.
  6. Render is always strict (--no-best-effort) with one worker; then -14 LUFS, poster as frame 0,
     and a check that the video is the right length, has sound and is not blank.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import html
import io
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import edge_tts

KIT = Path(__file__).resolve().parent
POOLS = Path(os.environ.get("PROMO_POOLS", Path.home() / "money/video/pools"))
WORK = Path(os.environ.get("PROMO_WORK", Path.home() / "money/video/hyperframes"))
HF_VERSION = os.environ.get("HF_VERSION", "0.8.66")
FFMPEG = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "/opt/homebrew/Caskroom/miniconda/base/bin/ffmpeg"
FFPROBE = os.environ.get("FFPROBE") or str(Path(FFMPEG).with_name("ffprobe"))
GL_SHIM = Path(__file__).resolve().parent / "tools/chrome-gl.sh"
OLD_MAC_CHROME = Path.home() / "money/remotion-project/node_modules/.remotion/chrome-headless-shell/mac-x64/chrome-headless-shell-mac-x64/chrome-headless-shell"
TZ = ZoneInfo("America/New_York")

FORMATS = {
    "promo": {"w": 1920, "h": 1080, "pad": 120, "h1": 118, "sub": 34, "chip": 30, "quote": 74, "name": 90, "phone": 104,
              "cap": 50, "cap_bottom": 74, "cap_max": 1500, "badge": 28, "by": 30, "tag": 38, "area": 24},
    # phone-sized: small text scaled up so it survives a 390-point-wide screen
    "social": {"w": 1080, "h": 1920, "pad": 84, "h1": 100, "sub": 42, "chip": 34, "quote": 64, "name": 80, "phone": 92,
               "cap": 54, "cap_bottom": 330, "cap_max": 940, "badge": 32, "by": 34, "tag": 42, "area": 30},
}
FADE_IN, FADE_OUT, OVERLAP = 0.33, 0.45, 0.33
SEPARATION_DB = float(os.environ.get("PROMO_SEPARATION_DB", 10.5))
# Voice over bed, MEASURED (scripts/mix-measured.py's method): ~7.5 dB is a present bed, 10.5 "a
# little quieter". A fixed bed level once left the voice 21 dB up and the music inaudible
# (the tour-company build, 2026-09-14), so the bed gain is bisected to this target before every render.


# ---------------------------------------------------------------- helpers
def sh(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def rgba(hex_: str, a: float) -> str:
    h = hex_.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{a})"


def probe_duration(p: Path) -> float:
    out = sh([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).stdout.strip()
    return float(out)


def loudness(path: Path, apply_to: Path | None = None, out: Path | None = None) -> dict:
    """Measure integrated loudness with loudnorm; with apply_to/out, do the linear second pass to -14 LUFS.

    Not ebur128: on FFmpeg 4.3.2 it fails on these files ("Error reinitializing filters!") and then
    prints an all-zero summary that reads as a real 0.0 LUFS (caught 2026-09-23).
    """
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr).group(0))
    if apply_to and out:
        af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
        sh([FFMPEG, "-v", "error", "-y", "-i", str(apply_to), "-af", af, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(out)])
    return m


def load_brief(path: Path) -> dict:
    b = json.loads(path.read_text())
    for k in ("site", "photos_dir"):
        if b.get(k):
            b[k] = str(Path(b[k]).expanduser())
    return b


def ledger() -> list[dict]:
    f = POOLS / "ledger.jsonl"
    return [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []


def pick(cands: list[dict], used: list[str], seed: str) -> dict:
    """Least recently used first; a stable hash of the client breaks ties so clients spread out."""
    last = {c["id"]: max((i for i, u in enumerate(used) if u == c["id"]), default=-1) for c in cands}
    return min(cands, key=lambda c: (last[c["id"]], hashlib.sha1((seed + c["id"]).encode()).hexdigest()))


def choose_media(brief: dict, reroll: bool = False) -> tuple[dict, dict]:
    """Rotation spreads voices and music ACROSS clients; one client's film keeps its picks on a rebuild.

    A client's last finished film (ledger) fixes its voice and music unless the brief pins others
    or --reroll asks for a fresh pick. A client's own films never count against it in the rotation.
    """
    pools = json.loads((POOLS / "pools.json").read_text())
    everything = ledger()
    mine = [e for e in everything if e.get("slug") == brief["slug"]]
    led = [e for e in everything if e.get("slug") != brief["slug"]]
    seed = brief["slug"]
    if mine and not reroll:
        last = mine[-1]
        brief = {**brief}
        if brief.get("voice", "auto") == "auto":
            brief["voice"] = last["voice_id"]
        m = {**brief.get("music", {})}
        if m.get("track", "auto") == "auto":
            m["track"] = last["music_id"]
        brief["music"] = m
    v = brief.get("voice", "auto")
    if v != "auto":
        voice = next((x for x in pools["voices"] if v in (x["id"], x["voice"])), {"id": v, "voice": v, "name": v})
    else:
        voice = pick([x for x in pools["voices"] if x["tier"] == 1], [e.get("voice_id") for e in led], seed)
    m = brief.get("music", {})
    if m.get("track", "auto") != "auto":
        music = next(x for x in pools["music"] if x["id"] == m["track"])
    else:
        mood = m.get("mood", "upbeat")
        cands = [x for x in pools["music"] if mood in x["moods"] and x["tier"] <= 2] or [x for x in pools["music"] if x["tier"] == 1]
        recent = led[-10:]
        clash = {e.get("music_id") for e in recent if e.get("trade") == brief.get("trade") or e.get("area") == brief.get("area")}
        cands = [x for x in cands if x["id"] not in clash] or cands
        music = pick(cands, [e.get("music_id") for e in led], seed)
    return voice, music


# ---------------------------------------------------------------- voice
async def _speak(text: str, voice: str, rate: str, out: Path) -> list[dict]:
    words, audio = [], bytearray()
    async for chunk in edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary").stream():
        if chunk["type"] == "audio":
            audio += chunk["data"]
        elif chunk["type"] == "WordBoundary":
            words.append({"text": chunk["text"], "start": chunk["offset"] / 1e7, "end": (chunk["offset"] + chunk["duration"]) / 1e7})
    out.write_bytes(bytes(audio))
    return words


def voice_scenes(brief: dict, voice: dict, shared: Path) -> list[dict]:
    """One file per scene line, with exact word timings; cached by text + voice."""
    vo = shared / "vo"
    vo.mkdir(parents=True, exist_ok=True)
    rate = brief.get("rate", "+0%")
    out = []
    for i, sc in enumerate(brief["scenes"]):
        text = sc.get("say", "").strip()
        if not text:
            out.append({"file": None, "dur": 0.0, "words": []})
            continue
        key = hashlib.sha1(f"{voice['voice']}|{rate}|{text}".encode()).hexdigest()[:10]
        mp3, meta = vo / f"vo-{i + 1}-{key}.mp3", vo / f"vo-{i + 1}-{key}.json"
        if not (mp3.exists() and meta.exists()):
            words = asyncio.run(_speak(text, voice["voice"], rate, mp3))
            meta.write_text(json.dumps(words))
        words = json.loads(meta.read_text())
        out.append({"file": mp3, "dur": probe_duration(mp3), "words": words})
    return out


# ---------------------------------------------------------------- timing
def plan(brief: dict, vo: list[dict]) -> dict:
    """Scene windows from the voice. Each scene: lead-in, its line, a tail; scenes overlap by a crossfade."""
    t, scenes, words = 0.0, [], []
    n = len(brief["scenes"])
    for i, (sc, v) in enumerate(zip(brief["scenes"], vo)):
        lead = 0.55 if i == 0 else 0.3
        vo_start = t + lead
        vo_end = vo_start + v["dur"]
        on_screen = sum(len(str(x if isinstance(x, str) else x.get("text", "")).split()) for x in sc.get("lines", []))
        on_screen += len(sc.get("sub", "").split()) + len(sc.get("quote", "").split())
        floor = 0.8 + 0.3 * on_screen  # brag's reading floor
        if i == n - 1:
            end = max(vo_end + 2.4, t + 4.8)
        else:
            end = max(vo_end + 0.35, t + floor)
        scenes.append({"start": round(t, 3), "dur": round(end - t, 3), "vo_start": round(vo_start, 3), "vo_end": round(vo_end, 3)})
        said, cur = sc.get("say", ""), 0
        for w in v["words"]:
            # WordBoundary text has no punctuation; find the word in the line to see if a sentence ends there
            at = said.find(w["text"], cur)
            stop = False
            if at >= 0:
                cur = at + len(w["text"])
                stop = bool(re.match(r"[\"')\]]*[.!?]", said[cur:]))
            words.append({"text": w["text"], "start": round(vo_start + w["start"], 3), "end": round(vo_start + w["end"], 3),
                          "scene": i, "stop": stop})
        t = end - OVERLAP if i < n - 1 else end
    return {"scenes": scenes, "words": words, "total": round(t, 3)}


def caption_pages(words: list[dict], scenes: list[dict]) -> list[dict]:
    """Pages of up to 6 words spanning at most 1.1 s, split at sentence ends and scene changes."""
    pages, cur = [], []
    for w in words:
        if cur and (w["start"] - cur[0]["start"] > 1.1 or len(cur) >= 6 or w["scene"] != cur[-1]["scene"]
                    or cur[-1].get("stop")):
            pages.append(cur)
            cur = []
        cur.append(w)
    if cur:
        pages.append(cur)
    out = []
    for k, p in enumerate(pages):
        start = p[0]["start"] - 0.05
        end = p[-1]["end"] + 0.3
        if k + 1 < len(pages):
            nxt = pages[k + 1][0]["start"] - 0.05
            end = nxt if nxt - p[-1]["end"] < 0.45 else min(end, nxt - 0.02)
        scene_end = scenes[p[0]["scene"]]["start"] + scenes[p[0]["scene"]]["dur"]
        end = min(end, scene_end)
        out.append({"start": round(start, 3), "dur": round(max(0.4, end - start), 3), "words": p})
    return out


def music_offset(music: dict, close_start: float, total: float) -> float:
    """Media offset so a strong measured beat lands on the close scene (brag: within 0.15 s)."""
    cues = json.loads((POOLS / music["cues"]).read_text())
    usable = [c["time"] for c in cues["strongCues"] if c["time"] >= close_start and c["time"] - close_start + total <= cues["duration"] - 0.5]
    return round((usable[0] - close_start) if usable else 0.0, 3)


# ---------------------------------------------------------------- measured mix
SR_MIX, HOP_MIX = 22050, 2205  # 100 ms frames, as in scripts/mix-measured.py
# Measured 2026-09-23 on HyperFrames 0.8.66 (2015 Mac): in its mix a mono edge-tts voice lands
# +3.0 dB against a stereo bed, relative to their nominal gains (least squares over 22 s, zero lag,
# residual -18 dB: voice x1.248, bed x0.887). Mechanism not pinned (its source-prep step alone is
# level-neutral); finish() re-measures every film, so a version that changes this gets caught.
HF_MONO_VOICE_DB = float(os.environ.get("HF_MONO_VOICE_DB", 3.0))


def decode_mono(path: Path) -> "np.ndarray":
    import numpy as np
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR_MIX), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(float)


def voice_timeline(vo_clips: list[tuple[Path, float]], total: float) -> "np.ndarray":
    import numpy as np
    out = np.zeros(int(total * SR_MIX) + SR_MIX)
    for f, start in vo_clips:
        a = decode_mono(f)
        i = int(start * SR_MIX)
        n = min(len(a), len(out) - i)
        if n <= 0:  # a clip that starts after the requested span (per-scene calibration asks for short spans)
            continue
        out[i:i + n] += a[:n]
    return out


def separation_db(mix: "np.ndarray", voice: "np.ndarray") -> float:
    """dB between the mix's voiced frames and its voice gaps (mix-measured.py's definition)."""
    import numpy as np
    n = min(len(mix), len(voice)) // HOP_MIX * HOP_MIX
    rms = lambda a: np.sqrt((a[:n].reshape(-1, HOP_MIX) ** 2).mean(axis=1))
    rm, rv = rms(mix), rms(voice)
    quiet, loud = rv < 0.003, rv > 0.03
    if not quiet.any() or not loud.any():
        return float("nan")
    return float(20 * np.log10(np.median(rm[loud])) - 20 * np.log10(max(np.median(rm[quiet]), 1e-9)))


def calibrate_bed(vo_clips: list[tuple[Path, float]], music_file: Path, m0: float, window: tuple[float, float]) -> tuple[float, float]:
    """Bisect the bed gain under the voice until the measured separation hits SEPARATION_DB.

    The music is sliced from the same film time as the voice (m0 + window start). Before
    2026-09-23 it was sliced from film time 0, so a window starting late measured the wrong
    stretch of music; harmless on a steady track, wrong on one with a drop.
    """
    a, b = int(window[0] * SR_MIX), int(window[1] * SR_MIX)
    voice = voice_timeline(vo_clips, window[1] + 1)[a:b] * 10 ** (HF_MONO_VOICE_DB / 20)
    bed = decode_mono(music_file)[int(m0 * SR_MIX) + a:][: len(voice)]
    lo, hi, best = 0.02, 1.0, (0.12, float("nan"))
    for _ in range(12):  # separation falls as the bed gain rises
        g = (lo + hi) / 2
        sep = separation_db(voice[: len(bed)] + g * bed, voice[: len(bed)])
        best = (g, sep)
        if abs(sep - SEPARATION_DB) < 0.3:
            break
        lo, hi = (g, hi) if sep > SEPARATION_DB else (lo, g)
    return round(best[0], 4), round(best[1], 2)


def calibrate_beds(vo_clips: list[tuple[Path, float]], music_file: Path, m0: float, windows: list) -> tuple[list, list]:
    """One bed gain per scene, each bisected over that scene's own voice (padded 0.4 s so its edges count as gaps).

    A single gain across the film was calibrated on the median, so on a track ~20 dB louder after its
    drop the lines over the loud part sat 1.5-2.6 dB over the music (PERM Tracker film, 2026-09-23).
    Scenes without a voice get None.
    """
    beds, sims = [], []
    for w in windows:
        if w is None:
            beds.append(None); sims.append(None)
            continue
        g, sep = calibrate_bed(vo_clips, music_file, m0, (max(0.0, w[0] - .4), w[1] + .4))
        beds.append(g); sims.append(sep)
    return beds, sims


# ---------------------------------------------------------------- fonts and mark
def fetch_fonts(brief: dict, dest: Path) -> str:
    """Download the brief's Google Fonts (latin subset) once, cached in the pools; return @font-face CSS."""
    import urllib.request
    cache = POOLS / "fonts"
    cache.mkdir(exist_ok=True)
    fams = [brief["fonts"][k] for k in ("display", "text")]
    q = "&".join(f"family={f['family'].replace(' ', '+')}:wght@{';'.join(map(str, f['weights']))}" for f in fams)
    css_cache = cache / (hashlib.sha1(q.encode()).hexdigest()[:10] + ".css")
    if not css_cache.exists():
        req = urllib.request.Request(f"https://fonts.googleapis.com/css2?{q}&display=swap",
                                     headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"})
        css_cache.write_text(urllib.request.urlopen(req, timeout=30).read().decode())
    css = css_cache.read_text()
    faces = []
    dest.mkdir(parents=True, exist_ok=True)
    for comment, block in re.findall(r"/\*\s*([\w-]+)\s*\*/\s*(@font-face\s*{[^}]*})", css):
        if comment != "latin":
            continue
        fam = re.search(r"font-family:\s*'([^']+)'", block).group(1)
        weight = re.search(r"font-weight:\s*([\d ]+);", block).group(1).strip()
        url = re.search(r"url\((https://[^)]+\.woff2)\)", block).group(1)
        name = f"{fam.replace(' ', '')}-{weight.replace(' ', '_')}-{hashlib.sha1(url.encode()).hexdigest()[:6]}.woff2"
        if not (cache / name).exists():
            (cache / name).write_bytes(urllib.request.urlopen(url, timeout=30).read())
        shutil.copy2(cache / name, dest / name)
        faces.append(f'@font-face{{font-family:"{fam}";font-weight:{weight};font-style:normal;src:url("assets/fonts/{name}") format("woff2");}}')
    if not faces:
        raise SystemExit("No latin @font-face blocks came back from Google Fonts; check the family names in the brief.")
    return "\n".join(faces)


def site_mark(brief: dict) -> str:
    """The brand mark straight from the site (primary source), or the brief's own SVG."""
    if brief.get("mark_svg"):
        return brief["mark_svg"]
    if brief.get("mark_from_site") and brief.get("site"):
        page = (Path(brief["site"]) / "dist/index.html").read_text()
        m = re.search(r'<svg class="mk"[^>]*>.*?</svg>', page, re.S)
        if m:
            return re.sub(r'class="mk"', 'class="mark-svg"', m.group(0))
    return ""


# ---------------------------------------------------------------- composition
def words_html(line, sid: str, li: int) -> str:
    text = line if isinstance(line, str) else line["text"]
    tone = "" if isinstance(line, str) else f" tone-{line.get('tone', 'soft')}"
    under = not isinstance(line, str) and line.get("underline")
    ws = "".join(f'<span class="w">{esc(w)}</span>' for w in text.split())
    bar = f'<span class="bar" id="{sid}-bar"></span>' if under else ""
    return f'<span class="line{tone}{" under" if under else ""}" id="{sid}-l{li}">{ws}{bar}</span>'


def compose(brief: dict, fmt: str, pl: dict, vo: list[dict], music: dict, m0: float, fonts_css: str, mark: str, beds: list) -> str:
    F = FORMATS[fmt]
    pal = brief["palette"]
    disp, txt = brief["fonts"]["display"]["family"], brief["fonts"]["text"]["family"]
    tl: list[str] = []
    body: list[str] = []
    audio: list[str] = []
    n = len(brief["scenes"])

    for i, (sc, win) in enumerate(zip(brief["scenes"], pl["scenes"])):
        sid, s0, d = f"s{i + 1}", win["start"], win["dur"]
        kind = sc["kind"]
        img = ""
        if sc.get("image"):
            kb = sc.get("kb", {})
            pos = esc(sc.get(f"focus_{fmt}") or sc.get("focus", "50% 50%"))
            img = (f'<div class="kb" id="{sid}-kb" style="transform-origin:{pos}">'
                   f'<img src="assets/img/{esc(Path(sc["image"]).name)}" alt="" style="object-position:{pos}"></div>')
            pan = kb.get("pan", -24 if i % 2 == 0 else 24) * (F["w"] / 1920)
            tl.append(f'tl.fromTo("#{sid}-kb",{{scale:{kb.get("from", 1.06)},x:0}},{{scale:{kb.get("to", 1.2)},x:{pan:.1f},duration:{d},ease:"none"}},{s0});')
        scrim = {
            "hero": f"linear-gradient(180deg,{rgba(pal['ink'], .5)},{rgba(pal['ink'], .3)} 42%,{rgba(pal['ink'], .88)})",
            "photo": f"linear-gradient(180deg,{rgba(pal['ink'], .8)},{rgba(pal['ink'], .66)})",
            "close": f"linear-gradient(180deg,{rgba(pal['ink'], .76)},{rgba(pal['ink'], .9)})",
            "quote": f"radial-gradient(120% 120% at 50% 20%,{pal['ink2']},{pal['ink']} 62%)",
        }[kind]
        parts = [img, f'<div class="scrim" style="background:{scrim}"></div>']
        if kind in ("hero", "photo"):
            badge = f'<div class="badge" id="{sid}-badge">{esc(sc["badge"])}</div>' if sc.get("badge") else ""
            lines = "".join(words_html(l, sid, k) for k, l in enumerate(sc.get("lines", [])))
            chips = "".join(f'<div class="chip tone-bg-{esc(c.get("tone", "accent"))}" id="{sid}-c{k}">{esc(c["label"])}</div>' for k, c in enumerate(sc.get("chips", [])))
            sub = f'<div class="sub" id="{sid}-sub">{esc(sc["sub"])}</div>' if sc.get("sub") else ""
            parts.append(f'<div class="content">{badge}<h1 class="h">{lines}</h1>{f"<div class=chips>{chips}</div>" if chips else ""}{sub}</div>')
            if sc.get("badge"):
                tl.append(f'tl.from("#{sid}-badge",{{y:14,opacity:0,duration:.5,ease:"power3.out"}},{s0 + .2:.3f});')
            tl.append(f'tl.from("#{sid} .h .w",{{y:26,opacity:0,duration:.6,ease:"power3.out",stagger:.1}},{s0 + (.4 if kind == "hero" else .27):.3f});')
            if any(not isinstance(l, str) and l.get("underline") for l in sc.get("lines", [])):
                tl.append(f'tl.from("#{sid}-bar",{{scaleX:0,duration:.6,ease:"power2.out"}},{s0 + 1.6:.3f});')
            for k, c in enumerate(sc.get("chips", [])):
                t = s0 + 1.3 + .33 * k
                tl.append(f'tl.from("#{sid}-c{k}",{{y:16,opacity:0,duration:.5,ease:"back.out(1.6)"}},{t:.3f});')
                audio.append(("pop", t, .28))
            if sc.get("sub"):
                tl.append(f'tl.from("#{sid}-sub",{{opacity:0,y:10,duration:.6,ease:"power2.out"}},{s0 + 2.1:.3f});')
        elif kind == "quote":
            parts.append(f'<div class="content center quote"><div class="qm" id="{sid}-qm">&ldquo;</div><div class="q" id="{sid}-q">{esc(sc["quote"])}</div><div class="by" id="{sid}-by">{esc(sc.get("by", ""))}</div></div>')
            tl.append(f'tl.from(["#{sid}-qm","#{sid}-q"],{{opacity:0,y:16,duration:.7,ease:"power3.out"}},{s0 + .2:.3f});')
            tl.append(f'tl.from("#{sid}-by",{{opacity:0,duration:.6}},{s0 + 1.2:.3f});')
        elif kind == "close":
            mk = f'<div class="mark" id="{sid}-mark">{mark}</div>' if mark else ""
            parts.append(f'<div class="content center close">{mk}<div class="name" id="{sid}-name">{esc(sc["name"])}</div>'
                         f'<div class="phone" id="{sid}-phone">{esc(sc["phone"])}</div><div class="tag" id="{sid}-tag">{esc(sc.get("tag", ""))}</div>'
                         f'<div class="area" id="{sid}-area">{esc(sc.get("area", ""))}</div></div>')
            if mark:
                tl.append(f'tl.from("#{sid}-mark",{{scale:.8,opacity:0,duration:.8,ease:"power3.out"}},{s0 + .13:.3f});')
            tl.append(f'tl.from("#{sid}-name",{{opacity:0,y:14,duration:.7,ease:"power3.out"}},{s0 + .13:.3f});')
            tl.append(f'tl.from("#{sid}-phone",{{opacity:0,y:18,duration:.6,ease:"power3.out"}},{s0 + .93:.3f});')
            tl.append(f'tl.from("#{sid}-tag",{{opacity:0,duration:.6}},{s0 + 1.53:.3f});')
            tl.append(f'tl.from("#{sid}-area",{{opacity:0,duration:.6}},{s0 + 2.07:.3f});')
            audio.append(("impact", s0 + .93, .32))
        # scene fades on the inner wrapper, never on the .clip itself (HyperFrames owns clip visibility)
        tl.append(f'tl.fromTo("#{sid}-in",{{opacity:0}},{{opacity:1,duration:{FADE_IN},ease:"none"}},{s0});')
        if i < n - 1:
            tl.append(f'tl.to("#{sid}-in",{{opacity:0,duration:{FADE_OUT},ease:"none"}},{s0 + d - FADE_OUT:.3f});')
            audio.append(("whoosh", max(0.0, s0 + d - OVERLAP - .12), .24))
        else:
            tl.append(f'tl.to("#{sid}-in",{{opacity:0,duration:.5,ease:"none"}},{s0 + d - .5:.3f});')
        body.append(f'<section id="{sid}" class="clip scene" data-start="{s0}" data-duration="{d}" data-track-index="{i % 2}"><div class="inner" id="{sid}-in">{"".join(parts)}</div></section>')

    # captions: one clip per page, words highlighted at their exact spoken time
    for k, pg in enumerate(caption_pages(pl["words"], pl["scenes"])):
        spans = "".join(f'<span class="t" id="c{k}-{j}">{esc((" " if j else "") + w["text"])}</span>' for j, w in enumerate(pg["words"]))
        body.append(f'<div id="c{k}" class="clip cap" data-start="{pg["start"]}" data-duration="{pg["dur"]}" data-track-index="20"><div class="pill">{spans}</div></div>')
        for j, w in enumerate(pg["words"]):
            tl.append(f'tl.set("#c{k}-{j}",{{color:"{pal["accent2_bright"]}"}},{w["start"]});')
            tl.append(f'tl.to("#c{k}-{j}",{{scale:1.07,duration:.07,yoyo:true,repeat:1,ease:"power1.out"}},{w["start"]});')

    # audio: voice per scene, one music bed with a volume lane, sparse SFX
    tags = []
    for i, (v, win) in enumerate(zip(vo, pl["scenes"])):
        if v["file"]:
            tags.append(f'<audio id="vo-{i + 1}" src="assets/vo/{v["file"].name}" data-start="{win["vo_start"]}" '
                        f'data-duration="{v["dur"]:.3f}" data-volume="1" data-track-index="{30 + i}"></audio>')
    total = pl["total"]
    # one bed gain per scene (see calibrate_beds): a track that gets louder mid-film would bury the
    # lines over its loud part under a single gain. Open about +9 dB in the intro and outro.
    voiced = [(w["vo_start"], w["vo_end"], g) for w, v, g in zip(pl["scenes"], vo, beds) if v["file"]]
    open_in, open_out = round(min(0.9, voiced[0][2] * 2.8), 4), round(min(0.9, voiced[-1][2] * 2.8), 4)
    lane = [{"t": 0, "v": 0}, {"t": 0.35, "v": open_in}, {"t": max(.4, voiced[0][0] - .05), "v": open_in}]
    for k, (s0, e0, g) in enumerate(voiced):
        t_in = s0 + (.25 if k == 0 else .05)
        if t_in <= lane[-1]["t"]:  # this line starts before the last one's hold ends: ramp straight across
            lane.pop()
        lane += [{"t": round(t_in, 3), "v": g}, {"t": round(e0 + .2, 3), "v": g}]
    last_vo = voiced[-1][1]
    lane += [{"t": round(last_vo + .8, 3), "v": open_out}, {"t": round(max(last_vo + .9, total - 1.6), 3), "v": open_out}, {"t": total, "v": 0}]
    auto = json.dumps({"version": 1, "lanes": [{"target": "volume", "points": lane}]}).replace('"', "&quot;")
    tags.append(f'<audio id="music-bed" data-timeline-role="music" src="assets/music/{Path(music["file"]).name}" data-start="0" '
                f'data-duration="{total}" data-media-start="{m0}" data-volume="1" data-automation="{auto}" data-track-index="40"></audio>')
    if brief.get("sfx", True):
        pools = json.loads((POOLS / "pools.json").read_text())
        count: dict[str, int] = {}
        for n_, (role, t, vol) in enumerate(audio):
            files = pools["sfx"][role]
            f = files[count.get(role, 0) % len(files)]
            count[role] = count.get(role, 0) + 1
            # every clip gets its real length and its own lane, or lint reads them as open-ended overlaps
            length = min(probe_duration(POOLS / f), 3.0)
            tags.append(f'<audio id="sfx-{n_ + 1}" src="assets/sfx/{Path(f).name}" data-start="{t:.3f}" '
                        f'data-duration="{length:.3f}" data-volume="{vol}" data-track-index="{50 + n_}"></audio>')

    css = f"""
{fonts_css}
:root{{--ink:{pal['ink']};--ink2:{pal['ink2']};--accent:{pal['accent']};--soft:{pal['accent_soft']};--accent2:{pal['accent2']};--bright:{pal['accent2_bright']};}}
html,body{{margin:0;background:var(--ink);}}
#root{{position:relative;width:100%;height:100%;overflow:hidden;background:var(--ink);color:#fff;font-family:"{txt}",sans-serif;}}
.scene{{position:absolute;inset:0;overflow:hidden;}}
.inner{{position:absolute;inset:0;width:100%;height:100%;}}
.kb{{position:absolute;inset:-3%;}}
.kb img{{width:100%;height:100%;object-fit:cover;display:block;}}
.scrim{{position:absolute;inset:0;}}
.content{{position:absolute;inset:0;box-sizing:border-box;padding:0 {F['pad']}px;display:flex;flex-direction:column;justify-content:center;}}
.content.center{{align-items:center;text-align:center;}}
.h{{margin:0;font-family:"{disp}",sans-serif;font-weight:900;font-size:{F['h1']}px;line-height:1.02;letter-spacing:-.02em;color:#fff;}}
.line{{display:block;position:relative;}}
.line.under{{display:inline-block;}}
.w{{display:inline-block;margin-right:.26em;}}
.bar{{position:absolute;left:0;right:.26em;bottom:6px;height:12px;border-radius:4px;background:var(--bright);transform-origin:left center;display:block;}}
.tone-soft{{color:var(--soft);}} .tone-accent2{{color:var(--bright);}}
.badge{{align-self:flex-start;margin-bottom:26px;background:var(--accent2);color:#fff;font-weight:700;font-size:{F['badge']}px;padding:10px 22px;border-radius:30px;}}
.chips{{display:flex;flex-wrap:wrap;gap:16px;margin-top:40px;}}
.chip{{font-weight:700;font-size:{F['chip']}px;letter-spacing:.02em;padding:12px 28px;border-radius:40px;color:#fff;}}
.tone-bg-accent{{background:var(--accent);}} .tone-bg-accent2{{background:var(--accent2);}}
.sub{{font-weight:500;font-size:{F['sub']}px;margin-top:28px;color:rgba(255,255,255,.93);max-width:{F['w'] - 2 * F['pad'] - 120}px;}}
.quote .qm{{font-family:"{disp}",sans-serif;font-weight:900;font-size:160px;line-height:.5;color:var(--accent);}}
.quote .q{{font-family:"{disp}",sans-serif;font-weight:700;font-size:{F['quote']}px;line-height:1.1;margin-top:22px;max-width:{F['w'] - 2 * F['pad']}px;}}
.quote .by{{font-weight:600;font-size:{F['by']}px;color:var(--soft);margin-top:32px;letter-spacing:.02em;}}
.close .mark{{width:96px;height:96px;margin-bottom:22px;display:block;}}
.close .mark svg{{width:96px;height:96px;display:block;}}
.close .name{{font-family:"{disp}",sans-serif;font-weight:900;font-size:{F['name']}px;line-height:1;letter-spacing:-.02em;}}
.close .phone{{font-family:"{disp}",sans-serif;font-weight:800;font-size:{F['phone']}px;color:var(--soft);margin-top:16px;}}
.close .tag{{font-weight:600;font-size:{F['tag']}px;color:rgba(255,255,255,.94);margin-top:16px;}}
.close .area{{font-weight:700;font-size:{F['area']}px;letter-spacing:.12em;text-transform:uppercase;color:rgba(255,255,255,.72);margin-top:24px;}}
.cap{{position:absolute;left:0;right:0;bottom:{F['cap_bottom']}px;display:flex;justify-content:center;}}
.pill{{max-width:{F['cap_max']}px;text-align:center;font-weight:700;font-size:{F['cap']}px;line-height:1.2;background:{rgba(pal['ink'], .86)};padding:16px 42px;border-radius:12px;box-shadow:0 14px 36px rgba(0,0,0,.4);}}
.t{{display:inline-block;white-space:pre;color:rgba(255,255,255,.95);}}
"""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width={F['w']}, height={F['h']}">
<title>{esc(brief['business'])} ({fmt})</title>
<script src="assets/vendor/gsap.min.js"></script>
<style>{css}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-width="{F['w']}" data-height="{F['h']}" data-duration="{total}">
{chr(10).join(body)}
{chr(10).join(tags)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tl)}
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""


# ---------------------------------------------------------------- commands
def formats_for(brief: dict, arg: str | None) -> list[str]:
    if arg == "both":
        return ["promo", "social"]
    return [arg] if arg else brief.get("formats", ["promo"])


def build(brief: dict, fmts: list[str], reroll: bool = False) -> None:
    root = WORK / brief["slug"]
    shared = root / "shared"
    voice, music = choose_media(brief, reroll)
    vo = voice_scenes(brief, voice, shared)
    pl = plan(brief, vo)
    close_start = pl["scenes"][-1]["start"]
    m0 = music_offset(music, close_start, pl["total"])
    mark = site_mark(brief)
    vo_clips = [(v["file"], w["vo_start"]) for v, w in zip(vo, pl["scenes"]) if v["file"]]
    beds, sims = calibrate_beds(vo_clips, POOLS / music["file"], m0, [(w["vo_start"], w["vo_end"]) if v["file"] else None for v, w in zip(vo, pl["scenes"])])
    for fmt in fmts:
        proj = root / fmt
        a = proj / "assets"
        for sub in ("img", "vo", "music", "sfx", "vendor"):
            (a / sub).mkdir(parents=True, exist_ok=True)
        fonts_css = fetch_fonts(brief, a / "fonts")
        shutil.copy2(KIT / "vendor/gsap.min.js", a / "vendor/gsap.min.js")
        for sc in brief["scenes"]:
            if sc.get("image"):
                shutil.copy2(Path(brief["photos_dir"]) / sc["image"], a / "img" / Path(sc["image"]).name)
        for v in vo:
            if v["file"]:
                shutil.copy2(v["file"], a / "vo" / v["file"].name)
        shutil.copy2(POOLS / music["file"], a / "music" / Path(music["file"]).name)
        pools = json.loads((POOLS / "pools.json").read_text())
        for role in ("pop", "impact", "whoosh"):
            for f in pools["sfx"][role]:
                shutil.copy2(POOLS / f, a / "sfx" / Path(f).name)
        (proj / "index.html").write_text(compose(brief, fmt, pl, vo, music, m0, fonts_css, mark, beds))
        # same project files `hyperframes init` writes (0.8.65), minus the registry block list
        (proj / "hyperframes.json").write_text(json.dumps({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
                                                           "paths": {"assets": "assets"}, "media": {"autoProxy": True}}, indent=2))
        (proj / "meta.json").write_text(json.dumps({"id": f"{brief['slug']}-{fmt}", "name": f"{brief['slug']}-{fmt}"}, indent=2))
    meta = {"voice": voice, "music": {k: music[k] for k in ("id", "title", "moods", "tempo", "file", "source")}, "music_offset": m0,
            "scenes": pl["scenes"], "total": pl["total"], "formats": fmts, "hf_version": HF_VERSION,
            "bed_gains": beds, "separation_target_db": SEPARATION_DB, "separation_simulated_db": sims,
            "vo_clips": [[str(f), t] for f, t in vo_clips]}
    (root / "build.json").write_text(json.dumps(meta, indent=1))
    print(f"built {brief['slug']}: {pl['total']} s, {len(pl['scenes'])} scenes, voice {voice['voice']}, music {music['id']} (from {m0} s), formats {fmts}")
    print(f"  music bed gain per scene {beds} -> {sims} dB separation, simulated (target {SEPARATION_DB})")
    for s in pl["scenes"]:
        print(f"  scene {s['start']:>6.2f}s  +{s['dur']:.2f}s  voice {s['vo_start']:.2f}-{s['vo_end']:.2f}")


def hf_env() -> dict:
    env = {**os.environ, "HYPERFRAMES_SKIP_SKILLS": "1", "HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1",
           "HYPERFRAMES_NO_UPDATE_CHECK": "1", "HYPERFRAMES_NO_AUTO_INSTALL": "1"}
    if "HYPERFRAMES_BROWSER_PATH" not in env and OLD_MAC_CHROME.exists():
        # the 2015 Mac: Chrome 149 through tools/chrome-gl.sh, which swaps HyperFrames' ANGLE-Metal
        # flags for ANGLE-OpenGL; Metal gives the HD 6000 no WebGL (a 3D block: 20 min -> 32 s)
        env["HYPERFRAMES_BROWSER_PATH"] = str(GL_SHIM if GL_SHIM.exists() else OLD_MAC_CHROME)
    ff_dir = str(Path(FFMPEG).parent)
    env["PATH"] = ff_dir + os.pathsep + env.get("PATH", "")
    return env


def render(brief: dict, fmts: list[str], draft: bool) -> None:
    root = WORK / brief["slug"]
    for fmt in fmts:
        proj = root / fmt
        (proj / "renders").mkdir(exist_ok=True)
        lint = subprocess.run(["npx", "--yes", f"hyperframes@{HF_VERSION}", "lint"], cwd=proj, env=hf_env(), capture_output=True, text=True)
        (proj / "lint.log").write_text(lint.stdout + lint.stderr)
        print(f"[{fmt}] lint exit {lint.returncode}")
        print("\n".join((lint.stdout + lint.stderr).strip().splitlines()[-12:]))
        if lint.returncode != 0:
            raise SystemExit(f"[{fmt}] lint failed; fix before rendering (see {proj / 'lint.log'})")
        out = proj / "renders" / f"{brief['slug']}-{fmt}-raw.mp4"
        cmd = ["npx", "--yes", f"hyperframes@{HF_VERSION}", "render", ".", "--no-best-effort", "--workers", "1",
               "--fps", "30", "--quality", "draft" if draft else "looks", "--output", str(out)]
        if hf_env().get("HYPERFRAMES_BROWSER_PATH") == str(GL_SHIM):
            cmd.append("--browser-gpu")  # the shim is the hardware path; say so, or HyperFrames picks software
        print(f"[{fmt}] render: {' '.join(cmd)}")
        with open(proj / "render.log", "w") as log:
            r = subprocess.run(cmd, cwd=proj, env=hf_env(), stdout=log, stderr=subprocess.STDOUT)
        print(f"[{fmt}] render exit {r.returncode}; log {proj / 'render.log'}")
        if r.returncode != 0 or not out.exists():
            raise SystemExit(f"[{fmt}] render failed (strict mode); read {proj / 'render.log'}")


def finish(brief: dict, fmts: list[str]) -> None:
    from PIL import Image, ImageStat
    root = WORK / brief["slug"]
    meta = json.loads((root / "build.json").read_text())
    for fmt in fmts:
        proj = root / fmt
        raw = proj / "renders" / f"{brief['slug']}-{fmt}-raw.mp4"
        final = proj / "renders" / f"{brief['slug']}-{fmt}.mp4"
        norm = proj / "renders" / "_norm.mp4"
        loudness(raw, apply_to=raw, out=norm)  # two-pass: measure, then a linear gain to -14 LUFS
        # poster as frame 0: the hero headline, settled (brag's method)
        s1 = meta["scenes"][0]
        poster = proj / "renders" / "poster.jpg"
        sh([FFMPEG, "-v", "error", "-y", "-ss", f"{s1['start'] + min(3.2, s1['dur'] - .6):.2f}", "-i", str(norm), "-frames:v", "1", "-q:v", "2", str(poster)])
        sh([FFMPEG, "-v", "error", "-y", "-i", str(norm), "-i", str(poster), "-filter_complex", "[0:v][1:v]overlay=0:0:enable='eq(n,0)'[v]",
            "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "copy",
            "-movflags", "+faststart", str(final)])
        norm.unlink()
        # verify: length, sound, not blank; contact sheet
        dur = probe_duration(final)
        streams = sh([FFPROBE, "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(final)]).stdout.split()
        frames, blank = [], 0
        for k in range(12):
            t = (k + .5) * dur / 12
            png = subprocess.run([FFMPEG, "-v", "error", "-ss", f"{t:.2f}", "-i", str(final), "-frames:v", "1",
                                  "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True).stdout
            im = Image.open(io.BytesIO(png)).convert("RGB")
            if ImageStat.Stat(im.convert("L")).stddev[0] < 6:
                blank += 1
            im.thumbnail((480, 480))
            frames.append(im)
        cols = 4
        w, h = frames[0].size
        sheet = Image.new("RGB", (cols * w, ((len(frames) + cols - 1) // cols) * h), "white")
        for k, im in enumerate(frames):
            sheet.paste(im, ((k % cols) * w, (k // cols) * h))
        sheet.save(proj / "renders" / "sheet.png")
        lm = loudness(final)
        lufs, peak = lm["input_i"], lm["input_tp"]
        voice = voice_timeline([(Path(f), t) for f, t in meta.get("vo_clips", [])], meta["total"] + 1)
        sep = separation_db(decode_mono(final), voice) if meta.get("vo_clips") else float("nan")
        ok = abs(dur - meta["total"]) < 0.2 and "audio" in streams and blank <= 1
        print(f"[{fmt}] {'OK' if ok else 'CHECK FAILED'}: {final.name} {dur:.2f}s (planned {meta['total']}s), streams {streams}, "
              f"blank frames {blank}/12, loudness {lufs} LUFS (true peak {peak} dBTP), voice over music {sep:.1f} dB measured "
              f"(target {meta.get('separation_target_db', SEPARATION_DB)}); sheet {proj / 'renders' / 'sheet.png'}")
        target = meta.get("separation_target_db", SEPARATION_DB)
        if sep == sep and abs(sep - target) > 1.5:  # sep == sep is False for NaN
            print(f"[{fmt}] WARNING: voice over music measured {sep:.1f} dB against a {target} dB target; "
                  f"HyperFrames' mix may have changed, so re-measure HF_MONO_VOICE_DB")
        if not ok:
            raise SystemExit(f"[{fmt}] verification failed; look at the sheet before using this file")
        entry = {"at": datetime.now(TZ).strftime("%Y-%m-%d %-I:%M %p %Z"), "slug": brief["slug"], "business": brief["business"],
                 "trade": brief.get("trade"), "area": brief.get("area"), "format": fmt, "voice_id": meta["voice"]["id"],
                 "voice": meta["voice"]["voice"], "music_id": meta["music"]["id"], "file": str(final), "duration": round(dur, 2),
                 "separation_db": round(sep, 1), "lufs": lufs}
        # one line per film: a re-finish replaces its old entry instead of piling up duplicates
        kept = [e for e in ledger() if e.get("file") != str(final)]
        (POOLS / "ledger.jsonl").write_text("".join(json.dumps(e) + "\n" for e in kept + [entry]))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("brief", type=Path)
    ap.add_argument("command", choices=["build", "render", "finish", "all"])
    ap.add_argument("--format", choices=["promo", "social", "both"])
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--reroll", action="store_true", help="pick a fresh voice and music instead of this client's last ones")
    a = ap.parse_args()
    brief = load_brief(a.brief)
    fmts = formats_for(brief, a.format)
    if a.command in ("build", "all"):
        build(brief, fmts, a.reroll)
    if a.command in ("render", "all"):
        render(brief, fmts, a.draft)
    if a.command in ("finish", "all"):
        finish(brief, fmts)


if __name__ == "__main__":
    sys.exit(main())
