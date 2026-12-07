#!/usr/bin/env python3
"""Every href, src, poster, srcset and root-relative content= in the shipped HTML must resolve.

The orphan audit answers "is any page unreachable"; this answers the other half: "does any
link, image, video or poster point at nothing". It exists because a card's href was built
from a content slug (`/hajj-umrah`) while the page lived at `/pilgrimages/hajj-umrah`, it
404'd live, and no gate saw it (the tour-company build, 2026-09-14).

Usage:
    python3 audit-dead-targets.py <site-root>          # exit 1 on any dead target
    python3 audit-dead-targets.py dist --host <domain> # also check absolute URLs on the site's own host
    python3 audit-dead-targets.py dist --tel +12025550100,+18005550199 --mailto info@example.com
                                                       # every tel:/mailto: must be one of these
    python3 audit-dead-targets.py --probe              # prove the gate on a built-in broken fixture

Since 2026-10-13 it also carries the generic passes of gutter-demo's build/audit-links.py:
  - IN-PAGE ANCHORS. `href="#team"` must name an id (or <a name>) on the same page, and
    `/about/#team` must name one on about's page. `#` alone and `#top` (which the HTML spec
    scrolls to the top with no element) are fine. An id a script adds after load reads as
    missing here: give it a real id in the markup.
  - OUTBOUND URL SHAPES that answer 200 and show the wrong thing (see
    references/verify-outbound-links.md): a Google Maps /maps/place/<name>/@lat,lng with no
    data= payload (a blank map; Google drops the name), and a Google search with a #lrd=
    fragment (needs a knowledge panel to render on a cold load). Facebook /pages/ and /p/
    display URLs and Nextdoor /page/ URLs that redirect to a canonical form print as WARN and
    don't fail the run.
  - TEL AND MAILTO, only when --tel / --mailto name the real values: every tel: link must
    be one of the numbers (compared as digits, a 10-digit number read as +1) and every
    mailto: one of the addresses. a1's hardcoded numbers stay in a1's own copy.
  - FORM action= targets resolve like any other link.

Since 2026-09-23 it also reads the three things the dist pruner has actually deleted:
CSS url() (read against the STYLESHEET's own folder, as a browser does: fonts.css names its
fonts relatively), preload imagesrcset, and, with --host, every absolute URL on the site's own
host in the HTML, sitemap.xml and web manifest (og:image, twitter:image, JSON-LD, canonical).
Run it on dist/ after prune-dist.py and before any deploy.

Resolution follows Netlify's static serving:
    /x        -> x, x.html, x/index.html        /x/  -> x/index.html
    rel/path  -> relative to the page's directory
    #frag, mailto:, tel:, sms:, http(s)://, //, data:, javascript:  -> skipped
    ?v=hash and #frag suffixes are stripped before lookup
Directories named in SKIP_DIRS (sources, research, dist, node_modules) are not pages.
"""
import re
import shutil
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

ATTR = re.compile(r'\b(href|src|poster|content|action)\s*=\s*["\']([^"\']+)["\']', re.I)
SRCSET = re.compile(r'\b(?:image)?srcset\s*=\s*["\']([^"\']+)["\']', re.I)
CSSURL = re.compile(r'url\(\s*["\']?([^"\')]+?)["\']?\s*\)', re.I)
MANIFEST_SRC = re.compile(r'"src"\s*:\s*"([^"]+)"')
SKIP = ("#", "mailto:", "tel:", "sms:", "http://", "https://", "//", "data:", "javascript:")
SKIP_DIRS = {"node_modules", "research", "video", "dist", ".netlify", "build", "__pycache__", "_retired"}
# ids and <a name> targets. The lookbehind keeps data-id= and aria-id= from counting.
IDS = re.compile(r'(?<![\w-])id\s*=\s*["\']([^"\']+)["\']', re.I)
NAMES = re.compile(r'<a\b[^>]*?(?<![\w-])name\s*=\s*["\']([^"\']+)["\']', re.I)
# Outbound shapes that answer 200 and render the wrong thing: these FAIL the run.
BANNED = [
    (re.compile(r"google\.[a-z.]+/maps/place/[^/?#]+/@[-\d.,z]+/?$", re.I),
     "maps/place/<name>/@lat,lng with no data= payload: Google drops the name and shows "
     "a blank map at those coordinates"),
    (re.compile(r"google\.[a-z.]+/search\?[^\"']*#lrd=", re.I),
     "Google search + #lrd fragment: depends on a knowledge panel rendering for a plain-text "
     "query, and the fragment isn't honoured on a cold load"),
]
# Display URLs that 301 to a canonical form: WARN only (the link works, one redirect late).
REDIRECTS = [
    (re.compile(r"facebook\.com/(?:pages/|p/)", re.I),
     "Facebook display URL; ship facebook.com/profile.php?id=<page id>"),
    # Nextdoor flipped its canonical form: on Nov 2 2026 /page/<slug>/ 302'd to /pages/<slug> and
    # /pages/ answered 200 (curl, browser UA and plain). The old rule warned on every correct link.
    (re.compile(r"nextdoor\.com/page/", re.I),
     "Nextdoor /page/<slug>/ 302s to /pages/<slug> (since Nov 2026)"),
]


