#!/usr/bin/env python3
"""Drop media from dist/ that nothing on the site actually references.

    python3 prune-dist.py <dist-dir>

Run it AFTER make-dist.py and BEFORE `netlify deploy`.

make-dist.py withholds by TYPE (no .py, no .md). It cannot know that
`assets/gbp/` is 177 MB of raw Google Business Profile originals used as a
source pool, or that the responsive ladder left 117 orphans behind when a photo
was swapped out. Both were about to be published: unreferenced, uncompressed,
and costing a 321 MB deploy for a site whose homepage weighs 979 KB.

References are collected from HTML **and CSS and JS and the webmanifest**,
because an orphan sweep that only reads HTML is how a previous build deleted
all twelve social cards. Nothing is removed from the project itself, only from
the publish directory, so a re-run of the build restores everything.
"""
import os
import re
import sys

DIST = sys.argv[1] if len(sys.argv) > 1 else "dist"
SCAN_EXT = (".html", ".css", ".js", ".webmanifest", ".xml", ".txt")
MEDIA_EXT = (".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif", ".mp4", ".svg", ".woff2")


def main():
    refs = set()
    for root, _d, files in os.walk(DIST):
        for f in files:
            if not f.endswith(SCAN_EXT):
                continue
            body = open(os.path.join(root, f), encoding="utf-8", errors="ignore").read()
            # a relative url() inside a CSS file resolves against THAT FILE'S
            # directory, not the site root. Treating every reference as
            # root-relative deleted 7 of the 10 woff2 files that
            # assets/fonts/fonts.css asks for -- they were only safe on sites
            # whose CSS happens to use absolute paths. Register both readings;
            # over-keeping is harmless, under-keeping ships 404s.
            here = os.path.relpath(root, DIST)
            for m in re.findall(r'["\'\(\s]([^"\'\(\)\s,]+\.(?:jpg|jpeg|png|webp|avif|gif|mp4|svg|woff2))', body):
                u = m.split("?")[0]
                if not u.startswith(("/", "http")):
                    refs.add(os.path.normpath(os.path.join(here, u)))
                # og:image and twitter:image are ABSOLUTE URLs. Comparing them
                # raw against relative paths marked all nine social cards
                # unreferenced and deleted them on the first live deploy, which
                # is the same way a previous build lost twelve of them. Reduce
                # every reference to a site-root path before comparing.
                u = re.sub(r"^[a-z]+://[^/]+", "", u)
                refs.add(os.path.normpath(u.lstrip("/")))

    # WORK OUT WHAT WOULD GO BEFORE ANYTHING GOES. The first version deleted
    # first and validated after, so its own safety check reported "refusing to
    # publish" about files it had already removed.
    # A frame sequence is addressed by JS as a computed URL ("/assets/seq/hall/frame_" +
    # n + ".webp"), so only the one frame the HTML names survives a literal scan and the
    # other 59 shipped as 404s (the tour-company build, 2026-09-14). Any quoted string in shipped JS
    # that names a directory or file-stem prefix under assets/ keeps everything that
    # starts with it. Over-keeping is harmless; under-keeping ships 404s.
    PREFIX_KEEP = set()
    for root, _, fs in os.walk(DIST):
        for f in fs:
            if f.endswith(".js"):
                js = open(os.path.join(root, f), encoding="utf-8", errors="ignore").read()
                for m in re.finditer(r"""['"](/?assets/[A-Za-z0-9_./-]*?)['"]""", js):
                    s = m.group(1).lstrip("/")
                    if "/" in s and not os.path.splitext(s)[1]:   # a prefix, not a whole file
                        PREFIX_KEEP.add(s)
    keep, drop = [], []
    for root, _d, files in os.walk(DIST):
        for f in files:
            p = os.path.join(root, f)
            if not f.endswith(MEDIA_EXT):
                continue
            rel = os.path.normpath(os.path.relpath(p, DIST))
            hit = rel in refs or any(rel.startswith(pref) for pref in PREFIX_KEEP)
            (keep if hit else drop).append(p)

    if not keep:
        raise SystemExit("prune matched ZERO referenced media: the scan is "
                         "broken, not the site")
    # things whose absence is invisible until someone shares a link
    for must in ("assets/og", "assets/img", "assets/fonts"):
        d = os.path.join(DIST, must)
        if not os.path.isdir(d):
            continue
        survivors = [p for p in keep if os.path.normpath(p).startswith(
            os.path.normpath(d) + os.sep)]
        if not survivors:
            raise SystemExit(
                f"prune would empty {must} ({len(os.listdir(d))} file(s)): "
                f"refusing. Absolute og:image/twitter:image URLs are the usual "
                f"cause; they must be reduced to a root path before comparing.")

    freed = sum(os.path.getsize(p) for p in drop)
    for p in drop:
        os.remove(p)
    for root, dirs, _f in os.walk(DIST, topdown=False):
        for d in dirs:
            try:
                os.rmdir(os.path.join(root, d))
            except OSError:
                pass
    og = os.path.join(DIST, "assets/og")
    print(f"  media referenced: {len(keep)}   unreferenced removed: {len(drop)} "
          f"({freed / 1e6:.1f} MB)")
    if os.path.isdir(og):
        print(f"  social cards surviving: {len(os.listdir(og))}")


if __name__ == "__main__":
    main()
