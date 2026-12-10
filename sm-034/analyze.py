#!/usr/bin/env python3
"""SM-034 v2 (after the 10 Dec 2026 gates): OSHA Form 300A summaries created after the 2 March deadline in 29 CFR 1904.41(c),
among establishments the rule covers. Standard library only.  python3 -I analyze.py  -> summary.json

Coverage (rule text, src/ecfr_1904_20260301.xml):
  250+ at any time (ITA `size` 3 = peak headcount) and not in a partially exempt industry (Non-Mandatory App A to Subpart B);
  20-249 at any time (size 2/21/22) and in an industry listed in App A to Subpart E.
  Rows carry 2012, 2017 or 2022 NAICS codes; the lists use older codes, so 2022 retail codes are mapped back (MAP_*).
  Government establishments (establishment_type 2, 3) are left out: whether they must file depends on the state.
Duplicates: rows with the same company, address, zip and identical injury figures are one establishment; the earliest ID is kept.
Late = created after the deadline. The record `id` rises with time across the file, so a row counts as late only if its date
  is after the deadline AND its id is above the 99.9th percentile of ids dated on or before the deadline. Rows dated late whose id says
  they were created by the deadline (later updates; OSHA keeps "the most recent record") are reported, not counted late.
Window: filings through 31 August of the following year for every year (the 2025 file ends there).
Weekend deadlines (2 Mar 2024 Sat, 2 Mar 2025 Sun): both the rule's date and the next Monday are reported.
"""
import csv, collections, gzip, json, os, re
from datetime import date, datetime, timedelta

H = os.path.dirname(os.path.abspath(__file__))
EXEMPT = set(open(os.path.join(H, "src/appendixA_subpartB_exempt.txt")).read().split())
APPA = set(x for x in open(os.path.join(H, "src/appendixA_prefixes.txt")).read().split() if x != "88")  # "88" was a citation artefact
# 2022 NAICS retail codes -> the older codes the two lists use (Census 2022 restructuring of retail)
MAP_APPA = {"4551": "4522", "4552": "4523", "4491": "4421", "4595": "4533", "4529": "4523", "4521": "4522", "445132": "4542"}   # 4521: 2012 department stores
MAP_EXEMPT = {"4492": "4431", "4581": "4481", "4582": "4482", "4583": "4483", "4591": "4511", "4592": "4512",
              "4593": "4531", "4594": "4532", "4561": "4461", "4571": "4471"}
YEARS = {
    "2025": ("data/ITA_300A_Summary_Data_2025_through_08-31-2026.csv", date(2026, 3, 2)),
    "2024": ("data/x24/ITA_300A_Summary_Data_2024_through_12-31-2025_v2.csv", date(2025, 3, 2)),
    "2023": ("data/x23/ITA 300A Summary Data 2023 through 12-31-2024_v2.csv", date(2024, 3, 2)),
}
FIG = ["annual_average_employees", "total_hours_worked", "total_deaths", "total_dafw_cases", "total_djtr_cases", "total_other_cases",
       "total_dafw_days", "total_djtr_days", "total_injuries"]

def day(s):
    s = (s or "").strip().split(" ")[0]
    for f in ("%m/%d/%Y", "%Y-%m-%d"):
        try: return datetime.strptime(s, f).date()
        except ValueError: pass
    return None

def mapped(n, table):
    for k in sorted(table, key=len, reverse=True):
        if n.startswith(k): return table[k]
    return n

def covered(r):
    if (r.get("establishment_type") or "").strip() in ("2", "3"): return None
    n = (r.get("naics_code") or "").strip(); sz = (r.get("size") or "").strip()
    if sz == "3": return "250+" if mapped(n, MAP_EXEMPT)[:4] not in EXEMPT else None
    if sz in ("2", "21", "22"):
        m = mapped(n, MAP_APPA)
        return "20-249 App A" if any(m.startswith(p) for p in APPA) else None
    return None

def company(r):
    return re.sub(r"\s+", " ", (r.get("company_name") or r.get("establishment_name") or "").upper()).strip()

NAMED = {"Walmart (incl. Sam's Club)": re.compile(r"^(WAL-?MART|SAM'?S (EAST|WEST|CLUB))"), "H-E-B": re.compile(r"^H-?E-?B\b")}

def load(yr):
    f, dl = YEARS[yr]; rows = []
    path = os.path.join(H, f)
    fh = open(path, encoding="latin-1") if os.path.exists(path) else gzip.open(path + ".gz", "rt", encoding="latin-1")   # the published folder ships .csv.gz
    for r in csv.DictReader(fh):
        r = {k.lower(): v for k, v in r.items()}
        if r.get("year_filing_for", yr) != yr: continue
        r["_d"] = day(r.get("date_submitted") or r.get("created_timestamp")); r["_id"] = int(r["id"])
        rows.append(r)
    return rows, dl

