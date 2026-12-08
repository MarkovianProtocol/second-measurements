#!/usr/bin/env python3
"""NGC census: every public model in NVIDIA's orgs (nvidia, nim, nvaie) (catalog search), every version, its createdDate and isSigned flag.
Claim (NVIDIA blog, 28 Jul 2025): "NVIDIA has been signing all NVIDIA-published models in the NGC Catalog with the
OpenSSF Model Signing (OMS) specification since March 2025." Anonymous API, 0.3 s between requests.
Usage: python3 -I census.py [max_models] > census_<date>.jsonl"""
import json, sys, time, urllib.parse, urllib.request
B = "https://api.ngc.nvidia.com/v2"
def get(u):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "markovianprotocol-census"}), timeout=60) as r: return json.load(r)
        except Exception as e: err = e; time.sleep(3 * (i + 1))
    return {"error": str(err)}
ORGS = {"nvidia", "nim", "nvaie"}   # NVIDIA's own publishing orgs on NGC
MAX = int(sys.argv[1]) if len(sys.argv) > 1 else 10**9
models, page = [], 0
while True:
    q = {"query": "*:*", "page": page, "pageSize": 100, "filters": [{"field": "orgName", "value": "nvidia"}]}
    d = get(f"{B}/search/catalog/resources/MODEL?q=" + urllib.parse.quote(json.dumps(q)))
    res = [r for g in d.get("results", []) for r in g.get("resources", [])]
    models += [r for r in res if r.get("orgName") in ORGS]
    if not res or page >= d.get("resultPageTotal", 0) - 1 or len(models) >= MAX: break
    page += 1; time.sleep(0.3)
seen = set()
for m in models[:MAX]:
    rid = m["resourceId"]
    if rid in seen: continue
    seen.add(rid)
    o = m["orgName"]
    path = f"{B}/models/{o}/{m['teamName']}/{m['name']}" if m.get("teamName") else f"{B}/models/{o}/{m['name']}"
    vp, vs = 0, []
    while True:
        d = get(f"{path}/versions?page-size=100&page-number={vp}")
        vs += d.get("modelVersions", [])
        pi = d.get("paginationInfo", {})
        if vp >= pi.get("totalPages", 1) - 1: break
        vp += 1; time.sleep(0.3)
    for v in vs:
        print(json.dumps({"model": rid, "org": m["orgName"], "team": m.get("teamName"), "name": m["name"], "version": v.get("versionId"),
                          "created": v.get("createdDate"), "updated": v.get("updatedDate"), "isSigned": v.get("isSigned"),
                          "status": v.get("status"), "files": v.get("totalFileCount"), "bytes": v.get("totalSizeInBytes")}), flush=True)
    if not vs: print(json.dumps({"model": rid, "error": d.get("error") or d.get("requestStatus")}), flush=True)
    time.sleep(0.3)
print(json.dumps({"models_listed": len(models)}), file=sys.stderr)
