"""Contact sheet of the frames where the screen visibly changed.

    python3 film-sheet.py <outDir> [--threshold 1.5] [--cols 4]

Pairs with film-load.mjs; see references/load-transitions.md.

Reads <outDir>/frames/*.jpg (named by ms since navigation start) and
<outDir>/timeline.json, keeps each frame whose mean pixel difference from the
last KEPT frame exceeds the threshold (0-255 scale), and writes
<outDir>/sheet.jpg with the time and the skeleton count at that moment under
each frame. Prints the number of distinct visual states: a clean load is
usually 2 to 4 (blank or curtain, skeleton, content); more means flashing.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat

out = Path(sys.argv[1])
thr = float(sys.argv[sys.argv.index("--threshold") + 1]) if "--threshold" in sys.argv else 1.5
cols = int(sys.argv[sys.argv.index("--cols") + 1]) if "--cols" in sys.argv else 4

frames = sorted(out.glob("frames/*.jpg"))
timeline = json.loads((out / "timeline.json").read_text()) if (out / "timeline.json").exists() else []
states = [e for e in timeline if e.get("why") != "shift"]


def state_at(ms: int) -> str:
    cur = None
    for e in states:
        if e["t"] <= ms:
            cur = e
        else:
            break
    if not cur:
        return ""
    bits = [f"sk {cur['sk']}", f"text {cur['text']}"]
    if cur.get("pre"):
        bits.append("curtain")
    if cur.get("spin"):
        bits.append(f"spin {cur['spin']}")
    return "  ".join(bits)


kept = []
prev = None
for f in frames:
    im = Image.open(f).convert("RGB")
    if prev is None:
        kept.append((f, im))
        prev = im
        continue
    if im.size != prev.size:
        kept.append((f, im))
        prev = im
        continue
    diff = ImageStat.Stat(ImageChops.difference(im, prev)).mean
    if sum(diff) / 3 > thr:
        kept.append((f, im))
        prev = im

if not kept:
    print("no frames")
    sys.exit(0)

w, h = kept[0][1].size
scale = 360 / w
tw, th = int(w * scale), int(h * scale)
label_h = 34
rows = (len(kept) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (tw + 8) + 8, rows * (th + label_h + 8) + 8), "white")
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 13)
except OSError:
    font = ImageFont.load_default()
for i, (f, im) in enumerate(kept):
    r, c = divmod(i, cols)
    x, y = 8 + c * (tw + 8), 8 + r * (th + label_h + 8)
    sheet.paste(im.resize((tw, th)), (x, y))
    ms = int(f.stem)
    draw.text((x, y + th + 2), f"{ms} ms", fill="black", font=font)
    draw.text((x, y + th + 17), state_at(ms), fill="#555", font=font)
sheet.save(out / "sheet.jpg", quality=80)
print(f"{len(frames)} frames, {len(kept)} distinct states -> {out / 'sheet.jpg'}")
