#!/usr/bin/env python3
"""Does production serve exactly the local dist/? Byte-compare every sitemap page and every
same-origin file those pages reference (href, src, srcset, imagesrcset, poster, og:image,
JSON-LD). Run it after every deploy, and instead of a second deploy when asked to "deploy
everything" with nothing changed: it proves live == committed without spending credits.

    python3 dist-vs-live.py <host> <dist-dir>        # exit 1 on any unexpected difference

Expected, and reported as such: the page carrying a Netlify form differs only inside its
<form> tag, because Netlify rewrites that tag at deploy (drops data-netlify and the honeypot
attribute, reorders the rest). Anything else that differs is a stale CDN copy (pages are
fetched with a cache-buster) or a deploy that did not publish what you think.

Written 2026-09-23 after the audit's first version matched `/site.webm` out of
`/site.webmanifest` (an unanchored extension regex) and reported a phantom missing asset.
"""
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/150.0 Safari/537.36"
EXT = r"(?:css|js|mjs|webp|avif|jpe?g|png|gif|svg|ico|woff2?|mp4|webm|webmanifest|json|xml|txt|pdf)"
# The lookahead is the fix: an extension only counts when the URL ends there.
LOCAL = re.compile(r'(?:href|src|poster|content)\s*=\s*["\'](/[^"\'#?\s]+\.' + EXT + r')(?=["\'?#])', re.I)
SRCSET = re.compile(r'\b(?:image)?srcset\s*=\s*["\']([^"\']+)["\']', re.I)
FORM_TAG = re.compile(rb"<form\b[^>]*>", re.I | re.S)


def get(url: str) -> tuple[int, bytes]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Cache-Control": "no-cache"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def local_page(dist: Path, path: str) -> Path | None:
    p = path.strip("/")
    for c in ([dist / "index.html"] if not p else [dist / f"{p}.html", dist / p / "index.html", dist / p]):
        if c.is_file():
            return c
    return None


def assets_in(html: str, host: str) -> set[str]:
    found = set(LOCAL.findall(html))
    for group in SRCSET.findall(html):
        for cand in group.split(","):
            parts = cand.strip().split()
            if parts and parts[0].startswith("/"):
                found.add(parts[0].split("?", 1)[0])
    same = re.compile(r"https?://" + re.escape(host) + r"(/[^\"'\s<>)\\?#]+\." + EXT + r")(?=[\"'?#\s<)])", re.I)
    found.update(same.findall(html))
    return found


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    host, dist = sys.argv[1], Path(sys.argv[2]).expanduser().resolve()
    base, cb = f"https://{host}", int(time.time())
    code, sm = get(f"{base}/sitemap.xml?cb={cb}")
    if code != 200:
        print(f"sitemap.xml returned {code}")
        return 1
    urls = re.findall(r"<loc>\s*([^<\s]+)", sm.decode())
    bad, assets = 0, set()
    same = form = 0
    for u in urls:
        path = re.sub(r"^https?://[^/]+", "", u) or "/"
        code, body = get(f"{u}{'&' if '?' in u else '?'}cb={cb}")
        lf = local_page(dist, path)
        if lf is None:
            print(f"NO LOCAL FILE  {path}")
            bad += 1
            continue
        lb = lf.read_bytes()
        if code == 200 and body == lb:
            same += 1
        elif code == 200 and FORM_TAG.sub(b"", body) == FORM_TAG.sub(b"", lb):
            form += 1
            print(f"form rewrite   {path} (expected: Netlify rewrote the <form> tag)")
        else:
            bad += 1
            print(f"DIFF           {path}: live {code} {len(body)} B vs local {len(lb)} B")
        assets |= assets_in(body.decode("utf-8", "ignore"), host)
    print(f"pages: {same} identical, {form} differ only by the form rewrite, {bad} unexpected, of {len(urls)}")
    a_same = a_bad = 0
    for a in sorted(assets):
        lf = dist / a.lstrip("/")
        if not lf.is_file():
            print(f"NOT IN DIST    {a}")
            a_bad += 1
            continue
        code, body = get(f"{base}{a}?cb={cb}")
        if code == 200 and body == lf.read_bytes():
            a_same += 1
        else:
            a_bad += 1
            print(f"ASSET DIFF     {a}: live {code} {len(body)} B vs local {lf.stat().st_size} B")
    print(f"assets: {a_same} identical, {a_bad} unexpected, of {len(assets)}")
    return 1 if bad or a_bad else 0


if __name__ == "__main__":
    sys.exit(main())
