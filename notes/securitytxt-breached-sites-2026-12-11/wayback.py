#!/usr/bin/env python3
"""For each domain that serves security.txt today (redirects followed, Contact field), find the earliest Wayback Machine
capture of its security.txt (status 200, text/plain) at the domain, www., and the final URL it redirects to; compare with
the date HIBP added the breach. Writes data/wayback_2026-12-11.json. python3 -I wayback.py"""
import json, os, time, urllib.request, urllib.parse
H = os.path.dirname(os.path.abspath(__file__))
R = {json.loads(l)["domain"]: json.loads(l) for l in open(os.path.join(H, "data/scan_2026-12-11.jsonl"))}
ok = json.load(open(os.path.join(H, "results.json")))["pass_follow_contact_hibp"]
UA = {"User-Agent": "second-measurements (markovianprotocol.com) security.txt recount"}
def earliest(u):
    q = "https://web.archive.org/cdx/search/cdx?" + urllib.parse.urlencode({"url": u, "output": "json", "filter": ["statuscode:200", "mimetype:text/plain"], "fl": "timestamp,original", "limit": "1"}, doseq=True)
    for i in range(4):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(q, headers=UA), timeout=60))
            return d[1][0] if len(d) > 1 else None
        except Exception as e:
            time.sleep(10 * (i + 1)); err = str(e)
    return "error: " + err
out = {}
for d in ok:
    urls = {f"{d}/.well-known/security.txt", f"www.{d}/.well-known/security.txt", R[d]["final_url"].split("://", 1)[1]}
    hits = {u: earliest(u) for u in sorted(urls)}; time.sleep(1.5)
    ts = [v for v in hits.values() if v and not str(v).startswith("error")]
    out[d] = {"queries": hits, "earliest": min(ts) if ts else None, "errors": [u for u, v in hits.items() if str(v).startswith("error")]}
    print(d, out[d]["earliest"], flush=True)
json.dump(out, open(os.path.join(H, "data/wayback_2026-12-11.json"), "w"), indent=1)
