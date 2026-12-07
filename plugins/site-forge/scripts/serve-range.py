"""Serve a built site locally the way a host does, with byte ranges, so <video> can seek and loop.

    python3 serve-range.py site/dist            # http://127.0.0.1:8731/
    python3 serve-range.py site/dist 8740       # another port

Python's own http.server ignores Range requests: a page's video can't seek (currentTime stays 0) and a loop can stall,
while Netlify serves ranges fine (a client site, Oct 21 2026). It serves the folder by path, not by changing into it, because a
build that deletes and remakes dist/ strands a chdir'd server with FileNotFoundError on every request.
"""
import functools
import http.server
import os
import re
import sys


class Handler(http.server.SimpleHTTPRequestHandler):
    def send_head(self):
        rng = self.headers.get("Range")
        path = self.translate_path(self.path)
        if not rng or os.path.isdir(path) or not os.path.exists(path):
            return super().send_head()
        m = re.match(r"bytes=(\d*)-(\d*)", rng)
        size = os.path.getsize(path)
        a = int(m.group(1)) if m.group(1) else 0
        b = min(int(m.group(2)) if m.group(2) else size - 1, size - 1)
        f = open(path, "rb")
        f.seek(a)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
        self.send_header("Content-Length", str(b - a + 1))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        self._left = b - a + 1
        return f

    def copyfile(self, src, dst):
        left = getattr(self, "_left", None)
        if left is None:
            return super().copyfile(src, dst)
        try:
            while left > 0:
                chunk = src.read(min(65536, left))
                if not chunk:
                    break
                dst.write(chunk)
                left -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass   # browsers cancel range requests all the time
        finally:
            src.close()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    root = os.path.abspath(sys.argv[1])
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8731
    http.server.ThreadingHTTPServer.daemon_threads = True
    print(f"serving {root} at http://127.0.0.1:{port}/")
    http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=root)).serve_forever()
