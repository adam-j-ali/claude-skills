"""Inventory a domain's DNS records from outside, and check a new DNS host against that inventory.

    python3 dns-inventory.py client.example > old-zone.txt                         # before moving DNS: what exists now
    python3 dns-inventory.py client.example --ns ns49.domaincontrol.com --expect want.txt
                                                                                  # after: every wanted record, asked of
                                                                                  # the new name server directly

A zone can't be exported from outside, so this asks for the apex records and every name an email or site-builder setup
commonly uses (www, mail, email, smtp, imap, pop, webmail, autodiscover, DKIM selectors, _dmarc, the usual SRV records).
It prints one line per record, `TYPE NAME VALUE` (MX as `MX @ <priority> <host>`), so an inventory is also an --expect
file: copy it, change the website lines to the new host, and check the new name server against it, before anything
else moves. Exit 1 when a wanted record is missing or different (a typo in a mail host name breaks email silently).

Built Oct 25 2026 (a client site: DNS moved from Wix to GoDaddy; the check caught three typos in the GoDaddy entries).
"""
import argparse
import subprocess
import sys

NAMES = ["@", "www", "mail", "email", "webmail", "smtp", "imap", "pop", "autodiscover", "autoconfig", "ftp", "_dmarc",
         "default._domainkey", "selector1._domainkey", "selector2._domainkey", "google._domainkey", "s1._domainkey",
         "k1._domainkey"]
APEX_TYPES = ["A", "AAAA", "MX", "TXT", "CAA", "NS"]
SRV = ["_autodiscover._tcp", "_submission._tcp", "_imap._tcp", "_imaps._tcp", "_pop3s._tcp", "_sip._tls", "_sipfederationtls._tcp"]


def dig(name: str, rtype: str, ns: str | None) -> list[str]:
    cmd = ["dig", "+short", "+time=3", "+tries=2", rtype, name] + ([f"@{ns}"] if ns else [])
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    return [l.strip().rstrip(".") for l in out.splitlines() if l.strip() and not l.startswith(";")]


def inventory(domain: str, ns: str | None) -> list[str]:
    rows = []
    for t in APEX_TYPES:
        for v in dig(domain, t, ns):
            rows.append(f"{t} @ {v}")
    for n in NAMES[1:]:
        fq = f"{n}.{domain}"
        cname = dig(fq, "CNAME", ns)
        if cname:   # a CNAME answers every type with its target: record it once, as the CNAME
            rows += [f"CNAME {n} {v}" for v in cname]
            continue
        for t in ["A", "TXT", "MX"]:
            rows += [f"{t} {n} {v}" for v in dig(fq, t, ns)]
    for s in SRV:
        rows += [f"SRV {s} {v}" for v in dig(f"{s}.{domain}", "SRV", ns)]
    return rows


def norm(line: str) -> str:
    return " ".join(line.replace('"', "").lower().rstrip(".").split())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("domain")
    ap.add_argument("--ns", help="ask this name server directly instead of the resolver")
    ap.add_argument("--expect", help="file of `TYPE NAME VALUE` lines that must all be present")
    a = ap.parse_args()
    rows = inventory(a.domain, a.ns)
    if not a.expect:
        print("\n".join(rows))
        return 0
    have = {norm(r) for r in rows}
    want = [l.strip() for l in open(a.expect) if l.strip() and not l.startswith("#")]
    bad = 0
    for w in want:
        ok = norm(w) in have
        bad += not ok
        print(("ok      " if ok else "MISSING ") + w)
    wanted_names = {(norm(w).split()[0], norm(w).split()[1]) for w in want}
    for r in rows:   # records on the server for a wanted name and type, but not in the list (an old parking IP, a typo)
        t, n = norm(r).split()[:2]
        if (t, n) in wanted_names and norm(r) not in {norm(w) for w in want}:
            bad += 1
            print("EXTRA   " + r)
    print(f"\n{len(want) - sum(1 for w in want if norm(w) not in have)} of {len(want)} wanted records present"
          + (f"; {bad} problem(s)" if bad else "; all match"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
