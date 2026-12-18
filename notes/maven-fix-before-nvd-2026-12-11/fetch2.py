#!/usr/bin/env python3
"""Second pass: (1) NVD 'published' from the NVD API for CVEs whose GitHub advisory has no nvd_published_at; (2) patched versions
of any GitHub-advisory package in the same Maven group as the upstream artifact; (3) Maven Central search-index upload time
(search.maven.org 'timestamp') for every patched version, as a check on repo1 Last-Modified. Cached in cache/. python3 -I fetch2.py"""
import json, os, time, urllib.request, urllib.error, hashlib, urllib.parse
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, "cache")
UA = {"User-Agent": "second-measurements (markovianprotocol.com)"}
def cached(name, fn):
    p = os.path.join(C, hashlib.sha1(name.encode()).hexdigest() + ".json")
    if os.path.exists(p): return json.load(open(p))
    v = fn(); json.dump(v, open(p, "w")); return v
def get(url):
    for i in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code in (403, 429, 503): time.sleep(8 * (i + 1)); continue
            return {"error": e.code}
        except Exception as e: time.sleep(5); last = str(e)
    return {"error": "retries"}
def nvd(cve):
    time.sleep(6.5)   # NVD public rate limit: 5 requests / 30 s without a key
    d = get(f"https://services.nvd.nist.gov/rest/json/cves/2.0?cveId={cve}")
    try: return {"published": d["vulnerabilities"][0]["cve"]["published"]}
    except Exception: return {"error": str(d)[:100]}
def central(g, a, v):
    q = urllib.parse.quote(f'g:"{g}" AND a:"{a}" AND v:"{v}"')
    d = get(f"https://search.maven.org/solrsearch/select?q={q}&core=gav&rows=1&wt=json")
    try:
        docs = d["response"]["docs"]; return {"timestamp_ms": docs[0]["timestamp"]} if docs else {"found": False}
    except Exception: return {"error": str(d)[:100]}
rows = json.load(open(os.path.join(H, "fetched.json")))
from concurrent.futures import ThreadPoolExecutor
import threading
jobs = {}; nvd_jobs = []
for r in rows:
    adv = cached("ghsa:" + r["cve"], lambda: None) or []
    groups = {u.split(":")[0] for u in r["upstream"]}; pk = []
    for a in adv if isinstance(adv, list) else []:
        for vv in a.get("vulnerabilities", []):
            name = vv["package"]["name"]; fpv = vv.get("first_patched_version")
            if fpv and ":" in name and (name in r["upstream"] or name.split(":")[0] in groups):
                pk.append({"package": name, "version": fpv, "exact_upstream": name in r["upstream"]}); jobs[(name, fpv)] = None
    r["patched_group"] = pk
    if r["advisories"] and not any(a.get("nvd_published_at") for a in r["advisories"]): nvd_jobs.append(r)
print("central jobs", len(jobs), "nvd jobs", len(nvd_jobs), flush=True)
def nvd_all():
    for k, r in enumerate(nvd_jobs):
        r["nvd_api"] = cached("nvd:" + r["cve"], lambda: nvd(r["cve"]))
        if k % 20 == 0: print("nvd", k, flush=True)
t = threading.Thread(target=nvd_all); t.start()
def one(key):
    name, v = key; g, art = name.split(":", 1)
    return key, cached(f"central:{name}:{v}", lambda: central(g, art, v))
with ThreadPoolExecutor(8) as ex:
    for k, (key, val) in enumerate(ex.map(one, list(jobs))):
        jobs[key] = val
        if k % 200 == 0: print("central", k, flush=True)
t.join()
for r in rows:
    for p in r["patched_group"]: p.update(jobs[(p["package"], p["version"])])
json.dump(rows, open(os.path.join(H, "fetched2.json"), "w"), indent=1); print("done", flush=True)
