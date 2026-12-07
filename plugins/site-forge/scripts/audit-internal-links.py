#!/usr/bin/env python3
"""Catch orphan pages: sitemap URLs nothing indexable links to.

Written 2026-08-23 after Ahrefs found junkremoval-demo.example sitting at
health 97 with a single error. `/junk-removal-<city>-st` — the largest city
in the service area — had exactly one inbound internal link, from `/404`, which
is noindex and excluded from the sitemap. To a crawler following links it was
unreachable. Cause was `others = [x for x in TOWNS if ...][:3]`: a five-item peer
list truncated to three, which drops whichever item is DECLARED LAST from every
other item's list.

Two things this checks that no existing site-forge gate did:

1. A page can be in the sitemap, return 200, be internally linked, and still be
   an orphan, because the only page linking to it is noindex. Link sources must
   be filtered to indexable pages or the count is a fiction.
2. Reads the PROJECT ROOT, not dist/. `build/site.py` writes `ROOT/<slug>.html`;
   dist/ is a separate make-dist.py artifact that goes stale silently and will
   happily show you a four-day-old copy of the file you just fixed.

Usage:
    audit-internal-links.py <site-dir>
    audit-internal-links.py --fleet ~/money
"""

import argparse
import collections
import pathlib
import re
import sys

# A page linked only from pages like these is still an orphan to a crawler.
NOINDEX_RE = re.compile(r'name=["\']robots["\'][^>]*content=["\'][^"\']*noindex', re.I)
LOC_RE = re.compile(r"<loc>([^<]+)</loc>")
HREF_RE = re.compile(r'<a\b[^>]*href=(["\'])(.*?)\1', re.I | re.S)

# How many inbound links before a page stops looking fragile. One real inbound
# link is not an orphan but it is one edit away from becoming one.
WEAK_THRESHOLD = 2


# Directories that hold build inputs or artefacts, never servable pages.
SKIP_DIRS = {"dist", "build", "qa", "research", "node_modules", "assets", ".git"}


def canonical_slug(path: str) -> str:
    """One normalisation used for BOTH sitemap URLs and hrefs.

    They must go through the same function. The first version of this gate
    stripped `.html` from hrefs but not from sitemap URLs, so on any site whose
    sitemap carries extensionless-vs-.html URLs the two sides could never match
    and every page looked like an orphan. That alone produced 8 fake findings on
    one site.

    Directory-style pages (`services/index.html`, served as `/services`)
    collapse to their directory, so `services/index`, `services/` and
    `/services` are all the same page.
    """
    path = path.split("#")[0].split("?")[0].strip("/")
    if path.endswith(".html"):
        path = path[:-5]
    if path.endswith("/index"):
        path = path[: -len("/index")]
    return path or "index"


def slug_from_url(url: str, host: str) -> str:
    path = url[len(host):] if url.startswith(host) else url
    return canonical_slug(path)


def normalise_href(href: str) -> str | None:
    """An href as a page slug, or None when it does not point at a local page."""
    href = href.split("#")[0].split("?")[0].strip()
    if not href or href.startswith(("http://", "https://", "mailto:", "tel:", "//", "javascript:")):
        return None
    href = href.lstrip("/")
    if href == "":
        return "index"
    # Ignore asset paths (.pdf, .jpg, ...); we only care about pages.
    tail = href.rsplit("/", 1)[-1]
    if "." in tail and not tail.endswith(".html"):
        return None
    return canonical_slug(href)


def audit(site: pathlib.Path) -> dict | None:
    """Return findings for one site, or None when it is not a built site-forge site."""
    sitemap = site / "sitemap.xml"
    pages = sorted(
        p for p in site.rglob("*.html")
        if not (set(p.relative_to(site).parts[:-1]) & SKIP_DIRS)
    )
    if not sitemap.exists() or not pages:
        return None

    locs = LOC_RE.findall(sitemap.read_text(encoding="utf-8", errors="ignore"))
    if not locs:
        return None
    host = re.match(r"(https?://[^/]+)", locs[0])
    host = host.group(1) if host else ""
    sitemap_slugs = [slug_from_url(u, host) for u in locs]

    slug_of_page = {p: canonical_slug(str(p.relative_to(site))) for p in pages}

    noindex, inbound = set(), collections.defaultdict(set)
    for page in pages:
        if NOINDEX_RE.search(page.read_text(encoding="utf-8", errors="ignore")):
            noindex.add(slug_of_page[page])

    for page in pages:
        me = slug_of_page[page]
        if me in noindex:
            continue  # a noindex page is not a link source a crawler will honour
        html = page.read_text(encoding="utf-8", errors="ignore")
        for _, href in HREF_RE.findall(html):
            target = normalise_href(href)
            if target and target != me:
                inbound[target].add(me)

    # The homepage is the crawl entry point and is reached directly, so it is
    # never an orphan. Without this every single-page site reported its only
    # page as orphaned, which is nonsense: nothing else exists to link to it.
    orphans = [s for s in sitemap_slugs if s != "index" and not inbound.get(s)]
    weak = [
        (s, sorted(inbound[s]))
        for s in sitemap_slugs
        if s != "index" and 0 < len(inbound.get(s, ())) < WEAK_THRESHOLD
    ]
    return {
        "pages": len(pages),
        "sitemap": len(sitemap_slugs),
        "noindex": sorted(noindex),
        "orphans": orphans,
        "weak": weak,
    }


def report(name: str, r: dict) -> int:
    # Counts BEFORE the verdict: a gate that cannot see its subject must not
    # read like a pass.
    print(f"  {name}")
    print(f"    html files {r['pages']} | sitemap URLs {r['sitemap']} | "
          f"noindex (excluded as link sources) {r['noindex'] or 'none'}")
    if r["orphans"]:
        for o in r["orphans"]:
            print(f"    ORPHAN  /{o}  (0 inbound links from any indexable page)")
    for slug, srcs in r["weak"]:
        print(f"    weak    /{slug}  (only {len(srcs)} inbound: {srcs})")
    if not r["orphans"] and not r["weak"]:
        print("    ok")
    return len(r["orphans"])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("site", nargs="?", help="built site directory (the PROJECT ROOT, not dist/)")
    ap.add_argument("--fleet", metavar="DIR", help="audit every built site under DIR")
    args = ap.parse_args()

    if not args.site and not args.fleet:
        ap.error("give a site directory or --fleet DIR")

    targets = []
    if args.fleet:
        root = pathlib.Path(args.fleet).expanduser()
        if not root.is_dir():
            print(f"fleet dir not found: {root}", file=sys.stderr)
            return 2
        targets = sorted(p for p in root.iterdir() if p.is_dir())
    else:
        targets = [pathlib.Path(args.site).expanduser().resolve()]

    print(f"audit-internal-links: scanning {len(targets)} director"
          f"{'y' if len(targets) == 1 else 'ies'}")
    orphans = scanned = 0
    for t in targets:
        r = audit(t)
        if r is None:
            continue
        scanned += 1
        orphans += report(t.name, r)

    if scanned == 0:
        # Loudly, not as a pass. An audit that inspected nothing is a failure.
        print("\nNO BUILT SITES FOUND. Point this at a project ROOT (where "
              "build/site.py writes <slug>.html), not at dist/.", file=sys.stderr)
        return 2

    print(f"\nscanned {scanned} site(s); {orphans} orphan page(s)")
    return 1 if orphans else 0


if __name__ == "__main__":
    sys.exit(main())
