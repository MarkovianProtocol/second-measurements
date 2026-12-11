#!/usr/bin/env python3
"""Annualized CPI-U inflation over every window ending November 2026 (BLS CUSR0000SA0, seasonally adjusted), plus core
(CUSR0000SA0L1E) and the 12-month change (CUUR0000SA0, not seasonally adjusted). Source: data/bls_cpi_20261211.json
(BLS public API v1, read 11 Dec 2026). python3 -I windows.py"""
import json
d = {s["seriesID"]: {(int(x["year"]), int(x["period"][1:])): float(x["value"]) for x in s["data"] if x["period"].startswith("M") and x["period"] != "M13" and x["value"] != "-"}   # "-" = no data (Oct 2025, shutdown)
     for s in json.load(open("data/bls_cpi_20261211.json"))["Results"]["series"]}
def back(y, m, k):
    m -= k
    while m <= 0: m += 12; y -= 1
    return (y, m)
end = (2026, 11)
print("window ending Nov 2026 | all items SA annualized | core SA annualized")
for k in range(1, 13):
    a = d["CUSR0000SA0"]; c = d["CUSR0000SA0L1E"]; s = back(*end, k)
    ra = ((a[end] / a[s]) ** (12 / k) - 1) * 100; rc = ((c[end] / c[s]) ** (12 / k) - 1) * 100
    print(f"{k:2d} months (from {s[0]}-{s[1]:02d}) | {ra:5.2f}% | {rc:5.2f}%")
u = d["CUUR0000SA0"]; print(f"12-month change, not seasonally adjusted: {(u[end]/u[back(*end,12)]-1)*100:.2f}%")
print("6-month window by end month (all items SA, annualized):")
for k in range(0, 11):
    e = back(*end, k); s = back(*e, 6); a = d["CUSR0000SA0"]
    print(f"  ending {e[0]}-{e[1]:02d}: " + (f"{((a[e]/a[s])**2-1)*100:.2f}%" if s in a else "n/a (start month missing)"))
