"""Speaker notes -> one narration MP3 (and a matching SRT) per slide, with edge-tts.

  notes-to-audio.py deck.pptx --out audio/ --voice en-US-AndrewNeural [--rate -5%]
  notes-to-audio.py deck.pptx --out audio/ --engine say --voice Samantha   (offline, macOS)
  notes-to-audio.py --list-voices --locale en-US        (add --engine say for the Mac voices)
  notes-to-audio.py deck.pptx --check        (only report which slides have notes)

Writes audio/01.mp3 and audio/01.srt (edge) or audio/01.m4a (say), numbered by slide,
which is the naming `pptx-motion.py audio` reads to embed the clips and set each
slide's advance timer.

edge-tts sends the text to Microsoft's online neural voices (internet needed, no key)
and returns word timings, so it also writes subtitles. `say` is macOS's own speech,
offline, with no word timings and therefore no SRT. If edge-tts answers HTTP 403, the
installed edge-tts is usually older than the service now accepts; updating it is an
install, so ask first.
The notes are read verbatim, so they must be spoken prose: no labels, brackets,
"Key points:" or duration lines. A slide with no notes stops the run (exit 2)
unless --skip-empty, because a silent slide in a narrated deck is usually a mistake.

Adapted from ppt-master's edge backend (https://github.com/hugohe3/ppt-master,
MIT License, Copyright (c) 2025-2026 Hugo He; full text in LICENSE-ppt-master.txt):
one streaming request yields both the audio and the WordBoundary timings the SRT is
cut from, and the notes are checked before any request is sent.
"""
from __future__ import annotations

import argparse
import asyncio
import os
import re
import sys

TICKS_PER_MS = 10_000          # edge-tts offsets are 100-ns ticks
SENTENCE_END = re.compile(r"[.!?]['\")\]]*$")


def slide_notes(deck: str, drop: re.Pattern | None) -> list[str]:
    from pptx import Presentation
    out = []
    for slide in Presentation(deck).slides:
        text = ""
        if slide.has_notes_slide:
            text = slide.notes_slide.notes_text_frame.text if slide.notes_slide.notes_text_frame else ""
        lines = [ln.strip() for ln in text.splitlines()]
        if drop:
            lines = [ln for ln in lines if not drop.search(ln)]
        out.append(" ".join(ln for ln in lines if ln))
    return out


def srt_time(ticks: int) -> str:
    ms = ticks // TICKS_PER_MS
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def cues(words: list[dict], max_chars: int) -> list[tuple[int, int, str]]:
    """Group word timings into subtitle cues: close on sentence ends or at max_chars."""
    out, cur = [], []
    for w in words:
        cur.append(w)
        text = " ".join(x["text"] for x in cur)
        if SENTENCE_END.search(w["text"]) or len(text) >= max_chars:
            out.append((cur[0]["offset"], w["offset"] + w["duration"], text))
            cur = []
    if cur:
        out.append((cur[0]["offset"], cur[-1]["offset"] + cur[-1]["duration"], " ".join(x["text"] for x in cur)))
    return out


async def synth(text: str, mp3: str, srt: str | None, voice: str, rate: str, max_chars: int) -> None:
    import edge_tts
    comm = edge_tts.Communicate(text, voice=voice, rate=rate, boundary="WordBoundary")
    words, got_audio = [], False
    tmp = mp3 + ".part"
    try:
        with open(tmp, "wb") as f:
            async for chunk in comm.stream():
                if chunk["type"] == "audio":
                    f.write(chunk["data"])
                    got_audio = True
                elif chunk["type"] == "WordBoundary":
                    words.append(chunk)
        if not got_audio:
            raise RuntimeError(f"edge-tts returned no audio for {os.path.basename(mp3)}")
        os.replace(tmp, mp3)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    if srt is not None:
        if not words:
            raise RuntimeError(f"edge-tts returned no word timings for {os.path.basename(mp3)}")
        with open(srt, "w", encoding="utf-8", newline="\n") as f:
            for i, (a, b, t) in enumerate(cues(words, max_chars), 1):
                f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{t}\n\n")


async def run(jobs, voice, rate, max_chars, concurrency) -> list[str]:
    sem = asyncio.Semaphore(concurrency)
    failed = []

    async def one(n, text, mp3, srt):
        async with sem:
            try:
                await synth(text, mp3, srt, voice, rate, max_chars)
                print(f"slide {n:>3}: {os.path.basename(mp3)} ({len(text.split())} words)")
            except Exception as e:                     # report every slide, then fail the run
                failed.append(f"slide {n}: {type(e).__name__}: {str(e)[:160]}")

    await asyncio.gather(*(one(*j) for j in jobs))
    return failed


