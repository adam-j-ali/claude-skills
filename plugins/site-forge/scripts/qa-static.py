#!/usr/bin/env python3
"""Static gates for a built site: one-file or multi-page. Prints PASS/FAIL with evidence.

    python3 qa-static.py <page.html | dist-dir> [--probe] [--allow=hooks] [--bend-infinite=animation,names]

A directory runs every *.html inside it. Linked stylesheets and scripts are followed
relative to each page, so a multi-file dist is checked as shipped. --probe first feeds the
gates a deliberately broken copy of the first page and prints how many failed: a gate that
cannot fail is not a gate (proven on the seafood build, 2026-09-23: the probe failed 10).

Gates: JS parses (node --check), CSS braces balance, CSP hashes cover inline code, no inline
style attributes, no em/en dashes in visible text, no exclamation marks outside quotes,
infinite animations are rotation-only, shadows neutral (no tinted glow), no duplicate
top-level selectors, type floor (14px, tracking <= .12em), img alt + unique ids + safe
_blank, one-file media blocks match their references, JS hooks have markup, no leftover
template tokens. Visible-text gates skip <q>, <blockquote> and .rv-reply (verbatim quotes).
"""
from __future__ import annotations

import base64
import hashlib
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

ROOT_: Path = Path('.')
ALLOW: set[str] = set()     # --allow=#a,[data-b]: hooks that belong to another build mode, printed, not hidden
BENT: set[str] = set()      # --bend-infinite=name,name: endless animations Adam allowed for this build (ui-rules.md:
                            # a declared bend, recorded in its DESIGN.md), printed every run, never hidden


class Text(HTMLParser):
    """Visible text plus alt/aria-label/title/placeholder; skips script, style, noscript, svg."""
    SKIP = ("script", "style", "noscript", "svg")

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip, self.out = 0, []

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        for k, v in attrs:
            if k in ("alt", "aria-label", "title", "placeholder") and v:
                self.out.append(v)

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.out.append(data.strip())


def visible(html: str) -> str:
    t = Text()
    t.feed(html)
    return "\n".join(t.out)


def strip_media(h: str) -> str:
    return re.sub(r'<script type="text/plain" id="m-[\w-]+">[^<]*</script>', "", h)


def sha(s: str) -> str:
    return "sha256-" + base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()


def resolve(page: Path, root: Path, url: str) -> Path | None:
    """Root-relative URLs resolve from the SITE root, relative ones from the page's folder.
    Resolving "/assets/..." from the page's folder made every subpage's CSS and JS gates run
    against nothing and pass vacuously (caught 2026-09-23 on the seafood build multi-page build)."""
    if url.startswith(("http:", "https:", "//", "data:")):
        return None
    u = url.split("?")[0].split("#")[0]
    p = (root / u.lstrip("/")) if u.startswith("/") else (page.parent / u)
    return p if p.exists() else None


def assets(page: Path, h: str, root: Path) -> tuple[list[str], list[str], list[str]]:
    """Returns (stylesheets as separate sources, scripts, missing asset urls)."""
    sheets = re.findall(r"<style[^>]*>(.*?)</style>", h, re.S)
    js = re.findall(r"<script(?![^>]*\btype=\"(?:text/plain|application/ld\+json|application/json)\")[^>]*>(.*?)</script>", h, re.S)
    missing = []
    for href in re.findall(r'<link[^>]+rel="stylesheet"[^>]+href="([^"]+)"', h) + \
            re.findall(r'<link[^>]+href="([^"]+)"[^>]+rel="stylesheet"', h):
        p = resolve(page, root, href)
        if p:
            sheets.append(p.read_text())
        elif not href.startswith(("http", "//")):
            missing.append(href)
    for src in re.findall(r'<script[^>]+src="([^"]+)"', h):
        p = resolve(page, root, src)
        if p:
            js.append(p.read_text())
        elif not src.startswith(("http", "//")):
            missing.append(src)
    return sheets, [j for j in js if j.strip()], missing


