#!/usr/bin/env python3
"""Cut a full-page capture into viewport-height frames and tile them into contact sheets.

    python3 contact-sheet.py <capture.png> <frame_h> [--cols 5] [--rows 1] [--scale 0.8]

A full-page screenshot of a 15,000px page is unreadable as one image and costs a lot to look at.
Cut at the viewport height (844 for a 390x844 phone, 900 for 1440x900) and each frame is one
screen as a visitor sees it, labelled with its scroll offset. Five phone frames at 0.8 make a
~1600px sheet; three desktop frames at 0.36 do the same. Writes <capture>-s1.png, -s2.png ...
beside the input and prints their paths.

Take the capture at DPR 1 (`emulate` 390x844x1): at DPR 3 a long page exceeds Chrome's 16,384px
texture limit. Scroll the page top to bottom first so lazy images and one-shot reveals have run.
A blank band inside a pinned section is the pin's scroll distance, not a defect.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("capture", type=Path)
    ap.add_argument("frame_h", type=int, help="viewport height in capture pixels")
    ap.add_argument("--cols", type=int, default=5)
    ap.add_argument("--rows", type=int, default=1)
    ap.add_argument("--scale", type=float, default=0.8)
    a = ap.parse_args()

    im = Image.open(a.capture).convert("RGB")
    W, H = im.size
    frames = [im.crop((0, y, W, min(y + a.frame_h, H))) for y in range(0, H, a.frame_h)]
    fw, fh, gap, label = int(W * a.scale), int(a.frame_h * a.scale), 8, 18
    per = a.cols * a.rows
    for s in range(0, len(frames), per):
        chunk = frames[s:s + per]
        rows = (len(chunk) + a.cols - 1) // a.cols
        sheet = Image.new("RGB", (a.cols * (fw + gap) - gap, rows * (fh + gap + label) - gap), (255, 0, 255))
        d = ImageDraw.Draw(sheet)
        for i, f in enumerate(chunk):
            x, y = (i % a.cols) * (fw + gap), (i // a.cols) * (fh + gap + label)
            sheet.paste(f.resize((fw, int(f.height * a.scale)), Image.LANCZOS), (x, y + label))
            d.text((x + 2, y + 2), f"#{s + i + 1}  y={(s + i) * a.frame_h}", fill=(0, 0, 0))
        out = a.capture.with_name(f"{a.capture.stem}-s{s // per + 1}.png")
        sheet.save(out)
        print(out, sheet.size)


if __name__ == "__main__":
    main()
