#!/usr/bin/env python3
"""Deploy a built dist/ to an existing Netlify site through Netlify's API, with no CLI installed.

    python3 netlify-api-deploy.py --site <site-id> --dir dist --host <expected-host>

Why it exists (Nov 2 2026, the seafood build): the netlify CLI lived in an nvm Node version that was later removed, so
`netlify` was gone from every Node on the Mac. The CLI's saved login was still in
~/Library/Preferences/netlify/config.json. This does what `netlify deploy --prod --dir dist --site <id>` does:
it sends every file's SHA1, Netlify answers with the ones it doesn't already have, those get uploaded, and the
deploy goes live when its state reads "ready".

- The token is read from the CLI's config and never printed. Pass NETLIFY_AUTH_TOKEN to use another.
- --site is required and the site's own host must equal --host before anything uploads, so this can never
  create a stray site or publish to the wrong one (the 2026-08-26 the junk-removal client accident, ~/money/CLAUDE.md).
- --dir must be a folder named dist that holds an index.html; a project root is refused.
- Exit 0 only when the deploy is ready and its URL is on --host. Then run dist-vs-live.py and verify-og.py.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.netlify.com/api/v1"


def token() -> str:
    if os.environ.get("NETLIFY_AUTH_TOKEN"):
        return os.environ["NETLIFY_AUTH_TOKEN"]
    cfg = json.loads(Path("~/Library/Preferences/netlify/config.json").expanduser().read_text())
    users = cfg.get("users") or {}
    uid = cfg.get("userId")
    user = users.get(uid) if uid in users else next(iter(users.values()), None)
    if not user:
        sys.exit("no saved Netlify login found; set NETLIFY_AUTH_TOKEN")
    return user["auth"]["token"]


def call(method: str, path: str, tok: str, body: bytes | None = None, ctype: str = "application/json", tries: int = 4) -> dict:
    for n in range(tries):
        req = urllib.request.Request(API + path, data=body, method=method,
                                     headers={"Authorization": f"Bearer {tok}", "Content-Type": ctype})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                raw = r.read()
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            if e.code < 500 or n == tries - 1:
                sys.exit(f"{method} {path.split('?')[0]} failed: HTTP {e.code} {e.read()[:200]!r}")
        except (urllib.error.URLError, TimeoutError) as e:
            if n == tries - 1:
                sys.exit(f"{method} {path.split('?')[0]} failed: {e}")
        time.sleep(2 * (n + 1))
    return {}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", required=True)
    ap.add_argument("--dir", required=True)
    ap.add_argument("--host", required=True, help="the host the site must serve, e.g. <client>.netlify.app")
    ap.add_argument("--title", default="")
    a = ap.parse_args()

    root = Path(a.dir).resolve()
    if root.name != "dist" or not (root / "index.html").is_file():
        sys.exit(f"refusing {root}: publish a built dist/ with an index.html, never a project root")
    tok = token()
    site = call("GET", f"/sites/{a.site}", tok)
    hosts = {urllib.parse.urlparse(site.get(k) or "").hostname for k in ("ssl_url", "url")} | {site.get("custom_domain")}
    if a.host not in hosts:
        sys.exit(f"site {a.site} serves {sorted(h for h in hosts if h)}, not {a.host}: stopping before any upload")

    files: dict[str, str] = {}
    for f in sorted(root.rglob("*")):
        if f.is_file() and not any(p.startswith(".") for p in f.relative_to(root).parts):
            files["/" + f.relative_to(root).as_posix()] = hashlib.sha1(f.read_bytes()).hexdigest()
    by_sha: dict[str, list[str]] = {}
    for path, sha in files.items():
        by_sha.setdefault(sha, []).append(path)

    body = {"files": files, "async": False}
    if a.title:
        body["title"] = a.title
    dep = call("POST", f"/sites/{a.site}/deploys", tok, json.dumps(body).encode())
    need = dep.get("required") or []
    print(f"deploy {dep['id']}: {len(files)} files, {len(need)} new to upload")
    for i, sha in enumerate(need, 1):
        path = by_sha[sha][0]
        data = (root / path.lstrip("/")).read_bytes()
        call("PUT", f"/deploys/{dep['id']}/files{urllib.parse.quote(path)}", tok, data, "application/octet-stream")
        print(f"  {i}/{len(need)}  {path}  {len(data):,} B")

    for _ in range(90):
        dep = call("GET", f"/deploys/{dep['id']}", tok)
        if dep.get("state") in ("ready", "error"):
            break
        time.sleep(2)
    url = dep.get("ssl_url") or dep.get("url") or ""
    print(f"state: {dep.get('state')}  url: {url}  published: {dep.get('published_at')}")
    if dep.get("state") != "ready" or urllib.parse.urlparse(url).hostname != a.host:
        sys.exit("deploy did not finish on the expected host")


if __name__ == "__main__":
    main()
