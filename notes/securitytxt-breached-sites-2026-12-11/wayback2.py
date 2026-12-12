#!/usr/bin/env python3
"""For each domain that serves security.txt today: every Wayback capture of its security.txt URLs (any status), to find
the last capture showing NO file (404/410, or an HTML page) before the first text/plain 200. With HIBP's AddedDate this
says whether the file was published before the breach was loaded, after it, or can't be told. python3 -I wayback2.py"""
import json, os, time, urllib.request, urllib.parse
H = os.path.dirname(os.path.abspath(__file__))
R = {json.loads(l)["domain"]: json.loads(l) for l in open(os.path.join(H, "data/scan_2026-12-11.jsonl"))}
ok = json.load(open(os.path.join(H, "results.json")))["pass_follow_contact_hibp"]
UA = {"User-Agent": "second-measurements (markovianprotocol.com) security.txt recount"}
def caps(u):
    q = "https://web.archive.org/cdx/search/cdx?" + urllib.parse.urlencode({"url": u, "output": "json", "fl": "timestamp,statuscode,mimetype", "collapse": "timestamp:8", "limit": "2000"})
    for i in range(4):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(q, headers=UA), timeout=90)); return d[1:]
        except Exception as e: time.sleep(10 * (i + 1)); err = str(e)
    return "error: " + err
out = {}
for d in ok:
    urls = sorted({f"{d}/.well-known/security.txt", f"www.{d}/.well-known/security.txt", R[d]["final_url"].split("://", 1)[1]})
    allc = []
    for u in urls:
        c = caps(u); time.sleep(1.5)
        if isinstance(c, str): out.setdefault(d, {}).setdefault("errors", []).append(u); continue
        allc += [(t, s, m, u) for t, s, m in c]
    allc.sort()
    good = [c for c in allc if c[1] == "200" and c[2] == "text/plain"]
    first_good = good[0][0] if good else None
    absent = [c for c in allc if (c[1] in ("404", "410") or (c[1] == "200" and c[2] == "text/html")) and (first_good is None or c[0] < first_good)]
    out.setdefault(d, {}).update({"first_text_plain_200": first_good, "last_absent_before_that": absent[-1] if absent else None, "n_captures": len(allc)})
    print(d, first_good, absent[-1][:2] if absent else None, flush=True)
json.dump(out, open(os.path.join(H, "data/wayback2_2026-12-11.json"), "w"), indent=1)
