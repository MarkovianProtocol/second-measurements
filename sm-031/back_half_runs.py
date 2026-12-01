#!/usr/bin/env python3
"""Share of each tenth of the list by the weekly run its latest result comes from (bare dates only). Usage: back_half_runs.py projects.csv PULL.jsonl"""
import json, csv, sys, collections
pos = {r["repo"]: i for i, r in enumerate(csv.DictReader(open(sys.argv[1])))}; N = len(pos)
RUNS = ["2026-11-16", "2026-11-09", "2026-11-02", "2026-10-26", "2026-10-19"]
t, c = collections.Counter(), collections.Counter()
for line in open(sys.argv[2]):
    x = json.loads(line); d = min(9, 10 * pos[x["repo"]] // N); t[d] += 1
    if x.get("date") in RUNS: c[(d, x["date"])] += 1
print("tenth " + " ".join(RUNS))
for d in range(10): print(d + 1, " ".join(f"{100 * c[(d, r)] / t[d]:.1f}" for r in RUNS))
