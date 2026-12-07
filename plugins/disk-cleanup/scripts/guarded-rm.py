#!/usr/bin/env python3
"""Delete, move or deduplicate files with a check and a manifest row for every action.

Built for a Nov 2026 cleanup of a home folder (7,856 deletions, 19 moves, 8 clones). Each action:
  - refuses a path outside the allowed roots, inside a protected path, missing, or open in any process (lsof);
  - writes a manifest row first (time, action, path, bytes, sha1 for files under ~/Documents and ~/Downloads, or --hash);
  - then acts. Deletes are permanent: use it only for what the owner approved.

  guarded-rm.py --manifest M.tsv [--root DIR] [--protect PATH] rm PATH... --why "reason" [--hash]
  guarded-rm.py --manifest M.tsv mv SRC DST --why "reason"        never overwrites; the hash must survive the move
  guarded-rm.py --manifest M.tsv clone KEEP COPY --why "reason"   COPY becomes an APFS clone of KEEP (same bytes
                                                                  required); its name, mode and dates stay
Roots default to ~/.claude, ~/Documents and ~/Downloads. Exit 0 when every action ran, 1 when any was refused.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import time

H = os.path.expanduser("~")
ROOTS = [f"{H}/.claude", f"{H}/Documents", f"{H}/Downloads"]
PROTECTED = [f"{H}/.claude/.git", f"{H}/.claude/plugins", f"{H}/.claude/security/agent-sdk-venv", f"{H}/.claude/jobs",
             f"{H}/.ssh", f"{H}/.gnupg", f"{H}/Library/Keychains"]
MEMORY = "/memory"  # any ~/.claude/projects/<folder>/memory


class Refused(Exception):
    pass


def sha1(p: str) -> str:
    x = hashlib.sha1()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            x.update(b)
    return x.hexdigest()


def size(p: str) -> int:
    if os.path.isfile(p) or os.path.islink(p):
        return os.lstat(p).st_size
    return sum(os.lstat(os.path.join(d, f)).st_size for d, _, fs in os.walk(p) for f in fs)


def inside(p: str, parent: str) -> bool:
    return p == parent or p.startswith(parent.rstrip("/") + "/")


class Cleaner:
    def __init__(self, manifest: str, roots: list[str], protect: list[str], force_hash: bool = False):
        self.manifest = os.path.abspath(os.path.expanduser(manifest))
        self.roots = [os.path.realpath(os.path.expanduser(r)) for r in roots]
        self.protect = [os.path.realpath(os.path.expanduser(p)) for p in PROTECTED + protect]
        self.force_hash = force_hash
        self.freed = 0

    def check(self, p: str) -> str:
        p = os.path.abspath(os.path.expanduser(p))
        real = os.path.realpath(p)
        if not os.path.lexists(p):
            raise Refused(f"missing: {p}")
        if not any(inside(real, r) for r in self.roots):
            raise Refused(f"outside the allowed roots: {p}")
        if any(inside(real, x) for x in self.protect) or (inside(real, f"{H}/.claude/projects") and MEMORY + "/" in real + "/"):
            raise Refused(f"protected: {p}")
        cmd = ["lsof", "-t", "+D", p] if os.path.isdir(p) and not os.path.islink(p) else ["lsof", "-t", "--", p]
        pids = subprocess.run(cmd, capture_output=True, text=True).stdout.split()
        if pids:
            raise Refused(f"open in pid {','.join(pids)}: {p}")
        return p

    def hashing(self, p: str) -> bool:
        return self.force_hash or inside(p, f"{H}/Documents") or inside(p, f"{H}/Downloads")

    def row(self, action: str, p: str, nbytes: int, digest: str = "") -> None:
        new = not os.path.exists(self.manifest)
        with open(self.manifest, "a") as m:
            if new:
                m.write("time\taction\tpath\tbytes\tsha1\n")
            m.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')}\t{action}\t{p.replace(H, '~')}\t{nbytes}\t{digest}\n")

    def rm(self, p: str, why: str) -> int:
        p = self.check(p)
        n = size(p)
        if os.path.isdir(p) and not os.path.islink(p):
            if self.hashing(p):
                for d, _, fs in os.walk(p):
                    for f in fs:
                        q = os.path.join(d, f)
                        self.row(f"delete ({why})", q, os.lstat(q).st_size, sha1(q) if os.path.isfile(q) else "")
            else:
                self.row(f"delete folder ({why})", p, n)
            shutil.rmtree(p)
        else:
            self.row(f"delete ({why})", p, n, sha1(p) if self.hashing(p) and os.path.isfile(p) else "")
            os.remove(p)
        self.freed += n
        return n

    def mv(self, src: str, dst: str, why: str) -> None:
        src = self.check(src)
        dst = os.path.abspath(os.path.expanduser(dst))
        if os.path.lexists(dst):
            raise Refused(f"target exists: {dst}")
        if not any(inside(os.path.realpath(os.path.dirname(dst)), r) for r in self.roots):
            raise Refused(f"target outside the allowed roots: {dst}")
        digest = sha1(src) if os.path.isfile(src) else ""
        self.row(f"move ({why}) -> {dst.replace(H, '~')}", src, size(src), digest)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.move(src, dst)
        if not (os.path.lexists(dst) and not os.path.lexists(src)):
            raise Refused(f"move did not complete: {src}")
        if digest and sha1(dst) != digest:
            raise Refused(f"bytes changed moving {src}")

    def clone(self, keep: str, copy: str, why: str) -> int:
        keep, copy = self.check(keep), self.check(copy)
        if not (os.path.isfile(keep) and os.path.isfile(copy)) or os.path.islink(copy):
            raise Refused("clone takes two regular files")
        digest = sha1(keep)
        if sha1(copy) != digest:
            raise Refused(f"not identical: {copy}")
        st = os.stat(copy)
        tmp = os.path.join(os.path.dirname(copy), f".clone-{os.getpid()}-{os.path.basename(copy)}")
        r = subprocess.run(["cp", "-c", keep, tmp], capture_output=True, text=True)
        if r.returncode:
            raise Refused(f"cp -c failed (not APFS?): {r.stderr.strip()}")
        os.chmod(tmp, st.st_mode & 0o7777)
        os.utime(tmp, ns=(st.st_atime_ns, st.st_mtime_ns))
        self.row(f"clone of {keep.replace(H, '~')} ({why})", copy, st.st_size, digest)
        os.replace(tmp, copy)
        if sha1(copy) != digest:
            raise Refused(f"clone differs: {copy}")
        self.freed += st.st_size
        return st.st_size


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--root", action="append", default=[], help="add an allowed root")
    ap.add_argument("--protect", action="append", default=[], help="add a protected path (a live session's files)")
    ap.add_argument("--hash", action="store_true", help="sha1 every file, wherever it is")
    ap.add_argument("--why", required=True)
    ap.add_argument("action", choices=["rm", "mv", "clone"])
    ap.add_argument("paths", nargs="+")
    a = ap.parse_args()
    c = Cleaner(a.manifest, ROOTS + a.root, a.protect, a.hash)
    refused = 0
    try:
        if a.action == "rm":
            for p in a.paths:
                try:
                    c.rm(p, a.why)
                except Refused as e:
                    refused += 1
                    print(f"refused: {e}", file=sys.stderr)
        elif len(a.paths) != 2:
            ap.error(f"{a.action} takes exactly two paths")
        else:
            getattr(c, a.action)(a.paths[0], a.paths[1], a.why)
    except Refused as e:
        print(f"refused: {e}", file=sys.stderr)
        return 1
    print(f"freed {c.freed / 1e6:.1f} MB; manifest {c.manifest}")
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())
