#!/usr/bin/env python3
"""Maven: is the fixed release on Maven Central before NVD publishes the CVE? Second pass over Wu et al.'s 832 CVEs.
NVD time: nvd_published_at in the GitHub advisory, else NVD API 'published'.
Release time, two variants: A = exact upstream artifact (as in the paper's upstream list); B = any GitHub-advisory package in
the same Maven group. Upload time = search.maven.org index timestamp; repo1 .pom Last-Modified kept as a cross-check.
python3 -I analyze2.py"""
import json, os, statistics, collections
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone
H = os.path.dirname(os.path.abspath(__file__)); rows = json.load(open(os.path.join(H, "fetched2.json")))
iso = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
def nvd_time(r):
    t = [iso(a["nvd_published_at"]) for a in r["advisories"] if a.get("nvd_published_at")]
    if not t and r.get("nvd_api", {}).get("published"): t = [iso(r["nvd_api"]["published"]).replace(tzinfo=timezone.utc)]
    return min(t) if t else None
def run(label, exact_only):
    stat = collections.Counter(); res = []; disagree = []; checked = set()
    for r in rows:
        if not r["advisories"]: stat["no GitHub advisory"] += 1; continue
        n = nvd_time(r)
        if not n: stat["no NVD date"] += 1; continue
        pk = [p for p in r.get("patched_group", []) if p["exact_upstream"] or not exact_only]
        if not pk: stat["no patched version for the artifact"] += 1; continue
        ts = [datetime.fromtimestamp(p["timestamp_ms"] / 1000, timezone.utc) for p in pk if p.get("timestamp_ms")]
        lm = [parsedate_to_datetime(p["last_modified"]) for p in r.get("patched", []) if p.get("last_modified")]
        if not ts and not lm: stat["patched version not on Maven Central"] += 1; continue
        f = min(ts) if ts else min(lm)
        lmv = {(p["package"], p["version"]): parsedate_to_datetime(p["last_modified"]) for p in r.get("patched", []) if p.get("last_modified")}
        for p in pk:
            k = (p["package"], p["version"])
            if p.get("timestamp_ms") and k in lmv:
                checked.add(k)
                if abs(p["timestamp_ms"] / 1000 - lmv[k].timestamp()) > 86400: disagree.append((r["cve"], k))
        d = (n - f).total_seconds() / 86400
        res.append({"cve": r["cve"], "release": f.isoformat(), "nvd": n.isoformat(), "release_before_nvd_days": round(d, 2), "source": "index" if ts else "last-modified"})
        stat["measured"] += 1
    b = [x for x in res if x["release_before_nvd_days"] > 0]; a = [x for x in res if x["release_before_nvd_days"] <= 0]
    print(f"\n== {label} ==\ncoverage: {dict(stat)}")
    print(f"before NVD: {len(b)} of {len(res)} ({100*len(b)/len(res):.1f}%)")
    lag = sorted(-x["release_before_nvd_days"] for x in a)
    if lag: print(f"after: {len(a)}; days after NVD: median {statistics.median(lag):.1f}, max {max(lag):.0f}; >30 d {sum(l>30 for l in lag)}, >120 d {sum(l>120 for l in lag)}; same day (<1 d) {sum(l<1 for l in lag)}")
    print(f"before: median lead {statistics.median(sorted(x['release_before_nvd_days'] for x in b)):.1f} days")
    print(f"same version, index vs Last-Modified differ >1 day: {len(disagree)} of {len(checked)} versions with both", disagree[:8])
    print(f"Last-Modified fallback used (no index time): {[x['cve'] for x in res if x['source'] != 'index']}")
    print(f"before NVD by at least 1 day: {sum(x['release_before_nvd_days'] >= 1 for x in res)} of {len(res)} ({100*sum(x['release_before_nvd_days'] >= 1 for x in res)/len(res):.1f}%)")
    return {"coverage": stat, "rows": res, "index_lastmod_disagree": [str(d) for d in disagree]}
out = {"A_exact_upstream": run("A: exact upstream artifact", True), "B_same_group": run("B: same Maven group", False)}
json.dump(out, open(os.path.join(H, "results2.json"), "w"), indent=1)
# Bracket: a CVE fixed on several release lines has several first-patched versions. "Earliest" = the first line fixed
# (used above); "last" = the moment every listed line had a fixed release. Index timestamps only.
for label, exact in (("A: exact upstream artifact", True), ("B: same Maven group", False)):
    n = lo = hi = 0
    for r in rows:
        t = nvd_time(r)
        ts = [datetime.fromtimestamp(p["timestamp_ms"] / 1000, timezone.utc) for p in r.get("patched_group", []) if p.get("timestamp_ms") and (p["exact_upstream"] or not exact)]
        if not t or not ts or not r["advisories"]: continue
        n += 1; lo += min(ts) < t; hi += max(ts) < t
    print(f"{label}, index times only: earliest fixed line before NVD {lo}/{n} ({100*lo/n:.1f}%); every listed line fixed before NVD {hi}/{n} ({100*hi/n:.1f}%)")