def gates(page: Path, h: str, root: Path | None = None, site_markup: str | None = None) -> list[tuple[str, bool, str]]:
    res = []
    root = root or page.parent
    body = strip_media(h)
    sheets, scripts, missing = assets(page, body, root)
    # comments out before any CSS gate: a comment holding a brace or a font size is not a rule
    sheets = [re.sub(r"/\*.*?\*/", "", x, flags=re.S) for x in sheets]
    css = "\n".join(sheets)
    res.append(("linked CSS and JS resolve", not missing, f"missing: {missing}"))

    bad_js = []
    for i, js in enumerate(scripts):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
            f.write(js)
        r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
        if r.returncode:
            bad_js.append(f"script {i}: {r.stderr.strip()[:200]}")
    res.append(("js parses (node --check)", not bad_js, " | ".join(bad_js)))

    depth, worst = 0, 0
    for ch in re.sub(r'url\([^)]*\)|"[^"]*"|\'[^\']*\'', "", css):
        depth += ch == "{"
        depth -= ch == "}"
        worst = min(worst, depth)
    res.append(("css braces balance", depth == 0 and worst == 0, f"final depth {depth}, min {worst}"))

    m = re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"', h)
    if m and "sha256-" in m.group(1):
        csp = m.group(1)
        miss = [f"style{i}" for i, s in enumerate(re.findall(r"<style[^>]*>(.*?)</style>", h, re.S)) if sha(s) not in csp]
        miss += [f"script{i}" for i, s in enumerate(re.findall(r"<script>(.*?)</script>", h, re.S)) if sha(s) not in csp]
        res.append(("csp hashes cover every inline style and script", not miss, f"unhashed: {miss}"))

    sa = re.findall(r'<[a-z][^>]*\sstyle="[^"]*"', body)
    res.append(("no inline style attributes", not sa, "; ".join(sa[:3])))

    vis = visible(body)
    dashes = [ln for ln in vis.splitlines() if "—" in ln or "–" in ln]
    res.append(("no em/en dashes in visible text", not dashes, " | ".join(dashes[:3])))

    # quoted material is verbatim and never ours: <q>, <blockquote>, owner replies, and any
    # span inside curly quotes. the junk-removal client and the truck client print reviews as &ldquo;...&rdquo; in a <p>,
    # so the curly-quote pass runs on the decoded text, not on the raw markup
    ours = re.sub(r"<q>.*?</q>|<blockquote.*?</blockquote>|<p class=\"rv-reply\">.*?</p>", "", body, flags=re.S)
    bang = [ln for ln in re.sub(r"“[^”]*”", "", visible(ours)).splitlines() if "!" in ln]
    res.append(("no exclamation marks outside quotes", not bang, " | ".join(bang[:3])))

    kf = dict(re.findall(r"@keyframes\s+([\w-]+)\s*\{(.*?\})\s*\}", css, re.S))
    inf = re.findall(r"animation:\s*([\w-]+)[^;}]*infinite", css) + \
        [n for n, in re.findall(r"animation-name:\s*([\w-]+)", css) if re.search(r"animation-iteration-count:\s*infinite", css)]
    bad = sorted({n for n in inf if ("rotate(360deg)" not in kf.get(n, "") or re.search(r"opacity|scale|translate", kf.get(n, ""))) and n not in BENT})
    res.append(("infinite animations are rotation-only", not bad, f"offenders: {bad}"))

    def blurred(layer: str) -> bool:
        """A glow needs blur. `0 1px 0 var(--line)` is a hairline rule drawn with a shadow."""
        bare = re.sub(r"\b(?:rgba?|hsla?|var|color-mix)\([^()]*(?:\([^()]*\)[^()]*)*\)|#[0-9a-fA-F]{3,8}|\binset\b", " ", layer)
        lens = re.findall(r"-?\d*\.?\d+(?:px|rem|em)?", bare)
        return len(lens) >= 3 and float(re.sub(r"[a-z]+$", "", lens[2])) != 0

    tinted = []
    for whole in re.findall(r"(?:box-shadow|drop-shadow)\s*[:(]([^;}]*)", css):
        for sh in re.split(r",(?![^()]*\))", whole):
            if not blurred(sh):
                continue
            for c in re.findall(r"rgba?\(([^)]*)\)", sh):
                nums = [float(x) for x in re.split(r"[,\s/]+", c.strip()) if x]
                if nums[:3] != [0, 0, 0]:
                    tinted.append(sh.strip()[:60])
            if re.search(r"var\(--(?!shadow)[\w-]+\)", sh) and not re.search(r"var\(--(ink|black|shadow)", sh):
                tinted.append(sh.strip()[:60])
            if re.search(r"#[0-9a-fA-F]{3,8}", sh) and not re.search(r"#0{3,6}\b", sh):
                tinted.append(sh.strip()[:60])
    res.append(("shadows neutral (no tinted glow)", not tinted, " | ".join(sorted(set(tinted))[:4])))

    dup = []
    for sheet in sheets:              # per stylesheet: inlined critical CSS legitimately repeats site.css
        top = re.sub(r"@media[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", sheet)
        top = re.sub(r"@(?:font-face|keyframes|supports|layer|container)[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", top)
        seen = set()
        for s in (x.strip() for x in re.findall(r"([^{}]+)\{[^{}]*\}", top)):
            if s in seen:
                dup.append(s)
            seen.add(s)
    res.append(("no duplicate top-level selectors", not dup, ", ".join(dup[:6])))

    small = re.findall(r"font:\s*\d+\s+([\d.]+)(rem|px)", css) + re.findall(r"font-size:\s*([\d.]+)(rem|px)", css)
    # 14px since Oct 13 2026 (Adam): the craft floor. It was 13.5, which passed .85rem
    # (13.6px) labels on 23 sites; each moves to .875rem the next time it is touched.
    tiny = [f"{v}{u}" for v, u in small if (float(v) * 16 if u == "rem" else float(v)) < 14]
    track = [v for v in re.findall(r"letter-spacing:\s*([\d.]+)em", css) if float(v) > .12]
    res.append(("type floor: text >= 14px, tracking <= .12em", not tiny and not track, f"tiny {tiny[:5]} track {track[:5]}"))

    imgs = re.findall(r"<img\b[^>]*>", body)
    noalt = [i[:80] for i in imgs if " alt=" not in i]
    ids = re.findall(r'\sid="([^"]+)"', body)
    dupid = sorted({i for i in ids if ids.count(i) > 1})
    blank = [a[:80] for a in re.findall(r"<a\b[^>]*target=\"_blank\"[^>]*>", body) if "noopener" not in a]
    res.append(("img alt, unique ids, safe _blank", not noalt and not dupid and not blank,
                f"noalt {noalt[:2]} dupid {dupid} blank {blank[:2]}"))

    blocks = set(re.findall(r'<script type="text/plain" id="m-([\w-]+)">', h))
    if blocks:
        refs = set(re.findall(r'data-[mv]="([\w-]+)"', body))
        res.append(("one-file media blocks match references", refs == blocks,
                    f"missing {sorted(refs - blocks)} unused {sorted(blocks - refs)}"))

    js_all = "\n".join(scripts)
    hooks = set(re.findall(r"\$\('(\[data-[\w-]+\]|#[\w-]+)'", js_all)) | \
        set(re.findall(r"querySelector\('(\[data-[\w-]+\]|#[\w-]+)'\)", js_all))
    markup = site_markup if site_markup is not None else body     # a shared script's hooks live on SOME page
    written = "\n".join(re.findall(r"'[^'\n]*<[^'\n]*'", js_all))   # markup the script injects itself

    def present(sel: str) -> bool:
        needle = sel[1:-1].split("=")[0] if sel.startswith("[") else f'id="{sel[1:]}"'
        return needle in markup or needle in written or needle.replace('"', '\\"') in written
    dead = [s for s in hooks if not present(s) and s not in ALLOW]
    res.append(("every JS hook has markup", not dead, f"no markup for {sorted(dead)}"))

    left = re.findall(r"\{\{[^}]*\}\}|<!--@", body)
    res.append(("no template tokens left", not left, str(left[:3])))

    # scraped text keeps its escapes: a review printed "scallops.\n She gave us" on the seafood build for a month
    # (Nov 2 2026); a double-escaped entity prints "&amp;" the same way
    leaked = re.findall(r".{0,30}(?:\\[ntr]|\\u[0-9a-fA-F]{4}|&(?:amp|nbsp|quot|#\d+);).{0,20}", visible(h))
    res.append(("no literal escapes in visible text", not leaked, str(leaked[:2])))
    return res


