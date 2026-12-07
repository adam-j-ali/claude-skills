#!/usr/bin/env python3
"""Local preview that behaves like Netlify, and can safely reach your phone.

There used to be two half-tools here and picking the wrong one cost a review
round each time:
  - `python3 -m http.server` implements no HTTP Range, so a video cannot seek and
    the scrubber snaps back to 0. That is indistinguishable from a broken player.
  - it also serves no extensionless URLs and no custom 404, so every internal
    link 404s locally and the 404 page cannot be tested at all.
This does all of it: extensionless resolution, a real 404 status served from
404.html, and byte-range requests.

LAN SERVING, AND THE GUARD ON IT
--------------------------------
Binding beyond loopback is how you get a real phone onto the build, and a real
phone is the ONLY way to QA mobile properly. Do that BEFORE the first deploy,
not after. Everything a phone can tell you it can tell you from here, and a
deploy costs credits and a review round.

It is also how a build ROOT ends up on the Wi-Fi. An orphaned preview was once
found serving 132 client phone numbers, and a project root routinely holds
research notes, private addresses and keys. So LAN serving is allowed only for a
directory that is safe to publish, and the guard inspects the directory itself
rather than trusting whoever typed the command.

Usage:
    python3 preview.py 8099 .                 # loopback, the whole project
    python3 preview.py 8099 dist 0.0.0.0      # LAN, phone-reachable, dist only
    python3 preview.py 8098 dist --qa         # loopback QA mode for the iframe size sweep

QA MODE (2026-09-23). The rendered sweep loads every page in a same-origin iframe
from one host page, so one script measures a whole site per width. A site's own
`X-Frame-Options: DENY` and `frame-ancestors 'none'` make every frame's document
null, and a host page without a viewport meta lays out at 980px under mobile
emulation, so the "phone" sweep silently measures 980. `--qa` (loopback only)
drops the framing ban for this one server and serves `/__qa/host.html`, a blank
page with the viewport meta. The real `_headers` file is never touched.
"""
from __future__ import annotations

import io
import os
import re
import socket
import socketserver
import sys
from http.server import SimpleHTTPRequestHandler

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
QA = "--qa" in sys.argv[1:]
PORT = int(ARGS[0]) if len(ARGS) > 0 else 8000
ROOT = os.path.abspath(ARGS[1] if len(ARGS) > 1 else ".")
HOST = ARGS[2] if len(ARGS) > 2 else "127.0.0.1"
QA_HOST = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
           '<meta name="viewport" content="width=device-width,initial-scale=1">'
           '<title>qa host</title></head><body></body></html>').encode()

# Any of these means the directory is a working tree, not a publishable site.
UNSAFE = ("research", "build", "node_modules", "qa", "src", ".git", ".env",
          "video", "assets/source", ".netlify", "package.json")


