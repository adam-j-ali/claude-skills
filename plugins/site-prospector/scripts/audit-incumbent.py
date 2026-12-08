#!/usr/bin/env python3
"""Audit an incumbent or competitor website from its public surfaces.

  ./audit-incumbent.py <domain-or-url> [--max N] [--json out.json] [--raw DIR]

WHAT IT IS FOR
--------------
Two jobs, and it is important to keep them apart because they lead to different
conversations:

  A. IS THIS SITE BROKEN FOR CUSTOMERS?   -> a rebuild pitch (scouting doctrine 2g)
  B. IS THIS SITE BROKEN FOR GOOGLE?      -> an SEO pitch, to someone whose site
                                             looks completely fine to them

A site can be flawless for a human visitor and invisible to search at the same
time. Verified live 2026-08-08: an SEO agency's own 87-page site loaded in 820ms,
looked good, and served ONE canonical (`/`) on every page. Nothing a customer
could ever notice. Do not let a class-B finding graduate into a class-A
"their site is really bad" verdict; that is the exact false positive that got
eight prospects wrongly flagged before.

WHAT IT CANNOT DO
-----------------
It fetches raw HTML. It therefore UNDER-REPORTS every page-builder site (Wix,
Weebly, Squarespace, Duda, GoDaddy, Shopify) and every SPA, because they inject
media and copy with JavaScript. Whenever `spa_shell` or `builder` fires, the
script says so and tells you to render. The scan only picks what to LOOK at; it
never ranks a site on its own.

THE SPA TEST (the highest-value check here)
-------------------------------------------
If every URL returns a byte-identical document, the site is client-rendered and
raw HTML tells you nothing about its content. But it tells you everything about
its <head>: whatever canonical/og/description is in that shell is what a
crawler sees on EVERY url unless JS rewrites it. Half-done head management
(title rewritten, canonical not) is common and is worse than no SEO at all,
because a wrong canonical is an active instruction, not a missing signal.
Confirm the render half in a browser; this script flags the candidate.
"""
import argparse
import concurrent.futures as cf
import hashlib
import html as H
import json
import re
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from itertools import combinations
from pathlib import Path

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")

COMMENT = re.compile(r"<!--.*?-->", re.S)          # MUST run first: a naive tag
BLOCK = re.compile(r"(?s)<(script|style|noscript|svg|template)[^>]*>.*?</\1>", re.I)
TAGS = re.compile(r"<[^>]+>")

BUILDERS = {
    "wix": r"wix\.com|wixstatic|_partials/wix",
    "squarespace": r"squarespace\.com|static1\.squarespace",
    "weebly": r"weebly\.com|editmysite",
    "wordpress": r"/wp-content/|/wp-includes/|wp-json",
    "duda": r"dudamobile|duda\.co|irp\.cdn-website",
    "godaddy": r"godaddysites|img1\.wsimg\.com",
    "shopify": r"cdn\.shopify\.com|shopify\.com/s/",
    "webflow": r"webflow\.com|assets\.website-files",
    "react-spa": r'<div id="root">\s*</div>|<div id="__next">\s*</div>',
}
SEC = ("strict-transport-security", "content-security-policy",
       "x-content-type-options", "x-frame-options", "referrer-policy",
       "permissions-policy", "cross-origin-opener-policy")
LEAKY = ("x-powered-by", "x-generator", "platform", "panel")


def text_of(h):
    """Strip comments FIRST. A `<[^>]+>` stripper leaves comment BODIES behind,
    which then read as page copy. That inflated a duplication measurement by
    ~13 words/page and produced a confident false finding before it was caught."""
    return re.sub(r"\s+", " ",
                  H.unescape(TAGS.sub(" ", BLOCK.sub(" ", COMMENT.sub(" ", h))))).strip()


def attr(h, pat, group=1):
    m = re.search(pat, h, re.I | re.S)
    return H.unescape(m.group(group)).strip() if m else ""


def meta(h, name, key="name"):
    m = re.search(rf'<meta[^>]+{key}=["\']{re.escape(name)}["\'][^>]*>', h, re.I)
    return attr(m.group(0), r'content=["\'](.*?)["\']') if m else ""