def pages(root: Path):
    for p in sorted(root.rglob("*.html")):
        if not (set(p.relative_to(root).parts[:-1]) & SKIP_DIRS):
            yield p


def targets(html: str):
    """(attribute, value) for every link-shaped value; srcset candidates come back as "src"."""
    for m in ATTR.finditer(html):
        attr, val = m.group(1).lower(), m.group(2).strip()
        if attr == "content" and not val.startswith("/"):
            continue  # meta content is only a local path when it starts with /
        yield attr, val.replace("&amp;", "&")
    for m in SRCSET.finditer(html):
        for cand in m.group(1).split(","):
            parts = cand.strip().split()
            if parts:
                yield "src", parts[0]


def target_file(root: Path, page: Path, url: str):
    """The file a local URL is served from (Netlify's rules), or None if nothing is."""
    url = unquote(url.split("#", 1)[0].split("?", 1)[0])
    if not url:
        return page
    if url.startswith("/"):
        base, rel = root, url.lstrip("/")
    else:
        base, rel = page.parent, url
    cand = (base / rel) if rel else base
    if cand.is_file():
        return cand
    if url.endswith("/") or cand.is_dir():
        return cand / "index.html" if (cand / "index.html").is_file() else None
    for c in (Path(str(cand) + ".html"), cand / "index.html"):
        if c.is_file():
            return c
    return None


def resolves(root: Path, page: Path, url: str) -> bool:
    return target_file(root, page, url) is not None


_ID_CACHE: dict = {}


def page_ids(path: Path) -> set:
    if path not in _ID_CACHE:
        html = path.read_text(errors="ignore")
        _ID_CACHE[path] = set(IDS.findall(html)) | set(NAMES.findall(html))
    return _ID_CACHE[path]


def anchor_missing(ids: set, frag: str) -> bool:
    frag = unquote(frag)
    if not frag or frag.startswith("!") or frag.startswith(":~:"):
        return False      # bare '#', hashbang routes, text fragments
    if frag.lower() == "top" and frag not in ids:
        return False      # the HTML spec scrolls '#top' to the top with no element
    return frag not in ids


def tel_digits(v: str) -> str:
    d = re.sub(r"\D", "", v)
    return "1" + d if len(d) == 10 else d


def same_host(text: str, host: str):
    """Absolute URLs on the site's own host, as root paths (og:image, JSON-LD, canonical, sitemap)."""
    pat = re.compile(r'https?://' + re.escape(host) + r'(/[^"\'\s<>)\\]*)?', re.I)
    for m in pat.finditer(text):
        yield m.group(0), (m.group(1) or "/")


def shipped(root: Path, pattern: str):
    for p in sorted(root.rglob(pattern)):
        if not (set(p.relative_to(root).parts[:-1]) & SKIP_DIRS):
            yield p