class Handler(SimpleHTTPRequestHandler):
    # ---------------------------------------------------------------------
    # Send the SAME headers production sends, parsed from the site's _headers.
    #
    # Without this the preview is a materially different environment and a whole
    # class of bug cannot be reproduced locally. 2026-08-13: a strict
    # `script-src 'self'` blocked an inline <script> carrying a map's data. In
    # production the map was completely dead, no hover, no click, no panel, with
    # nothing on the page to show for it and only a console CSP violation. Every
    # local check passed, because this server sent no CSP at all.
    # ---------------------------------------------------------------------
    # Re-read when the file changes: a rebuild writes new CSP hashes for its new
    # inline styles, and a server holding the old ones blocks them. Parsing once
    # per process meant a restart after every rebuild (ten in one session).
    _SITE_HEADERS = None          # (mtime, {header: value})

    @classmethod
    def _site_headers(cls, root):
        f = os.path.join(root, "_headers")
        mtime = os.path.getmtime(f) if os.path.exists(f) else None
        if cls._SITE_HEADERS is None or cls._SITE_HEADERS[0] != mtime:
            hdrs, current = {}, None
            if mtime is not None:
                for line in open(f, errors="ignore"):
                    if not line.strip():
                        continue
                    if not line[0].isspace():
                        current = line.strip()
                    elif current in ("/*", "/**") and ":" in line:
                        k, v = line.split(":", 1)
                        hdrs[k.strip()] = v.strip()
            cls._SITE_HEADERS = (mtime, hdrs)
        return cls._SITE_HEADERS[1]

    # ---------------------------------------------------------------------
    # EXCEPT `upgrade-insecure-requests`, which this plain-HTTP server must drop.
    #
    # 2026-09-23, measured on the LAN preview: with it in the CSP, the browser
    # rewrote every stylesheet, script, font and image to https://<lan-ip>:<port>
    # and every one failed (status 0), so the phone got an unstyled page with no
    # images and no JS. Loopback (127.0.0.1) is exempt, which is why every
    # desktop check passed. In production the site is already HTTPS and the
    # directive is a no-op for same-origin requests, so removing it here makes
    # the preview MORE faithful, not less.
    # ---------------------------------------------------------------------
    # And no-cache on everything the site's `/*` block leaves uncached. With only a
    # Last-Modified date, Chrome caches heuristically (10% of the file's age), so right
    # after a rebuild the size sweep measured the OLD pages from cache and reported a
    # fixed defect as still there (2026-09-23). no-cache means revalidate every time:
    # a 304 when nothing changed, the new file when it did.
    def end_headers(self):
        site = self._site_headers(getattr(self, "directory", os.getcwd()))
        if not any(k.lower() == "cache-control" for k in site):
            self.send_header("Cache-Control", "no-cache")
        for k, v in site.items():
            if QA and k.lower() == "x-frame-options":
                continue
            if k.lower() == "content-security-policy":
                parts = [d.strip() for d in v.split(";")
                         if d.strip() and d.strip().lower() != "upgrade-insecure-requests"]
                if QA:
                    parts = ["frame-ancestors 'self'" if p.lower().startswith("frame-ancestors")
                             else "frame-src 'self' " + p[len("frame-src"):].strip()
                             if p.lower().startswith("frame-src ") and "'self'" not in p else p
                             for p in parts]
                v = "; ".join(parts)
            try:
                self.send_header(k, v)
            except Exception:
                pass
        super().end_headers()

    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def send_head(self):
        if QA and self.path.split("?")[0] == "/__qa/host.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(QA_HOST)))
            self.end_headers()
            return io.BytesIO(QA_HOST)
        path = self.translate_path(self.path.split("?")[0])
        # extensionless first: /services -> services.html -> services/index.html
        if not os.path.isdir(path) and not os.path.exists(path):
            for cand in (path + ".html", os.path.join(path, "index.html")):
                if os.path.isfile(cand):
                    self.path = "/" + os.path.relpath(cand, ROOT)
                    path = cand
                    break
            else:
                return self.send_404()

        rng = self.headers.get("Range")
        if not rng or not os.path.isfile(path):
            return super().send_head()

        size = os.path.getsize(path)
        m = re.match(r"bytes=(\d*)-(\d*)", rng)
        start = int(m.group(1) or 0)
        end = min(int(m.group(2)) if m.group(2) else size - 1, size - 1)
        f = open(path, "rb")
        f.seek(start)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        return _Limited(f, end - start + 1)

    def send_404(self):
        p = os.path.join(ROOT, "404.html")
        body = (open(p, "rb").read() if os.path.isfile(p)
                else b"<h1>404</h1><p>and there is no 404.html to serve</p>")
        self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        return None


class _Limited:
    def __init__(self, f, n):
        self.f, self.n = f, n

    def read(self, k=-1):
        if self.n <= 0:
            return b""
        d = self.f.read(self.n if k < 0 else min(k, self.n))
        self.n -= len(d)
        return d

    def close(self):
        self.f.close()


def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return None


if QA and HOST not in ("127.0.0.1", "localhost"):
    sys.exit("--qa loosens the framing headers, so it only runs on 127.0.0.1")

if HOST not in ("127.0.0.1", "localhost"):
    bad = [d for d in UNSAFE if os.path.exists(os.path.join(ROOT, d))]
    if bad:
        sys.exit(
            f"refusing to serve {ROOT} on {HOST}.\n"
            f"it contains: {', '.join(bad)}\n"
            f"that directory would be readable by every device on the Wi-Fi.\n\n"
            f"build a publishable copy and serve that instead:\n"
            f"  python3 <site-forge>/scripts/make-dist.py .\n"
            f"  python3 <site-forge>/scripts/preview.py {PORT} dist 0.0.0.0")

socketserver.ThreadingTCPServer.allow_reuse_address = True
with socketserver.ThreadingTCPServer((HOST, PORT), Handler) as srv:
    print(f"serving {ROOT}")
    print(f"  http://127.0.0.1:{PORT}")
    if QA:
        print(f"  QA mode: framing allowed; sweep host page http://127.0.0.1:{PORT}/__qa/host.html")
    if HOST not in ("127.0.0.1", "localhost"):
        ip = lan_ip()
        if ip:
            print(f"  http://{ip}:{PORT}   <- from your phone, same Wi-Fi")
    srv.serve_forever()
