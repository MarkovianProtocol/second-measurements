"""Recompute the figures in Wolf Richter, "Warsh Promised Regime Change at the Fed..." (Wolf Street, 3 Dec 2026).
Standard library only. Inputs:
  data/h41_ddp_wednesday_levels.csv  H.4.1 Wednesday levels, $ millions (Fed Data Download Program; see extract_ddp.py)
  data/h41_2026-12-03.htm            H.4.1 release of 3 Dec 2026 (week ended Wed 2 Dec), as a cross-check
  data/nyfed_repo_lastTwoWeeks_as_of_2026-12-07.json  NY Fed repo operation results (Standing Repo Facility)
"""
import csv, json, os, re, html
H = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(H, "data", "h41_ddp_wednesday_levels.csv"))))
def v(d, k):
    r = next(r for r in rows if r["date"] == d)
    return int(r[k])
def series(k):
    return [(r["date"], int(r[k])) for r in rows if r[k]]
B = 1000.0  # millions -> billions
NOW = "2026-12-02"  # Wednesday level in the release of Thu 3 Dec 2026
out = []
p = out.append

# Cross-check the DDP figures against the release page itself (table 5, consolidated statement)
t = open(os.path.join(H, "data", "h41_2026-12-03.htm"), encoding="utf-8").read()
t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
t5 = t[t.index("Consolidated Statement of Condition of All Federal Reserve Banks"):]
def first_after(label, s):
    m = re.search(re.escape(label) + r"\s*(?:\d\s+)?(?:\(0\)\s*)?(-?[\d,]+)", s)
    return int(m.group(1).replace(",", ""))
chk = {"Mortgage-backed securities": ("mbs_held_outright",), "Total assets": ("total_assets",),
       "U.S. Treasury securities": ("treasury_securities",), "Bills": ("treasury_bills",)}
for label, (k,) in chk.items():
    rel = first_after(label, t5)
    p(f"release-page check {label}: release {rel:,} vs DDP {v(NOW, k):,} -> {'match' if rel == v(NOW, k) else 'MISMATCH'}")
p("")

# 1. Total assets $6.738T
ta = v(NOW, "total_assets")
p(f"[1] Total assets, Wed {NOW}: ${ta/1e6:.4f}T  (claim $6.738T)")
# 2. down ~$10B from a month ago / from beginning of August
for d in ("2026-11-04", "2026-08-05"):
    p(f"[2] Change vs {d} ({v(d,'total_assets')/1e6:.4f}T): {(ta - v(d,'total_assets'))/B:+.1f}B  (claim: down about $10B)")
# 3. recent high Aug 12 at $6.789T
s26 = [x for x in series("total_assets") if x[0] >= "2026-01-01"]
hi = max(s26, key=lambda x: x[1])
p(f"[3] 2026 weekly high: {hi[0]} ${hi[1]/1e6:.4f}T  (claim: Aug 12 at $6.789T; gap {(6789000-hi[1])/B:+.1f}B)")
p(f"    Aug 12 to now: {(ta - v('2026-08-12','total_assets'))/B:+.1f}B")
# 4. MBS $1.87T, down $15B in November
mbs = v(NOW, "mbs_held_outright")
p(f"[4] MBS held outright (current face value), Wed {NOW}: ${mbs/1e6:.4f}T  (claim $1.87T)")
for a, b in (("2026-11-04", NOW), ("2026-10-28", "2026-11-25")):
    p(f"    MBS change {a} -> {b}: {(v(b,'mbs_held_outright') - v(a,'mbs_held_outright'))/B:+.1f}B  (claim: -$15B in November)")
# 5. shed $871B, about 31.8%, from the 2022 peak
mser = series("mbs_held_outright")
pk = max(mser, key=lambda x: x[1])
shed = pk[1] - mbs
p(f"[5] All-time MBS weekly peak: {pk[0]} ${pk[1]/1e6:.4f}T")
p(f"    Shed since peak: ${shed/B:.1f}B  (claim $871B);  share of peak: {100*shed/pk[1]:.2f}%  (claim about 31.8%)")
p(f"    Check: {shed/B:.1f} / ({mbs/B:.1f} + {shed/B:.1f}) = {100*shed/(mbs+shed):.2f}%  -> 31.8% is decline as a share of the peak")
# 6. Treasuries $4.597T; bills $589B, +$16B in November
tr = v(NOW, "treasury_securities"); bl = v(NOW, "treasury_bills")
p(f"[6] Treasury securities: ${tr/1e6:.4f}T (claim $4.597T); bills ${bl/B:.1f}B (claim $589B)")
for a, b in (("2026-11-04", NOW), ("2026-10-28", "2026-11-25")):
    p(f"    Bills change {a} -> {b}: {(v(b,'treasury_bills') - v(a,'treasury_bills'))/B:+.1f}B  (claim +$16B)")
# 7. T-bill share 3.0% (Nov 2025) -> 8.7%
for d in ("2025-11-05", "2025-11-12", "2025-11-19", "2025-11-26"):
    p(f"[7] Bills share {d}: {100*v(d,'treasury_bills')/v(d,'total_assets'):.2f}%  (claim 3.0%)")
sh = 100 * bl / ta
p(f"    Bills share {NOW}: {sh:.3f}%  (claim 8.7%); ratio to 26 Nov 2025: {sh/(100*v('2025-11-26','treasury_bills')/v('2025-11-26','total_assets')):.2f}x (claim 'nearly tripled')")
# 8. RMPs added about $200B, late Dec 2025 - mid Aug 2026
a, b = "2025-12-10", "2026-08-12"
dbill = v(b, "treasury_bills") - v(a, "treasury_bills"); dmbs = v(b, "mbs_held_outright") - v(a, "mbs_held_outright")
p(f"[8] {a} -> {b}: bills {dbill/B:+.1f}B, MBS {dmbs/B:+.1f}B, bills net of MBS replacement {(dbill+dmbs)/B:+.1f}B, total assets {(v(b,'total_assets')-v(a,'total_assets'))/B:+.1f}B  (claim: about $200B)")
# 9. Discount window $9B, unchanged from a month ago
p(f"[9] Primary credit {NOW}: {v(NOW,'primary_credit')/B:.1f}B; 2026-11-04: {v('2026-11-04','primary_credit')/B:.1f}B  (claim $9B, unchanged)")
# 10. SRF: $23B Nov 27, $42B Nov 30, $1B 'today' (3 Dec)
ops = json.load(open(os.path.join(H, "data", "nyfed_repo_lastTwoWeeks_as_of_2026-12-07.json")))["repo"]["operations"]
day = {}
for o in ops:
    day[o["operationDate"]] = day.get(o["operationDate"], 0) + int(o["totalAmtAccepted"])
for d in ("2026-11-27", "2026-11-30", "2026-12-01", "2026-12-02", "2026-12-03"):
    p(f"[10] SRF accepted {d}: ${day[d]/1e9:.2f}B")
p("     (claims: $23B Nov 27, $42B Nov 30, $1B on 3 Dec; H.4.1 Wednesday 2 Dec repo = $2.6B)")
# 11. Premiums: not split by security type in H.4.1
p(f"[11] Unamortized premiums on all securities held outright {NOW}: ${v(NOW,'unamortized_premiums')/B:.1f}B (not split between Treasuries and MBS in H.4.1)")
p(f"     MBS at 2022 peak week {pk[0]}: premiums on all securities that week ${v(pk[0],'unamortized_premiums')/B:.1f}B")
print("\n".join(out))
open(os.path.join(H, "results.txt"), "w").write("\n".join(out) + "\n")
