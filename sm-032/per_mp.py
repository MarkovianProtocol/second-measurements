"""Per-MP late registrations counted by registration date (one batch = one registration), more than 7 days past the deadline,
registered at least 3 months before the last register read, so a rectification note has had time to appear.
Usage: python3 -I per_mp.py late_ReceivedDate.json late_ReceivedDate_end.json data/flags.jsonl 2026-08-23"""
import json, sys, collections
start, end, F, cutoff = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[3])}, sys.argv[4]
endlate = {x["id"] for x in end if x["days_over"] > 7}
rows = collections.defaultdict(lambda: dict(dates=set(), entries=0, noted=0, noted_dates=set(), end_dates=set(), maxd=0))
for x in start:
    if x["days_over"] <= 7 or x["registered"] > cutoff: continue
    r = rows[x["member"]]; r["dates"].add(x["registered"]); r["entries"] += 1; r["maxd"] = max(r["maxd"], x["days_over"])
    if F[x["id"]].get("rectified"): r["noted"] += 1; r["noted_dates"].add(x["registered"])
    if x["id"] in endlate: r["end_dates"].add(x["registered"])
tab = sorted(((m, len(r["dates"]), r["entries"], len(r["noted_dates"]), len(r["end_dates"]), r["maxd"]) for m, r in rows.items() if len(r["dates"]) >= 3), key=lambda t: (-t[1], -t[2]))
out = dict(cutoff=cutoff, mps_3plus_dates=len(tab), with_no_note=sum(t[3] == 0 for t in tab),
           mps_3plus_dates_end_reading=sum(t[4] >= 3 for t in tab),
           with_no_note_end_reading=sum(t[4] >= 3 and t[3] == 0 for t in tab),
           columns=["MP", "late registration dates", "entries", "dates with a note", "dates still late if the clock starts at the end of a date range", "most days past"],
           table=tab)
print(json.dumps(out, indent=1))
