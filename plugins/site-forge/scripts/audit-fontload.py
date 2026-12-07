#!/usr/bin/env python3
"""Gate: font loading, reveal gating and image sizing. Exit 1 on any HIGH.

Codifies the fixes made across the fleet on 2026-08-05. Every check here exists
because the defect it looks for was measured on a live site, not because it
seemed like a good idea.

  HIGH  font CDN reference       a third-party font request cannot be preloaded
                                 (gstatic URLs are hashed and rotate), and costs
                                 two extra DNS+TLS round trips
  HIGH  missing fallback face    without size-adjust the swap RE-WRAPS the page.
                                 Measured: Georgia rendered 30% wider than
                                 Cormorant Garamond; Arial 47% wider than Big
                                 Shoulders Display
  HIGH  fallback face unused     defining it and leaving it out of the stack
                                 changes nothing, and looks finished
  HIGH  curtain on window.load   waits for every below-fold image, does NOT wait
                                 for fonts: slow AND still snaps
  HIGH  gate waits on lazy img   deadlock. Nothing scrolls while the curtain is
                                 up, so a lazy above-fold image never loads, so
                                 the gate never resolves, so the curtain never
                                 lifts
  HIGH  gate with no deadline    a gate that CAN hang is a way to ship a blank
                                 page
  HIGH  curtain, no <noscript>   with JS off the curtain never lifts at all
  MED   img without width/height reserves no space, so it shoves the page down
                                 when it decodes
  MED   hand-bumped ?v=<int>     a version you will forget to bump; two correct
                                 fixes once read as "still broken" for hours

Usage:  audit-fontload.py <site-dir> [...]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SKIP_DIRS = {"dist", ".git", "node_modules", "research", "src", "_archive",
             "promo", "build", "qa"}
SKIP_FILES = {"ogcard.html"}

RE_CDN = re.compile(r"fonts\.googleapis\.com|fonts\.gstatic\.com|api\.fontshare\.com")
RE_FB_FACE = re.compile(r"font-family:\s*['\"]([^'\"]+) Fallback['\"]")
RE_FACE_BLOCK = re.compile(r"@font-face\s*\{(.*?)\}", re.S)
RE_IMG = re.compile(r"<img\b[^>]*?>", re.S | re.I)
RE_SRC = re.compile(r'\bsrc=(["\'])(.*?)\1')  # quote backref: [^"\'] truncates at an apostrophe
RE_VINT = re.compile(r"\.(?:css|js)\?v=(\d{1,3})(?=[\"'])")
RE_CURTAIN = re.compile(
    r'(?:id|class)="[^"]*\b(?:pre|preloader|loader|splash|curtain|pageload)[a-z-]*\b"',
    re.I)
RE_LOAD_GATE = re.compile(
    r"addEventListener\(\s*['\"]load['\"]\s*,\s*[^)]{0,60}"
    r"(?:finish|reveal|dismiss|hideLoader|go)\b")


def read(site: Path, *exts: str) -> dict[Path, str]:
    out = {}
    for p in sorted(site.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in exts:
            continue
        if SKIP_DIRS & set(p.relative_to(site).parts) or p.name in SKIP_FILES:
            continue
        out[p] = p.read_text(errors="replace")
    return out


def audit(site: Path) -> list[tuple[str, str, str]]:
    findings: list[tuple[str, str, str]] = []
    html = read(site, ".html")
    css = read(site, ".css")
    js = read(site, ".js")
    if not html:
        return [("HIGH", str(site), "no HTML found; is this a site directory?")]

    all_html = "".join(html.values())
    all_css = "".join(css.values())
    all_js = "".join(js.values()) + all_html
    fonts_css = site / "assets" / "fonts" / "fonts.css"
    fonts_text = fonts_css.read_text(errors="replace") if fonts_css.exists() else ""

    # --- 1. no third-party font requests -----------------------------------
    for p, t in {**html, **css}.items():
        body = re.sub(r"/\*.*?\*/", "", t, flags=re.S) if p.name == "fonts.css" else t
        if RE_CDN.search(body):
            findings.append(("HIGH", p.name, "loads fonts from a third-party CDN; "
                                             "self-host so they can be preloaded"))
            break

    # --- 2 & 3. fallback faces exist AND are used --------------------------
    real_families = set()
    for block in RE_FACE_BLOCK.findall(fonts_text):
        m = re.search(r"font-family:\s*['\"]([^'\"]+)", block)
        if m and "Fallback" not in m.group(1):
            real_families.add(m.group(1))
    fb_families = set(RE_FB_FACE.findall(fonts_text))

    if real_families and not fb_families:
        findings.append(("HIGH", "assets/fonts/fonts.css",
                         f"{len(real_families)} font families with NO metric-matched "
                         "fallback; the swap will re-wrap the page"))
    for fam in sorted(real_families - fb_families):
        findings.append(("HIGH", "assets/fonts/fonts.css",
                         f"'{fam}' has no '{fam} Fallback' face"))

    stacks = all_css + all_html
    for fam in sorted(fb_families):
        if f"{fam} Fallback" not in stacks.replace(fonts_text, ""):
            findings.append(("HIGH", "font stacks",
                             f"'{fam} Fallback' is defined but never used in a "
                             "font-family stack, so it does nothing"))

    # --- 4-7. the reveal gate ----------------------------------------------
    has_curtain_pages = [p for p, t in html.items() if RE_CURTAIN.search(t)]
    if has_curtain_pages:
        gated = ("__whenFirstScreenReady" in all_js) or ("firstScreenFonts" in all_js)
        if not gated and RE_LOAD_GATE.search(all_js):
            findings.append(("HIGH", "preloader",
                             "curtain still dismisses on window.load; it waits for "
                             "below-fold images and not for fonts"))
        if gated:
            if "getAttribute('loading')" not in all_js:
                findings.append(("HIGH", "preloader",
                                 "reveal gate does not skip loading=lazy images; "
                                 "an above-fold lazy image deadlocks the curtain"))
            if not re.search(r"setTimeout\(\s*once\s*,\s*\d+\s*\)", all_js):
                findings.append(("HIGH", "preloader",
                                 "reveal gate has no internal deadline; a hung gate "
                                 "leaves a permanently blank page"))
        for p in has_curtain_pages:
            blocks = re.findall(r"<noscript>(.*?)</noscript>", html[p], re.S | re.I)
            if not any(re.search(r"display\s*:\s*none", b, re.I) for b in blocks):
                findings.append(("HIGH", p.name,
                                 "curtain with no <noscript> fallback; with JS off "
                                 "it never lifts"))

    # --- 7b. scrollbar gutter -----------------------------------------------
    # Without it the viewport widens while the preloader locks scrolling, and
    # every line re-wraps 15px the instant the curtain lifts.
    if has_curtain_pages and "scrollbar-gutter" not in (all_css + all_html):
        findings.append(("HIGH", "stylesheet",
                         "no `html{scrollbar-gutter:stable}`; the page shifts 15px "
                         "when the curtain lifts and the scrollbar returns"))

    # --- 7c. the progress bar must count something ---------------------------
    if has_curtain_pages and re.search(r"Math\.random\s*\(", all_js):
        if "__preProgress" not in all_js:
            findings.append(("MED", "preloader",
                             "progress bar driven by Math.random(); it is not "
                             "reporting anything real"))

    # --- 8. image dimensions ------------------------------------------------
    missing = 0
    for t in html.values():
        for tag in RE_IMG.findall(t):
            m = RE_SRC.search(tag)
            if not m or not m.group(2).strip() or m.group(2).startswith("data:"):
                continue
            if not (re.search(r"\bwidth=", tag) and re.search(r"\bheight=", tag)):
                missing += 1
    if missing:
        findings.append(("MED", "images",
                         f"{missing} <img> without width+height; each one shifts "
                         "the page when it decodes"))

    # --- 9. cache busting ---------------------------------------------------
    vints = sorted(set(RE_VINT.findall(all_html)))
    if vints:
        findings.append(("MED", "asset links",
                         f"hand-bumped ?v={','.join(vints)}; use a content hash "
                         "(_tools/hash-assets.py) so it cannot go stale"))
    return findings


def main() -> int:
    targets = [Path(a) for a in sys.argv[1:]] or [Path(".")]
    worst = 0
    for site in targets:
        site = site.resolve()
        pages = [p for p in site.rglob("*.html")
                 if not SKIP_DIRS & set(p.relative_to(site).parts)
                 and p.name not in SKIP_FILES]
        print(f"\nauditing {site}  ({len(pages)} page(s))")
        findings = audit(site)
        if not findings:
            print("  clean")
            continue
        for level, where, msg in sorted(findings, key=lambda f: f[0] != "HIGH"):
            print(f"  [{level:<4}] {where:<28} {msg}")
        highs = sum(1 for f in findings if f[0] == "HIGH")
        print(f"  {len(findings)} finding(s): {highs} high")
        worst = max(worst, 1 if highs else 0)
    return worst


if __name__ == "__main__":
    sys.exit(main())
