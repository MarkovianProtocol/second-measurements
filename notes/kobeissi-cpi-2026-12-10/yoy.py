"""The Kobeissi Letter on November 2026 CPI (X, 10 Dec 2026): 12-month changes, all items and core, from BLS CPI-U not
seasonally adjusted (CUUR0000SA0, CUUR0000SA0L1E), BLS public API v1 read 11 Dec 2026. python3 -I yoy.py"""
import json
S = {s["seriesID"]: {(int(x["year"]), int(x["period"][1:])): float(x["value"]) for x in s["data"] if x["period"] != "M13" and x["value"] != "-"}
     for s in json.load(open("data/bls_cpi_nsa_20261211.json"))["Results"]["series"]}
for sid, name in (("CUUR0000SA0", "All items"), ("CUUR0000SA0L1E", "Core (less food and energy)")):
    v = S[sid]; yoy = {}
    for (y, m) in sorted(v):
        if (y - 1, m) in v: yoy[(y, m)] = 100 * (v[(y, m)] / v[(y - 1, m)] - 1)
    nov = yoy[(2026, 11)]
    print(f"{name}: November 2026 {nov:.2f}% (published to one decimal: {nov:.1f}%)")
    print("  2026 by month: " + ", ".join(f"{m:02d} {yoy[(2026, m)]:.2f}" if (2026, m) in yoy else f"{m:02d} n/a" for m in range(1, 12)))
    prev = [k for k in sorted(yoy) if k < (2026, 11)]
    hi_r = next(k for k in reversed(prev) if round(yoy[k], 1) > round(nov, 1))
    hi_u = next(k for k in reversed(prev) if yoy[k] > nov)
    eq_r = [k for k in prev if k > hi_r and round(yoy[k], 1) == round(nov, 1)]
    print(f"  one decimal: last month higher = {hi_r[0]}-{hi_r[1]:02d} ({yoy[hi_r]:.1f}%); months between that tie it: {[f'{y}-{m:02d}' for y, m in eq_r]}")
    print(f"  unrounded: last month higher = {hi_u[0]}-{hi_u[1]:02d} ({yoy[hi_u]:.2f}%)")
print("October 2025 has no index (no data collected in the shutdown), so October 2026 has no 12-month change.")
