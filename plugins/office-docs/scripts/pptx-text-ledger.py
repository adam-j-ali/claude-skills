"""Prove a re-laid-out or restyled deck kept every word: compare the source deck's text,
slide by slide, with the new deck's.

  pptx-text-ledger.py source.pptx new.pptx [--notes] [--no-additions] [--map 1:1,2:2,3:3]

Every source paragraph, table cell, chart title, category and series name must appear
(spacing ignored) on the matching slide of the new deck; a missing one fails (exit 1).
Words the new deck adds are counted per slide and listed. With --no-additions any
added text fails too, which is the bar for "same content, new layout".

Adapted from ppt-master's beautify_inventory.py --verify
(https://github.com/hugohe3/ppt-master, MIT License, Copyright (c) 2025-2026 Hugo He;
full text in LICENSE-ppt-master.txt).
"""
from __future__ import annotations

import argparse
import re
import sys

from pptx import Presentation


def squash(s: str) -> str:
    return re.sub(r"\s+", "", s).casefold()


def shape_strings(shape) -> list[str]:
    out = []
    if shape.shape_type is not None and shape.shape_type == 6:          # group
        for s in shape.shapes:
            out += shape_strings(s)
        return out
    if getattr(shape, "has_text_frame", False) and shape.has_text_frame:
        out += [p.text for p in shape.text_frame.paragraphs]
    if getattr(shape, "has_table", False) and shape.has_table:
        for row in shape.table.rows:
            out += [c.text for c in row.cells]
    if getattr(shape, "has_chart", False) and shape.has_chart:
        ch = shape.chart
        if ch.has_title and ch.chart_title.has_text_frame:
            out.append(ch.chart_title.text_frame.text)
        for plot in ch.plots:
            out += [str(c) for c in plot.categories]
            out += [s.name for s in plot.series if s.name]
    return out


def deck_strings(path: str, notes: bool) -> list[list[str]]:
    slides = []
    for slide in Presentation(path).slides:
        strings = []
        for shape in slide.shapes:
            strings += shape_strings(shape)
        if notes and slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            strings += [p.text for p in slide.notes_slide.notes_text_frame.paragraphs]
        slides.append([s for s in strings if squash(s)])
    return slides


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("new")
    ap.add_argument("--notes", action="store_true", help="hold speaker notes to the same bar")
    ap.add_argument("--no-additions", action="store_true")
    ap.add_argument("--map", help="source:new slide pairs, e.g. 1:1,2:3 (default: same position)")
    a = ap.parse_args()

    src, new = deck_strings(a.source, a.notes), deck_strings(a.new, a.notes)
    if a.map:
        pairs = [tuple(int(x) for x in p.split(":")) for p in a.map.split(",")]
    else:
        if len(src) != len(new):
            print(f"slide count differs: source {len(src)}, new {len(new)}; pass --map")
            return 1
        pairs = [(i, i) for i in range(1, len(src) + 1)]
    missing_total, added_total = 0, 0
    for s, n in pairs:
        have = squash("".join(new[n - 1]))
        missing = [x for x in src[s - 1] if squash(x) not in have]
        pool = squash("".join(src[s - 1]))
        added = [x for x in new[n - 1] if squash(x) not in pool]
        missing_total += len(missing)
        added_total += sum(len(squash(x)) for x in added)
        status = "ok" if not missing and not added else ""
        print(f"slide {s:>3} -> {n:>3}: {len(src[s - 1])} strings, {len(missing)} missing, "
              f"{sum(len(squash(x)) for x in added)} chars added {status}")
        for x in missing:
            print(f"     MISSING  {x[:90]!r}")
        for x in added:
            print(f"     added    {x[:90]!r}")
    print(f"\n{missing_total} missing string(s), {added_total} added character(s)")
    if missing_total or (a.no_additions and added_total):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
