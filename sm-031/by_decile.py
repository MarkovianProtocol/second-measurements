#!/usr/bin/env python3
"""Coverage by position in the weekly-scan inventory (projects.csv order, split into tenths). Usage: by_decile.py projects.csv PULL.jsonl"""
import json, csv, sys, collections
pos = {r["repo"]: i for i, r in enumerate(csv.DictReader(open(sys.argv[1])))}; N = len(pos)
t, l, p, nr, rd = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter(), {}
for line in open(sys.argv[2]):
    x = json.loads(line); d = min(9, 10 * pos[x["repo"]] // N); t[d] += 1; dt = x.get("date") or ""   # exact bare date = weekly batch; timestamped = Action
    l[d] += dt == "2026-11-16"; p[d] += dt == "2026-11-09"; nr[d] += x["status"] == 404; rd.setdefault(d, x["read_at"][:13])
print("decile n latest% prev% none% first-read")
for d in range(10): print(d, t[d], round(100 * l[d] / t[d], 1), round(100 * p[d] / t[d], 1), round(100 * nr[d] / t[d], 1), rd[d])
