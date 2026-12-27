"""Read a deck's visual identity, then restyle it: theme colours, theme fonts, and
literal colours or typefaces typed straight onto shapes. Text is never touched, and
the script proves it.

  pptx-restyle.py report deck.pptx [--json]
  pptx-restyle.py apply  deck.pptx -o out.pptx
        [--theme-color accent1=1F6FEB --theme-color dk2=1B2A41]
        [--major-font "Georgia"] [--minor-font "Calibri"]
        [--map-color 4472C4=1F6FEB] [--map-font "Comic Sans MS=Calibri"] [--allow-unused]

`report` lists the theme's colour slots and fonts, then what the slides actually use:
literal colours, typefaces and sizes ranked by how much text carries them. A deck
whose shapes carry literal colours will not change colour when the theme does; the
report says so, and --map-color is the fix.

`apply` refuses a --map-color or --map-font that matched nothing (a typo there is
the classic silent no-op) unless --allow-unused, and checks every slide's text is
identical before and after.

Adapted from ppt-master (https://github.com/hugohe3/ppt-master, MIT License,
Copyright (c) 2025-2026 Hugo He; full text in LICENSE-ppt-master.txt): the identity
read (declared theme plus frequency-ranked observed overrides) from
beautify_identity.py, and attribute-scoped literal replacement from update_spec.py.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pptx_pkg import Package, local, q  # noqa: E402

SLOTS = ("dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5",
         "accent6", "hlink", "folHlink")
# Faces PowerPoint ships on Windows and Mac. Anything else may be swapped on another computer.
SAFE_FONTS = {"arial", "arial black", "calibri", "calibri light", "cambria", "cambria math", "candara",
              "century gothic", "consolas", "constantia", "corbel", "courier new", "franklin gothic",
              "garamond", "georgia", "gill sans mt", "impact", "palatino linotype", "segoe ui", "tahoma",
              "times new roman", "trebuchet ms", "verdana", "aptos", "helvetica", "helvetica neue"}
STYLE_PARTS = re.compile(r"^ppt/(slides|slideLayouts|slideMasters|charts|notesSlides|diagrams|theme)/[^/]+\.xml$")


def themes(pkg):
    return sorted(n for n in pkg.parts if re.fullmatch(r"ppt/theme/theme\d+\.xml", n))


def slide_texts(pkg) -> list[str]:
    out = []
    for s in pkg.slides():
        out.append("\x1f".join((t.text or "") for t in pkg.xml(s).iter(q("a:t"))))
    return out


def theme_info(pkg, name):
    root = pkg.xml(name)
    scheme = root.find(f".//{q('a:clrScheme')}")
    colors = {}
    for slot in SLOTS:
        el = scheme.find(q("a:" + slot)) if scheme is not None else None
        if el is None or not len(el):
            continue
        c = el[0]
        colors[slot] = c.get("val") if local(c.tag) == "srgbClr" else f"{c.get('val')} (system, last {c.get('lastClr')})"
    fonts = {}
    for role, tag in (("headings", "a:majorFont"), ("body", "a:minorFont")):
        f = root.find(f".//{q(tag)}")
        if f is not None and f.find(q("a:latin")) is not None:
            fonts[role] = f.find(q("a:latin")).get("typeface")
    return {"name": scheme.get("name") if scheme is not None else None, "colors": colors, "fonts": fonts}


def observed(pkg):
    colors, faces, sizes = Counter(), Counter(), Counter()
    for name in pkg.parts:
        if not STYLE_PARTS.match(name) or name.startswith("ppt/theme/"):
            continue
        root = pkg.xml(name)
        for c in root.iter(q("a:srgbClr")):
            colors[c.get("val", "").upper()] += 1
        if not name.startswith("ppt/slides/"):
            continue
        for r in root.iter(q("a:r")):
            n = len("".join((t.text or "") for t in r.iter(q("a:t"))))
            rpr = r.find(q("a:rPr"))
            if rpr is None:
                continue
            latin = rpr.find(q("a:latin"))
            if latin is not None:
                faces[latin.get("typeface")] += n
            if rpr.get("sz"):
                sizes[int(rpr.get("sz")) / 100] += n
    return colors, faces, sizes


def cmd_report(pkg, a) -> int:
    data = {"themes": {t: theme_info(pkg, t) for t in themes(pkg)}}
    colors, faces, sizes = observed(pkg)
    data["literal_colors"] = colors.most_common(15)
    data["run_typefaces_by_chars"] = faces.most_common(10)
    data["run_sizes_pt_by_chars"] = sizes.most_common(8)
    declared = {f for t in data["themes"].values() for f in t["fonts"].values()}
    data["fonts_not_on_safe_list"] = sorted(
        f for f in declared | set(faces) if f and not f.startswith("+") and f.lower() not in SAFE_FONTS)
    if a.json:
        print(json.dumps(data, indent=2))
        return 0
    for t, info in data["themes"].items():
        print(f"{t}  (colour scheme {info['name']!r})")
        print("   colours: " + ", ".join(f"{k}={v}" for k, v in info["colors"].items()))
        print("   fonts:   " + ", ".join(f"{k}={v}" for k, v in info["fonts"].items()))
    print("literal colours on slides, layouts, masters and charts (count):")
    print("   " + (", ".join(f"{c} x{n}" for c, n in colors.most_common(15)) or "none; colour comes from the theme"))
    print("typefaces typed onto runs (characters carried):")
    print("   " + (", ".join(f"{f} {n}" for f, n in faces.most_common(10)) or "none; text uses the theme fonts"))
    print("run sizes in pt (characters carried; the most common body size is usually the first non-title row):")
    print("   " + (", ".join(f"{s:g}pt {n}" for s, n in sizes.most_common(8)) or "none; sizes come from the layouts"))
    if data["fonts_not_on_safe_list"]:
        print("fonts that may be swapped on another computer: " + ", ".join(data["fonts_not_on_safe_list"]))
    if sum(colors.values()) > 20:
        print("NOTE: many literal colours. Changing a theme slot will not recolour these; map them with --map-color.")
    return 0


def hexval(v: str) -> str:
    v = v.strip().lstrip("#").upper()
    if not re.fullmatch(r"[0-9A-F]{6}", v):
        raise SystemExit(f"{v!r} is not a six-digit hex colour")
    return v


def cmd_apply(pkg, a) -> int:
    before = slide_texts(pkg)
    changes = Counter()
    for spec in a.theme_color:
        slot, value = spec.split("=", 1)
        if slot not in SLOTS:
            raise SystemExit(f"theme slot {slot!r}; choose from {', '.join(SLOTS)}")
        value = hexval(value)
        for t in themes(pkg):
            root = pkg.xml(t)
            for el in root.iter(q("a:" + slot)):
                if el.getparent() is None or local(el.getparent().tag) != "clrScheme":
                    continue
                for child in list(el):
                    el.remove(child)
                new = el.makeelement(q("a:srgbClr"), {"val": value})
                el.append(new)
                changes[f"theme {slot}"] += 1
            pkg.set_xml(t)
    for role, face in (("majorFont", a.major_font), ("minorFont", a.minor_font)):
        if not face:
            continue
        for t in themes(pkg):
            root = pkg.xml(t)
            for f in root.iter(q("a:" + role)):
                latin = f.find(q("a:latin"))
                if latin is not None:
                    latin.set("typeface", face)
                    latin.attrib.pop("panose", None)
                    changes[f"theme {role}"] += 1
            pkg.set_xml(t)
    cmaps = {hexval(k): hexval(v) for k, v in (s.split("=", 1) for s in a.map_color)}
    fmaps = dict(s.split("=", 1) for s in a.map_font)
    hits = Counter()
    for name in list(pkg.parts):
        # the theme's own slots belong to --theme-color; maps are for colours typed onto shapes
        if not STYLE_PARTS.match(name) or name.startswith("ppt/theme/"):
            continue
        root, dirty = pkg.xml(name), False
        if cmaps:
            for c in root.iter(q("a:srgbClr")):
                v = (c.get("val") or "").upper()
                if v in cmaps:
                    c.set("val", cmaps[v]); hits[f"color {v}"] += 1; dirty = True
        if fmaps:
            for tag in ("a:latin", "a:ea", "a:cs", "a:sym"):
                for f in root.iter(q(tag)):
                    if f.get("typeface") in fmaps:
                        hits[f"font {f.get('typeface')}"] += 1
                        f.set("typeface", fmaps[f.get("typeface")])
                        f.attrib.pop("panose", None)
                        dirty = True
        if dirty:
            pkg.set_xml(name)
    unused = [f"color {k}" for k in cmaps if not hits[f"color {k}"]] + \
             [f"font {k}" for k in fmaps if not hits[f"font {k}"]]
    for k, v in sorted({**changes, **hits}.items()):
        print(f"   {k}: {v} change(s)")
    if unused and not a.allow_unused:
        raise SystemExit(f"these mappings matched nothing (typo, or the deck uses theme colours there): {unused}")
    if not changes and not hits:
        raise SystemExit("nothing to change")
    pkg.save(a.out)
    after = slide_texts(Package(a.out))
    if after != before:
        bad = [i + 1 for i, (x, y) in enumerate(zip(before, after)) if x != y]
        raise SystemExit(f"TEXT CHANGED on slides {bad}: restyle must never touch text")
    print(f"text identical on all {len(after)} slides; wrote {a.out}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("report"); r.add_argument("deck"); r.add_argument("--json", action="store_true")
    p = sub.add_parser("apply"); p.add_argument("deck"); p.add_argument("-o", "--out", required=True)
    p.add_argument("--theme-color", action="append", default=[])
    p.add_argument("--major-font"); p.add_argument("--minor-font")
    p.add_argument("--map-color", action="append", default=[])
    p.add_argument("--map-font", action="append", default=[])
    p.add_argument("--allow-unused", action="store_true")
    a = ap.parse_args()
    pkg = Package(a.deck)
    if a.cmd == "report":
        return cmd_report(pkg, a)
    if os.path.abspath(a.out) == os.path.abspath(a.deck):
        raise SystemExit("write to a new file, not over the source deck")
    return cmd_apply(pkg, a)


if __name__ == "__main__":
    sys.exit(main())
