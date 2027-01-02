#!/usr/bin/env python3
"""Count rows.jsonl (Google deps.dev), list.json (ecosyste.ms) and poms.jsonl (Maven Central) into summary.json and exposed.csv."""
import collections as C, csv, json, random
L = json.load(open("data/list.json")); R = {r["n"]: r for r in map(json.loads, open("data/rows.jsonl"))}; P = {p["n"]: p for p in map(json.loads, open("data/poms.jsonl"))}
A = [r for r in R.values() if r["st"] in ("STILL", "updated", "removed")]
use = lambda r: L[r["n"]].get("dependent_repos_count") or 0
def sh(X):
    s = sum(r["st"] == "STILL" for r in X); m = [r for r in X if r["releases_since"]]; f = sum(r["st"] != "STILL" for r in m)
    return dict(exposed=len(X), still=s, still_pct=round(100 * s / max(1, len(X)), 1), updated=sum(r["st"] == "updated" for r in X), removed=sum(r["st"] == "removed" for r in X), released_since=len(m), released_since_fixed=f, released_since_fixed_pct=round(100 * f / max(1, len(m)), 1), still_no_release_since=sum(r["st"] == "STILL" and not r["releases_since"] for r in X))
S = dict(listed=len(L), statuses=dict(C.Counter(r["st"] for r in R.values())), all=sh(A))
for k in ("DIRECT", "INDIRECT"): S[k.lower()] = sh([r for r in A if r["relation"] == k])
S["use"] = {f"{a}-{b}": sh([r for r in A if a <= use(r) <= b]) for a, b in ((0, 0), (1, 9), (10, 99), (100, 10**9))}
S["top100"] = sh(sorted(A, key=lambda r: -use(r))[:100])
def soft(r):   # every log4j-core entry in the current build file is provided/test/optional: users don't receive it from this package
    d = P.get(r["n"], {}).get("deps"); return bool(d) and all(x[1] in ("provided", "test", "tes") or x[2] for x in d)
S["still_soft"] = sum(r["st"] == "STILL" and soft(r) for r in A); S["without_soft"] = sh([r for r in A if not soft(r)]); S["released_in_year_before"] = sh([r for r in A if r["olddate"] >= "2020-12-10"]); S["judged_on_older_release"] = sum(bool(r.get("newest")) and r["newest"] != r["nowv"] for r in A)
S["relocated_still"] = sum(r["st"] == "STILL" and bool(P.get(r["n"], {}).get("relocated")) for r in A)
S["still_only_2.15.0"] = sum(r["st"] == "STILL" and r["now"] == "2.15.0" for r in A)
yr = C.Counter(r["last"][:4] for r in A if r["st"] == "STILL"); S["still_last_release_year"] = dict(sorted(yr.items()))
g = C.defaultdict(list); [g[r["n"].split(":")[0]].append(r["st"] == "STILL") for r in A]; S["publishers"] = len(g); S["publishers_any_still"] = sum(any(x) for x in g.values()); S["publisher_mean_pct"] = round(100 * sum(sum(x) / len(x) for x in g.values()) / len(g), 1)
random.seed(1); G = list(g.values()); b = sorted(100 * sum(map(sum, x)) / sum(map(len, x)) for x in (random.choices(G, k=len(G)) for _ in range(2000))); S["bootstrap95_by_publisher"] = [round(b[50], 1), round(b[1949], 1)]
json.dump(S, open("summary.json", "w"), indent=1)
with open("exposed.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow("package,outcome,relation,release_before_disclosure,date,log4j_then,release_now,date_now,log4j_now,last_release_any,repositories_using_it".split(","))
    for r in sorted(A, key=lambda r: -use(r)): w.writerow([r["n"], r["st"].lower(), r["relation"], r["oldv"], r["olddate"], r["was"], r["nowv"], r["nowdate"], r["now"], r["last"][:10], use(r)])
print(json.dumps(S, indent=1))