def probe(page: Path) -> None:
    h = page.read_text()
    broken = re.sub(r"(<p\b)", r'\1 style="color:red"', h, count=1)
    broken = broken.replace("</p>", " — probe!</p>", 1)
    broken = broken.replace(' alt="', ' data-x="', 1)
    broken = re.sub(r"(<p\b[^>]*>)", lambda m: m.group(1) + "probe\\n escape ", broken, count=1)
    # the pulse goes into the page's <style>, or a new one when every rule lives in an external file (a strict-CSP
    # build has no <style>; before Oct 20 2026 the probe silently skipped this gate on such sites)
    pulse = "@keyframes pz{50%{opacity:.4}}.pz{animation:pz 1s infinite;box-shadow:0 0 20px rgba(224,89,47,.6)}"
    broken = (re.sub(r"(<style[^>]*>)", lambda m: m.group(1) + pulse, broken, count=1) if re.search(r"<style[^>]*>", broken)
              else broken.replace("</head>", f"<style>{pulse}</style></head>", 1))
    failed = [n for n, ok, _ in gates(page, broken, ROOT_) if not ok]
    print(f"PROBE: the broken copy failed {len(failed)} gate(s): {failed}")


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    global ROOT_, ALLOW, BENT
    for a in sys.argv[1:]:
        if a.startswith("--allow="):
            ALLOW = set(filter(None, a.split("=", 1)[1].split(",")))
        if a.startswith("--bend-infinite="):
            BENT = set(filter(None, a.split("=", 1)[1].split(",")))
    if ALLOW:
        print(f"allowed hooks (another build mode, not checked): {sorted(ALLOW)}")
    if BENT:
        print(f"declared bend, endless animations allowed for this build: {sorted(BENT)}")
    target = Path(args[0]).expanduser()
    pages = sorted(target.rglob("*.html")) if target.is_dir() else [target]
    ROOT_ = target if target.is_dir() else target.parent
    union = "\n".join(strip_media(p.read_text()) for p in pages) if target.is_dir() else None
    if "--probe" in sys.argv:
        probe(pages[0])
    bad = 0
    for page in pages:
        res = gates(page, page.read_text(), ROOT_, union)
        fails = [r for r in res if not r[1]]
        bad += len(fails)
        print(f"{'PASS' if not fails else 'FAIL'}  {page}  ({len(res) - len(fails)}/{len(res)})")
        for name, _, ev in fails:
            print(f"      {name}: {ev}")
    print("ALL PASS" if not bad else f"{bad} FAILURE(S)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
