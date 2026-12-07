#!/usr/bin/env python3
"""Two defects Google reproduced verbatim in a client's SERP listing.

GLUED TEXT   Adjacent elements with no whitespace between them concatenate when
             any text extractor walks the DOM. `<b>Northeast <State></b><span>Junk
             Removal</span>` reads as "Northeast <State>Junk Removal", and that
             exact malformed string appeared in Google's snippet. Browsers hide it
             because CSS makes the spans block-level; crawlers do not.

SITE NAME    Google's WebSite structured data is the primary signal, but its docs
             say it falls back to the domain when "less confident in a name you
             provided". Confidence comes from corroboration: og:site_name, the
             <title>, headings and other homepage text. A homepage whose title and
             H1 never contain the business name has nothing backing the schema.

Prints what it inspected before any verdict.

The glue rule is NOT kept here. It is fix-glued-text.py's find_joins(), imported
from the file beside this one, so this gate reports exactly what the fixer fixes.
This file used to carry its own 13-tag copy of the rule; the fixer's list grew to
~50 tags plus a punctuation and a <br> case, and on one test page the copy found
1 join where the fixer found 5.
"""
import argparse, html, importlib.util, os, re, sys

SKIP_TAGS = re.compile(r"<(script|style|svg|template|noscript)\b.*?</\1>", re.S | re.I)


def _glue_rule():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix-glued-text.py")
    spec = importlib.util.spec_from_file_location("fix_glued_text", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.find_joins


find_joins = _glue_rule()


def visible(markup):
    m = SKIP_TAGS.sub(" ", markup)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m))).strip()


def glued(markup):
    """Every join fix-glued-text.py would rewrite, each with 45 characters of
    context either side. find_joins already ignores script, style, svg, template
    and noscript blocks, so a hit is never inside the inlined CSS."""
    return [re.sub(r"\s+", " ", markup[max(0, a - 45):b + 45])
            for a, b, _rep in find_joins(markup)]


def html_pages(site):
    """Every .html under the site, as paths relative to it. Recursive, because a build
    that ships `about/index.html` has most of its pages one level down: the top-level
    listdir this replaced inspected 2 of the truck client' 11 pages and reported clean."""
    out = []
    for dp, dns, fs in os.walk(site):
        dns[:] = sorted(d for d in dns if not d.startswith((".", "_")) and d != "node_modules")
        out += [os.path.relpath(os.path.join(dp, f), site) for f in fs if f.endswith(".html")]
    return sorted(out)


def audit(site):
    pages = html_pages(site)
    if not pages:
        return None
    res = {"site": os.path.basename(os.path.dirname(site.rstrip("/")) or site),
           "pages": len(pages), "glue": [], "name": []}
    for f in pages:
        markup = open(os.path.join(site, f), encoding="utf-8", errors="replace").read()
        for g in glued(markup):
            res["glue"].append(f"{f}: {g}")
        if f != "index.html":
            continue
        # --- site-name corroboration, homepage only
        title = (re.search(r"<title>(.*?)</title>", markup, re.S) or [None, ""])[1]
        title = html.unescape(re.sub(r"\s+", " ", title)).strip()
        og = re.search(r'<meta property="og:site_name" content="([^"]*)"', markup)
        og = html.unescape(og.group(1)) if og else None
        ws = re.search(r'"@type"\s*:\s*"WebSite".*?"name"\s*:\s*"([^"]*)"', markup, re.S)
        ws = html.unescape(ws.group(1)) if ws else None
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", markup, re.S)
        h1 = visible(h1.group(1)) if h1 else ""
        name = ws or og
        if not ws:
            res["name"].append("no WebSite schema name (Google's PRIMARY site-name signal)")
        if not og:
            res["name"].append("no og:site_name")
        if name:
            def norm(x):
                return re.sub(r"[^a-z0-9]", "", (x or "").lower())
            body = visible(markup)
            if norm(name) not in norm(title):
                res["name"].append(f"<title> does not contain the site name {name!r} -> {title!r}")
            if norm(name) not in norm(h1):
                res["name"].append(f"<h1> does not contain the site name -> {h1[:58]!r}")
            if og and ws and og != ws:
                res["name"].append(f"og:site_name {og!r} != WebSite name {ws!r}")
            # the name as it appears in readable homepage text
            if norm(name) not in norm(body):
                res["name"].append("the site name appears NOWHERE in the homepage text")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--fleet", action="store_true")
    a = ap.parse_args()
    targets = []
    if a.fleet:
        for n in sorted(os.listdir(a.target)):
            d = os.path.join(a.target, n, "dist")
            if os.path.isdir(d):
                targets.append(d)
    else:
        d = os.path.join(a.target, "dist")
        targets = [d if os.path.isdir(d) else a.target]
    # name the directory, always. This script silently preferred <dir>/dist and
    # then reported a stale build as the current one -- the same trap it was
    # written to help find.
    print(f"inspecting {len(targets)} target(s):")
    for t in targets:
        print(f"  {os.path.abspath(t)}")
    print()
    tg = tn = 0
    for t in targets:
        r = audit(t)
        if not r:
            continue
        label = t.replace(os.path.expanduser("~/money/"), "").replace("/dist", "")
        if r["glue"] or r["name"]:
            print(f"  {label}  ({r['pages']} pages)")
            for g in r["glue"][:6]:
                print(f"     GLUED  {g}")
            if len(r["glue"]) > 6:
                print(f"     GLUED  ... and {len(r['glue'])-6} more")
            for n in r["name"]:
                print(f"     NAME   {n}")
            print()
        tg += len(r["glue"]); tn += len(r["name"])
    print(f"totals: {tg} glued-text join(s), {tn} site-name weakness(es)")
    return 1 if (tg or tn) else 0


if __name__ == "__main__":
    sys.exit(main())
