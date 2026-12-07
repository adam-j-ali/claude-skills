#!/usr/bin/env python3
"""Cut generated transition clips into one numbered WebP frame sequence for a scroll-scrub hero.

Pillow writes the WebP (this Mac's ffmpeg 4.3.2 has no libwebp). Each clip's last frame is the next
clip's first (both are the shared still), so it is dropped except on the final clip; a light temporal
denoise smooths the Space's 12-frame encoder pulse. Writes frames/f0001.webp ... and frames.json.

Usage: scrub-frames.py [--raw] <out_dir> <width> <clip1.mp4> [clip2.mp4 ...]
  --raw  skip the denoise (Veo clips have no encoder pulse, and the filter would ghost real motion)
"""
import json, subprocess, sys, tempfile
from pathlib import Path

from PIL import Image


def main() -> int:
    args = sys.argv[1:]
    raw = "--raw" in args
    args = [a for a in args if a != "--raw"]
    out, width, clips = Path(args[0]), int(args[1]), [Path(c) for c in args[2:]]
    vf = f"scale={width}:-2:flags=lanczos" if raw else f"atadenoise=s=9,scale={width}:-2:flags=lanczos"
    frames_dir = out / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    for old in frames_dir.glob("f*.webp"):
        old.unlink()
    n, sizes = 0, 0
    for ci, clip in enumerate(clips):
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-vf",
                            vf, f"{td}/p%04d.png"], check=True)
            pngs = sorted(Path(td).glob("p*.png"))
            if ci < len(clips) - 1:
                pngs = pngs[:-1]                      # shared still: the next clip starts on it
            for p in pngs:
                n += 1
                dest = frames_dir / f"f{n:04d}.webp"
                Image.open(p).convert("RGB").save(dest, "WEBP", quality=72, method=6)
                sizes += dest.stat().st_size
    w, h = Image.open(frames_dir / "f0001.webp").size
    (out / "frames.json").write_text(json.dumps({"count": n, "width": w, "height": h, "ext": "webp"}))
    print(f"{n} frames at {w}x{h}, {sizes / 1e6:.1f} MB total, {sizes / n / 1e3:.0f} KB each")
    return 0


if __name__ == "__main__":
    sys.exit(main())
