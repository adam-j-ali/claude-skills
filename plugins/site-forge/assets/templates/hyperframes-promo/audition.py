"""Build labelled audition files for the media pools, so picks are made by ear.

Each voice says its own name then a sample line; each music track is announced
(by the house voice) then plays a 12 s excerpt from its first strong beat; each
SFX role is announced then its sounds play. Writes to <pools>/auditions/:

    voices.mp3   music.mp3   sfx.mp3   (plus one file per item under voices/ and music/)

Usage:
    python3 audition.py [--pools ~/money/video/pools] [--only voices|music|sfx]
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import subprocess
import tempfile
from pathlib import Path

import edge_tts

FFMPEG = os.environ.get("FFMPEG", "ffmpeg")
LINE = "Spotless windows, gutters that flow. Call today for your free quote."
ANNOUNCER = "en-US-AndrewNeural"


def run(*args: str) -> None:
    subprocess.run([FFMPEG, "-v", "error", "-y", *args], check=True)


def tts(text: str, voice: str, out: Path) -> None:
    asyncio.run(edge_tts.Communicate(text, voice).save(str(out)))


def to_wav(src: Path, out: Path, start: float = 0.0, dur: float | None = None, fade_out: float = 0.0) -> None:
    """Normalise any clip to 44.1 kHz stereo WAV, optionally excerpted and faded."""
    args = ["-ss", f"{start:.3f}", "-i", str(src)]
    if dur:
        args += ["-t", f"{dur:.3f}"]
    af = ["aresample=44100", "aformat=channel_layouts=stereo"]
    if dur and fade_out:
        af += [f"afade=t=in:d=0.3", f"afade=t=out:st={max(0.0, dur - fade_out):.3f}:d={fade_out:.3f}"]
    run(*args, "-af", ",".join(af), "-c:a", "pcm_s16le", str(out))


def concat(parts: list[Path], out: Path, gap: float = 0.7) -> None:
    """Join WAV parts with silence between them and encode one MP3."""
    with tempfile.TemporaryDirectory() as td:
        sil = Path(td, "sil.wav")
        run("-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo", "-t", f"{gap}", "-c:a", "pcm_s16le", str(sil))
        lst = Path(td, "list.txt")
        lines = []
        for p in parts:
            lines += [f"file '{p}'", f"file '{sil}'"]
        lst.write_text("\n".join(lines))
        run("-f", "concat", "-safe", "0", "-i", str(lst), "-c:a", "libmp3lame", "-q:a", "3", str(out))


def fresh_dir(d: Path) -> None:
    """Empty a per-item folder before writing it. Files are numbered by pool position, so a
    removed item left every later number behind under its old name (17 orphans on Oct 13 2026)."""
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob("*.mp3"):
        f.unlink()


def voices(pools: dict, root: Path, work: Path) -> None:
    d = root / "auditions/voices"
    fresh_dir(d)
    parts = []
    for n, v in enumerate(pools["voices"], 1):
        mp3 = d / f"{n:02d} {v['name']} ({v['voice']}).mp3"
        tts(f"This is {v['name'].split(' (')[0]}. {LINE}", v["voice"], mp3)
        wav = work / f"v{n}.wav"
        to_wav(mp3, wav)
        parts.append(wav)
        print("voice", n, v["voice"])
    concat(parts, root / "auditions/voices.mp3")


def music(pools: dict, root: Path, work: Path) -> None:
    d = root / "auditions/music"
    fresh_dir(d)
    parts = []
    for n, m in enumerate(pools["music"], 1):
        cues = json.loads((root / m["cues"]).read_text())
        start = next((c["time"] for c in cues["strongCues"] if c["time"] >= 8.0), 8.0)
        start = min(start, max(0.0, cues["duration"] - 13))
        label = work / f"ml{n}.mp3"
        tts(f"Track {n}. {m['title'].replace('&', 'and')}. {', '.join(m['moods'])}.", ANNOUNCER, label)
        lw, xw = work / f"ml{n}.wav", work / f"mx{n}.wav"
        to_wav(label, lw)
        to_wav(root / m["file"], xw, start=start, dur=12.0, fade_out=1.5)
        run("-i", str(xw), "-c:a", "libmp3lame", "-q:a", "3", str(d / f"{n:02d} {m['id']}.mp3"))
        parts += [lw, xw]
        print("music", n, m["id"], f"from {start:.1f}s")
    concat(parts, root / "auditions/music.mp3", gap=0.5)


def sfx(pools: dict, root: Path, work: Path) -> None:
    parts = []
    for role, files in pools["sfx"].items():
        label = work / f"sl-{role}.mp3"
        tts(f"{role.replace('kenney', 'Kenney picks')}.", ANNOUNCER, label)
        lw = work / f"sl-{role}.wav"
        to_wav(label, lw)
        parts.append(lw)
        for i, f in enumerate(files):
            w = work / f"s-{role}-{i}.wav"
            to_wav(root / f, w, dur=3.0)
            parts.append(w)
    concat(parts, root / "auditions/sfx.mp3", gap=0.45)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--pools", type=Path, default=Path.home() / "money/video/pools")
    ap.add_argument("--only", choices=["voices", "music", "sfx"])
    a = ap.parse_args()
    pools = json.loads((a.pools / "pools.json").read_text())
    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        for name, fn in (("voices", voices), ("music", music), ("sfx", sfx)):
            if a.only in (None, name):
                fn(pools, a.pools, work)
    print("auditions ->", a.pools / "auditions")


if __name__ == "__main__":
    main()