def get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA,
                                               "Accept": "text/html,*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, dict(r.headers), r.read()


def discover(base, cap):
    """robots.txt -> sitemap(s) -> urls. Falls back to on-page links."""
    urls, notes = [], []
    try:
        _, _, rb = get(base + "/robots.txt", 15)
        sms = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", rb.decode("utf-8", "replace"))
    except Exception:
        sms = []
    if not sms:
        sms = [base + "/sitemap.xml", base + "/sitemap_index.xml"]
    seen_sm = set()
    queue = list(sms)
    while queue and len(urls) < cap:
        sm = queue.pop(0)
        if sm in seen_sm:
            continue
        seen_sm.add(sm)
        try:
            st, _, b = get(sm, 25)
            s = b.decode("utf-8", "replace")
        except Exception:
            continue
        if "<html" in s[:400].lower():          # a 404 page dressed as XML
            continue
        locs = re.findall(r"<loc>\s*(.*?)\s*</loc>", s)
        if "<sitemapindex" in s:
            queue += locs
            notes.append(f"sitemap index -> {len(locs)} child sitemaps")
        else:
            urls += locs
    if not urls:
        notes.append("NO SITEMAP — falling back to homepage links only")
        try:
            _, _, b = get(base + "/", 25)
            h = b.decode("utf-8", "replace")
            host = base.split("//", 1)[1]
            for m in re.findall(r'href=["\']([^"\'#]+)', h):
                u = (base + m) if m.startswith("/") else m
                if u.startswith(base) or f"//{host}" in u:
                    urls.append(u.split("?")[0])
        except Exception as e:
            notes.append(f"homepage fetch failed: {e}")
    urls = list(dict.fromkeys(u for u in urls if u.startswith("http")))[:cap]
    return urls, notes


def fetch_one(url, rawdir):
    row = {"url": url}
    try:
        t0 = time.time()
        st, hdr, body = get(url)
        row.update(status=st, ms=round((time.time() - t0) * 1000), bytes=len(body))
    except urllib.error.HTTPError as e:
        row.update(status=e.code, error="HTTPError")
        return row
    except Exception as e:
        row.update(status=0, error=f"{type(e).__name__}: {e}")
        return row
    h = body.decode("utf-8", "replace")
    row["sha"] = hashlib.sha1(body).hexdigest()[:12]
    if rawdir:
        slug = re.sub(r"[^a-z0-9]+", "_", url.split("://", 1)[1].lower())[:110] or "root"
        (Path(rawdir) / f"{slug}.html").write_text(h, encoding="utf-8")
    t = text_of(h)
    row.update(
        title=attr(h, r"<title[^>]*>(.*?)</title>"),
        desc=meta(h, "description"),
        robots=meta(h, "robots"),
        canonical=attr(h, r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\'](.*?)["\']'),
        og={k: meta(h, f"og:{k}", "property") for k in
            ("title", "description", "image", "url", "type", "site_name", "locale")},
        ogdim=[meta(h, f"og:image:{k}", "property") for k in
               ("width", "height", "type", "alt")],
        tw={k: (meta(h, f"twitter:{k}") or meta(h, f"twitter:{k}", "property"))
            for k in ("card", "title", "description", "image", "image:alt")},
        h1=[text_of(x) for x in re.findall(r"<h1[^>]*>(.*?)</h1>", h, re.S | re.I)],
        words=len(t.split()), text=t[:30000],
        viewport=meta(h, "viewport"),
        imgs=len(re.findall(r"<img\b", h, re.I)),
        lazy=len(re.findall(r'loading=["\']lazy', h, re.I)),
        avif=len(re.findall(r"\.avif", h, re.I)),
        forms=len(re.findall(r"<form\b", h, re.I)),
        tel=sorted(set(re.findall(r'href=["\']tel:([^"\']+)', h, re.I))),
        inline_css=sum(len(x) for x in re.findall(r"<style[^>]*>(.*?)</style>", h, re.S | re.I)),
        maps=bool(re.search(r"google\.com/maps|maps\.google\.com", h, re.I)),
        prices=sorted(set(re.findall(r"\$\s?[\d,]{2,}(?:\.\d\d)?(?:\s?/\s?\w+)?", t))),
        builder=[k for k, p in BUILDERS.items() if re.search(p, h, re.I)],
        jsonld=[],
    )
    for m in re.finditer(r'<script[^>]+ld\+json[^>]*>(.*?)</script>', h, re.S | re.I):
        try:
            row["jsonld"].append(json.loads(m.group(1).strip()))
        except Exception:
            pass
    return row