out = {}
for yr in YEARS:
    rows, dl = load(yr)
    window_end = date(dl.year, 8, 31)
    mon = dl + timedelta(days={5: 2, 6: 1}.get(dl.weekday(), 0))
    # ids come in more than one series (2024: ~2.5 million and ~1,002 million), each rising with time; set the boundary per series
    series = lambda i: i >= 10**9
    def boundary(c, s):   # 99.9th percentile of the series' ids dated on/before the cut-off (a few stray rows must not move it)
        ids = sorted(r["_id"] for r in rows if r["_d"] and r["_d"] <= c and series(r["_id"]) == s)
        return ids[int(0.999 * (len(ids) - 1))] if ids else -1
    bound = {c: {s: boundary(c, s) for s in (False, True)} for c in {dl, mon}}
    created_after = lambda r, c: r["_id"] > bound[c][series(r["_id"])]
    seen = {}; dup = 0
    for r in sorted(rows, key=lambda r: r["_id"]):
        key = (company(r).replace(" ", ""), re.sub(r"\W", "", (r.get("street_address") or "").upper()), (r.get("zip_code") or "")[:5],
               tuple((r.get(k) or "").strip() for k in FIG))
        if key in seen: dup += 1; r["_dup"] = True
        else: seen[key] = r["_id"]
    res = {"deadline": str(dl), "next_business_day_date": str(mon), "window_end": str(window_end), "rows_in_file": len(rows),
           "duplicate_rows_dropped": dup}
    req = [r for r in rows if not r.get("_dup") and r["_d"] and r["_d"] <= window_end and covered(r)]
    res["required"] = len(req)
    for label, c in (("rule", dl), ("next_business_day", mon)):
        if label == "next_business_day" and c == dl: continue
        b = bound[c]
        late = [r for r in req if r["_d"] > c and created_after(r, c)]
        redated = [r for r in req if r["_d"] > c and not created_after(r, c)]
        ld = sorted((r["_d"] - c).days for r in late)
        named = {}
        for nm, pat in NAMED.items():
            mine = [r for r in req if pat.match(company(r))]
            ml = [r for r in mine if r["_d"] > c and created_after(r, c)]
            named[nm] = {"required": len(mine), "late": len(ml), "dated_late_created_on_time": sum(1 for r in mine if r["_d"] > c and not created_after(r, c)),
                         "late_dates": dict(collections.Counter(str(r["_d"]) for r in ml).most_common(3))}
        nl = sum(v["late"] for v in named.values()); nr = sum(v["required"] for v in named.values())
        tiers = collections.Counter(covered(r) for r in req); tl = collections.Counter(covered(r) for r in late)
        res[label] = {"cutoff": str(c), "id_boundary": {"series_low": b[False], "series_high": b[True]}, "late": len(late), "late_share": round(100 * len(late) / len(req), 2),
                      "over_7d": sum(x > 7 for x in ld), "over_30d": sum(x > 30 for x in ld), "median_days_late": ld[len(ld) // 2],
                      "dated_late_but_created_by_deadline": len(redated),
                      "by_tier": {t: {"required": tiers[t], "late": tl[t]} for t in tiers},
                      "named": named, "late_without_named": len(late) - nl, "required_without_named": len(req) - nr,
                      "share_without_named": round(100 * (len(late) - nl) / (len(req) - nr), 2),
                      "top_late_companies": collections.Counter(company(r) for r in late).most_common(8)}
    out[yr] = res
    for label in ("rule", "next_business_day"):
        if label in res:
            x = res[label]
            print(f"CY{yr} [{label} {x['cutoff']}] required {res['required']:,}: late {x['late']:,} ({x['late_share']}%), >7d {x['over_7d']:,}, >30d {x['over_30d']:,}, "
                  f"median {x['median_days_late']}d; dated late but created by deadline {x['dated_late_but_created_by_deadline']:,}; "
                  f"without Walmart+H-E-B {x['share_without_named']}%")
            for nm, v in x["named"].items(): print(f"     {nm}: {v['late']:,} of {v['required']:,} late {v['late_dates']}; dated late but created on time {v['dated_late_created_on_time']:,}")
    print(f"     duplicates dropped {dup:,}")
json.dump(out, open(os.path.join(H, "summary.json"), "w"), indent=1, default=str)
print("wrote summary.json")
