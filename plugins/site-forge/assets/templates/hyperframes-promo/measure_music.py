"""Measure a music track's beat grid and strong cues, in brag's cue-file schema.

The model can't hear, so reveals get locked to measured beats instead of guesses
(brag's method). Needs only numpy and FFmpeg: no librosa, nothing to install.

Usage:
    python3 measure_music.py track.mp3 [more.mp3 ...] [--out-dir cues/]

Writes `<stem>.music-cues.json` beside each track (or into --out-dir) with
duration, tempo, every beat (time, intensity) and the strongest ~20% as
`strongCues`. Checked 2026-09-23 against brag's librosa analysis of its five tracks:
tempo within 1%, and 92-95% of beats within 50 ms on four of them (68% on vol. 10).
Where a brag cue file exists, prefer it.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
from pathlib import Path

import numpy as np

SR, N_FFT, HOP = 22050, 2048, 512
FFMPEG = os.environ.get("FFMPEG", "ffmpeg")


def decode(path: Path) -> np.ndarray:
    """Decode any audio file to mono float32 at SR via FFmpeg."""
    raw = subprocess.run(
        [FFMPEG, "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, dtype=np.float32)


def mel_filterbank(n_mels: int = 64, fmin: float = 30.0, fmax: float = SR / 2) -> np.ndarray:
    """Triangular mel filters, so low frequencies (the kick) weigh like the ear hears them."""
    hz2mel = lambda f: 2595 * np.log10(1 + f / 700)
    mel2hz = lambda m: 700 * (10 ** (m / 2595) - 1)
    pts = mel2hz(np.linspace(hz2mel(fmin), hz2mel(fmax), n_mels + 2))
    freqs = np.fft.rfftfreq(N_FFT, 1 / SR)
    fb = np.zeros((n_mels, len(freqs)))
    for i in range(n_mels):
        lo, c, hi = pts[i], pts[i + 1], pts[i + 2]
        fb[i] = np.clip(np.minimum((freqs - lo) / (c - lo), (hi - freqs) / (hi - c)), 0, None)
    return fb


def onset_envelope(y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Mel spectral-flux onset strength, frame RMS and low-band energy per hop.

    Linear-frequency flux is dominated by the many high bins (hi-hats), which put
    the beat grid about 0.4 of a beat off the kick; mel weighting fixed that
    (checked against brag's librosa analysis, 2026-09-23).
    """
    n = 1 + max(0, (len(y) - N_FFT) // HOP)
    idx = np.arange(N_FFT)[None, :] + HOP * np.arange(n)[:, None]
    frames = y[idx] * np.hanning(N_FFT)[None, :]
    mag = np.abs(np.fft.rfft(frames, axis=1))
    mel_db = 10 * np.log10(np.maximum((mag ** 2) @ mel_filterbank().T, 1e-10))
    flux = np.maximum(0.0, np.diff(mel_db, axis=0, prepend=mel_db[:1])).mean(axis=1)
    rms = np.sqrt((frames ** 2).mean(axis=1))
    freqs = np.fft.rfftfreq(N_FFT, 1 / SR)
    bass = mag[:, freqs < 150].sum(axis=1)
    return flux, rms, bass


def tempo_period(env: np.ndarray, lo_bpm: float = 60, hi_bpm: float = 160) -> float:
    """Beat period in frames from the onset envelope's autocorrelation.

    A gentle log-normal prior centred on 120 BPM picks the musically likely
    octave, the same way beat trackers usually break the half/double ambiguity.
    """
    e = env - env.mean()
    ac = np.correlate(e, e, mode="full")[len(e) - 1:]
    fps = SR / HOP
    lags = np.arange(len(ac))
    bpm = np.where(lags > 0, 60 * fps / np.maximum(lags, 1), 0)
    ok = (bpm >= lo_bpm) & (bpm <= hi_bpm)
    prior = np.exp(-0.5 * (np.log2(np.maximum(bpm, 1) / 120) / 0.9) ** 2)
    score = np.where(ok, ac * prior, -np.inf)
    lag = int(np.argmax(score))
    # Refine to a fractional lag with a parabola through the peak.
    if 1 <= lag < len(ac) - 1:
        a, b, c = ac[lag - 1], ac[lag], ac[lag + 1]
        denom = a - 2 * b + c
        if denom != 0:
            return lag + 0.5 * (a - c) / denom
    return float(lag)


def track_beats(env: np.ndarray, period: float, tightness: float = 100.0) -> list[int]:
    """Dynamic-programming beat tracker (Ellis 2007, the method librosa uses).

    Each beat is scored by onset strength plus how close its gap to the previous
    beat is to the tempo period, so the grid follows the music instead of
    locking one phase for the whole track.
    """
    env = env / (env.std() or 1.0)
    w = np.exp(-0.5 * (np.arange(-period, period + 1) * 32.0 / period) ** 2)
    local = np.convolve(env, w, "same")
    cum = np.zeros_like(local)
    back = -np.ones(len(local), dtype=int)
    lo, hi = int(round(period / 2)), int(round(2 * period))
    for i in range(len(local)):
        js = np.arange(max(0, i - hi), max(0, i - lo) + 1)
        js = js[js < i]
        if len(js) == 0:
            cum[i] = local[i]
            continue
        score = cum[js] - tightness * np.log((i - js) / period) ** 2
        k = int(np.argmax(score))
        cum[i], back[i] = local[i] + score[k], js[k]
    peaks = np.where((cum[1:-1] > cum[:-2]) & (cum[1:-1] >= cum[2:]))[0] + 1
    if len(peaks):
        last = int(peaks[cum[peaks] >= 0.5 * np.median(cum[peaks])][-1])
    else:
        last = int(np.argmax(cum))
    beats = [last]
    while back[beats[-1]] >= 0:
        beats.append(int(back[beats[-1]]))
    return beats[::-1]


def measure(path: Path) -> dict:
    y = decode(path)
    flux, rms, bass = onset_envelope(y)
    period = tempo_period(flux)
    beats = track_beats(flux, period)
    fps = SR / HOP
    center = (N_FFT / 2) / SR  # frame i is centred N_FFT/2 samples after its start

    def norm(a: np.ndarray) -> np.ndarray:
        top = np.percentile(a, 99) or 1.0
        return np.clip(a / top, 0, 1)

    f, r, b = norm(flux), norm(rms), norm(bass)
    rows = []
    for i in beats:
        lo, hi = max(0, i - 8), min(len(f), i + 9)
        contrast = float(np.clip(f[i] - np.median(f[lo:hi]), 0, 1))
        inten = float(0.4 * f[i] + 0.3 * r[i] + 0.2 * b[i] + 0.1 * contrast)
        rows.append({
            "time": round(i / fps + center, 4),
            "intensity": round(inten, 4),
            "features": {"onsetStrength": round(float(f[i]), 4), "localOnsetContrast": round(contrast, 4),
                         "rms": round(float(r[i]), 4), "bassEnergy": round(float(b[i]), 4)},
        })
    cut = np.percentile([x["intensity"] for x in rows], 80) if rows else 1
    strong = [dict(x, kind="strong_beat") for x in rows if x["intensity"] >= cut]
    return {
        "schemaVersion": 1,
        "source": {"filename": path.name, "trackStem": path.stem},
        "duration": round(len(y) / SR, 2),
        "tempo": round(60 * fps / period, 2),
        "analysis": {"method": "mel spectral-flux onsets, autocorrelation tempo with a 120 BPM prior, dynamic-programming beats",
                     "sampleRate": SR, "hop": HOP},
        "beats": rows,
        "strongCues": strong,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("tracks", nargs="+", type=Path)
    ap.add_argument("--out-dir", type=Path)
    a = ap.parse_args()
    for t in a.tracks:
        cues = measure(t)
        out = (a.out_dir or t.parent) / f"{t.stem}.music-cues.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(cues, indent=1))
        print(f"{t.name}: {cues['tempo']} BPM, {len(cues['beats'])} beats, {len(cues['strongCues'])} strong cues -> {out}")


if __name__ == "__main__":
    main()
