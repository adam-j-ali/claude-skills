#!/usr/bin/env python3
"""audit-critical-css.py -- catch the "hero is HUGE on first load" bug statically.

WHY THIS EXISTS
---------------
2026-08-11, reported by Adam on a live client site: "the background title image
at the top is huge, when u refresh it fixes itself". Root cause was NOT the hero
CSS, which was correct. It was that ALL of it lived in site.css and nothing was
inlined. Until that file arrives over the network:

  * the media wrapper is a static block instead of position:absolute;inset:0
  * so the hero <img> falls back to its width="2400" ATTRIBUTE and renders
    ~2400px wide, blowing the document out sideways
  * and .pre (the preloader that should have masked all of this) is not
    position:fixed either, so it covers nothing

A cached stylesheet applies before first paint; a cold one does not. That is the
whole "fixed itself on refresh" behaviour. Safari shows it most readily because
it is the strictest implementer of preload/render ordering.

A fleet sweep found FIVE sites with the same defect. Every markup-level gate
passed all of them, because the markup was never wrong.

WHAT IT CHECKS (per page)
-------------------------
1. an inline <style> exists in <head> and precedes the LAST stylesheet link
   (sitting between fonts.css and site.css is correct, not a defect)
2. that block constrains images: a selector ending in `img` carrying BOTH
   width:100% and object-fit
3. if the page renders a .pre preloader, the block pins it position:fixed
4. THE HEADER, added 2026-08-11 after this gate passed a site that still had the
   bug. It only ever looked at the hero. On gutter-demo the unstyled header
   measured 1350px tall on a 390x844 phone -- the logo painted at its
   width="320" height="260" attributes and the nav <ul> stacked with every
   submenu open -- which pushed the hero to y=1392, entirely off screen. So:
   every <img> in the chrome above <main> that carries a width attribute must be
   sized by the inline block, and every nav <ul> in it must have a display set.
5. reports the largest width= attribute on the page as the blast radius

IT PRINTS ITS COUNTS BEFORE ITS VERDICT, and returns BLIND rather than OK when
it found no pages or no oversized images -- a gate that cannot see its subject
reads exactly like a pass.

USAGE
  python3 audit-critical-css.py [dir]        # default: cwd
  exit 0 = clean/blind, 1 = findings
"""
import re
import sys
from pathlib import Path

SKIP = {"node_modules", ".git", ".netlify", "build", "qa", "research",
        "originals", "raw", "source", "_tools", "tmp"}
# Anything wider than this can overflow a phone AND most laptops when unstyled.
BIG = 900


def head_of(html: str) -> str:
    i = html.lower().find("</head>")
    return html[:i] if i != -1 else html


def inline_blocks(head: str) -> list[str]:
    return re.findall(r"<style[^>]*>(.*?)</style>", head, re.S | re.I)


def local_sheets(head: str) -> list[str]:
    """Same-origin stylesheet links only.

    A page whose ONLY <link rel=stylesheet> are a Google Fonts sheet and a CDN
    utility sheet, with all of its own CSS inline, has no gap to bridge: nothing
    render-blocking is pending that lays the page out. Counting those cost this
    gate its credibility on the first fleet run -- it reported the fully-inlined
    single-page builds as broken, which is exactly backwards.
    """
    out = []
    for m in re.finditer(r"<link[^>]+rel=[\"']?stylesheet[^>]*>", head, re.I):
        href = re.search(r'href="([^"]+)"', m.group(0))
        if not href:
            continue
        u = href.group(1)
        if not (u.startswith("http") or u.startswith("//")):
            out.append(u)
    return out


def chrome_of(html: str) -> str:
    """Markup between <body> and the first <main>: the header and anything above it.

    This is the region a visitor is staring at during the unstyled window, and
    it is the region the original version of this gate never looked at.
    """
    lo = html.lower()
    i = lo.find("<body")
    j = lo.find("<main")
    if i == -1:
        return ""
    return html[i:j] if j > i else html[i:i + 6000]


