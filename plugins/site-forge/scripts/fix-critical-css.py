#!/usr/bin/env python3
"""Inline the above-the-fold CSS into every page of a site, derived from its own
stylesheet and its own markup.

THE BUG THIS FIXES
------------------
WebKit lays out and paints before a pending <link rel=stylesheet> arrives once
its internal timer fires, so Safari and every iOS browser show the raw markup
for a moment. What that looks like is not subtle: on gutter-demo, measured at
390x844 with the stylesheet disabled, the header was 1350px tall -- the logo
painting at its width="320" height="260" attributes and the nav <ul> stacked as
a bullet list with every submenu open -- which pushed the hero to y=1392, off
screen. It "fixes itself" on reload because the second load has the stylesheet in
cache and applies it before first paint. Adam reported it twice.

WHY IT IS GENERATED, NOT HAND-WRITTEN
-------------------------------------
A hand-written subset drifts the moment someone edits the stylesheet, and the
first attempt at this site covered the hero and missed the header entirely. The
block emitted here is the stylesheet's OWN text, and the class list it keys on is
read out of the page's OWN markup, so it works on a site whose header is .hdr and
one whose header is .site-head without being told.

WHAT IT KEEPS
-------------
  * every rule whose selector names a class that appears above <main>
    (the chrome: header, nav, brand, buttons, skip link, preloader) or on the
    first section inside <main> (the hero)
  * every rule that names NO class at all -- that is the base reset. The
    predicate has to be "names no class" rather than a list of allowed tags:
    listing img/li/a as anchors also keeps `.aw-head img` and `.prodgrid li`,
    which is most of a stylesheet.
  * :root and any @media / @supports wrapper with survivors inside it
  * @font-face rules carrying no src:url() -- the metric-matched
    '<Family> Fallback' faces, ~250 bytes, which are what stops the first paint
    from re-wrapping when the real faces land

USAGE
  python3 fix-critical-css.py <site-dir> [--write] [--pages index.html,...]
Without --write it prints what it would do and changes nothing.
"""
from __future__ import annotations

import os
import re
import sys

MARK_OPEN = '<style data-critical="generated">'
MARK_RE = re.compile(r'<style data-critical="generated">.*?</style>\s*', re.S)
# The older hand-written block, so a site that has one gets it replaced rather
# than ending up with two competing inline blocks. Matched on the leading
# /* CRITICAL comment whatever its wording, because those comments differ per
# site AND because one of them contains the literal text "<img>" while
# explaining the bug -- which tripped the concrete-scanning client's own missing-alt gate on every
# page. A comment is not markup, but a regex over raw HTML cannot tell.
LEGACY_RE = re.compile(r"<style>\s*/\*\s*CRITICAL.*?</style>\s*", re.S | re.I)


def strip_comments(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def minify(css: str) -> str:
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>])\s*", r"\1", css)
    return css.replace(";}", "}").strip()


# @import / @charset / @namespace end at a SEMICOLON, not a brace. Left in place
# they glue themselves to the front of the next chunk, which then looks like an
# at-rule and gets dropped -- and on landclearing-demo the next chunk was
# :root, so every CSS variable came out undefined and the header rendered in
# Times at 16px instead of Barlow at 12.8px. Strip them before splitting; the
# real stylesheet still carries them.
_STATEMENT_AT = re.compile(r"@(?:import|charset|namespace)\b[^;{]*;", re.I)


