#!/usr/bin/env python3
"""Nvidia 10-Q/10-K timing against its earnings 8-Ks (Item 2.02), from SEC EDGAR's submissions file.
python3 -I timing.py src/CIK0001045810_submissions_2026-12-02.json"""
import json, sys, datetime as dt
D = dt.date.fromisoformat
r = json.load(open(sys.argv[1]))["filings"]["recent"]; n = len(r["form"])
q = sorted((r["reportDate"][i], r["filingDate"][i], r["form"][i]) for i in range(n) if r["form"][i] in ("10-Q", "10-K"))
e = sorted(r["filingDate"][i] for i in range(n) if r["form"][i] == "8-K" and "2.02" in r["items"][i])
print("| Quarter ended | Form | Earnings 8-K | Filed | Days after earnings | Days after quarter end |")
print("|---|---|---|---|---|---|")
for p, f, form in q:
    er = max(x for x in e if D(p) < D(x) <= D(f))   # latest Item 2.02 8-K before the filing (2022: 8 Aug preliminary, 24 Aug release)
    print(f"| {p} | {form} | {er} | {f} | {(D(f)-D(er)).days} | {(D(f)-D(p)).days} |")
last_e = max(e); pend = [x for x in e if not any(D(p) < D(x) <= D(f) for p, f, _ in q)]
print(f"\nEarnings 8-Ks with no 10-Q/10-K yet: {pend}")
print(f"10-Q filings: {sum(1 for x in q if x[2]=='10-Q')}, latest days after quarter end for a 10-Q: {max((D(f)-D(p)).days for p,f,form in q if form=='10-Q')}")
