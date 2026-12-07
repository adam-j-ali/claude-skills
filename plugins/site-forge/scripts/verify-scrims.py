#!/usr/bin/env python3
"""Composite the REAL scrim over the REAL photo at the REAL RENDERED box, and measure the
contrast white text actually gets, per text zone, at the 99th-percentile pixel.

This exists because "I still can't read it" is the failure mode, and because the
opposite failure is just as bad: a scrim heavy enough to guarantee legibility
destroys the photograph you paid for. Eyeballing gets both wrong. Solving the
mean gets it wrong too, because the mean passes while the bright patch directly
under the headline fails.

MEASURE THE RENDERED BOX FIRST. `min-height` is a FLOOR, not a cap: a hero
solved against a 720px box actually rendered at 900px, so the solve was against
pixels nobody sees. Re-solving at the true box also found 14% of headroom,
which is 14% more photograph.

`--solve` searches for the LIGHTEST scrim that still clears the target, so the
photo keeps as much of itself as possible.

Exit 1 if any zone falls under the target.

SCOPE. This gate applies only to a site with scrimmed hero images AND the image
index the junk-removal client-lineage builds write (assets/img/index.json, slug -> sizes). With
no index.json it says so and exits 0: there is nothing here for it to measure, and
crashing read like "the site is broken" (on Oct 13 2026 only junkremoval-demo,
landscaping-demo and gutter-demo carried one).

The scrim layers below (HERO, PHERO, HDR) and the text zones are ONE SITE'S:
gutter-demo, copied from ~/money/gutter-demo/assets/css/site.css
(.hero-media::after, .phero-media::after, .hdr:not(.solid)::before) by way of its
build/verify-hero.py. On any other site, copy that site's own gradient stops in
before trusting a number.

Run from the site folder, or set SITE_DIR=<site folder>.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from PIL import Image
import json

TARGET = 7.0          # display type over photography needs margin over the 4.5 floor
# cwd or argv, NEVER a path relative to this script: a vendored tool that
# resolves against its own location looks for images that exist for no project.
import os
ROOT = Path(os.environ.get("SITE_DIR", os.getcwd()))
IMG = ROOT / "assets" / "img"
INDEX = IMG / "index.json"
# Widths come FROM THE INDEX, never from a constant: one source photo tops out at
# 768px and a hardcoded -1600 crashes on it. Loaded in main(), after the check
# that the site has one.
_IDX: dict = {}


def biggest(slug: str) -> Path:
    w = max(w for w, _ in _IDX[slug]["sizes"])
    return IMG / f"{slug}-{w}.jpg"


def srgb(c):
    c /= 255.0
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4


def rel_l(p):
    return .2126 * srgb(p[0]) + .7152 * srgb(p[1]) + .0722 * srgb(p[2])


def ratio_white(L):
    return 1.05 / (L + .05)


def stops(x, pts):
    for i in range(len(pts) - 1):
        x0, a0 = pts[i]
        x1, a1 = pts[i + 1]
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0) if x1 > x0 else 0
            return a0 + (a1 - a0) * t
    return pts[-1][1]


def cover_sampler(im, box_w, box_h, ox, oy):
    """Return f(fx, fy) -> pixel, replicating CSS object-fit:cover exactly.

    Sampling the raw image instead of the cropped one is the single easiest way
    to solve a scrim for pixels the visitor never sees.
    """
    W, Hh = im.size
    px = im.load()
    scale = max(box_w / W, box_h / Hh)
    dw, dh = W * scale, Hh * scale
    off_x = (dw - box_w) * ox
    off_y = (dh - box_h) * oy

    def sample(fx, fy):
        sx = (fx * box_w + off_x) / scale
        sy = (fy * box_h + off_y) / scale
        return px[min(W - 1, max(0, int(sx))), min(Hh - 1, max(0, int(sy)))]
    return sample


# ---- these MUST mirror the layers in .hero-media::after, in the same order ----
HERO = dict(
    base=0.172,
    side=[(0, 0.796), (0.36, 0.733), (0.58, 0.323), (0.8, 0.043), (1, 0.022)],
    top=[(0, 0.365), (0.18, 0.086), (0.36, 0.0), (1, 0.0)],
    bot=[(0, 0.0), (0.74, 0.0), (1, 0.323)],
)
HDR = [(0.00, .90), (0.55, .78), (1.00, .60)]   # .hdr:not(.solid)::before

PHERO = dict(
    base=0.284,
    side=[(0, 0.97), (0.38, 0.911), (0.62, 0.45), (0.84, 0.118), (1, 0.095)],
    top=[(0, 0.379), (0.18, 0.083), (0.36, 0.0), (1, 0.0)],
    bot=[(0, 0.0), (1, 0.0)],
)

HERO_ZONES = {
    "nav strip": (0.00, 0.00, 1.00, 0.13),
    "eyebrow":   (0.02, 0.15, 0.42, 0.23),
    "headline":  (0.02, 0.23, 0.56, 0.62),
    "lede":      (0.02, 0.62, 0.50, 0.78),
    "buttons":   (0.02, 0.78, 0.40, 0.89),
    "hero-meta": (0.02, 0.89, 0.72, 1.00),
}
PHERO_ZONES = {
    "nav strip": (0.00, 0.00, 1.00, 0.22),
    "crumb":     (0.02, 0.36, 0.46, 0.46),
    "headline":  (0.02, 0.46, 0.60, 0.80),
    "lede":      (0.02, 0.80, 0.56, 1.00),
}

def _media_block(html: str, kind: str):
    """Find a hero/photo-header MEDIA WRAPPER and return (slug, focal_y).

    Matched by INTENT, not by one project's class name. Across the fleet the
    wrapper has been called hero-media, phero-media, phero-bg, hero-bg and
    hero-photo; a gate keyed to a single spelling finds nothing on the next site
    and reports that as a clean pass. `kind` is "hero" (home) or "phero" (inner).
    """
    for m in re.finditer(
            r'<div[^>]*class="[^"]*\b' + kind +
            r'[-_]?(?:media|bg|img|image|photo|wrap)?\b[^"]*"[^>]*>(.*?)</div>',
            html, re.S):
        blk = m.group(1)
        slug = re.search(r'/assets/img/([a-z0-9-]+?)-\d+\.(?:avif|webp|jpg|png)', blk)
        if not slug:
            continue
        fy = re.search(r'object-position:\s*[\d.]+%\s+([\d.]+)%', blk)
        return slug.group(1), (float(fy.group(1)) / 100 if fy else 0.42)
    return None


def home_hero(root: Path):
    """The home hero photo, derived from index.html.

    This was hardcoded to one project's slug ("hero-white-colonial"), so the gate
    died with a KeyError on every other site in the fleet -- which reads as "the
    tool is broken here" rather than "the tool only ever ran on one site".
    """
    idx = root / "index.html"
    if not idx.exists():
        return None
    html = idx.read_text()
    return _media_block(html, "hero") or _media_block(html, "phero")


def header_images(root: Path):
    """Derive the inner header photos AND their focal points from the built pages.

    This was a hardcoded list plus a hardcoded 0.42 focal Y. Both went stale the
    moment a page swapped its photo: the gate then audited an image that is no
    longer a header, skipped the one that is, and tested a crop that does not
    ship. A gate that names the wrong target reads exactly like a pass.
    """
    out, seen = [], set()
    for p in sorted(root.glob("*.html")):
        if p.name == "index.html":
            continue
        got = _media_block(p.read_text(), "phero")
        if not got:
            continue
        if got in seen:
            continue
        seen.add(got)
        out.append((p.name, got[0], got[1]))
    return out


def measure(sample, zones, cfg, k=1.0, with_hdr=False):
    """k scales every scrim layer, so a solver can sweep one number."""
    out = {}
    for name, (x0, y0, x1, y1) in zones.items():
        vals = []
        for iy in range(46):
            fy = y0 + (y1 - y0) * (iy / 45)
            for ix in range(58):
                fx = x0 + (x1 - x0) * (ix / 57)
                a = 1 - (1 - min(1, cfg["base"] * k)) \
                      * (1 - min(1, stops(fx, cfg["side"]) * k)) \
                      * (1 - min(1, stops(fy, cfg["top"]) * k)) \
                      * (1 - min(1, stops(fy, cfg["bot"]) * k))
                if with_hdr and name == "nav strip":
                    a = 1 - (1 - a) * (1 - stops((fy - y0) / (y1 - y0), HDR))
                p = sample(fx, fy)
                vals.append(rel_l(tuple(c * (1 - a) for c in p)))
        vals.sort()
        out[name] = ratio_white(vals[int(.99 * len(vals)) - 1])
    return out


def run(label, slug, box, zones, cfg, ox, oy, with_hdr, solve):
    im = Image.open(biggest(slug)).convert("RGB")
    s = cover_sampler(im, *box, ox, oy)
    k = 1.0
    if solve:
        lo, hi = 0.2, 2.5
        for _ in range(18):                       # binary search the lightest pass
            mid = (lo + hi) / 2
            r = measure(s, zones, cfg, mid, with_hdr)
            if min(r.values()) >= TARGET:
                hi = mid
            else:
                lo = mid
        k = hi
    r = measure(s, zones, cfg, k, with_hdr)
    ok = min(r.values()) >= TARGET
    print(f"  {label:<28} k={k:.3f}  " +
          "  ".join(f"{n}:{v:.1f}" for n, v in r.items()) +
          ("  OK" if ok else "  FAIL"))
    return ok, k


def main() -> int:
    solve = "--solve" in sys.argv
    if not INDEX.is_file():
        print(f"verify-scrims: no {INDEX} -- this gate applies only to sites with scrimmed "
              "hero images and an assets/img/index.json (the junk-removal client-lineage builds). "
              "Nothing measured; exit 0.")
        return 0
    _IDX.update(json.load(open(INDEX)))
    print(f"target {TARGET}:1 for white text, measured at the 99th-percentile pixel"
          + ("  [SOLVING for the lightest scrim that passes]" if solve else ""))
    fails = []

    print("\nhome hero (1440x900 box, the height the content actually forces):")
    hh = home_hero(ROOT)
    if not hh:
        print("  no home hero photo found in index.html -- skipped")
    else:
        hslug, hfy = hh
        ok, k = run(f"{hslug} (index.html, y={hfy:.0%})", hslug, (1440, 900),
                    HERO_ZONES, HERO, .50, hfy, True, solve)
        if not ok:
            fails.append("home hero")
        if solve:
            print(f"    -> multiply every HERO stop by {k:.3f}")

    print("\ninner photo headers (1440x460 box):")
    worst = 0
    heads = header_images(ROOT)
    print(f"  header photos in use, read from the built pages: {len(heads)}")
    for page, slug, fy in heads:
        ok, k = run(f"{slug} ({page}, y={fy:.0%})", slug, (1440, 460),
                    PHERO_ZONES, PHERO, .50, fy, True, solve)
        worst = max(worst, k)
        if not ok:
            fails.append(slug)
    if solve:
        print(f"    -> multiply every PHERO stop by {worst:.3f} (worst photo sets it)")

    if fails:
        print("\nFAILING:", ", ".join(fails))
        return 1
    print("\nall zones clear the target")
    return 0


if __name__ == "__main__":
    sys.exit(main())
