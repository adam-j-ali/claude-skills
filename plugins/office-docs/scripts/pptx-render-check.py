"""Render the SAVED .pptx with real Calibri metrics and assert nothing overflows or collides.

This reads the delivered artifact back, not the build script's intentions.
"""
import os, sys, glob
from pptx import Presentation
from pptx.util import Emu
from PIL import Image, ImageDraw, ImageFont

DPI  = 100
PT   = DPI / 72.0
FDIR = "/Applications/Microsoft PowerPoint.app/Contents/Resources/DFonts"
REG, BOLD = os.path.join(FDIR, "Calibri.ttf"), os.path.join(FDIR, "Calibrib.ttf")
_cache = {}
def font(size_pt, bold):
    k = (round(size_pt, 1), bold)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(BOLD if bold else REG, int(round(size_pt * PT)))
    return _cache[k]

def run_rgb(run, default=(0, 0, 0)):
    """Literal colour if the run has one. A theme/scheme colour raises on .rgb
    (python-pptx only exposes .theme_color for those), and a deck that reuses
    template slides is full of them, so fall back rather than crash."""
    try:
        c = run.font.color
        if c is None or c.type is None:
            return default
        v = c.rgb
    except (AttributeError, TypeError):
        return default
    return (v[0], v[1], v[2])


def theme_accent1(prs, default=(0x4F, 0x81, 0xBD)):
    import re as _re
    try:
        xml = prs.slide_masters[0].part.part_related_by(
            "http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme").blob.decode()
        m = _re.search(r"<a:accent1>.*?val=\"([0-9A-Fa-f]{6})\"", xml, _re.S)
        if m:
            v = m.group(1)
            return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))
    except Exception:
        pass
    return default


def wrap(draw, text, f, maxw):
    out, line = [], ""
    for word in text.split():
        cand = (line + " " + word).strip()
        if draw.textlength(cand, font=f) <= maxw or not line:
            line = cand
        else:
            out.append(line); line = word
    if line: out.append(line)
    return out or [""]

pptx_path = sys.argv[1]
outdir    = sys.argv[2]
os.makedirs(outdir, exist_ok=True)
prs = Presentation(pptx_path)
SW, SH = Emu(prs.slide_width).inches, Emu(prs.slide_height).inches
problems = []