def ld_types(j):
    out, stack = [], [j]
    while stack:
        x = stack.pop()
        if isinstance(x, dict):
            t = x.get("@type")
            out += (t if isinstance(t, list) else [t]) if t else []
            stack += list(x.values())
        elif isinstance(x, list):
            stack += x
    return [t for t in out if isinstance(t, str)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--max", type=int, default=200)
    ap.add_argument("--json")
    ap.add_argument("--raw")
    a = ap.parse_args()

    base = a.target if a.target.startswith("http") else "https://" + a.target
    base = base.rstrip("/")
    host = base.split("//", 1)[1]
    if a.raw:
        Path(a.raw).mkdir(parents=True, exist_ok=True)

    # ---- header + stack fingerprint, before anything else -------------------
    print(f"### TARGET  {base}")
    try:
        st, hdr, _ = get(base + "/")
        hl = {k.lower(): v for k, v in hdr.items()}
        sec = [s for s in SEC if s in hl]
        print(f"### HTTP {st}   server={hl.get('server','?')}")
        print(f"### SECURITY HEADERS {len(sec)}/7  present: {', '.join(sec) or 'none'}")
        leaks = {k: hl[k] for k in LEAKY if k in hl}
        if leaks:
            print(f"### STACK LEAKED IN HEADERS: {leaks}")
    except Exception as e:
        print(f"### HOMEPAGE UNREACHABLE: {e}")
        print("### -> that IS the finding. Mechanical failure, class A.")
        return 1

    urls, notes = discover(base, a.max)
    for n in notes:
        print(f"### NOTE {n}")
    if not urls:
        print("### FOUND ZERO URLS — the gate cannot see its subject. Aborting "
              "rather than reporting a clean result.")
        return 2
    print(f"### PAGES DISCOVERED {len(urls)}\n")

    rows = []
    with cf.ThreadPoolExecutor(max_workers=4) as ex:
        for i, r in enumerate(ex.map(lambda u: fetch_one(u, a.raw), urls), 1):
            rows.append(r)
            if i % 25 == 0 or i == len(urls):
                print(f"  fetched {i}/{len(urls)}", flush=True)
    ok = [r for r in rows if r.get("status") == 200]
    print(f"\n### FETCHED OK {len(ok)}/{len(rows)}")
    bad = [r for r in rows if r.get("status") != 200]
    if bad:
        print(f"### NON-200 ({len(bad)}): " +
              ", ".join(f"{r['url'].replace(base,'')}={r.get('status')}" for r in bad[:8]))
    if not ok:
        return 2

    findings_a, findings_b, notes2 = [], [], []

    # ---- SPA / builder ------------------------------------------------------
    shas = Counter(r["sha"] for r in ok)
    top_sha, top_n = shas.most_common(1)[0]
    spa = top_n > 1 and top_n >= max(3, 0.6 * len(ok))
    builders = Counter(b for r in ok for b in r["builder"])
    if builders:
        notes2.append(f"platform signatures: " +
                      ", ".join(f"{k}({v})" for k, v in builders.most_common()))
    if spa:
        shell = next(r for r in ok if r["sha"] == top_sha)
        print(f"\n### CLIENT-RENDERED SPA: {top_n}/{len(ok)} pages are ONE "
              f"byte-identical document ({shell['bytes']}B, sha {top_sha})")
        print(f"###   every crawler sees this on all {top_n}: ")
        print(f"###     title     {shell['title'][:88]}")
        print(f"###     canonical {shell['canonical'] or '(none)'}")
        print(f"###     og:url    {shell['og'].get('url') or '(none)'}")
        print(f"###     words     {shell['words']}")
        print("###   -> RENDER IT. Raw HTML cannot tell you the content. But if "
              "JS does not\n###      rewrite canonical/og per route, every page "
              "declares itself a duplicate.")
        findings_b.append(f"SPA: {top_n} pages share one shell; verify canonical in a browser")
    elif any("wordpress" in r["builder"] or "wix" in r["builder"] for r in ok):
        notes2.append("page-builder detected: media/copy counts from raw HTML "
                      "are UNDER-REPORTS. Render before characterising their media.")

    # ---- class A: broken for customers -------------------------------------
    noview = [r for r in ok if not r["viewport"]]
    numview = [r for r in ok if re.search(r"width\s*=\s*\d", r["viewport"] or "")]
    if noview:
        findings_a.append(f"{len(noview)} page(s) have NO viewport meta "
                          f"(check for real horizontal overflow at 390px before calling it)")
    if numview:
        findings_a.append(f"{len(numview)} page(s) declare a NUMERIC viewport width "
                          f"— desktop-only layout on a phone: {numview[0]['viewport']}")

    # ---- class B: broken for Google ----------------------------------------
    canon_bad = [r for r in ok
                 if r["canonical"] and r["canonical"].rstrip("/") != r["url"].rstrip("/")]
    canon_home = [r for r in canon_bad if r["canonical"].rstrip("/") == base]
    if canon_home:
        findings_b.append(f"** {len(canon_home)}/{len(ok)} pages canonicalise to the "
                          f"HOMEPAGE — they instruct Google not to index them **")
    elif canon_bad:
        findings_b.append(f"{len(canon_bad)}/{len(ok)} canonicals do not match their own URL")
    if sum(1 for r in ok if not r["canonical"]) == len(ok):
        findings_b.append("no canonical tag anywhere")

    t = Counter(r["title"] for r in ok)
    d = Counter(r["desc"] for r in ok if r["desc"])
    dt = {k: v for k, v in t.items() if v > 1}
    if dt:
        findings_b.append(f"duplicate titles: {len(dt)} group(s) over {sum(dt.values())} pages"
                          + (f" (worst x{max(dt.values())})" if dt else ""))
    dd = {k: v for k, v in d.items() if v > 1}
    if dd:
        findings_b.append(f"duplicate meta descriptions over {sum(dd.values())} pages")
    noh1 = [r for r in ok if not r["h1"]]
    mh1 = [r for r in ok if len(r["h1"]) > 1]
    if noh1 and not spa:
        findings_b.append(f"{len(noh1)} page(s) with no <h1>")
    if mh1:
        findings_b.append(f"{len(mh1)} page(s) with multiple <h1>")

    tags = Counter()
    for r in ok:
        n = sum(1 for k in r["og"] if r["og"][k]) + sum(1 for x in r["ogdim"] if x) \
            + sum(1 for k in r["tw"] if r["tw"][k])
        tags[n] += 1
    # A full 16/16 is a PASS and must not be printed in a findings list — a
    # gate that lists its passes trains you to skim the failures.
    spread = " ".join(f"{k}×{v}" for k, v in sorted(tags.items()))
    if min(tags) < 16:
        findings_b.append(f"social tags out of 16: {spread}")
    else:
        notes2.append(f"social tags 16/16 on every page — pass")

    lds = Counter()
    for r in ok:
        lds.update(set(t2 for j in r["jsonld"] for t2 in ld_types(j)))
    have_ld = sum(1 for r in ok if r["jsonld"])
    LOCALS = {"LocalBusiness", "Organization", "ProfessionalService"}
    NARROW = {"Plumber", "Electrician", "RoofingContractor", "HVACBusiness",
              "HousePainter", "MovingCompany", "Locksmith", "GeneralContractor",
              "LandscapingBusiness", "AutoRepair", "PestControlBusiness",
              "SelfStorage", "HomeAndConstructionBusiness", "AutomotiveBusiness"}
    if not have_ld:
        findings_b.append("NO structured data on any page")
    else:
        if not (set(lds) & NARROW) and (set(lds) & LOCALS):
            findings_b.append(f"structured data uses a broad type "
                              f"({', '.join(sorted(set(lds) & LOCALS))}) — no narrow "
                              f"LocalBusiness subtype")
        if "Service" not in lds:
            findings_b.append("no Service schema on any page")
        if "FAQPage" not in lds:
            notes2.append("no FAQPage schema (only a gap if a visible FAQ exists)")

    # ---- doorway / template duplication ------------------------------------
    dup_line = None
    if not spa:
        def sents(x):
            return {s.strip() for s in re.split(r"(?<=[.!?])\s+", x)
                    if 25 < len(s.strip()) < 400}
        c = Counter()
        for r in ok:
            c.update(sents(r["text"]))
        chrome = {s for s, n in c.items() if n > 0.4 * len(ok)}
        uniq = {r["url"]: sents(r["text"]) - chrome for r in ok}
        uw = {u: sum(len(x.split()) for x in s) for u, s in uniq.items()}
        thin = sum(1 for v in uw.values() if v < 150)
        body = [u for u in uniq if uw[u] > 60]
        pairs = []
        for x, y in combinations(body, 2):
            sx, sy = uniq[x], uniq[y]
            if sx and sy:
                j = len(sx & sy) / min(len(sx), len(sy))
                if j > 0.6:
                    pairs.append((j, x, y))
        pairs.sort(reverse=True)
        ws = sorted(uw.values())
        dup_line = (f"unique body words after removing {len(chrome)} chrome "
                    f"sentence(s): median {ws[len(ws)//2]}; {thin}/{len(ok)} pages "
                    f"under 150")
        if pairs:
            top = pairs[0]
            findings_b.append(f"DOORWAY PAGES: {len(pairs)} page-pair(s) share >60% of "
                              f"their non-chrome sentences (worst {top[0]*100:.1f}%: "
                              f"{top[1].replace(base,'')} ~ {top[2].replace(base,'')})")

    # ---- weight / perf proxies ---------------------------------------------
    b = sorted(r["bytes"] for r in ok)
    icss = sorted(r["inline_css"] for r in ok)
    imgs, lazy = sum(r["imgs"] for r in ok), sum(r["lazy"] for r in ok)

    # ---- report -------------------------------------------------------------
    print(f"\n{'='*74}\nWORDS   median {sorted(r['words'] for r in ok)[len(ok)//2]}"
          f"   HTML median {b[len(b)//2]/1024:.1f}KB  max {b[-1]/1024:.1f}KB")
    print(f"        inline CSS median {icss[len(icss)//2]/1024:.1f}KB   "
          f"images {imgs} ({lazy} lazy)   avif refs {sum(r['avif'] for r in ok)}")
    if dup_line:
        print(f"        {dup_line}")
    if lds:
        print("SCHEMA  " + ", ".join(f"{k}×{v}" for k, v in lds.most_common(10)))
    money = Counter(p for r in ok for p in r["prices"])
    if money:
        print("PRICES  " + ", ".join(f"{k}({v})" for k, v in money.most_common(12)))
    tels = sorted({x for r in ok for x in r["tel"]})
    if tels:
        print("TEL     " + ", ".join(tels[:6]))
    for n in notes2:
        print(f"NOTE    {n}")

    print(f"\n{'-'*74}\nCLASS A — BROKEN FOR CUSTOMERS  (a rebuild pitch; "
          f"doctrine 2g requires a MECHANICAL failure)")
    if findings_a:
        for f in findings_a:
            print(f"  !! {f}")
        print("  -> STILL NOT A VERDICT. Render at 390x844 and LOOK before "
              "scoring this REBUILD.")
    else:
        print("  none found in raw HTML. On this evidence the site WORKS for its "
              "customers.\n  Per the hard rule: a working website is a SKIP.")

    print(f"\nCLASS B — BROKEN FOR GOOGLE  (an SEO conversation with someone whose "
          f"site looks fine)")
    for f in findings_b:
        print(f"  -  {f}")

    if a.json:
        Path(a.json).write_text(json.dumps(rows, indent=1))
        print(f"\nwrote {a.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
