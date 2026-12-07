#!/usr/bin/env python3
"""Before-vs-after Lighthouse, interleaved B A A B B A A B, one Chrome at a time.

    python3 lh-abba.py <before-url> <after-url> [--pairs 4] [--desktop] [--out DIR]
    python3 lh-abba.py --read DIR                # re-read finished runs, no new ones

Why interleave (2026-09-23): three "before" runs then three "after" runs on the junk-removal client's homepage
said the change REGRESSED the score 74 to 55. The same two builds interleaved said 45 to 55,
an improvement. Machine load drifts between blocks; alternating spreads it over both sides.

Why not trust the absolute number: this laptop benchmarks ~450 (`benchmarkIndex`) and every
run warns "slower CPU than Lighthouse expects"; the local preview sends no compression. the junk-removal client
scored 82 on PageSpeed Insights and 33-68 here. Compare the two columns; take the absolute
phone score from pagespeed.web.dev after deploy.

The reader names the LCP element from `lcp-breakdown-insight` (Lighthouse 13 has no
`largest-contentful-paint-element` audit; a reader keyed on it returns blank). Read that
element before changing anything a loading curtain waits for (field lesson 373).
"""
import glob
import json
import os
import shutil
import statistics as st
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def npx() -> str:
    found = shutil.which("npx") or sorted(glob.glob(os.path.expanduser("~/.nvm/versions/node/*/bin/npx")))[-1:]
    if not found:
        sys.exit("npx not found")
    return found if isinstance(found, str) else found[0]


def pinned_lighthouse() -> str:
    """Resolve @latest ONCE so every run in a comparison uses the same version."""
    v = subprocess.run([npx(), "--yes", "lighthouse@latest", "--version"], capture_output=True, text=True).stdout.strip()
    return f"lighthouse@{v}" if v else "lighthouse@latest"


def run(url: str, out: Path, lh: str, desktop: bool) -> bool:
    out.unlink(missing_ok=True)
    cmd = [npx(), "--yes", lh, url, "--only-categories=performance", "--output=json", f"--output-path={out}",
           "--quiet", "--chrome-flags=--headless=new --no-sandbox --disable-gpu"]
    cmd += ["--preset=desktop"] if desktop else ["--form-factor=mobile", "--screenEmulation.mobile"]
    try:
        subprocess.run(["nice", "-n", "5", *cmd], timeout=240, capture_output=True)
    except subprocess.TimeoutExpired:
        return False
    return out.exists()


def summary(f: Path) -> dict:
    j = json.loads(f.read_text())
    a = j["audits"]
    el, parts = "", {}
    for it in a.get("lcp-breakdown-insight", {}).get("details", {}).get("items", []):
        if it.get("type") == "node":
            el = it.get("selector", "")
        for row in it.get("items", []) if isinstance(it.get("items"), list) else []:
            if "subpart" in row:
                parts[row["subpart"]] = round(row.get("duration", 0))
    return dict(score=round(j["categories"]["performance"]["score"] * 100),
                lcp=a["largest-contentful-paint"]["numericValue"], fcp=a["first-contentful-paint"]["numericValue"],
                tbt=a["total-blocking-time"]["numericValue"], el=el, parts=parts,
                bench=j.get("environment", {}).get("benchmarkIndex"), warn=any("slower CPU" in w for w in j.get("runWarnings", [])))


def report(d: Path) -> None:
    rows: dict[str, list[dict]] = {"before": [], "after": []}
    for f in sorted(d.glob("*.json"), key=lambda p: int(p.stem.split("-")[1])):
        lab = f.stem.split("-")[0]
        s = summary(f)
        rows.setdefault(lab, []).append(s)
        print(f"{f.stem:10} {s['score']:3}  LCP {s['lcp']/1000:4.1f}s  FCP {s['fcp']/1000:4.1f}s  TBT {s['tbt']:5.0f}ms  "
              f"| {s['el'][-48:]} {s['parts']}")
    for lab, rs in rows.items():
        if rs:
            print(f"MEDIAN {lab:6} n={len(rs)} score {st.median(r['score'] for r in rs):.0f} {sorted(r['score'] for r in rs)}  "
                  f"LCP {st.median(r['lcp'] for r in rs)/1000:.2f}s  TBT {st.median(r['tbt'] for r in rs):.0f}ms  "
                  f"FCP {st.median(r['fcp'] for r in rs)/1000:.2f}s")
    allr = [r for rs in rows.values() for r in rs]
    if allr and any(r["warn"] for r in allr):
        print(f"NOTE benchmarkIndex ~{st.median(r['bench'] or 0 for r in allr):.0f}: Lighthouse warns this CPU is slower than it "
              "expects. The comparison holds; the absolute score does not. Take that from PageSpeed Insights.")


def main() -> int:
    args = sys.argv[1:]
    if "--read" in args:
        report(Path(args[args.index("--read") + 1]))
        return 0
    if len(args) < 2:
        print(__doc__)
        return 2
    before, after = args[0], args[1]
    pairs = int(args[args.index("--pairs") + 1]) if "--pairs" in args else 4
    out = Path(args[args.index("--out") + 1]) if "--out" in args else Path(tempfile.mkdtemp(prefix="lh-abba-"))
    out.mkdir(parents=True, exist_ok=True)
    lh, desktop = pinned_lighthouse(), "--desktop" in args
    order = [lab for i in range(pairs) for lab in (("before", "after") if i % 2 == 0 else ("after", "before"))]
    print(f"{lh}, {'desktop' if desktop else 'mobile'}, {len(order)} runs into {out}", flush=True)
    for i, lab in enumerate(order):
        t = time.time()
        ok = run(before if lab == "before" else after, out / f"{lab}-{i}.json", lh, desktop)
        print(f"  run {i} {lab:6} {'ok' if ok else 'FAILED'} {time.time()-t:.0f}s", flush=True)
    report(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
