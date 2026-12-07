#!/usr/bin/env python3
"""Turn a short generated clip into a seamless HD hero loop with local tools only (free).

1. drop 2 frames at each end (Wan's ends are the sharp input photo, so they pop) and smooth the
   Space's 12-frame encoder pulse (atadenoise);
2. splice the loop frame-exactly: play frames k..n-1, blending the last k of them toward frames
   0..k-1 so the final frame IS frame k-1 and the next loop starts at frame k (one ordinary step);
3. play the loop three times, motion-interpolate to exactly 2x the native rate, keep the middle
   copy by frame index (so the interpolation also runs across the seam), scale to 1920 wide.

Usage: make_loop.py <in.mp4> <out.mp4> [overlap_frames=10]
"""
import json, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
from PIL import Image


def run(*a):
    subprocess.run(list(a), check=True)


def main() -> int:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    k = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                      "stream=r_frame_rate", "-of", "json", str(src)], capture_output=True, text=True).stdout)
    num, den = map(int, info["streams"][0]["r_frame_rate"].split("/"))
    fps = num / den
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        run("ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", "atadenoise=s=9", str(td / "c%04d.png"))
        F = [np.asarray(Image.open(f).convert("RGB"), dtype=np.float32) for f in sorted(td.glob("c*.png"))][2:-2]
        n = len(F)
        loop = list(F[k:n - k])
        for j in range(k):                                    # tail of the clip fades into its own opening
            w = (j + 1) / k
            loop.append((1 - w) * F[n - k + j] + w * F[j])
        m = len(loop)
        for i, fr in enumerate(loop * 3):
            Image.fromarray(fr.clip(0, 255).astype(np.uint8)).save(td / f"l{i:04d}.png")
        run("ffmpeg", "-v", "error", "-y", "-framerate", f"{fps:g}", "-i", str(td / "l%04d.png"), "-vf",
            f"minterpolate=fps={2 * fps:g}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,"
            f"trim=start_frame={2 * m}:end_frame={4 * m},setpts=PTS-STARTPTS,scale=1920:-2:flags=lanczos,format=yuv420p",
            "-c:v", "libx264", "-crf", "20", "-preset", "slow", "-movflags", "+faststart", "-an", str(out))
    run("ffmpeg", "-v", "error", "-y", "-i", str(out), "-frames:v", "1", "-q:v", "3", str(out.with_suffix(".jpg")))
    print(f"{n} clean frames -> loop of {m} at {fps:g} fps -> {out.name} at {2 * fps:g} fps, {2 * m} frames")
    return 0


if __name__ == "__main__":
    sys.exit(main())
