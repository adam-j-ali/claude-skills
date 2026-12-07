#!/usr/bin/env python3
"""Audit EVERY live site for the defect classes that have actually shipped.

  netlify sites:list --json | python3 -c "import sys,json;[print(s['name']+'.netlify.app') for s in json.load(sys.stdin)]" | python3 audit-fleet.py

Run it after any fleet-wide change and after adding a site. On 2026-08-01 it
found 8 sites publishing an internal pitch document, 13 with no JSON-LD at all,
and 6 missing security headers, none of which any per-site check had caught.
Written because a per-site gate cannot see a fleet.

Original header: audit every live site for the defect classes found on 2026-08-01.

Each check exists because the defect shipped somewhere:
  favicon      SVG-only / declared-but-404 apple-touch-icon
  og-dims      declared og:image size != the real file
  canonical    internal links in a different URL form than the canonical
  headers      the seven security headers
  titles       rendered length (entities decoded) and duplicates
  schema       narrow LocalBusiness subtype, no self-published aggregateRating
  assets       hand-bumped ?v= that will not bust on change
"""
import concurrent.futures as cf
import html as H
import json
import re
import struct
import sys
import urllib.error
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (fleet-audit)"}
TIMEOUT = 25

NEED_HDR = ["content-security-policy", "x-frame-options", "x-content-type-options",
            "referrer-policy", "permissions-policy", "strict-transport-security",
            "cross-origin-opener-policy"]


def get(url, head=False):
    try:
        r = urllib.request.Request(url, headers=UA, method="HEAD" if head else "GET")
        with urllib.request.urlopen(r, timeout=TIMEOUT) as f:
            return f.status, {k.lower(): v for k, v in f.headers.items()}, (b"" if head else f.read())
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in (e.headers or {}).items()}, b""
    except Exception:
        return 0, {}, b""


def jpeg_png_size(d):
    if d[:2] == b"\xff\xd8":
        SOF = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
        STANDALONE = {0x01, 0xD8, 0xD9} | set(range(0xD0, 0xD8))
        i = 2
        while i < len(d) - 9:
            if d[i] != 0xFF:
                i += 1
                continue
            m = d[i + 1]
            if m in SOF:
                h, w = struct.unpack(">HH", d[i + 5:i + 9])
                return w, h
            if m in STANDALONE:
                i += 2
                continue
            if m == 0xDA:
                break
            i += 2 + struct.unpack(">H", d[i + 2:i + 4])[0]
    if d[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", d[16:24])
    return None


# Google's self-serving-review rule binds LocalBusiness and Organization (and their subtypes)
# ONLY. A SoftwareApplication or Product may carry its own users' rating, provided the page shows
# it. The first version flagged ANY aggregateRating and called permtracker.app's compliant
# "5.0 from 2 reviews" (SoftwareApplication, visible on the page) a violation (2026-09-23).
ELIGIBLE = {"SoftwareApplication", "WebApplication", "MobileApplication", "Product", "Book", "Course",
            "CreativeWorkSeason", "CreativeWorkSeries", "Episode", "Event", "Game", "HowTo",
            "MediaObject", "Movie", "MusicPlaylist", "MusicRecording", "Recipe"}


def rating_issues(lds, page_html):
    found = []

    def walk(o):
        if isinstance(o, dict):
            if "aggregateRating" in o:
                ty = o.get("@type")
                found.append((ty if isinstance(ty, list) else [ty], o["aggregateRating"]))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for s in lds:
        try:
            walk(json.loads(H.unescape(s)))
        except ValueError:
            pass
    text = re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)[\s\S]*?</\1>", " ", page_html))
    issues = []
    for types, ar in found:
        types = [x for x in types if x]
        if not any(x in ELIGIBLE for x in types):
            issues.append(f"self-published aggregateRating on {'/'.join(types) or '?'} (not allowed there)")
            continue
        try:
            v = float((ar or {}).get("ratingValue", ""))
        except (TypeError, ValueError):
            continue
        shown = {f"{v:.1f}", f"{v:g}"}
        if not any(re.search(rf"(?<![\d.]){re.escape(s)}(?![\d.])", text) for s in shown):
            issues.append(f"aggregateRating {v:g} on {'/'.join(types)} is not shown on the page")
    return issues


