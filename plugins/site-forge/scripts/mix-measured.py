#!/usr/bin/env python3
"""Mix a voiceover over a music bed at a MEASURED separation, then remux into an mp4.

Why: `mix-audio.sh` at a fixed bed volume produced 21 dB of separation (music inaudible)
and MONO output on the tour-company build route films (2026-09-14). Separation is measured in the
FINISHED mix, in the voice's own gaps (voice RMS < 0.003 per 100 ms frame) against the
voiced frames (RMS > 0.03), and the bed gain is bisected until it lands on the target.

Usage:
    python3 mix-measured.py --vo vo.mp3 --music bed.mp3 --mp4 film.mp4 [--target 10.5] [--tail 1.2]

The mp4's video stream is copied untouched (`-c:v copy`); audio becomes stereo 48 kHz AAC
192k, loudnorm I=-16 TP=-1.5. The bed loops and fades if the voice outruns it.
Target guidance: ~7.5 dB reads as a present bed under a narrator; 10.5 dB is "a little
quieter" (what the tour-company build owner asked for). Print the MEASURED number in the report.
Needs numpy (miniconda python) and ffmpeg/ffprobe (miniconda or PATH).
"""
import argparse
import os
import shutil
import subprocess
import tempfile
import wave

import numpy as np

MINI = "/opt/homebrew/Caskroom/miniconda/base/bin"
FFMPEG = shutil.which("ffmpeg") or f"{MINI}/ffmpeg"
FFPROBE = shutil.which("ffprobe") or f"{MINI}/ffprobe"


def duration(path: str) -> float:
    out = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


def load_mono(path: str) -> np.ndarray:
    with wave.open(path) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
        if w.getnchannels() == 2:
            a = a.reshape(-1, 2).mean(axis=1)
    return a


def mix(vo: str, music: str, dur: float, gain: float, tail: float, out: str) -> None:
    fc = (f"[1:a]aloop=loop=-1:size=2e9,atrim=0:{dur + tail:.2f},afade=t=out:st={dur - 0.3:.2f}:d=1.5,volume={gain:.3f}[m];"
          f"[0:a]apad=pad_dur={tail:.2f}[v];[v][m]amix=inputs=2:duration=first,volume=2,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", vo, "-i", music, "-filter_complex", fc,
                    "-map", "[a]", "-ac", "2", "-ar", "48000", out], check=True)


def separation(mix_wav: str, vo: str, tmp: str) -> float:
    m_wav, v_wav = os.path.join(tmp, "m.wav"), os.path.join(tmp, "v.wav")
    for src, dst in ((mix_wav, m_wav), (vo, v_wav)):
        subprocess.run([FFMPEG, "-v", "error", "-y", "-i", src, "-ac", "1", "-ar", "22050", "-f", "wav", dst], check=True)
    m, v = load_mono(m_wav), load_mono(v_wav)
    n = min(len(m), len(v))
    m, v = m[:n], v[:n]
    hop = 2205
    frames = n // hop
    rms = lambda a: np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) for i in range(frames)])
    rm, rv = rms(m), rms(v)
    quiet, loud = rv < 0.003, rv > 0.03
    if not quiet.any() or not loud.any():
        raise SystemExit("no voice-silent or no voiced frames found; cannot measure")
    return 20 * np.log10(np.median(rm[loud])) - 20 * np.log10(np.median(rm[quiet]))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vo", required=True)
    ap.add_argument("--music", required=True)
    ap.add_argument("--mp4", required=True, help="rendered film; its audio is replaced in place")
    ap.add_argument("--target", type=float, default=10.5, help="dB of voice over bed, measured (default 10.5)")
    ap.add_argument("--tail", type=float, default=1.2, help="seconds of bed after the voice ends")
    ap.add_argument("--tolerance", type=float, default=0.4)
    a = ap.parse_args()
    dur = duration(a.vo)
    tmp = tempfile.mkdtemp()
    mix_wav = os.path.join(tmp, "mix.wav")
    lo, hi, best = 0.15, 3.0, (None, None)
    for _ in range(7):  # separation falls as bed gain rises
        g = (lo + hi) / 2
        mix(a.vo, a.music, dur, g, a.tail, mix_wav)
        s = separation(mix_wav, a.vo, tmp)
        best = (g, s)
        if abs(s - a.target) < a.tolerance:
            break
        if s > a.target:
            lo = g
        else:
            hi = g
    print(f"{os.path.basename(a.mp4)}: bed gain {best[0]:.2f} -> separation {best[1]:.1f} dB (target {a.target})")
    final = a.mp4 + ".tmp.mp4"
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", a.mp4, "-i", mix_wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000", "-shortest", final], check=True)
    os.replace(final, a.mp4)
    shutil.rmtree(tmp, ignore_errors=True)
    print("   remuxed, video stream copied")


if __name__ == "__main__":
    main()