def audit(root: Path, host: str = "", tels=None, mails=None, stats=None):
    """Dead targets as (page, url) pairs, the original contract. With stats (a dict) it
    also fills stats["problems"] with (kind, page, url, why) for the anchor, shape and
    tel/mailto passes, stats["warn"] with redirect shapes, and the inspected counts."""
    st = stats if stats is not None else {}
    st.setdefault("problems", []); st.setdefault("warn", [])
    for k in ("pages", "local", "anchors", "external", "tel", "mailto"):
        st.setdefault(k, 0)
    want_tel = {tel_digits(t) for t in tels} if tels else None
    want_mail = {m.lower() for m in mails} if mails else None
    dead = []
    for page in pages(root):
        st["pages"] += 1
        rel_page = str(page.relative_to(root))
        html = page.read_text(errors="ignore")
        for attr, url in targets(html):
            low = url.lower()
            if low.startswith("tel:"):
                st["tel"] += 1
                if want_tel is not None and tel_digits(url[4:]) not in want_tel:
                    st["problems"].append(("tel", rel_page, url, "not one of --tel"))
                continue
            if low.startswith("mailto:"):
                st["mailto"] += 1
                if want_mail is not None:
                    for addr in url[7:].split("?", 1)[0].split(","):
                        if unquote(addr).strip().lower() not in want_mail:
                            st["problems"].append(("mailto", rel_page, url, "not one of --mailto"))
                            break
                continue
            if low.startswith(("http://", "https://")):
                st["external"] += 1
                for pat, why in BANNED:
                    if pat.search(url):
                        st["problems"].append(("shape", rel_page, url, why))
                for pat, why in REDIRECTS:
                    if pat.search(url):
                        st["warn"].append(("redirect", rel_page, url, why))
                continue
            if attr == "href" and url.startswith("#"):
                st["anchors"] += 1
                if anchor_missing(page_ids(page), url[1:]):
                    st["problems"].append(("anchor", rel_page, url, "no element on this page has that id"))
                continue
            if url.startswith(SKIP):
                continue
            st["local"] += 1
            f = target_file(root, page, url)
            if f is None:
                dead.append((rel_page, url))
            elif attr == "href" and "#" in url and f.suffix == ".html":
                st["anchors"] += 1
                if anchor_missing(page_ids(f), url.split("#", 1)[1]):
                    st["problems"].append(("anchor", rel_page, url,
                                           f"no element on {f.relative_to(root)} has that id"))
        if host:
            for full, path in same_host(html, host):
                if not resolves(root, page, path):
                    dead.append((str(page.relative_to(root)), full))
    for css in shipped(root, "*.css"):
        for url in CSSURL.findall(css.read_text(errors="ignore")):
            url = url.strip()
            if url.startswith(SKIP):
                continue
            if not resolves(root, css, url):
                dead.append((str(css.relative_to(root)), url))
    for extra in [*shipped(root, "*.webmanifest"), *shipped(root, "sitemap*.xml")]:
        text = extra.read_text(errors="ignore")
        for url in MANIFEST_SRC.findall(text) if extra.suffix == ".webmanifest" else []:
            if not url.startswith(SKIP) and not resolves(root, extra, url):
                dead.append((str(extra.relative_to(root)), url))
        for full, path in same_host(text, host) if host else []:
            if not resolves(root, extra, path):
                dead.append((str(extra.relative_to(root)), full))
    return dead


