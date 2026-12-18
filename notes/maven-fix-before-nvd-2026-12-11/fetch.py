#!/usr/bin/env python3
"""For each of Wu et al.'s 832 CVEs (PATCH.csv: CVE -> upstream group:artifact): GitHub advisory (first_patched_version for that
package, nvd_published_at) and the Maven Central upload time of each patched version (Last-Modified of its .pom on repo1).
Caches every response in cache/ so the run can be redone offline. python3 -I fetch.py"""
import csv, json, os, subprocess, time, urllib.request, urllib.error, hashlib
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, "cache"); os.makedirs(C, exist_ok=True)
rows = list(csv.DictReader(open(os.path.join(H, "wu2023/artifact/MavenEcoSysResearch-main/csv/PATCH.csv"))))
up = {}
for r in rows: up.setdefault(r["CVE_ID"], set()).add(":".join(r["G:A:V"].split(":")[:2]))
def cached(name, fn):
    p = os.path.join(C, hashlib.sha1(name.encode()).hexdigest() + ".json")
    if os.path.exists(p): return json.load(open(p))
    v = fn(); json.dump(v, open(p, "w")); return v
def ghsa(cve):
    out = subprocess.run(["gh", "api", f"/advisories?cve_id={cve}&ecosystem=maven&per_page=100"], capture_output=True, text=True)
    return json.loads(out.stdout) if out.returncode == 0 else {"error": out.stderr[:200]}
def pom_time(ga, v):
    g, a = ga.split(":"); url = f"https://repo1.maven.org/maven2/{g.replace('.', '/')}/{a}/{v}/{a}-{v}.pom"
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, method="HEAD", headers={"User-Agent": "second-measurements (markovianprotocol.com)"}), timeout=30)
        return {"url": url, "last_modified": r.headers.get("Last-Modified")}
    except urllib.error.HTTPError as e: return {"url": url, "error": e.code}
    except Exception as e: return {"url": url, "error": str(e)[:100]}
out = []
for i, (cve, gas) in enumerate(sorted(up.items())):
    adv = cached("ghsa:" + cve, lambda: ghsa(cve))
    rec = {"cve": cve, "upstream": sorted(gas), "advisories": [], "patched": []}
    if isinstance(adv, list):
        for a in adv:
            rec["advisories"].append({"ghsa": a["ghsa_id"], "nvd_published_at": a.get("nvd_published_at"), "published_at": a.get("published_at")})
            for v in a.get("vulnerabilities", []):
                if v["package"]["name"] in gas and v.get("first_patched_version"):
                    t = cached(f"pom:{v['package']['name']}:{v['first_patched_version']}", lambda: pom_time(v["package"]["name"], v["first_patched_version"]))
                    rec["patched"].append({"package": v["package"]["name"], "version": v["first_patched_version"], **t})
    else: rec["error"] = adv
    out.append(rec)
    if i % 50 == 0: print(i, cve, len(rec["patched"]), flush=True)
json.dump(out, open(os.path.join(H, "fetched.json"), "w"), indent=1)
print("done", len(out))
