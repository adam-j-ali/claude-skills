#!/usr/bin/env python3
"""Audit band tone and dividers on the BUILT pages. Exit 1 on any finding.

Portable across builds: tone is read from each section's own class list, and the
fill tokens are configurable below. Written 2026-08-07 after Adam flagged
"clashing dividers everywhere" on a build whose per-seam shapes all looked
individually correct. It found 11 real issues on the first run.

Three faults this catches, all of which shipped and all of which Adam spotted:

  1. dark-to-dark  — two ink bands in a row merge into one smear with a seam,
                     and no divider rescues it.
  2. wrong fill    — a divider paints the colour of a band that is no longer its
                     neighbour, so the shape reads as a rendering fault.
  3. double seam   — band N has a bottom divider AND band N+1 has a top one, so
                     one seam carries two shapes stacked.

Tone is read from the section's own classes, so it cannot drift from the markup.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

DARK = {"dark", "statband", "ctaband", "phero", "hero", "marquee"}
TINT = {"tint"}

PAPER = "var(--paper)"
LIMEROCK = "var(--limerock)"
INK = "var(--ink)"
OLIVE = "var(--olive)"

FILL_FOR = {"L": PAPER, "T": LIMEROCK, "D": INK, "O": OLIVE}


def _lum(hexv: str) -> float:
    r, g, b = (int(hexv[i:i + 2], 16) for i in (0, 2, 4))
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255


def _sat(hexv: str) -> float:
    v = [int(hexv[i:i + 2], 16) for i in (0, 2, 4)]
    return (max(v) - min(v)) / 255


def derive_tones(root: Path):
    """Build a class -> tone map from the site's OWN stylesheet.

    Hardcoding one project's class vocabulary is exactly why this gate produced
    29 false findings on a correct build: it had never heard of `maroonband` or
    `marq`, and its tint threshold was tuned to a different palette. Reading the
    real background declarations makes it build-agnostic, which is the same
    "match intent, not one project's names" rule the preloader gate needed.
    """
    css = "".join(f.read_text() for f in root.rglob("*.css"))
    variables = {}
    for m in re.finditer(r"--([a-z0-9-]+)\s*:\s*(#[0-9a-fA-F]{6})", css):
        variables[m.group(1)] = m.group(2)[1:]

    def resolve(val: str):
        val = val.strip()
        m = re.match(r"var\(--([a-z0-9-]+)", val)
        if m:
            return variables.get(m.group(1))
        m = re.match(r"#([0-9a-fA-F]{6})", val)
        return m.group(1) if m else None

    tones = {}
    HEXTONE.clear()
    for m in re.finditer(r"\.([a-z][a-z0-9-]*)\s*\{([^}]*)\}", css):
        cls, body = m.group(1), m.group(2)
        bm = re.search(r"(?<!-)background(?:-color)?\s*:\s*([^;}]+)", body)
        if not bm:
            continue
        hexv = resolve(bm.group(1))
        if not hexv:
            continue
        lum, sat = _lum(hexv), _sat(hexv)
        if sat > 0.22 and lum < 0.55:
            tones[cls] = "M"                 # a saturated dark: brand band
        elif lum < 0.55:
            tones[cls] = "D"
        elif lum > 0.985:
            tones[cls] = "L"
        else:
            tones[cls] = "T"
        HEXTONE[hexv.lower()] = tones[cls]
    # the paper is whichever light value the body/root actually uses
    for name in ("paper", "bg", "white", "cream"):
        if name in variables:
            HEXTONE[variables[name].lower()] = "L"
    for name in ("tint", "limerock", "tint-2", "sand", "mist"):
        if name in variables:
            HEXTONE.setdefault(variables[name].lower(), "T")
    return tones


def fill_tone(fill: str) -> str:
    """Classify a divider fill as L/T/D/M without caring how it was written.

    Builds spell the same colour as `var(--paper)` or `#FFFFFF`; comparing the
    literal string makes this gate fire on every divider of a perfectly correct
    build. Hex is classified by luminance, custom properties by name.
    """
    f = fill.strip().lower()
    m = re.match(r"var\(--([a-z0-9-]+)\)", f)
    if m:
        n = m.group(1)
        if n in ("paper", "white", "bg"):
            return "L"
        if n in ("tint", "limerock", "tint-2", "sand"):
            return "T"
        if n in ("maroon", "brand", "red", "accent"):
            return "M"
        return "D"
    m = re.match(r"#([0-9a-f]{6})", f)
    if m:
        h = m.group(1)
        if h in HEXTONE:                     # this site's OWN palette wins
            return HEXTONE[h]
        lum, sat = _lum(h), _sat(h)
        if sat > 0.22 and lum < 0.55:
            return "M"
        if lum < 0.55:
            return "D"
        return "L" if lum > 0.985 else "T"
    return "?"


DERIVED = {}
HEXTONE = {}


def tone(classes: str) -> str:
    c = set(classes.split())
    for k in c:                              # the site's own CSS wins
        if k in DERIVED:
            return DERIVED[k]
    if "statband" in c:
        return "O"
    if c & DARK:
        return "D"
    if c & TINT:
        return "T"
    return "L"


def sections(html: str):
    """Top-level bands in document order, with any dividers they declare."""
    out = []
    # a BAND is a <section>. Matching any <div> whose class contains "hero"
    # also matched .hero-media / .phero-media and invented dozens of findings.
    for m in re.finditer(r'<section class="([^"]*)"', html):
        cls = m.group(1)
        # look ahead only as far as the next band opener
        nxt = html.find('<section class="', m.end())
        chunk = html[m.end(): nxt if nxt > 0 else len(html)]
        # Match a DIVIDER BY VOCABULARY, not by one project's class name, and
        # find its fill wherever it lives. Two things broke this before:
        #   * the fill sits on the <svg> in some builds and the <path> in others
        #   * an optional regex group after a lazy quantifier prefers to match
        #     empty, so `<svg[^>]*?(fill=...)?[^>]*>` silently found nothing
        # Sides: dv-t / dv-b when present, otherwise assume a bottom divider,
        # which is what a bare `.wave` under a hero always is.
        dvs = []
        # SUBSTRING, not \b. A word boundary before the vocabulary word means
        # "topcut" / "bottomcut" / "angledcut" never match, because there is no
        # boundary inside a single word. That is how this gate read ZERO dividers
        # on a build that names them .topcut and .wave, and correctly said BLIND.
        for dm in re.finditer(
                r'<(?:div|span)[^>]*class="([^"]*(?:dv|wave|divider|sep|cut|notch|slant|angle)'
                r'[a-z0-9-]*[^"]*)"',
                chunk):
            tail = chunk[dm.end(): dm.end() + 600]
            fm = re.search(r'\sfill="([^"]+)"', tail)
            if not fm:
                continue
            side = "t" if "dv-t" in dm.group(1) or "-top" in dm.group(1) else "b"
            dvs.append((side, fm.group(1)))
        out.append({"cls": cls, "tone": tone(cls), "dv": dvs})
    return out


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    DERIVED.update(derive_tones(root))
    print(f"tone map derived from this site's CSS: {len(DERIVED)} class(es)")
    _SKIP = {'dist','node_modules','.git','.netlify','build','_tools','tools',
         'generator','qa','screenshots','shots','tmp','originals','raw','source'}
    # rglob, not glob: every multipage build puts pages in directories, and a flat
    # glob read 2 of 21 on a real client site while printing a confident verdict.
    files = sorted(p for p in root.rglob("*.html")
                   if p.name != "ogcard.html"
                   and not (_SKIP & set(p.relative_to(root).parts[:-1])))
    print(f"auditing {len(files)} page(s) in {root.resolve()}")
    bad = 0
    total_dv = 0
    any_bands = False
    for f in files:
        secs = sections(f.read_text())
        any_bands = any_bands or bool(secs)
        total_dv += sum(len(s["dv"]) for s in secs)
        seq = "".join(s["tone"] for s in secs)
        issues = []

        # 1. dark-to-dark. A marquee is a thin rule, so D-marquee-D is deliberate
        #    and reads as one block; only flag full band pairs.
        for i in range(len(secs) - 1):
            a, b = secs[i], secs[i + 1]
            if a["tone"] in "DO" and b["tone"] in "DO" \
               and "marquee" not in a["cls"] and "marquee" not in b["cls"]:
                issues.append(f"dark-to-dark: '{a['cls'][:28]}' -> '{b['cls'][:28]}'")

        # 2 & 3. divider fill must equal the neighbour's tone; one shape per seam
        for i, s in enumerate(secs):
            for side, fill in s["dv"]:
                j = i + 1 if side == "b" else i - 1
                if not (0 <= j < len(secs)):
                    continue
                got, want = fill_tone(fill), secs[j]["tone"]
                if got != "?" and got != want:
                    issues.append(
                        f"divider fill: '{s['cls'][:24]}' dv-{side} paints a {got} colour "
                        f"({fill}) but its neighbour '{secs[j]['cls'][:24]}' is {want}")
                if s["tone"] in "LT" and secs[j]["tone"] in "LT":
                    issues.append(
                        f"no-contrast divider: '{s['cls'][:22]}' dv-{side} sits on a "
                        f"{s['tone']}->{secs[j]['tone']} seam. White and tint differ by about 4%, "
                        f"so the shape reads as a rendering fault. Light-to-light gets nothing.")
            if i + 1 < len(secs):
                if any(d[0] == "b" for d in s["dv"]) and any(d[0] == "t" for d in secs[i + 1]["dv"]):
                    issues.append(f"double seam between '{s['cls'][:24]}' and '{secs[i+1]['cls'][:24]}'")

        status = "ok" if not issues else f"{len(issues)} issue(s)"
        print(f"\n  {f.name:<22} {len(secs):>2} bands  {sum(len(x['dv']) for x in secs)} dv  "
              f"tones {seq:<14} {status}")
        for it in issues:
            print(f"      - {it}")
        bad += len(issues)

    if total_dv == 0 and any_bands:
        print("\nFAIL: this gate inspected ZERO dividers across pages that DO have bands.\n"
              "      It is not seeing the markup. Fix the gate before trusting a pass.")
        return 2
    print(f"\n{total_dv} divider(s) inspected across {len(files)} page(s), {bad} issue(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
