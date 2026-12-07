#!/usr/bin/env python3
"""Porkbun DNS over the API instead of the browser panel.

Credentials live in ~/.config/porkbun/creds.json (chmod 600), NEVER in ~/money --
that tree gets published. "Opt In All Domains" is ON for the persona account, so
this key covers every domain including client registrations made in future.

Driving the web panel cost real time on the first client: the session expired
mid-task, a native <select> ignored arrow keys, and a delete click reported a CDP
timeout while actually succeeding. None of that exists here.

    porkbun-dns.py list   <domain>
    porkbun-dns.py add    <domain> <TYPE> <host|@> <content> [prio] [ttl]
    porkbun-dns.py delete <domain> <record-id>

Examples, the four records every new client site needs:
    porkbun-dns.py add example.com ALIAS @    apex-loadbalancer.netlify.com
    porkbun-dns.py add example.com CNAME www  <site>.netlify.app
    porkbun-dns.py add example.com TXT   @    "google-site-verification=..."
    porkbun-dns.py add example.com TXT   _dmarc "v=DMARC1; p=none; rua=mailto:dmarc@example.com; fo=1"
"""
import json, pathlib, sys, urllib.error, urllib.request

BASE = "https://api.porkbun.com/api/json/v3"
CREDS = pathlib.Path.home() / ".config" / "porkbun" / "creds.json"


def call(path: str, extra: dict | None = None) -> dict:
    if not CREDS.exists():
        sys.exit(f"no credentials at {CREDS}")
    c = json.loads(CREDS.read_text())
    body = {"apikey": c["apikey"], "secretapikey": c["secretapikey"], **(extra or {})}
    req = urllib.request.Request(f"{BASE}/{path}", data=json.dumps(body).encode(),
                                 method="POST", headers={"Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=45))
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read()[:300].decode(errors='replace')}")


def main() -> int:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cmd, domain = sys.argv[1], sys.argv[2]

    if cmd == "list":
        d = call(f"dns/retrieve/{domain}")
        recs = d.get("records", [])
        # print the count BEFORE the verdict: a listing that found nothing must not
        # read like a clean domain.
        print(f"{domain}: {len(recs)} record(s), status {d.get('status')}")
        for r in recs:
            prio = f"  prio {r['prio']}" if r.get("prio") not in (None, "", "0") else ""
            print(f"  {r['id']:<12} {r['type']:<6} {r['name'][:46]:<46} {r['content'][:60]}{prio}")
        return 0

    if cmd == "add":
        typ, host, content = sys.argv[3], sys.argv[4], sys.argv[5]
        extra = {"type": typ, "name": "" if host == "@" else host, "content": content,
                 "ttl": sys.argv[7] if len(sys.argv) > 7 else "600"}
        if len(sys.argv) > 6 and sys.argv[6] not in ("-", ""):
            extra["prio"] = sys.argv[6]
        d = call(f"dns/create/{domain}", extra)
        print(f"{d.get('status')}  id={d.get('id')}  {typ} {host} -> {content[:60]}")
        return 0 if d.get("status") == "SUCCESS" else 1

    if cmd == "delete":
        d = call(f"dns/delete/{domain}/{sys.argv[3]}")
        print(d.get("status"))
        return 0 if d.get("status") == "SUCCESS" else 1

    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main())
