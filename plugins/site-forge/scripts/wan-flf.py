#!/usr/bin/env python3
"""Run one first/last-frame clip on the multimodalart Wan 2.2 ZeroGPU Space.

Uses the Hugging Face token in ~/.cache/huggingface/token when present (the account's daily GPU
quota; the token is read from the file and never printed), anonymous otherwise. The Space reserves
180 s of quota per call even though a 2-3 s clip uses about 48 s, so a call needs 180 s left.

Usage: wan-flf.py <start.jpg> <end.jpg> "<prompt>" <out.mp4> [duration_seconds]
"""
import json, sys, time, urllib.request, uuid
from pathlib import Path

H = "https://multimodalart-wan-2-2-first-last-frame.hf.space"
TOKEN_FILE = Path.home() / ".cache/huggingface/token"
AUTH = {"Authorization": "Bearer " + TOKEN_FILE.read_text().strip()} if TOKEN_FILE.exists() else {}


def upload(path: str) -> str:
    boundary = uuid.uuid4().hex
    data = open(path, "rb").read()
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"files\"; filename=\"{path.split('/')[-1]}\"\r\n"
            f"Content-Type: image/jpeg\r\n\r\n").encode() + data + f"\r\n--{boundary}--\r\n".encode()
    req = urllib.request.Request(f"{H}/gradio_api/upload", data=body,
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}", **AUTH})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())[0]


def main() -> int:
    start, end, prompt, out = sys.argv[1:5]
    dur = float(sys.argv[5]) if len(sys.argv) > 5 else 2.1
    fd = lambda p: {"path": p, "meta": {"_type": "gradio.FileData"}}  # noqa: E731
    s_path, e_path = upload(start), upload(end)
    payload = {"data": [fd(s_path), fd(e_path), prompt, None, dur, 8, 1, 1, 42, True]}
    payload["data"][3] = "色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走,过曝，"
    req = urllib.request.Request(f"{H}/gradio_api/call/generate_video", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json", **AUTH})
    ev = json.loads(urllib.request.urlopen(req, timeout=60).read())["event_id"]
    t0 = time.time()
    print("queued", ev, flush=True)
    print("as", "your account (token)" if AUTH else "anonymous", flush=True)
    with urllib.request.urlopen(urllib.request.Request(f"{H}/gradio_api/call/generate_video/{ev}", headers=AUTH), timeout=900) as r:
        event = None
        for raw in r:
            line = raw.decode().strip()
            if line.startswith("event:"):
                event = line[6:].strip()
            elif line.startswith("data:"):
                data = line[5:].strip()
                if event == "complete":
                    res = json.loads(data)
                    vid = res[0]
                    url = vid.get("url") if isinstance(vid, dict) else None
                    url = url or (vid.get("video", {}).get("url") if isinstance(vid, dict) else None)
                    print("done in", round(time.time() - t0), "s; seed", res[1], flush=True)
                    urllib.request.urlretrieve(url, out)
                    print("saved", out)
                    return 0
                if event == "error":
                    print("ERROR from Space:", data[:500]); return 1
                print(event, data[:160], flush=True)
    print("stream ended without a result"); return 1


if __name__ == "__main__":
    sys.exit(main())
