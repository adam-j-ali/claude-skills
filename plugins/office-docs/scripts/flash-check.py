"""WCAG 2.3.1 check. A flash is a pair of opposing swings of 10% relative luminance (darker side under 0.80), or of saturated red. It counts where a quarter of
a 10-degree field swings the same way together. The field here is a third of the picture each way, slid across it. More than three flashes (six swings) in a second fails.
usage: flash-check.py VIDEO...   (needs numpy and ffmpeg)"""
import subprocess, sys
import numpy as np
GW, GH = 32, 32
bad = 0
for v in sys.argv[1:]:
    fps = eval(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", v], capture_output=True, text=True).stdout.strip().strip(","))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", f"scale={GW}:{GH}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, GH, GW, 3) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    for name, L in (("general", lin @ np.array([0.2126, 0.7152, 0.0722])), ("red", None)):
        if L is None:       # W3C working definition: to or from R/(R+G+B) >= 0.8, and more than 0.2 apart in CIE 1976 u'v'
            X, Y, Z = (lin @ np.array(c) for c in ([0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]))
            q = X + 15 * Y + 3 * Z
            dk = Y < 0.004                 # near black has no colour to speak of: hold it at white
            u_, v_ = np.where(dk, 0.1978, 4 * X / np.maximum(q, 1e-9)), np.where(dk, 0.4683, 9 * Y / np.maximum(q, 1e-9))
            far = np.hypot(u_ - 0.4507, v_ - 0.5229)                  # distance from pure red
            L = np.where((lin[..., 0] / np.maximum(lin.sum(-1), 1e-6) >= 0.8) & ~dk, 0.0, np.maximum(far, 0.001)) / 2       # halved, so 0.2 apart reads as 0.1
        ext, d = L[0].copy(), np.zeros((GH, GW))
        U, D = np.zeros((len(L), GH, GW), bool), np.zeros((len(L), GH, GW), bool)
        for i in range(1, len(L)):
            up, dn = (L[i] - ext >= 0.1) & (ext < 0.8), (ext - L[i] >= 0.1) & (L[i] < 0.8)
            U[i], D[i] = up & (d <= 0), dn & (d >= 0)
            d = np.where(up, 1, np.where(dn, -1, d))
            ext = np.where(up | dn | ((d > 0) & (L[i] > ext)) | ((d < 0) & (L[i] < ext)), L[i], ext)
        k, B, worst, where, over = int(round(fps)), GH // 3 + 1, 0, 0, set()
        for y in range(0, GH - B + 1, 3):
            for x in range(0, GW - B + 1, 3):
                u, w = U[:, y:y + B, x:x + B].mean((1, 2)), D[:, y:y + B, x:x + B].mean((1, 2))
                ev, last = [], 0
                for i in range(1, len(L)):      # swings that arrive within two frames of each other are one swing
                    a_, b_ = u[i] + u[i - 1], w[i] + w[i - 1]
                    p = 1 if a_ >= 0.25 and a_ > b_ else -1 if b_ >= 0.25 else 0
                    if p and p != last:
                        ev.append(i)
                        last = p
                for q, e in enumerate(ev):
                    m = sum(1 for z in ev[q:] if z < e + k)
                    if m > 6:
                        over.add(round(e / fps, 1))
                    if m > worst:
                        worst, where = m, e / fps
        ok = worst <= 6
        bad |= not ok
        print("OK  " if ok else "FAIL", v.split("/")[-1], name, f"most swings in one second: {worst} (limit 6)", f"at {where:.2f} s" if worst else "", f"over the limit from: {sorted(over)}" if over else "")
sys.exit(bad)
