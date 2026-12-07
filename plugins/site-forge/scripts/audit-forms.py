#!/usr/bin/env python3
"""audit-forms.py -- fleet check for the two ways a contact form silently loses leads.

WHY THIS EXISTS
---------------
2026-08-11 sweep of 37 Netlify sites found BOTH failure modes in production, and
neither is visible from the site itself:

1. `processing_settings.ignore_html_forms: true` -- Netlify only creates the form
   endpoint if it DETECTS the form at deploy time. With detection off, the POST
   hits a path that was never created and the visitor lands on "Page not found".
   The markup is irrelevant: data-netlify, the honeypot and the hidden form-name
   were all correct on every affected site. Five sites were broken this way, one
   with ZERO submissions in its entire life.
   *** The tell is listSiteForms returning 0 for a site that visibly serves a form. ***
   Fixing it needs BOTH a settings PATCH and a REDEPLOY -- detection only runs on deploy.

2. A working form with NO notification hook. Submissions sit in the Netlify
   dashboard, which nobody opens. Eight sites were losing leads this way.

USAGE
  python3 audit-forms.py            # whole fleet
  python3 audit-forms.py <site>...  # named sites only (bare name ok)

Exit 0 = clean/blind, 1 = findings. Needs an authenticated `netlify` CLI.

GOTCHAS BAKED IN
  * getSite rejects a BARE site name; it needs a UUID or <name>.netlify.app.
  * A headless POST is correctly filed as SPAM, not "verified" -- so if you probe
    a form by hand, check ?state=spam before concluding it dropped the submission,
    and delete the test row afterwards.
"""
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

TIMEOUT = 25


def cli(method: str, payload: dict):
    r = subprocess.run(["netlify", "api", method, "--data", json.dumps(payload)],
                       capture_output=True, text=True)
    out = (r.stdout or "").strip()
    if not out.startswith(("[", "{")):
        return None
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        return None


def serves_form(name: str) -> bool:
    """Does the live site actually render a Netlify form anywhere obvious?"""
    for path in ("/", "/contact", "/contact/"):
        try:
            req = urllib.request.Request(f"https://{name}.netlify.app{path}",
                                         headers={"User-Agent": "audit-forms"})
            html = urllib.request.urlopen(req, timeout=TIMEOUT).read().decode(
                "utf-8", "replace")
        except Exception:
            continue
        if re.search(r"<form[^>]*data-netlify", html, re.I):
            return True
    return False


def main() -> int:
    wanted = set(sys.argv[1:])
    sites = cli("listSites", {}) or []
    if not sites:
        print("BLIND: could not list any sites. Is the netlify CLI authenticated?")
        return 0
    if wanted:
        sites = [s for s in sites if s.get("name") in wanted]
        if not sites:
            print(f"BLIND: none of {sorted(wanted)} matched a site.")
            return 0

    print(f"auditing {len(sites)} site(s)")

    def probe(s):
        sid, name = s["id"], s.get("name", "?")
        ignore = bool((s.get("processing_settings") or {}).get("ignore_html_forms"))
        forms = cli("listSiteForms", {"site_id": sid}) or []
        hooks = cli("listHooksBySiteId", {"site_id": sid}) or []
        emails = [h for h in hooks if h.get("type") == "email" and not h.get("disabled")]
        # only pay for the HTTP fetch when the answer could change the verdict
        has_form = serves_form(name) if (ignore or not forms) else True
        return name, ignore, len(forms), len(emails), has_form

    with ThreadPoolExecutor(6) as ex:
        rows = sorted(ex.map(probe, sites))

    broken, silent, ok, inert = [], [], [], []
    for name, ignore, nforms, nmail, has_form in rows:
        if ignore and has_form:
            broken.append(name)
        elif ignore:
            inert.append(name)           # detection off but no form -- harmless
        elif nforms and not nmail:
            silent.append(name)
        elif nforms:
            ok.append(name)
        else:
            inert.append(name)

    print(f"  {len(ok)} healthy | {len(broken)} submissions 404 | "
          f"{len(silent)} no recipient | {len(inert)} no form (n/a)")
    print()
    print(f"{'SITE':<34} {'DETECT':<8} {'FORMS':<6} {'NOTIFY':<7} VERDICT")
    print("-" * 74)
    for name, ignore, nforms, nmail, has_form in rows:
        if ignore and has_form:
            v = "*** SUBMISSIONS 404 ***"
        elif ignore:
            v = "n/a (no form)"
        elif nforms and not nmail:
            v = "!! NO RECIPIENT"
        elif nforms:
            v = "ok"
        else:
            v = "n/a (no form)"
        print(f"{name:<34} {'OFF' if ignore else 'on':<8} {nforms:<6} {nmail:<7} {v}")

    if not rows:
        print("\nBLIND: nothing inspected.")
        return 0

    if broken or silent:
        print()
        if broken:
            print("SUBMISSIONS 404 -- PATCH ignore_html_forms=false AND REDEPLOY:")
            for n in broken:
                print(f"  {n}")
        if silent:
            print("NO RECIPIENT -- leads land in the dashboard and nobody is told:")
            for n in silent:
                print(f"  ./form-email.sh add {n} <email>")
        return 1

    print("\nclean: every site serving a form has detection on and a recipient")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
