#!/usr/bin/env python3
"""Lighthouse on EVERY sitemap page, one Chrome at a time, with the failing audits named.

    python3 lh-sweep.py <base-url> [--categories accessibility,best-practices,seo] [--desktop] [--out DIR]

<base-url> is the host to test: a local preview (http://127.0.0.1:8101) or the live site.
The sitemap is read from that base and each <loc> path is mapped onto it, so a preview whose
sitemap names the production host still tests the preview. Exit 1 when any page scores
under 100 in any requested category.

Why (2026-09-23): "100 on accessibility" was claimed from 8 sampled pages; the full sweep
(25 pages, about 30 s each) is what made it a fact, and the only way to see a regression on a
page nobody sampled. Leave performance out of a sweep: one run per page is noise on this
laptop (see lh-abba.py). A page marked noindex (404, thanks) will fail SEO by design; those
are not in a sitemap.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path


def npx() -> str:
    found = shutil.which("npx") or sorted(glob.glob(os.path.expanduser("~/.nvm/versions/node/*/bin/npx")))[-1:]
    if not found:
        sys.exit("npx not found")
    return found if isinstance(found, str) else found[0]


def main() -> int:
    args = sys.argv[1:]
    if not args or args[0].startswith("--"):
        print(__doc__)
        return 2
    base = args[0].rstrip("/")
    cats = args[args.index("--categories") + 1] if "--categories" in args else "accessibility,best-practices,seo"
    out = Path(args[args.index("--out") + 1]) if "--out" in args else Path(tempfile.mkdtemp(prefix="lh-sweep-"))
    out.mkdir(parents=True, exist_ok=True)
    sm = urllib.request.urlopen(f"{base}/sitemap.xml", timeout=30).read().decode()
    paths = [re.sub(r"^https?://[^/]+", "", u) or "/" for u in re.findall(r"<loc>\s*([^<\s]+)", sm)]
    if not paths:
        print("sitemap has no <loc> entries; refusing to report a pass")
        return 1
    v = subprocess.run([npx(), "--yes", "lighthouse@latest", "--version"], capture_output=True, text=True).stdout.strip()
    lh = f"lighthouse@{v}" if v else "lighthouse@latest"
    print(f"{lh}, {len(paths)} pages, categories {cats}, JSON in {out}", flush=True)
    short = 0
    for path in paths:
        rep = out / ((path.strip("/").replace("/", "_") or "home") + ".json")
        rep.unlink(missing_ok=True)
        cmd = [npx(), "--yes", lh, base + path, f"--only-categories={cats}", "--output=json", f"--output-path={rep}",
               "--quiet", "--chrome-flags=--headless=new --no-sandbox --disable-gpu"]
        cmd += ["--preset=desktop"] if "--desktop" in args else ["--form-factor=mobile", "--screenEmulation.mobile"]
        t = time.time()
        try:
            subprocess.run(["nice", "-n", "5", *cmd], timeout=240, capture_output=True)
        except subprocess.TimeoutExpired:
            pass
        if not rep.exists():
            print(f"{path:44} NO REPORT (timeout or crash)", flush=True)
            short += 1
            continue
        j = json.loads(rep.read_text())
        scores, fails = {}, []
        for k, c in j["categories"].items():
            scores[k] = round((c["score"] or 0) * 100)
            fails += [r["id"] for r in c["auditRefs"]
                      if r.get("weight", 0) > 0 and j["audits"][r["id"]].get("score") is not None
                      and j["audits"][r["id"]]["score"] < 1]
        if any(s < 100 for s in scores.values()):
            short += 1
        print(f"{path:44} " + "  ".join(f"{k} {s}" for k, s in scores.items())
              + f"  {time.time()-t:.0f}s" + (f"  FAILS {','.join(fails)}" if fails else ""), flush=True)
    print(f"{len(paths) - short} of {len(paths)} pages at 100 in every requested category")
    return 1 if short else 0


if __name__ == "__main__":
    sys.exit(main())
