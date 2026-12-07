#!/usr/bin/env python3
"""Full-page screenshots that actually contain the photographs.

    python3 fullpage-shot.py <url> [<url> ...] [--out DIR] [--width 1440] [--scale 2] [--web]

WHY THIS EXISTS. The Claude-in-Chrome automation tab reports `document.hidden:
true`, and one consequence is that IMAGES DO NOT COMPOSITE INTO A SCREENSHOT.
They decode fine -- `naturalWidth > 0`, and a canvas `drawImage` + `getImageData`
returns real pixels -- but the capture comes back with grey boxes where every
photo should be. Handing that to a client reads as a broken site. Headless
Chrome composites correctly and can capture the whole page in one image.

FOUR THINGS THAT EACH COST A ROUND TRIP:

1. `--remote-allow-origins=*` MUST BE QUOTED in zsh or the glob expands and
   Chrome never sees the flag. The failure is a 403 on the websocket handshake,
   which reads like an auth problem and is not.
2. `/json/list` returns EMPTY unless you send `Host: localhost`.
3. websocket-client sends an Origin header that Chrome rejects; pass
   `suppress_origin=True`.
4. ORDER MATTERS, and this is the one that silently ruins the picture: size the
   viewport to the whole page FIRST, then wait for images, THEN capture. Doing
   the scroll pass at 900px tall and only resizing at the end leaves every
   `loading=lazy` image still in flight, so a third of the page comes back grey
   and everything else looks right.

Also: SendUserFile rejects a file over roughly 1MB with a bare HTTP 400. `--web`
writes a downscaled companion sized to go through.
"""
from __future__ import annotations
import argparse, base64, json, pathlib, subprocess, sys, time, urllib.request

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PORT = 9455

PREP = """(async()=>{
  const s=document.createElement('style');
  s.textContent='*{transition:none!important;animation:none!important}'
   +'.reveal,[data-reveal]{opacity:1!important;transform:none!important}'
   +'html{scroll-behavior:auto!important}';
  document.head.appendChild(s);
  document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager');
  return document.documentElement.scrollHeight;})()"""

SETTLE = """(async()=>{
  const im=[...document.images];
  await Promise.all(im.map(i=>i.complete?0:new Promise(r=>{i.onload=i.onerror=r})));
  await Promise.all(im.map(i=>i.decode().catch(()=>0)));
  await new Promise(r=>setTimeout(r,900));
  return im.length+'/'+im.filter(i=>i.naturalWidth>0).length;})()"""


def running_debug_chromes() -> int:
    out = subprocess.run(["ps", "-eo", "command"], capture_output=True, text=True).stdout
    return sum(1 for l in out.splitlines() if "--remote-debugging-port" in l)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--out", default=".")
    ap.add_argument("--width", type=int, default=1440)
    ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("--web", action="store_true",
                    help="also write a downscaled copy small enough for SendUserFile")
    a = ap.parse_args()

    try:
        import websocket
    except ImportError:
        print("pip install websocket-client", file=sys.stderr)
        return 2

    # NEVER run two headless browsers at once: it took this machine down twice.
    if running_debug_chromes():
        print("a debug Chrome is already running; refusing to launch another", file=sys.stderr)
        return 2

    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    prof = out / ".shotprofile"
    subprocess.run(["rm", "-rf", str(prof)], check=False)
    proc = subprocess.Popen(
        [CHROME, "--headless=new", f"--remote-debugging-port={PORT}",
         "--remote-allow-origins=*",          # quoted for us: no shell involved here
         f"--user-data-dir={prof}", "--hide-scrollbars", "--disable-gpu",
         f"--window-size={a.width},900", "about:blank"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        page = None
        for _ in range(30):
            time.sleep(0.5)
            try:
                req = urllib.request.Request(f"http://127.0.0.1:{PORT}/json/list",
                                             headers={"Host": "localhost"})
                tabs = json.loads(urllib.request.urlopen(req, timeout=5).read())
                page = next((t for t in tabs if t["type"] == "page"), None)
                if page: break
            except Exception:
                continue
        if not page:
            print("chrome never exposed a page target", file=sys.stderr); return 1

        ws = websocket.create_connection(
            f"ws://127.0.0.1:{PORT}/devtools/page/{page['id']}",
            timeout=180, suppress_origin=True)
        n = [0]

        def cmd(method, **params):
            n[0] += 1
            ws.send(json.dumps({"id": n[0], "method": method, "params": params}))
            while True:
                m = json.loads(ws.recv())
                if m.get("id") == n[0]:
                    if "error" in m:
                        raise SystemExit(f"{method}: {m['error']}")
                    return m.get("result", {})

        cmd("Page.enable"); cmd("Runtime.enable")
        for url in a.urls:
            slug = (url.rstrip("/").split("/")[-1] or "index").split("?")[0]
            cmd("Emulation.clearDeviceMetricsOverride")
            cmd("Page.navigate", url=f"{url}{'&' if '?' in url else '?'}cb={int(time.time())}")
            time.sleep(5)
            h = cmd("Runtime.evaluate", awaitPromise=True, returnByValue=True,
                    expression=PREP)["result"]["value"]
            cmd("Emulation.setDeviceMetricsOverride", width=a.width,
                height=min(int(h), 16000), deviceScaleFactor=a.scale, mobile=False)
            time.sleep(1.0)
            got = cmd("Runtime.evaluate", awaitPromise=True, returnByValue=True,
                      expression=SETTLE)["result"]["value"]
            h2 = int(cmd("Page.getLayoutMetrics")["cssContentSize"]["height"])
            if h2 > int(h):     # the settle can reflow it taller
                cmd("Emulation.setDeviceMetricsOverride", width=a.width,
                    height=min(h2, 16000), deviceScaleFactor=a.scale, mobile=False)
                time.sleep(1.0)
            r = cmd("Page.captureScreenshot", format="jpeg", quality=86,
                    captureBeyondViewport=True)
            p = out / f"{slug}.jpg"
            p.write_bytes(base64.b64decode(r["data"]))
            print(f"  {p.name:28} images {got}, {h2}px tall, {p.stat().st_size//1024} KB")
            if a.web:
                from PIL import Image
                im = Image.open(p); w = 1200
                im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
                wp, q = out / f"{slug}-web.jpg", 82
                while True:
                    im.save(wp, quality=q, optimize=True, progressive=True)
                    if wp.stat().st_size < 900_000 or q <= 55: break
                    q -= 8
                print(f"  {wp.name:28} {wp.stat().st_size//1024} KB (SendUserFile-safe)")
        ws.close()
    finally:
        proc.terminate()
        try: proc.wait(timeout=10)
        except Exception: proc.kill()
        subprocess.run(["rm", "-rf", str(prof)], check=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