def split_top_level(css: str):
    css = _STATEMENT_AT.sub("", css)
    i, n, depth, start = 0, len(css), 0, 0
    while i < n:
        c = css[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth < 0:                    # a stray top-level } (real, seen in
                depth = 0                    # site.css) would desync everything
                start = i + 1
            elif depth == 0:
                chunk = css[start:i + 1]
                yield ("at" if chunk.lstrip().startswith("@") else "rule", chunk)
                start = i + 1
        i += 1


_NAMED = re.compile(r"\.([A-Za-z][\w-]*)")


def chrome_classes(html: str) -> set[str]:
    """Classes that can occupy the first viewport: the chrome, plus the hero."""
    lo = html.lower()
    b = lo.find("<body")
    m = lo.find("<main")
    top = html[b:m] if (b != -1 and m > b) else html[max(b, 0):max(b, 0) + 8000]
    # the first section inside <main> is the hero; take a generous slice of it
    hero = html[m:m + 4000] if m != -1 else ""
    out: set[str] = set()
    for blob in (top, hero):
        for a in re.findall(r'class="([^"]*)"', blob):
            out.update(a.split())
    return out


def keep_rules(body: str, anchors: set[str]) -> str:
    out = []
    for kind, chunk in split_top_level(body):
        if kind == "at":
            continue
        sel, _, decl = chunk.partition("{")
        if not sel.strip() or not decl.strip():
            continue
        if any(selector_ok(s, anchors) for s in sel.split(",")):
            out.append(chunk)
    return "".join(out)


def selector_ok(sel: str, anchors: set[str]) -> bool:
    named = _NAMED.findall(sel)
    if not named:
        return True                                    # base reset / element rule
    return any(c in anchors for c in named)


def extract(css_text: str, anchors: set[str]) -> str:
    raw = strip_comments(css_text)
    parts = []
    for kind, chunk in split_top_level(raw):
        if kind == "rule":
            sel, _, decl = chunk.partition("{")
            if sel.strip() and decl.strip() and any(
                    selector_ok(s, anchors) for s in sel.split(",")):
                parts.append(chunk)
            continue
        head, _, rest = chunk.partition("{")
        h = head.strip().lower()
        if h.startswith("@font-face"):
            # metric-only fallback faces are tiny and load-bearing; real faces
            # carry a src:url() and would drag a whole font file into the HTML
            if "url(" not in rest.lower():
                parts.append(chunk)
            continue
        if not (h.startswith("@media") or h.startswith("@supports")):
            continue
        inner = keep_rules(rest[:rest.rfind("}")], anchors)
        if inner:
            parts.append(f"{head.strip()}{{{inner}}}")
    return minify("".join(parts))


def local_sheets(html: str, page_dir: str, root: str) -> list[str]:
    """Absolute paths of the same-origin stylesheets this page links, in order."""
    out = []
    for m in re.finditer(r'<link[^>]+rel=["\']?stylesheet["\']?[^>]*>', html, re.I):
        href = re.search(r'href="([^"]+)"', m.group(0))
        if not href:
            continue
        u = href.group(1).split("?")[0]
        if u.startswith("http") or u.startswith("//"):
            continue
        p = os.path.join(root, u.lstrip("/")) if u.startswith("/") \
            else os.path.normpath(os.path.join(page_dir, u))
        if os.path.exists(p):
            out.append(p)
    return out


def process(path: str, root: str, write: bool, revert: bool = False):
    html = open(path, encoding="utf-8").read()
    head_end = html.lower().find("</head>")
    if head_end == -1:
        return None
    if revert:
        out = MARK_RE.sub("", html, count=1)
        if out != html and write:
            open(path, "w", encoding="utf-8").write(out)
        return (os.path.relpath(path, root), 0, 0) if out != html else None

    sheets = local_sheets(html[:head_end], os.path.dirname(path), root)
    if not sheets:
        return None                                    # nothing render-blocking to bridge

    # A page that already inlines more CSS than it links has no gap to bridge:
    # a junk-removal client-junk links only a 4KB fonts.css and carries 78KB of real CSS in a
    # <style>. Adding a block there is pure noise on a paying client's site.
    own = sum(len(b) for b in re.findall(r"<style[^>]*>(.*?)</style>",
                                         MARK_RE.sub("", html[:head_end]), re.S | re.I))
    linked = sum(os.path.getsize(x) for x in sheets)
    if own > linked:
        return None

    anchors = chrome_classes(html)
    css = extract("\n".join(open(s, encoding="utf-8").read() for s in sheets), anchors)
    if not css:
        return None

    # A block that reads var(--x) without carrying the definitions resolves every
    # one of them to nothing: fonts fall back to Times at the initial size and the
    # header comes out the wrong height. That is what an unhandled leading
    # @import did here, silently, on three sites.
    if "var(--" in css and ":root" not in css:
        raise SystemExit(f"{path}: critical css uses CSS variables but carries no "
                         f":root definitions -- refusing to write a block that "
                         f"resolves every var() to nothing")

    cleaned = MARK_RE.sub("", html, count=1)
    cleaned = LEGACY_RE.sub("", cleaned, count=1)
    # sit before the LAST stylesheet link: parsed immediately so it bridges the
    # gap, while the real sheet still lands later and wins the cascade
    links = list(re.finditer(r'<link[^>]+rel=["\']?stylesheet', cleaned[:cleaned.lower().find("</head>")], re.I))
    if not links:
        return None
    at = links[-1].start()
    out = cleaned[:at] + MARK_OPEN + css + "</style>\n" + cleaned[at:]
    if write:
        open(path, "w", encoding="utf-8").write(out)
    return (os.path.relpath(path, root), len(css),
            sum(os.path.getsize(s) for s in sheets))


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    write = "--write" in sys.argv
    revert = "--revert" in sys.argv
    root = os.path.abspath(args[0] if args else ".")
    only = None
    for a in sys.argv[1:]:
        if a.startswith("--pages="):
            only = set(a.split("=", 1)[1].split(","))

    # Recurse. a junk-removal client-v2 (a paying client) uses directory-per-page --
    # about/index.html, junk-removal/cleanouts/index.html -- so a top-level-only
    # walk found 2 of its 21 pages and reported success.
    skip = {"dist", "build", "research", "qa", "node_modules", ".netlify",
            ".git", "assets", "originals", "raw", "source", "_tools", "video"}
    pages = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip and not d.startswith(".")]
        for f in filenames:
            if f.endswith(".html"):
                pages.append(os.path.relpath(os.path.join(dirpath, f), root))
    pages.sort()
    if only:
        pages = [p for p in pages if p in only or os.path.basename(p) in only]
    print(f"{os.path.basename(root)}: {len(pages)} page(s){'' if write else '   (dry run)'}")
    if not pages:
        print("  BLIND: no HTML at the top level of this directory")
        return 0

    done = 0
    for p in pages:
        r = process(os.path.join(root, p), root, write, revert)
        if r is None:
            print(f"  {p:<30} skipped (no local stylesheet, or it already self-inlines)")
            continue
        rel, n, total = r
        done += 1
        if revert:
            print(f"  {rel:<30} generated block removed")
        else:
            print(f"  {rel:<30} {n/1024:5.1f}KB inlined  ({100*n/total:4.1f}% of {total/1024:.0f}KB)")
    print(f"  {done}/{len(pages)} page(s) {'updated' if write else 'would be updated'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
