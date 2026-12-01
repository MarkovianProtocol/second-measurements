#!/usr/bin/env python3
"""How many no-result repositories were already on the weekly-scan list in ossf/scorecard v5.1.0 (12 Feb 2025), and the oldest
weekly-run date the API still serves. Usage: on_old_list.py OLD_projects.csv PULL.jsonl NO_RESULT_SAMPLE.jsonl"""
import csv, json, sys, collections
old = {r["repo"] for r in csv.DictReader(open(sys.argv[1]))}
nr, dates = [], collections.Counter()
for line in open(sys.argv[2]):
    x = json.loads(line)
    if x["status"] == 404: nr.append(x["repo"])
    elif x.get("date") and len(x["date"]) == 10: dates[x["date"][:7]] += 1
samp = [json.loads(l)["repo"] for l in open(sys.argv[3])]
print(f"v5.1.0 list {len(old):,}; no-result {len(nr):,}, on the v5.1.0 list {sum(r in old for r in nr):,}; sample {len(samp)}, on it {sum(r in old for r in samp)}")
print("oldest month with a bare-date result:", min(dates), "| months present:", len(dates))
print("bare-date results by month, 2026:", {m: dates[m] for m in sorted(dates) if m >= "2026-08"})
