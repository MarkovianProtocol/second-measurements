#!/usr/bin/env python3
"""Coverage by tenth of projects.csv, split by whether the name (owner/repo) contains a capital letter.
projects.csv is in byte order of github.com/owner/repo: digits first, then owners starting A-Z, then owners starting a-z,
so the first tenths are mostly names with capitals. Names with and without capitals differ in every tenth.
Usage: by_decile_case.py projects.csv PULL.jsonl"""
import json, csv, sys, collections
rows = [r["repo"] for r in csv.DictReader(open(sys.argv[1]))]; N = len(rows); pos = {r: i for i, r in enumerate(rows)}
print("inventory", N, "| byte-sorted:", all(rows[i] <= rows[i + 1] for i in range(N - 1)),
      "| first owner starting a-z at index", next(i for i, r in enumerate(rows) if "a" <= r.split("/")[1][:1] <= "z"))
t, l, nr = collections.Counter(), collections.Counter(), collections.Counter()
for line in open(sys.argv[2]):
    x = json.loads(line); r = x["repo"]; d = min(9, 10 * pos[r] // N)
    k = "cap" if any(c.isupper() for c in r) else "low"
    for key in ((d, k), ("all", k)):
        t[key] += 1; l[key] += x.get("date") == "2026-11-16"; nr[key] += x["status"] == 404
f = lambda key: f"{t[key]:>8} {100 * l[key] / t[key]:5.1f} {100 * nr[key] / t[key]:5.1f}"
print("tenth | with a capital: n latest% none% | all lowercase: n latest% none%")
for d in range(10): print(f"{d + 1:>5} | {f((d, 'cap'))} | {f((d, 'low'))}")
print("  all | " + f(("all", "cap")) + " | " + f(("all", "low")))