def say_one(text: str, m4a: str, voice: str, rate: str) -> None:
    """macOS speech to AIFF, then afconvert to AAC .m4a (both ship with macOS)."""
    import subprocess
    import tempfile
    wpm = round(180 * (1 + int(rate.rstrip("%")) / 100))
    with tempfile.TemporaryDirectory() as tmp:
        src, aiff = os.path.join(tmp, "notes.txt"), os.path.join(tmp, "notes.aiff")
        open(src, "w", encoding="utf-8").write(text)
        subprocess.run(["say", "-v", voice, "-r", str(wpm), "-o", aiff, "-f", src], check=True)
        subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", aiff, m4a], check=True)


async def list_voices(locale: str | None) -> None:
    import edge_tts
    voices = (await edge_tts.VoicesManager.create()).voices
    for v in sorted(voices, key=lambda x: (x["Locale"], x["ShortName"])):
        if locale and v["Locale"] != locale:
            continue
        print(f'{v["Locale"]:<8} {v["ShortName"]:<34} {v["Gender"]:<7} '
              f'{", ".join(v.get("VoiceTag", {}).get("VoicePersonalities", []))}')


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck", nargs="?")
    ap.add_argument("--out", default="audio")
    ap.add_argument("--voice")
    ap.add_argument("--engine", choices=("edge", "say"), default="edge")
    ap.add_argument("--rate", default="+0%", help="e.g. -5%%, +10%%")
    ap.add_argument("--no-srt", action="store_true")
    ap.add_argument("--max-chars", type=int, default=42, help="subtitle cue length (42 suits English)")
    ap.add_argument("--concurrency", type=int, default=3)
    ap.add_argument("--skip-empty", action="store_true")
    ap.add_argument("--drop-lines", help="regex; note lines matching it are not read aloud")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--list-voices", action="store_true")
    ap.add_argument("--locale")
    a = ap.parse_args()

    if a.list_voices:
        if a.engine == "say":
            import subprocess
            out = subprocess.run(["say", "-v", "?"], capture_output=True, text=True).stdout
            loc = (a.locale or "").replace("-", "_")
            print("\n".join(ln for ln in out.splitlines() if not loc or loc in ln))
        else:
            asyncio.run(list_voices(a.locale))
        return 0
    if not a.deck:
        ap.error("deck.pptx is required")
    if a.rate and not re.fullmatch(r"[+-]\d+%", a.rate):
        ap.error("--rate wants a signed percent such as -5% or +10%")
    notes = slide_notes(a.deck, re.compile(a.drop_lines) if a.drop_lines else None)
    empty = [i for i, t in enumerate(notes, 1) if not t]
    for i, t in enumerate(notes, 1):
        flag = []
        if re.search(r"\[[^\]]*\]|^\s*(key points|duration|note)\s*:", t, re.I):
            flag.append("has a label or bracket that will be read aloud")
        print(f"slide {i:>3}: {len(t.split()):>4} words" + (f"  ({'; '.join(flag)})" if flag else "")
              + ("  EMPTY" if not t else ""))
    if a.check:
        return 2 if empty else 0
    if empty and not a.skip_empty:
        print(f"\nslides {empty} have no notes; write them, or pass --skip-empty", file=sys.stderr)
        return 2
    if not a.voice:
        ap.error("--voice is required (see --list-voices --locale en-US)")
    os.makedirs(a.out, exist_ok=True)
    width = max(2, len(str(len(notes))))
    jobs, failed = [], []
    for i, t in enumerate(notes, 1):
        if not t:
            continue
        stem = os.path.join(a.out, f"{i:0{width}d}")
        for old in (".mp3", ".m4a", ".wav", ".srt"):      # one clip per slide, whichever engine made it
            if os.path.exists(stem + old):
                os.unlink(stem + old)
        if a.engine == "say":
            try:
                say_one(t, stem + ".m4a", a.voice, a.rate)
                print(f"slide {i:>3}: {os.path.basename(stem)}.m4a ({len(t.split())} words)")
            except Exception as e:
                failed.append(f"slide {i}: {e}")
        else:
            jobs.append((i, t, stem + ".mp3", None if a.no_srt else stem + ".srt"))
    if jobs:
        failed += asyncio.run(run(jobs, a.voice, a.rate, a.max_chars, max(1, a.concurrency)))
    if failed:
        print("\nFAILED:\n   " + "\n   ".join(failed), file=sys.stderr)
        if any("403" in f for f in failed):
            print("edge-tts was refused (403): the installed edge-tts is probably out of date. "
                  "Ask before updating it, or use --engine say.", file=sys.stderr)
        return 1
    print(f"\nwrote {sum(1 for t in notes if t)} clip(s) to {a.out}/; next: pptx-motion.py audio {a.deck} "
          f"-o <new>.pptx --audio-dir {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
