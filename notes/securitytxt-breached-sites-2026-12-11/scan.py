#!/usr/bin/env python3
"""Fetch https://<domain>/.well-known/security.txt for every breached domain: Scott Helme's 641 (2023) plus every domain
in HIBP's breach list (read 11 Dec 2026). Records each hop of any redirect chain, the final status, Content-Type, and
whether the body has an RFC 9116 "Contact:" field. Writes data/scan_<date>.jsonl. python3 -I scan.py"""
import json, os, re, ssl, sys, time, http.client, urllib.parse, datetime as dt
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))
UA = "second-measurements (markovianprotocol.com) security.txt recount"
helme = [l.strip().lower() for l in open(os.path.join(H, "data/helme2023_output.txt")) if l.strip()]
hibp = sorted({b["Domain"].strip().lower() for b in json.load(open(os.path.join(H, "data/hibp_breaches_20261211.json"))) if b.get("Domain", "").strip()})
domains = sorted(set(helme) | set(hibp))
ctx = ssl.create_default_context()
def get(url):
    u = urllib.parse.urlsplit(url)
    C = http.client.HTTPSConnection if u.scheme == "https" else http.client.HTTPConnection
    kw = {"context": ctx} if u.scheme == "https" else {}
    c = C(u.hostname, u.port, timeout=15, **kw)
    c.request("GET", (u.path or "/") + ("?" + u.query if u.query else ""), headers={"User-Agent": UA, "Accept": "text/plain, */*"})
    r = c.getresponse(); body = r.read(65536); c.close()
    return r.status, r.getheader("Content-Type", ""), r.getheader("Location"), body
def probe(d):
    url = f"https://{d}/.well-known/security.txt"; hops = []
    try:
        for _ in range(8):
            st, ct, loc, body = get(url)
            hops.append({"url": url, "status": st, "content_type": ct})
            if st in (301, 302, 303, 307, 308) and loc:
                url = urllib.parse.urljoin(url, loc); continue
            text = body.decode("utf-8", "replace")
            return {"domain": d, "hops": hops, "final_url": url, "final_status": st, "content_type": ct,
                    "has_contact": bool(re.search(r"(?im)^\s*contact\s*:\s*\S", text)), "looks_html": bool(re.search(r"(?i)<html|<!doctype", text[:2000])),
                    "bytes": len(body)}
        return {"domain": d, "hops": hops, "error": "too many redirects"}
    except Exception as e:
        return {"domain": d, "hops": hops, "error": f"{type(e).__name__}: {e}"[:200]}
out = os.path.join(H, f"data/scan_{dt.date.today().isoformat()}.jsonl")
t0 = time.time()
with ThreadPoolExecutor(24) as ex, open(out, "w") as f:
    for i, r in enumerate(ex.map(probe, domains)):
        r["in_helme2023"] = r["domain"] in helme; r["in_hibp"] = r["domain"] in hibp
        f.write(json.dumps(r) + "\n")
        if i % 200 == 0: print(i, len(domains), round(time.time() - t0), flush=True)
print("done", len(domains), out)