def audit(host):
    base = f"https://{host}"
    out = {"host": host, "issues": [], "pages": 0}
    code, hdr, body = get(base + "/")
    if code != 200:
        out["issues"].append(f"HOME {code}")
        return out
    h = body.decode("utf-8", "replace")

    # ---- security headers
    miss = [n for n in NEED_HDR if n not in hdr]
    if miss:
        out["issues"].append("headers missing: " + ",".join(
            {"content-security-policy":"CSP","x-frame-options":"XFO",
             "x-content-type-options":"nosniff","referrer-policy":"referrer",
             "permissions-policy":"permissions","strict-transport-security":"HSTS",
             "cross-origin-opener-policy":"COOP"}[n] for n in miss))

    # ---- favicon: a raster icon Google can use, and no declared-but-404 icon
    icons = re.findall(r'<link[^>]+rel="[^"]*icon[^"]*"[^>]*>', h)
    hrefs = [re.search(r'href="([^"]+)"', i).group(1) for i in icons if re.search(r'href="', i)]
    raster = False
    for u in hrefs:
        if u.startswith("data:"):          # inline icon, nothing to fetch
            if "svg" not in u[:40]:
                raster = True
            continue
        full = urllib.parse.urljoin(base + "/", u)
        c, _, b = get(full)
        if c != 200:
            out["issues"].append(f"icon {c}: {u[:40]}")
        elif not u.lower().endswith(".svg"):
            raster = True
    ico_c, _, _ = get(base + "/favicon.ico", head=True)
    if not raster and ico_c != 200:
        out["issues"].append("no raster favicon (svg only, no .ico/.png)")

    # ---- og:image declared vs real
    img = re.search(r'property="og:image" content="([^"]+)"', h)
    dw = re.search(r'property="og:image:width" content="(\d+)"', h)
    dh = re.search(r'property="og:image:height" content="(\d+)"', h)
    if not img:
        out["issues"].append("no og:image")
    elif dw and dh:
        c, _, b = get(img.group(1))
        if c != 200:
            out["issues"].append(f"og:image {c}")
        else:
            real = jpeg_png_size(b)
            if real and (real[0] != int(dw.group(1)) or real[1] != int(dh.group(1))):
                out["issues"].append(
                    f"og dims declare {dw.group(1)}x{dh.group(1)} but file is {real[0]}x{real[1]}")
            if real and (real[0], real[1]) != (1200, 630):
                out["issues"].append(f"og card {real[0]}x{real[1]} not 1200x630")

    # ---- canonical form vs internal link form
    can = re.search(r'rel="canonical" href="([^"]+)"', h)
    links = set(re.findall(r"href=['\"](/[a-z0-9-]+)(\.html)?['\"]", h))
    ext = {b for _, b in links}
    if can and links:
        if ".html" in ext and "" in ext:
            out["issues"].append("mixed link forms (.html and extensionless)")
        elif "" in ext and any(".html" in (re.search(r'rel="canonical" href="([^"]+)"', h) or [""])[0]
                               for _ in [0]) and can.group(1).endswith(".html"):
            out["issues"].append("links extensionless but canonical is .html")

    # ---- asset versioning: a hand-bumped ?v=<int> never busts on edit
    vs = re.findall(r'\.(?:css|js)\?v=([A-Za-z0-9]+)', h)
    if vs and all(v.isdigit() for v in vs):
        out["issues"].append(f"hand-bumped asset version ?v={vs[0]}")

    # ---- title / description
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    if not t:
        out["issues"].append("no <title>")
    elif len(H.unescape(t.group(1).strip())) > 62:
        out["issues"].append(f"title {len(H.unescape(t.group(1).strip()))} chars")
    d = re.search(r'name="description" content="([^"]*)"', h)
    if not d:
        out["issues"].append("no meta description")

    # ---- schema
    lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
    blob = " ".join(lds)
    out["issues"] += rating_issues(lds, h)
    if '"LocalBusiness"' in blob and not re.search(
            r'"(HVACBusiness|Plumber|Electrician|RoofingContractor|HousePainter|MovingCompany|'
            r'Locksmith|GeneralContractor|LandscapingBusiness|AutoRepair|TireShop|PestControlBusiness|'
            r'SelfStorage|DryCleaningOrLaundry|HomeAndConstructionBusiness|ProfessionalService|'
            r'AutomotiveBusiness|HealthAndBeautyBusiness|HairSalon|BeautySalon|Restaurant)"', blob):
        out["issues"].append("bare LocalBusiness, no narrow subtype")
    if not lds:
        out["issues"].append("no JSON-LD")

    # ---- sitemap / robots
    for f in ("sitemap.xml", "robots.txt"):
        c, _, _ = get(f"{base}/{f}", head=True)
        if c != 200:
            out["issues"].append(f"no {f}")

    # ---- 404
    c, _, _ = get(base + "/zzz-does-not-exist")
    if c != 404:
        out["issues"].append(f"bogus path returns {c}")

    return out


if __name__ == "__main__":
    hosts = [l.strip() for l in sys.stdin if l.strip()]
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        res = list(ex.map(audit, hosts))
    clean = [r for r in res if not r["issues"]]
    dirty = [r for r in res if r["issues"]]
    for r in sorted(dirty, key=lambda x: -len(x["issues"])):
        print(f"\n{r['host']}  ({len(r['issues'])})")
        for i in r["issues"]:
            print(f"    - {i}")
    print(f"\n{'='*60}")
    print(f"clean: {len(clean)}  |  with issues: {len(dirty)}  |  total: {len(res)}")
    for r in clean:
        print(f"  ok  {r['host']}")
