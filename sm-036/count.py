"""SM-036. OpenSSL's security policy (the one-month aim is in the policy since its 7 Sep 2014 version, archived 8 Sep 2014): High-severity issues are kept private;
"our aim would be no longer than a month where this is something under our control".
For every High or Critical in OpenSSL's advisories since 7 Sep 2014: report date (from the advisory text), advisory date
(filename), days private, how many CVEs the advisory carried, and who reported it.  python3 -I count.py -> highs.csv, summary.json"""
import csv, datetime as dt, glob, json, os, re, statistics
MON = {m: i for i, m in enumerate(["january","february","march","april","may","june","july","august","september","october","november","december"], 1)}
START = dt.date(2014, 9, 7)   # policy page: "Last modified 7th September 2014"
SPLIT = dt.date(2015, 10, 29)  # first archived copy with today's Critical/High split
# Rows whose report date the text gives in another form, read by hand (advisory text quoted in the note).
HAND = {"CVE-2022-3786": ("2022-10-18", "discovered on 18th October 2022 by Viktor Dukhovni while researching CVE-2022-3602"),
        "CVE-2015-0204": (None, "reported 22 Oct 2014, but rated Low while private and published as Low on 8 January 2015 (20150108.txt); the 19 March 2015 advisory raised it to High after it was public; never kept private as a High"),
        "CVE-2016-2108": ("2016-03-31", "two bugs, reported April 2015 and 1 March 2016; that together they were a vulnerability \"was reported by David Benjamin (Google) on March 31st 2016\"")}
def pdate(s):
    s = s.replace(",", " ")
    m = re.search(r"(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?([A-Za-z]+)\s+(\d{4})", s)
    if m and m.group(2).lower() in MON: return dt.date(int(m.group(3)), MON[m.group(2).lower()], int(m.group(1)))
    m = re.search(r"([A-Za-z]+)\s+(\d{1,2})(?:st|nd|rd|th)?\s+(\d{4})", s)
    if m and m.group(1).lower() in MON: return dt.date(int(m.group(3)), MON[m.group(1).lower()], int(m.group(2)))
rows = []
for f in sorted(glob.glob("src/adv/*.txt")):
    adate = dt.datetime.strptime(os.path.basename(f)[:8], "%Y%m%d").date()
    if adate < START: continue
    t = open(f, encoding="utf-8", errors="replace").read()
    heads = list(re.finditer(r"^(.*\((CVE-\d{4}-\d+)\).*)\n=+\s*$", t, re.M))
    for i, h in enumerate(heads):
        blk = t[h.end(): heads[i+1].start() if i+1 < len(heads) else len(t)]
        sev = (re.search(r"Severity:\s*(\w+)", blk) or [None, ""])[1]
        if sev.lower() not in ("high", "critical"): continue
        flat = re.sub(r"\s+", " ", blk); cve = h.group(2)
        rep = re.search(r"reported (?:to (?:OpenSSL|us|the OpenSSL project) )?(?:on |by .{0,200}? on )(.{0,40})", flat, re.I)
        rd = pdate(rep.group(1)) if rep else None; note = rep.group(0) if rep else ""
        by = re.search(r"reported (?:to OpenSSL )?(?:on [^.]*? )?by (.{0,120}?)[.\n]", flat, re.I)
        if cve in HAND:
            rd = dt.date.fromisoformat(HAND[cve][0]) if HAND[cve][0] else None; note = "by hand: " + HAND[cve][1]
        rows.append(dict(cve=cve, severity=sev, advisory=adate.isoformat(), reported=rd.isoformat() if rd else "",
                         days=(adate - rd).days if rd else "", cves_in_advisory=len(heads), file=os.path.basename(f),
                         reporter=by.group(1).strip() if by else "", report_text=note[:220]))
with open("highs.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def period(r): return "2025-2026" if r["advisory"] >= "2025-01-01" else "2014-2023"
S = {}
for p in ("2014-2023", "2025-2026"):
    rr = [r for r in rows if period(r) == p and r["days"] != "" and r["severity"].lower() == "high"]  # the one-month aim is for High; Critical is "as soon as possible"
    S[p] = dict(rated_high=len([r for r in rows if period(r) == p and r["severity"].lower() == "high"]), dated=len(rr), within_30=sum(r["days"] <= 30 for r in rr),
                over_30=[(r["cve"], r["days"]) for r in rr if r["days"] > 30], median_days=statistics.median(r["days"] for r in rr),
                cves_per_advisory=sorted(r["cves_in_advisory"] for r in rr))
rr = [r for r in rows if r["days"] != "" and r["severity"].lower() == "high" and "2015-10-29" <= r["advisory"] < "2025-01-01"]
S["2015-10-29 to 2023 (today's High definition)"] = dict(dated=len(rr), within_30=sum(r["days"] <= 30 for r in rr), median_days=statistics.median(r["days"] for r in rr))
S["no_high_between"] = [max(r["advisory"] for r in rows if r["advisory"] < "2025-01-01"), min(r["advisory"] for r in rows if r["advisory"] >= "2025-01-01")]
json.dump(S, open("summary.json", "w"), indent=1); print(json.dumps(S, indent=1))
for r in rows: print(r["advisory"], r["cve"], r["severity"], r["reported"], r["days"], r["cves_in_advisory"], "|", r["reporter"][:60])