def _sized_by(crit: str, classes: set[str], prop: str) -> bool:
    """Is some rule in `crit` whose selector names one of `classes` setting `prop`?"""
    for rule in re.finditer(r"([^{}]+)\{([^}]*)\}", crit):
        sel, body = rule.group(1), rule.group(2).replace(" ", "")
        if not re.search(rf"(^|[^-\w]){prop}\s*:", body):
            continue
        if any(c in re.findall(r"\.([A-Za-z][\w-]*)", sel) for c in classes):
            return True
    return False


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    if not root.is_dir():
        print(f"FAIL: {root} is not a directory")
        return 2

    files = sorted(
        p for p in root.rglob("*.html")
        if not (SKIP & set(p.relative_to(root).parts[:-1]))
    )
    print(f"auditing {len(files)} page(s) in {root.resolve()}")
    if not files:
        print("BLIND: no HTML found. Wrong directory?")
        return 0

    findings: list[str] = []
    pages_with_big = 0
    biggest = 0
    chrome_imgs = chrome_menus = inlined_pages = 0

    for f in files:
        rel = f.relative_to(root)          # NOT f.name: a stale dist/ copy and its
        html = f.read_text(errors="ignore")  # source read as the same finding, which
        head = head_of(html)                 # is how 17 findings looked like 17 pages
        crit_all = "\n".join(inline_blocks(head))
        chrome = chrome_of(html)

        if not local_sheets(head):
            # all CSS is already inline (or only third-party font/CDN sheets are
            # linked): there is no pre-stylesheet window to protect
            inlined_pages += 1
            continue

        # --- the header, which is what a visitor actually sees flash ----------
        for tag in re.finditer(r"<img\b[^>]*>", chrome):
            t = tag.group(0)
            w = re.search(r'\bwidth="(\d+)"', t)
            if not w or int(w.group(1)) < 100:
                continue                       # already small enough to be harmless
            chrome_imgs += 1
            # a logo is nearly always sized by an ancestor rule, so accept any
            # `… img{…height|width…}` in the block rather than demanding the
            # element carry its own class.
            ok = any(re.search(r"(^|[^-\w])(height|width)\s*:",
                               r.group(2).replace(" ", ""))
                     for r in re.finditer(r"([^{}]*\bimg)\s*\{([^}]*)\}", crit_all))
            if not ok:
                findings.append(
                    f"{rel}: header <img width=\"{w.group(1)}\"> is not sized by the "
                    f"inline critical CSS, so it paints {w.group(1)}px wide until "
                    f"the stylesheet lands.")

        for ul in re.finditer(r"<ul\b([^>]*)>(.*?)</ul>", chrome, re.S | re.I):
            attrs, body = ul.group(1), ul.group(2)
            if body.lower().count("<li") < 3:
                continue
            m = re.search(r'class="([^"]*)"', attrs)
            if not m:
                continue
            chrome_menus += 1
            classes = set(m.group(1).split())
            if not _sized_by(crit_all, classes, "display"):
                findings.append(
                    f"{rel}: nav <ul class=\"{m.group(1)}\"> has no display set in "
                    f"the inline critical CSS, so it stacks as a bullet list "
                    f"(with every submenu open) until the stylesheet lands.")

        widths = [int(w) for w in re.findall(r"<img[^>]*\bwidth=\"(\d+)\"", html)]
        big = [w for w in widths if w >= BIG]
        if big:
            pages_with_big += 1
            biggest = max(biggest, max(big))
        else:
            # nothing on this page can blow out; the checks below are moot
            continue

        blocks = inline_blocks(head)
        crit = "\n".join(blocks)

        if not blocks:
            findings.append(
                f"{rel}: NO inline critical CSS, and an <img width=\"{max(big)}\"> "
                f"on the page. Until site.css lands that image renders at "
                f"{max(big)}px wide.")
            continue

        # Must come before the LAST stylesheet link -- NOT the first. A site may
        # load fonts.css before site.css, and sitting between them is correct:
        # the block is parsed immediately (so it bridges the gap) while site.css
        # still lands later and wins the cascade with its fuller rules. Checking
        # against the FIRST link flagged 12 correct pages on landclearing-demo.
        links = [m for m in re.finditer(r"<link[^>]+rel=[\"']?stylesheet[^>]*>", head, re.I)
                 if not re.search(r'href="(?:https?:)?//', m.group(0))]
        m_style = re.search(r"<style[^>]*>", head, re.I)
        if links and m_style and m_style.start() > links[-1].start():
            findings.append(
                f"{rel}: inline <style> comes after EVERY stylesheet link, so the "
                f"real stylesheet has already applied and this block can only "
                f"override it, never bridge the gap it exists for.")

        # the actual constraint: some `... img ... { ... width:100% ... object-fit ... }`
        # Test each comma-separated selector on its own. Requiring the GROUP to
        # end in `img` missed the portfolio build's `.hero-media img,.hero-media video{...}`
        # and reported 9 pages broken whose hero measured identically styled and
        # unstyled (390x844 both ways).
        constrained = False
        for rule in re.finditer(r"([^{}]+)\{([^}]*)\}", crit):
            body = rule.group(2).replace(" ", "")
            if "width:100%" not in body or "object-fit" not in body:
                continue
            if any(sel.strip().endswith("img") for sel in rule.group(1).split(",")):
                constrained = True
                break
        if not constrained:
            findings.append(
                f"{rel}: inline critical CSS present but it never constrains an "
                f"image (needs a `… img{{width:100%;height:100%;object-fit:cover}}` "
                f"rule). Largest img attribute is {max(big)}px.")

        # the preloader can only mask the flash if it is itself pinned
        if re.search(r'class="[^"]*\bpre\b[^"]*"', html):
            pre_fixed = any(
                "position:fixed" in r.group(1).replace(" ", "")
                for r in re.finditer(r"\.pre\s*\{([^}]*)\}", crit))
            if not pre_fixed:
                findings.append(
                    f"{rel}: page renders a .pre preloader but the inline CSS "
                    f"does not pin it position:fixed, so it covers nothing during "
                    f"the very window it exists for.")

    print(f"pages carrying an img wider than {BIG}px: {pages_with_big}"
          f"   largest width attribute seen: {biggest or 'none'}")
    print(f"header images checked: {chrome_imgs}   nav lists checked: {chrome_menus}")
    print(f"pages with no local stylesheet (all CSS inline): {inlined_pages} -- skipped")

    if pages_with_big == 0 and chrome_imgs == 0 and chrome_menus == 0:
        print("BLIND: no oversized image and no header chrome, so this gate proved nothing.")
        return 0

    print()
    if findings:
        for x in findings:
            print("  - " + x)
        print(f"\n{len(findings)} finding(s)")
        return 1
    print("clean: every page with a large image inlines a constraint before its stylesheet")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