def probe() -> int:
    d = Path(tempfile.mkdtemp())
    (d / "about").mkdir()
    (d / "assets").mkdir()
    (d / "index.html").write_text(
        '<a href="/about">ok</a><a href="/about/">ok</a><a href="/about/#team">ok</a>'
        '<img src="/assets/a.webp?v=abc"><a href="/missing">bad</a>'
        '<video poster="/assets/nope.jpg"></video><a href="mailto:x@y.z">ok</a>'
        '<meta property="og:image" content="/assets/og.png">'
        '<link rel="preload" as="image" imagesrcset="/assets/a.webp 480w, /assets/c.avif 800w">'
        '<meta property="twitter:image" content="https://example.test/assets/card.png">'
        '<a href="https://example.test/about">ok</a><a href="https://other.test/nope">skip</a>'
        # anchors: #faq exists, #nope doesn't, # and #top are fine, data-id is not an id
        '<section id="faq"></section><div data-id="ghost"></div>'
        '<a href="#faq">ok</a><a href="#nope">bad</a><a href="#">ok</a><a href="#top">ok</a>'
        '<a href="#ghost">bad</a><a href="/about/#nobody">bad</a>'
        # outbound shapes
        '<a href="https://www.google.com/maps/place/Acme+Gutters/@39.96,-83.00,17z">bad</a>'
        '<a href="https://www.google.com/maps/place//data=!4m3!3m2!1s0x1:0x2!12e1">ok</a>'
        '<a href="https://www.google.com/search?q=acme#lrd=0x1,0x2,1">bad</a>'
        '<a href="https://www.facebook.com/p/Acme-100012345/">warn</a>'
        # tel/mailto against --tel/--mailto
        '<a href="tel:+1-2025550100">ok</a><a href="tel:2025550100">ok</a>'
        '<a href="tel:+12025550199">bad</a><a href="mailto:X@Y.Z?subject=hi">ok</a>'
        '<a href="mailto:wrong@y.z">bad</a>'
        '<form action="/thanks"></form>'
    )
    (d / "assets" / "site.css").write_text(
        '@font-face{src:url(../fonts/f.woff2)}.a{background:url("/assets/a.webp")}'
        '.b{background:url(data:image/png;base64,xx)}'
    )
    (d / "about" / "index.html").write_text(
        '<h2 id="team">Team</h2>'
        '<a href="../">ok</a><img srcset="/assets/a.webp 480w, /assets/b.webp 800w" src="../assets/a.webp">'
    )
    (d / "assets" / "a.webp").write_bytes(b"x")
    stats: dict = {}
    dead = audit(d, host="example.test", tels=["+12025550100"], mails=["x@y.z"], stats=stats)
    shutil.rmtree(d)
    _ID_CACHE.clear()
    got = sorted(u for _, u in dead)
    want = sorted(["/assets/b.webp", "/assets/nope.jpg", "/assets/og.png", "/missing",
                   "/assets/c.avif", "https://example.test/assets/card.png", "../fonts/f.woff2",
                   "/thanks"])
    got_p = sorted((k, u) for k, _p, u, _w in stats["problems"])
    want_p = sorted([
        ("anchor", "#nope"), ("anchor", "#ghost"), ("anchor", "/about/#nobody"),
        ("shape", "https://www.google.com/maps/place/Acme+Gutters/@39.96,-83.00,17z"),
        ("shape", "https://www.google.com/search?q=acme#lrd=0x1,0x2,1"),
        ("tel", "tel:+12025550199"), ("mailto", "mailto:wrong@y.z")])
    got_w = sorted(u for _k, _p, u, _w in stats["warn"])
    want_w = ["https://www.facebook.com/p/Acme-100012345/"]
    ok = got == want and got_p == want_p and got_w == want_w
    print(("PROBE OK" if ok else "PROBE FAILED") + f": dead={got} want={want}")
    if got_p != want_p:
        print(f"  problems={got_p}\n  want    ={want_p}")
    if got_w != want_w:
        print(f"  warn={got_w} want={want_w}")
    return 0 if ok else 2


def _list_arg(name: str):
    if name not in sys.argv:
        return None
    i = sys.argv.index(name) + 1
    if i >= len(sys.argv):
        raise SystemExit(f"{name} needs a comma-separated value")
    return [v.strip() for v in sys.argv[i].split(",") if v.strip()]


def main() -> int:
    if "--probe" in sys.argv:
        return probe()
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    root = Path(sys.argv[1]).resolve()
    host = sys.argv[sys.argv.index("--host") + 1] if "--host" in sys.argv else ""
    stats: dict = {}
    dead = audit(root, host, tels=_list_arg("--tel"), mails=_list_arg("--mailto"), stats=stats)
    # counts BEFORE the verdict, so "0 problems" can never mean "found nothing to inspect"
    print(f"{stats['pages']} page(s): {stats['local']} local target(s), {stats['anchors']} anchor(s), "
          f"{stats['external']} external URL(s), {stats['tel']} tel:, {stats['mailto']} mailto:"
          + ("" if "--tel" in sys.argv or "--mailto" in sys.argv
             else " (pass --tel/--mailto to check those)"))
    for page, url in dead:
        print(f"DEAD    {page}  ->  {url}")
    for kind, page, url, why in stats["problems"]:
        print(f"{kind.upper():<7} {page}  ->  {url}\n        {why}")
    for _kind, page, url, why in stats["warn"]:
        print(f"WARN    {page}  ->  {url}\n        {why}")
    bad = len(dead) + len(stats["problems"])
    print(f"{len(dead)} dead target(s), {len(stats['problems'])} other problem(s), "
          f"{len(stats['warn'])} warning(s) across {stats['pages']} page(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