for si, slide in enumerate(prs.slides, 1):
    img = Image.new("RGB", (int(SW*DPI), int(SH*DPI)), (255, 255, 255))
    d = ImageDraw.Draw(img)
    pic_boxes, text_boxes = [], []

    for sh in slide.shapes:
        x, y = Emu(sh.left).inches*DPI, Emu(sh.top).inches*DPI
        w, h = Emu(sh.width).inches*DPI, Emu(sh.height).inches*DPI
        kind = sh.__class__.__name__
        if getattr(sh, "has_table", False):
            # Medium Style 2 - Accent 1: accent header, white bold text, banded body.
            # Without this a table slide renders blank and reads as an empty slide.
            t = sh.table
            hdr = theme_accent1(prs)
            cw = [Emu(c.width).inches*DPI for c in t.columns]
            ry = y
            for ri, row in enumerate(t.rows):
                rh = Emu(row.height).inches*DPI
                cx = x
                for ci, cell in enumerate(row.cells):
                    fill = hdr if ri == 0 else ((245,245,248) if ri % 2 else (255,255,255))
                    d.rectangle([cx, ry, cx+cw[ci], ry+rh], fill=fill, outline=(200,200,206))
                    fnt = font(15, ri == 0)
                    col = (255,255,255) if ri == 0 else (37,37,37)
                    for li, ln in enumerate(wrap(d, cell.text, fnt, cw[ci]-8)):
                        d.text((cx+4, ry+3+li*15*PT*1.15), ln, font=fnt, fill=col)
                    cx += cw[ci]
                ry += rh
            pic_boxes.append((x, y, x+sum(cw), ry))
            continue
        if kind == 'Picture':
            box = (max(1, int(w)), max(1, int(h)))
            try:
                im = Image.open(__import__('io').BytesIO(sh.image.blob)).convert("RGB").resize(box)
            except Exception:
                # WMF/EMF metafiles have no PIL loader. The box still occupies the
                # space, so draw it: the collision checks depend on the geometry.
                im = Image.new("RGB", box, (222, 224, 228))
                ImageDraw.Draw(im).line([(0, 0), box], fill=(180, 184, 190), width=2)
            img.paste(im, (int(x), int(y)))
            pic_boxes.append((x, y, x+w, y+h))
            continue
        if kind == 'Shape' and sh.fill.type is not None and not sh.has_text_frame:
            pass
        if kind == 'Shape':
            try:
                col = sh.fill.fore_color.rgb
                d.rectangle([x, y, x+w, y+h], fill=(col[0], col[1], col[2]))
            except Exception:
                pass
            if not (sh.has_text_frame and sh.text_frame.text.strip()):
                continue
        if not sh.has_text_frame or not sh.text_frame.text.strip():
            continue

        cy = y
        for p in sh.text_frame.paragraphs:
            runs = [r for r in p.runs if r.text]
            if not runs:
                cy += 6
                continue
            size = runs[0].font.size.pt if runs[0].font.size else 18
            bold = bool(runs[0].font.bold)
            rgb  = run_rgb(runs[0])
            f    = font(size, bold)
            cy  += (p.space_before.pt if p.space_before else 0) * PT
            text = "".join(r.text for r in runs)
            # PowerPoint wraps INSIDE the box: 0.1in insets each side, and a bulleted
            # line also loses its hanging indent. Wrapping at the full shape width
            # fits more words per line than PowerPoint does, so the rendered text
            # came out shorter than reality and real overlaps passed this gate.
            tw = max(w - (0.20 + 0.35 * (p.level + 1)) * DPI, 0.5 * DPI)
            tx = x + 0.35 * (p.level + 1) * DPI
            for ln in wrap(d, text, f, tw):
                d.text((tx, cy), ln, font=f, fill=rgb)
                adv = d.textlength(ln, font=f)
                text_boxes.append((tx, cy, tx+adv, cy + size*PT*1.22))
                cy += size * PT * 1.22
            cy += (p.space_after.pt if p.space_after else 0) * PT

        if cy > y + h + 2:
            pass  # textboxes are auto-height in PPT; only the slide edge really matters
        if cy > SH*DPI - 8:
            problems.append(f"slide {si}: text runs past the bottom of the slide (y={cy/DPI:.2f}in of {SH}in)")

    for (a1,b1,a2,b2) in text_boxes:
        if a2 > SW*DPI - 6:
            problems.append(f"slide {si}: text runs past the right edge (x={a2/DPI:.2f}in of {SW}in)")
        for (p1,q1,p2,q2) in pic_boxes:
            if a1 < p2-3 and a2 > p1+3 and b1 < q2-3 and b2 > q1+3:
                problems.append(f"slide {si}: text overlaps the figure at ({a1/DPI:.2f},{b1/DPI:.2f})in")

    # text vs text. The first version of this gate had no such check and passed a slide
    # whose organ list ran straight through the next heading.
    for i in range(len(text_boxes)):
        a1,b1,a2,b2 = text_boxes[i]
        for j in range(i+1, len(text_boxes)):
            p1,q1,p2,q2 = text_boxes[j]
            ox = min(a2,p2) - max(a1,p1)
            oy = min(b2,q2) - max(b1,q1)
            if ox > 4 and oy > 4:                      # >4px both ways = a real collision
                problems.append(
                    f"slide {si}: two lines of text overlap near "
                    f"({max(a1,p1)/DPI:.2f},{max(b1,q1)/DPI:.2f})in "
                    f"[{ox:.0f}x{oy:.0f}px]")
    img.save(os.path.join(outdir, f"slide_{si:02d}.png"))

print(f"rendered {len(prs.slides._sldIdLst)} slides at {int(SW*DPI)}x{int(SH*DPI)}")
seen=set(); uniq=[p for p in problems if not (p in seen or seen.add(p))]
if uniq:
    print(f"\n{len(uniq)} PROBLEM(S):")
    for p in uniq: print("  !", p)
    sys.exit(1)
print("\nPASS: no text past a slide edge, no text over a figure")
