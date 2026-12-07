"""SM-032: Commons Register entries registered more than 28 days after the deadline-starting event.
Rules (HC 1083 Guide): Cat 1.1 >£300/source/yr, clock = receipt of payment (para 13); Cat 2 >£1,500 single, or
donations >£500 from one source summing >£1,500 in a calendar year; Cat 3 and 5 >£300 single or aggregate/yr.
Deadline for an item = 28 days after the later of (its own date, the date the source's yearly total crossed the threshold).
Usage: python3 -I analyze.py <interests.json> [ReceivedDate|AcceptedDate]  -> prints summary JSON"""
import json, sys, collections, datetime as dt, re
src, DATEF = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "ReceivedDate")
CLOCK = sys.argv[3] if len(sys.argv) > 3 else "start"   # "end": a benefit with ReceivedEndDate starts its clock at the end date
# (the Guide says subscriptions, memberships and secondments are "generally regarded as received on their start dates", fn 21/29/38;
#  it says nothing for other benefits spread over several days, so "end" is the reading most favourable to the Member)
START = dt.date(2024, 8, 5)  # after new MPs' first-registration month following the 4 Jul 2024 election
D = lambda s: dt.date.fromisoformat(s[:10]) if s else None
TH = {"1.1": (300, 0), "2": (1500, 500), "3": (300, 0), "5": (300, 0)}  # (threshold, min single item counted toward aggregate)
items = json.load(open(src))
# New Members (Code para 5, Guide Ch.1 para 2) register benefits received in the 12 months before election "within one month of
# their election"; earnings before election are not required. Commons membership periods from members-api /Members/History.
import os, calendar
HIST = {int(k): [(D(h["membershipStartDate"]), D(h["membershipEndDate"]) if h["membershipEndDate"] else dt.date(2100, 1, 1)) for h in v]
        for k, v in json.load(open(os.path.join(os.path.dirname(src) or ".", "history.json"))).items()}
def one_month_after(d):
    y, m = d.year + (d.month == 12), d.month % 12 + 1
    return dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))
def election_before(mid, date):
    """None if the MP was a Member on `date`; else the start of the next membership (the election that made them a new Member)."""
    ps = HIST.get(mid, [])
    if any(s <= date < e for s, e in ps): return None
    nxt = [s for s, e in ps if s > date]
    return min(nxt) if nxt else None
rows = []
for x in items:
    c = x["category"]["number"]
    if c not in TH or x["category"].get("type", "Commons") != "Commons": continue
    f = {g["name"]: g["value"] for g in x.get("fields", [])}
    if c == "1.1":
        if f.get("PaymentReceived") is False: continue  # registered before payment: on time by para 13
        date, key = D(f.get("ReceivedDate")), (x["member"]["id"], c, x.get("parentInterestId"))
    else:
        date = D(f.get(DATEF) or f.get("ReceivedDate"))
        START_DATED = re.search(r"membership|subscription|secondment|seconded", " ".join(str(f.get(k) or "") for k in ("PaymentDescription", "DonorOtherDetails")) + " " + x["summary"], re.I)
        if CLOCK == "end" and f.get("ReceivedEndDate") and date and D(f["ReceivedEndDate"]) > date and not START_DATED:
            date = D(f["ReceivedEndDate"])   # the Guide's footnotes keep subscriptions, memberships and secondments on their start dates
        donor = (f.get("DonorName") or f.get("DonorCompanyName") or x["summary"].split(" - ")[0]).lower()
        key = (x["member"]["id"], c, re.sub(r"[^a-z0-9]", "", donor))
    if not date or not x.get("registrationDate"): continue
    rows.append(dict(id=x["id"], cat=c, key=key, date=date, value=float(f.get("Value") or 0), reg=D(x["registrationDate"]),
                     member=x["member"]["nameDisplayAs"], party=x["member"].get("party"), summary=x["summary"]))
# de-duplicate: same MP, category, payer/donor key, value and date registered twice -> keep the earliest registration
seen, dedup = {}, []
for r in sorted(rows, key=lambda r: (r["reg"], r["id"])):
    k = (r["key"], r["value"], r["date"], r["summary"][:40])
    if k in seen: continue
    seen[k] = 1; dedup.append(r)
DUPES = len(rows) - len(dedup); rows = dedup
# aggregation: per (key, calendar year), walk in date order
groups = collections.defaultdict(list)
for r in rows: groups[(r["key"], r["date"].year)].append(r)
for (key, yr), g in groups.items():
    th, minitem = TH[key[1]]; total, crossed = 0.0, None
    for r in sorted(g, key=lambda r: r["date"]):
        if r["value"] > minitem: total += r["value"]
        if crossed is None and total > th: crossed = r["date"]
        r["single_over"] = r["value"] > th
    for r in g:
        r["registrable"] = crossed is not None and (r["value"] > minitem or r["single_over"])
        r["deadline"] = (max(r["date"], crossed) + dt.timedelta(days=28)) if crossed else None
        el = election_before(key[0], r["date"])
        if crossed and el:
            if key[1] == "1.1": r["registrable"] = False   # earnings before election: not required
            else: r["deadline"] = max(r["deadline"], one_month_after(el))
out = collections.OrderedDict()
LAST = max(D(s) for x in items for s in x.get("seen_in", []))   # last register read; a later deadline can't have been missed yet
def summ(sel, name):
    s = [r for r in sel if r["registrable"] and r["date"] >= START and r["deadline"] <= LAST]
    late = [r for r in s if r["reg"] > r["deadline"]]
    out[name] = dict(entries=len(s), late=len(late), late_pct=round(100 * len(late) / max(1, len(s)), 1),
                     mps_late=len({r["key"][0] for r in late}), mps=len({r["key"][0] for r in s}),
                     median_days_over=sorted((r["reg"] - r["deadline"]).days for r in late)[len(late) // 2] if late else None)
    return late
alllate = summ(rows, "all")
for c in TH: summ([r for r in rows if r["cat"] == c], "cat " + c)
summ([r for r in rows if r["single_over"]], "single items over threshold (no aggregation)")
out["duplicates_dropped"] = DUPES; out["last_register"] = str(LAST); out["date_field"] = DATEF; out["clock"] = CLOCK; out["source"] = src; out["window_start"] = str(START)
pm = collections.Counter(r["party"] for r in alllate); out["late_by_party"] = dict(pm.most_common())
mm = collections.Counter(r["member"] for r in alllate); out["top_members_late"] = mm.most_common(10)
json.dump([dict(id=r["id"], cat=r["cat"], member=r["member"], member_id=r["key"][0], date=r["date"], deadline=r["deadline"], registered=r["reg"],
                days_over=(r["reg"] - r["deadline"]).days, value=r["value"], summary=r["summary"]) for r in alllate],
          open(f"late_{DATEF}{'_end' if CLOCK == 'end' else ''}.json", "w"), indent=0, default=str)
print(json.dumps(out, indent=1, default=str))
