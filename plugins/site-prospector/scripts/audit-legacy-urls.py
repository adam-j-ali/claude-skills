#!/usr/bin/env python3
"""audit-legacy-urls.py -- find the URLs a domain used to serve that now 404.

WHY THIS EXISTS
---------------
2026-08-11, A#1 Seamless Gutter Solutions. They replaced an 11-year-old six-page
Weebly site with a one-page build on their OWN long-held domain, and every one of
the old URLs started returning 404 with no redirect. Nothing on the live site shows
this. No page-level gate can see it, because the evidence is in what the domain used
to serve, not in what it serves now.

It is worth a script for two reasons:

1. **As a pitch.** It is free, verifiable, time-sensitive and entirely about THEIR
   loss, not our opinion. "Six pages Google has known since 2015 return page-not-found,
   and it is six lines to fix" outperforms every design critique ever written. Offer
   the fix for nothing whether or not they hire you: highest-trust move available.
2. **As a build gate.** When WE rebuild a site that had a predecessor, every old URL
   must resolve. Run this against our own staging host before shipping.

USAGE
  python3 audit-legacy-urls.py <domain>                  # audit the domain against itself
  python3 audit-legacy-urls.py <domain> --live <host>    # old URLs of <domain> vs OUR build
  python3 audit-legacy-urls.py example-business.com --live <client>.netlify.app

Exit 0 = clean, 1 = dead legacy URLs found, 2 = BLIND (nothing was checked).

BLIND is its own exit code on purpose (changed 2026-10-13). It used to exit 0, the same
as clean, so a caller that reads only the exit code (a build gate, a sweep loop) recorded
a pass for a domain it never checked. A run that can't tell must end red.

GOTCHAS BAKED IN
  * Wayback returns 429 and 503 freely. Retries with backoff and reports BLIND rather
    than "0 problems", because a rate-limited lookup reads exactly like a clean one.
  * `/` and `/index.html` are the same page; both are reported, neither is deduped,
    because a redirect map has to name both.
  * Netlify serves flat `dist/*.html` at 200 AND at the pretty URL, so an old
    `/products.html` can come back 200 without any redirect rule. That is a PASS for
    reachability but it is reported separately: relying on a host default is weaker
    than an explicit `301!`, which is what actually retires the URL.
"""
import argparse, json, re, sys, time, urllib.error, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0 Safari/537.36"}
CDX = ("http://web.archive.org/cdx/search/cdx?url={d}&matchType=domain&output=json"
       "&fl=original,timestamp&collapse=urlkey&filter=statuscode:200"
       "&filter=mimetype:text/html&limit=500")


def wayback_paths(domain: str):
    """Every path that ever returned 200 text/html. None means BLIND, not empty."""
    url = CDX.format(d=domain)
    for attempt in range(5):
        try:
            raw = urllib.request.urlopen(
                urllib.request.Request(url, headers=UA), timeout=60).read().decode()
        except Exception as e:
            print(f"  wayback attempt {attempt+1}: {e}")
            time.sleep(12 * (attempt + 1))
            continue
        if not raw.strip().startswith("["):
            print(f"  wayback attempt {attempt+1}: rate-limited")
            time.sleep(12 * (attempt + 1))
            continue
        rows = json.loads(raw)
        out = {}
        host = re.escape(domain)
        for orig, ts in rows[1:]:
            p = re.sub(rf"^https?://(www\.)?{host}(:80|:443)?", "", orig).split("?")[0] or "/"
            if not p.startswith("/"):
                continue                      # a different host in the domain match
            out.setdefault(p, []).append(ts)
        return out
    return None


def probe(host: str, path: str):
    req = urllib.request.Request("https://" + host + path, headers=UA, method="HEAD")
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k): return None
    op = urllib.request.build_opener(NoRedirect)
    try:
        r = op.open(req, timeout=25)
        return r.status, r.headers.get("location")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("location")
    except Exception as e:
        return None, str(e)[:40]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("domain", help="domain whose HISTORY we read, e.g. example-business.com")
    ap.add_argument("--live", help="host to test the old URLs against (default: the domain itself)")
    a = ap.parse_args()
    live = a.live or a.domain

    print(f"reading the archived history of {a.domain}")
    paths = wayback_paths(a.domain)
    if paths is None:
        print("BLIND (exit 2): Wayback would not answer after 5 attempts. This proved NOTHING. "
              "Re-run later; do not record a pass.")
        return 2
    print(f"paths that ever returned 200 text/html: {len(paths)}")
    if not paths:
        print(f"BLIND (exit 2): the archive has no HTML for {a.domain}. Either it never had a "
              "site, or it was never crawled. This proved nothing either way; do not record "
              "a pass.")
        return 2

    print(f"testing each against https://{live}\n")
    print(f"{'OLD URL':<30} {'NOW':<6} {'FIRST':<9} {'LAST':<9} NOTE")
    print("-" * 78)
    dead, implicit, ok = [], [], []
    for p in sorted(paths):
        ts = sorted(paths[p])
        code, loc = probe(live, p)
        if code in (301, 302, 307, 308):
            note = f"-> {loc}"; ok.append(p)
        elif code == 200 and (p == "/" or "." not in p.rsplit("/", 1)[-1]):
            # the canonical URL for that content, or an extensionless path we also
            # serve. Nothing to retire. Telling you to 301 `/` to `/` is the first
            # thing this gate did wrong, so it is spelled out rather than implied.
            note = "200 (canonical, nothing to retire)"; ok.append(p)
        elif code == 200:
            note = "200 (host resolves the filename; no explicit rule)"; implicit.append(p)
        elif code in (404, 410):
            note = "*** DEAD ***"; dead.append(p)
        else:
            note = f"unexpected ({loc})"; dead.append(p)
        print(f"{p:<30} {str(code):<6} {ts[0][:8]:<9} {ts[-1][:8]:<9} {note}")

    print(f"\n  {len(ok)} redirected   {len(implicit)} reachable but unmapped   "
          f"{len(dead)} DEAD   ({len(paths)} archived)")

    if dead:
        print("\nDEAD LEGACY URLS. Every one of these was indexed and now returns nothing.")
        print("Netlify `_redirects` (301! is required where a real file shadows the rule):")
        for p in dead:
            print(f"  {p:<26} /            301")
        print("\n  ^ point each at its real successor, not all at /.")
        return 1
    if implicit:
        print("\nReachable, but only because the host resolves the filename. Add explicit "
              "301! rules so it does not depend on a platform default:")
        for p in implicit:
            # the regex stays outside the f-string: Python before 3.12 rejects a
            # backslash inside an f-string expression, and /usr/bin/python3 is 3.9
            target = re.sub(r"\.[a-z0-9]+$", "", p) or "/"
            print(f"  {p:<26} {target:<12} 301!")
    print("\nclean: every URL this domain ever served still resolves")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
