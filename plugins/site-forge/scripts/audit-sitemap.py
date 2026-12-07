#!/usr/bin/env python3
"""Audit sitemap.xml for the fields Google ACTUALLY reads.

Google's own doc (developers.google.com/search/docs/crawling-indexing/sitemaps/
build-sitemap): "Google ignores <priority> and <changefreq> values", and it uses
<lastmod> "if it's consistently and verifiably accurate."

So the common shape -- changefreq + priority, no lastmod -- ships the two fields
Google throws away and omits the one it reads. Measured 2026-09-05 across this
fleet: 28 of 36 sitemaps had no lastmod, 24 shipped changefreq, 30 shipped priority.

A lastmod is only worth having if it is TRUE. Three ways it is not, all seen live:
  hardcoded   a literal date frozen in the generator, stale from the next edit on
  stamped     datetime.now() at build time, so every page claims to change every build
  derived     a content hash per page, dated only when that page's bytes change  <-- correct

The first two are worse than no lastmod, because Google learns to discount the
field. This flags them separately rather than lumping them together.

  python3 audit-sitemap.py <site-dir>
  python3 audit-sitemap.py --fleet ~/money
"""
from __future__ import annotations

import re
import sys
import collections
from pathlib import Path

NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


def find_sitemap(d: Path):
    for c in (d / "sitemap.xml", d / "dist" / "sitemap.xml"):
        if c.exists():
            return c
    return None


def classify_source(d: Path):
    """How does this site PRODUCE its lastmod? Read the generator, not the output.

    An all-identical set of dates is ambiguous from the XML alone: it is exactly
    what a correct content-derived sitemap looks like the day a site-wide change
    ships. Only the generator distinguishes honest from frozen.
    """
    for f in list(d.rglob("*.py")):
        if any(p in f.parts for p in (".git", "node_modules", "__pycache__")):
            continue
        try:
            txt = f.read_text(errors="ignore")
        except Exception:
            continue
        for line in txt.splitlines():
            if "<lastmod>" not in line:
                continue
            if re.search(r"<lastmod>\s*20\d\d-\d\d-\d\d\s*</lastmod>", line):
                return "hardcoded", f.name
            if re.search(r"\{(today|now|date|stamp)[^}]*\}", line):
                return "stamped", f.name
            return "derived", f.name
    return "none", ""


def audit(d: Path, quiet=False):
    sm = find_sitemap(d)
    if not sm:
        return None
    t = sm.read_text(errors="ignore")
    locs = t.count("<loc>")
    lastmod = re.findall(r"<lastmod>([^<]+)</lastmod>", t)
    cf, pr = t.count("<changefreq>"), t.count("<priority>")
    kind, where = classify_source(d)
    issues = []
    if locs and not lastmod:
        issues.append("HIGH  no <lastmod> -- the ONLY sitemap field Google reads")
    if kind == "hardcoded":
        issues.append(f"HIGH  <lastmod> is a literal date frozen in {where} -- "
                      f"stale from the next edit on, worse than absent")
    if kind == "stamped":
        issues.append(f"HIGH  <lastmod> stamped at build time in {where} -- every page "
                      f"claims to change every build, so Google discounts the field")
    if cf:
        issues.append(f"LOW   {cf} <changefreq> -- Google ignores this")
    if pr:
        issues.append(f"LOW   {pr} <priority> -- Google ignores this")
    if lastmod and len(set(lastmod)) == 1 and kind == "derived":
        issues.append(f"INFO  all {len(lastmod)} dates are {lastmod[0]} -- correct if a "
                      f"site-wide change shipped that day, suspicious otherwise")
    if not quiet:
        print(f"\n{d.name}  ({locs} urls, lastmod={len(lastmod)}, "
              f"changefreq={cf}, priority={pr}, source={kind})")
        for i in issues:
            print(f"    {i}")
        if not issues:
            print("    clean")
    return issues


def main() -> int:
    args = sys.argv[1:]
    if args and args[0] == "--fleet":
        root = Path(args[1]).expanduser() if len(args) > 1 else Path.home() / "money"
        print(f"auditing sitemaps under {root}")
        tally = collections.Counter()
        high = 0
        for d in sorted(p for p in root.iterdir() if p.is_dir()):
            r = audit(d)
            if r is None:
                continue
            tally["sites"] += 1
            for i in r:
                tally[i.split()[0]] += 1
            high += sum(1 for i in r if i.startswith("HIGH"))
        print(f"\n{tally['sites']} sitemap(s); {high} HIGH finding(s)")
        return 1 if high else 0
    d = Path(args[0]).expanduser() if args else Path.cwd()
    r = audit(d)
    if r is None:
        print(f"{d}: no sitemap.xml found")
        return 0
    return 1 if any(i.startswith("HIGH") for i in r) else 0


if __name__ == "__main__":
    sys.exit(main())
