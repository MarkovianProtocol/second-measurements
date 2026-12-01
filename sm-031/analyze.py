#!/usr/bin/env python3
"""SM-031: OpenSSF Scorecard "scans more than 1.3 million repositories every week" vs its own REST API.
Inputs: data/projects.csv (scorecard-infra inventory, commit in data/projects_commit.txt), data/all.jsonl (pull_all.py: one
API read per repo: status 200 + 'date' of the latest result, or 404). The weekly batch stamps results with the run date (a Monday).
Outputs: summary.json, output (stdout)."""
import csv, json, collections, datetime as dt, sys
inv = {}
import os
for r in csv.DictReader(open(os.environ.get("PROJECTS", "data/projects.csv"))):
    meta = dict(kv.split(":", 1) if ":" in kv else (kv, "1") for kv in (r["metadata"] or "").split(",") if kv)
    dep = meta.get("num_dependents_deps.dev")
    inv[r["repo"]] = {"dependents": int(dep) if dep and dep.isdigit() else None, "critical": "criticality_score" in meta}
rows = {}
for l in open(sys.argv[1] if len(sys.argv) > 1 else "data/all.jsonl"):
    try:
        x = json.loads(l); rows[x["repo"]] = x
    except Exception:
        pass
def is_monday(d):
    try: return dt.date.fromisoformat(d).weekday() == 0
    except ValueError: return False
runs = sorted({x["date"] for x in rows.values() if x["status"] == 200 and x.get("date") and "T" not in x["date"] and is_monday(x["date"])})
# argv[2] pins the run of interest (the read ended on Monday 23 Nov 2026, when the next run starts)
latest = sys.argv[2] if len(sys.argv) > 2 else (runs[-1] if runs else None)
prev = max([r for r in runs if r < latest], default=None)
def bucket(x):
    if x["status"] == 404: return "no result"
    if x["status"] != 200: return "name can't be requested"
    raw = x.get("date") or ""
    if "T" in raw: return "Scorecard Action (timestamped)"     # weekly-batch results carry a bare date; Action results a full timestamp
    d = raw[:10]
    if d == latest: return "latest run"
    if d == prev: return "run before"
    return "2-4 weeks old" if (dt.date.fromisoformat(latest) - dt.date.fromisoformat(d)).days <= 28 else "older"
def table(name, keys):
    c = collections.Counter(bucket(rows[k]) for k in keys); n = sum(c.values())
    print(f"{name:34} n={n:>9,}  " + "  ".join(f"{b}: {c[b]:>8,} ({100*c[b]/n:4.1f}%)" for b in ["latest run", "run before", "2-4 weeks old", "older", "Scorecard Action (timestamped)", "no result", "name can't be requested"] if n))
    return {b: c[b] for b in c} | {"n": n}
read = [k for k in rows if k in inv]
print(f"inventory {len(inv):,}; read {len(read):,}; latest run date {latest}, previous {prev}")
S = {"inventory": len(inv), "read": len(read), "latest": latest, "previous": prev, "all": table("all inventory repos read", read)}
def depgrp(k):
    d = inv[k]["dependents"]
    if d is None: return "no dependents count"
    return "0 dependents" if d == 0 else ("1-99" if d < 100 else ("100-9,999" if d < 10000 else "10,000+"))
S["by_dependents"] = {}
for g in ["0 dependents", "1-99", "100-9,999", "10,000+", "no dependents count"]:
    S["by_dependents"][g] = table("dependents (deps.dev) " + g, [k for k in read if depgrp(k) == g])
S["critical"] = table("criticality_score listed", [k for k in read if inv[k]["critical"]])
S["date_hist"] = dict(collections.Counter(x["date"] for x in rows.values() if x["status"] == 200 and x.get("date") and "T" not in x["date"]).most_common(15))
json.dump(S, open("summary.json", "w"), indent=1)
