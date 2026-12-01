#!/usr/bin/env python3
"""SM-030: U.S. Commission on Civil Rights state advisory committee meetings, Federal Register notice lead time.

Rule tested: 45 CFR 703.8(c)(1) (USCCR's own rule, unchanged since 2016): "Notice shall be published in the Federal
Register at least 15 days prior to the meetings, provided that in emergencies such requirement may be waived."
Second line: GSA's FACA rule 41 CFR 102-3.150 (15 calendar days until 16 Dec 2025, 7 since; less only for
"exceptional circumstances" with "the reasons ... included in the advisory committee meeting notice").

Unit: a MEETING = (committee, meeting date). Lead = meeting date minus the publication date of the EARLIEST notice
in the Federal Register that names that meeting date. So a correction or repeat notice for an already-noticed meeting
doesn't count against it; a meeting moved to a new date is timed from the first notice of the new date.

Inputs: data/fr_docs.json (every USCCR Federal Register document, 2020 to date, via the FR API) and data/txt/
(full text of every advisory-committee notice). Meeting dates are read from each notice's DATES paragraph; when a
date's stated weekday doesn't fit its year, the year that fits is used (fixes typos like "Tuesday, January 28, 2024"
for 2025). A notice "states a reason" if it carries USCCR's "Exceptional Circumstance" statement or says the notice
is given less/fewer than N days ahead.
"""
import json, os, re, html, collections, datetime as dt, sys

M = "January February March April May June July August September October November December".split()
W = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
DATE = re.compile(r"(?:(" + "|".join(W) + r"),?\s+)?(" + "|".join(M) + r")\.?\s+(\d{1,2})(?:st|nd|rd|th)?((?:\s*(?:,|and|&|-|–|through)\s*\d{1,2}(?:st|nd|rd|th)?(?![\d:]))*)(?:,?\s+(\d{4}))?")
REASON = re.compile(r"Exceptional Circumstance|(?:less|fewer) than (?:15|fifteen|7|seven) (?:calendar )?days", re.I)
MOVED = re.compile(r"reschedul|postpone|new date|change (?:in|of) (?:the )?(?:meeting )?date|changed to|now scheduled|will now (?:convene|take place|be held)|previously announced", re.I)
GSA_CHANGE = dt.date(2025, 12, 16)
MEASURED = dt.date.fromisoformat(open("data/retrieved_at.txt").read()[:10])  # only meetings held by the day we read the Register

def text(dn):
    p = f"data/txt/{dn}.txt"
    if not os.path.exists(p):
        return None
    t = html.unescape(re.sub(r"<[^>]*>", "", open(p, errors="ignore").read()))
    t = re.sub(r"\[\[Page \d+\]\]", " ", t)  # page markers can split a date: "March [[Page 11940]] 13, 2025"
    return re.sub(r"\s+", " ", t)

DAYP = r"(?:(?:" + "|".join(W) + r"),?\s+)?(?:" + "|".join(M) + r")\.?\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{4}"
CITES = [re.compile(r"Federal Register (?:of|on|dated|published)?,?\s*(?:on\s+)?" + DAYP, re.I),
         re.compile(r"published (?:a notice )?(?:in the Federal Register )?(?:on )?" + DAYP, re.I),
         re.compile(r"\(not " + DAYP + r"\)", re.I),
         re.compile(r"(?:at|during|on) its " + DAYP, re.I)]  # "voted ... at its August 18, 2020 planning meeting"
DAYP_LOOSE = r"(?:(?:" + "|".join(W) + r"),?\s+)?(?:" + "|".join(M) + r")\.?\s+\d{1,2}(?:st|nd|rd|th)?(?:,?\s+\d{4})?"
def strip_cites(s):
    """Remove dates that cite an earlier Federal Register issue or a superseded date, not a meeting."""
    for c in CITES:
        s = c.sub(" ", s)
    # Guam / CNMI notices repeat each date in Eastern Time in parentheses: "(Monday, March 20, 2023, from 7 p.m. ET)"
    s = re.sub(r"\([^()]*(?:ET|Eastern|EST|EDT)[^()]*\)", " ", s)
    return s

def dates_in(s, pub, keep_year=False):
    """Dates in s. A date with no year takes the year (publication year or the next) that fits its weekday,
    or failing that the first one on/after publication minus 60 days."""
    out = []
    for m in DATE.finditer(s):
        wd, mon, d1, more = m.group(1), M.index(m.group(2)) + 1, int(m.group(3)), m.group(4)
        y = int(m.group(5)) if m.group(5) else None
        if y is None and not wd:
            continue  # bare "March 3" with neither year nor weekday: too ambiguous to use
        days = [d1] + [int(x) for x in re.findall(r"\d{1,2}", more or "")]
        for k, dd in enumerate(days):
            cands = [y] if y else [pub.year, pub.year + 1, pub.year - 1]
            x = None
            for yy in cands:
                try:
                    z = dt.date(yy, mon, dd)
                except ValueError:
                    continue
                if x is None and y:
                    x = z
                if (k > 0) or not wd or W[z.weekday()] == wd:
                    if y or (z - pub).days >= -60:
                        x = z
                        break
            if x is not None and y and k == 0 and wd and W[x.weekday()] != wd and not keep_year:
                for yy in (y + 1, y - 1):
                    try:
                        z = dt.date(yy, mon, dd)
                    except ValueError:
                        continue
                    if W[z.weekday()] == wd:
                        x = z
                        break
            if x is not None:
                out.append(x)
    return out

def committee(title):
    m = re.search(r"of the (.+?) (?:State )?Advisory Committee", title)
    return (m.group(1) if m else title).replace("Hawai'i", "Hawaii").strip()

docs = json.load(open("data/fr_docs.json"))
ac = [d for d in docs if "advisory committee" in d["title"].lower()
      and re.search(r"meeting|briefing|hearing|panel|forum|session", d["title"], re.I)]  # drops 9 charter renewals / nominations / paperwork notices
missing_text, no_dates, notices = [], [], []
for d in ac:
    t = text(d["document_number"])
    if t is None:
        missing_text.append(d["document_number"]); continue
    pub = dt.date.fromisoformat(d["publication_date"])
    m = re.search(r"DATES?:(.*?)(?:ADDRESS|FOR FURTHER|SUPPLEMENTARY|Web ?link|Zoom|Online)", t)
    ds = dates_in(strip_cites(m.group(1)), pub) if m else []
    if not ds:  # corrections: "correct the date and time to read: Tuesday, April 14, 2020 at 2:00 p.m."
        m3 = re.search(r"correct(?:ed)? (?:the )?(?:\S+ ){0,6}to read:?(.{0,200})", t, re.I)
        ds = dates_in(strip_cites(m3.group(1)), pub) if m3 else []
    if not ds:  # older notices put the date in the SUMMARY ("...will be held on Tuesday, March 3, 2020...")
        m2 = re.search(r"SUMMARY:(.*?)(?:FOR FURTHER|SUPPLEMENTARY|Dated:)", t)
        ds = dates_in(strip_cites(m2.group(1)[:1500]), pub) if m2 else []
    # ignore dates more than 400 days from publication (references to statutes, report years, etc.)
    ds = sorted({x for x in ds if abs((x - pub).days) <= 400})
    if not ds:
        no_dates.append(d["document_number"]); continue
    fl = re.search(r"Filed:?\s*(\d{1,2})[-/](\d{1,2})[-/](\d{2,4})", t)  # "[FR Doc. 2023-25842 Filed 11-21-23; 8:45 am]"
    filed = dt.date(int(fl.group(3)) % 100 + 2000, int(fl.group(1)), int(fl.group(2))) if fl else None
    notices.append(dict(doc=d["document_number"], title=d["title"], committee=committee(d["title"]), pub=pub, filed=filed,
                        dates=ds, reason=bool(REASON.search(t)), moved=bool(MOVED.search(t[:4000])),
                        followup=bool(re.search(r"(?:published|publishing) (?:a|its) (?:notice|document)|is correcting|correct(?:ion|ing) (?:to|of) (?:the|its)|; correction|; revision|serves as an amendment|amendment to the", t[:2500], re.I)
                                  or re.search(r"correct|amend|revis|cancel", d["title"], re.I)),
                        correction=bool(re.search(r"correct|amend|cancel", d["title"], re.I)), url=d.get("html_url")))

cancelled, moved_from = set(), set()
for d in ac:
    t = text(d["document_number"]) or ""
    t = re.sub(r"Dated:.*", " ", t)                                   # the signature date
    t = re.sub(r"Federal Register\s*/\s*Vol\.[^\]]*?\d{4}\s*/", " ", t)  # running page headers
    pub = dt.date.fromisoformat(d["publication_date"])
    c = committee(d["title"])
    body_says = re.search(r"cancel", t[t.find("SUMMARY"):] if "SUMMARY" in t else t, re.I)
    if re.search(r"cancel", d["title"], re.I) and not body_says:  # titled a cancellation, text never says "cancel" (e.g. 2023-26194)
        ms = re.search(r"SUMMARY:(.*?)(?:FOR FURTHER|SUPPLEMENTARY)", t)
        if ms:
            for x in dates_in(strip_cites(ms.group(1)), pub, keep_year=True):
                cancelled.add((c, x))
    for mc in re.finditer(r"cancel", t, re.I):  # "The meeting scheduled for ... is cancelled." / "The following meetings are cancelled: ..."
        after = t[mc.start():mc.start() + 160]
        stop = re.search(r"(?<!a\.m)(?<!p\.m)\.\s+[A-Z]", after)  # end of the cancelling sentence; "a.m." / "p.m." are not sentence ends
        win = t[max(0, mc.start() - 220):mc.start()] + (after[:stop.start()] if stop else after)
        for x in dates_in(strip_cites(win), pub, keep_year=True):
            cancelled.add((c, x))
    # a moved meeting: an old date followed by a NEW date ("... September 1 ... is changed to Friday, September 3")
    for m in re.finditer(r"(?:initially supplied date of|previously announced for|meeting (?:on|scheduled for)|originally scheduled for)\s+(" + DAYP_LOOSE + r")"
                         r"((?:(?!The meeting|cancel).){0,250}?)\b(?:is changed to|changed to|now scheduled for|will now (?:convene|take place|be held) on|instead on|amendment to)\b\s*(?:the following \w+,?\s*)?(" + DAYP_LOOSE + r")?", t, re.I):
        if m.group(3) or "amendment to" in m.group(0).lower():
            for x in dates_in(m.group(1), pub, keep_year=bool(re.search(r"\d{4}", m.group(1)))):
                moved_from.add((c, x))
    for m in re.finditer(r"amendment to the initially supplied date of\s+(" + DAYP + r")", t, re.I):
        for x in dates_in(m.group(1), pub, keep_year=True):
            moved_from.add((c, x))
dropped = {}
meet = {}
for n in sorted(notices, key=lambda n: n["pub"]):
    if re.search(r"cancel", n["title"], re.I) or n["followup"]:
        continue  # cancellations and follow-up notices (corrections, revisions, moves) never start a meeting's clock
    for x in n["dates"]:
        if (n["committee"], x) in cancelled or (n["committee"], x) in moved_from:
            if dt.date(2020, 1, 1) <= x <= MEASURED and (x - n["pub"]).days >= -30:
                dropped.setdefault((n["committee"], x), "cancelled" if (n["committee"], x) in cancelled else "moved")
            continue
        k = (n["committee"], x)
        if k not in meet:
            meet[k] = dict(committee=n["committee"], date=x, first=n, notices=[n["doc"]])
        else:
            meet[k]["notices"].append(n["doc"])
OV = json.load(open("overrides.json"))
bydoc = {n["doc"]: n for n in notices}
for o in OV["add"]:
    d0 = next(d for d in ac if d["document_number"] == o["notice"])
    n = bydoc.get(o["notice"]) or dict(doc=o["notice"], title=d0["title"], committee=o["committee"], pub=dt.date.fromisoformat(d0["publication_date"]),
                                       filed=None, dates=[], reason=False, moved=False, correction=False, followup=False, url=d0.get("html_url"))
    t0 = text(o["notice"]); fl = re.search(r"Filed:?\s*(\d{1,2})[-/](\d{1,2})[-/](\d{2,4})", t0)
    n["filed"] = dt.date(int(fl.group(3)) % 100 + 2000, int(fl.group(1)), int(fl.group(2))) if fl else None
    n["reason"] = bool(REASON.search(t0))
    key = (o["committee"] + (" / " + o["session"] if o.get("session") else ""), dt.date.fromisoformat(o["date"]))
    meet.setdefault(key, dict(committee=key[0], date=key[1], first=n, notices=[o["notice"]], override=o["why"]))
rows = []
for k, v in meet.items():
    n = v["first"]
    lead = (v["date"] - n["pub"]).days
    if lead < -30:  # a past date cited in a later notice (e.g. "at its meeting on ..."); not a meeting being noticed
        continue
    if v["date"] > MEASURED or v["date"].year < 2020:  # future meetings can only have been noticed early so far
        continue
    rows.append(dict(committee=v["committee"], meeting=str(v["date"]), year=v["date"].year, notice=n["doc"], pub=str(n["pub"]),
                     filed=str(n["filed"]) if n["filed"] else None, lead=lead,
                     filed_lead=(v["date"] - n["filed"]).days if n["filed"] else None,
                     reason=n["reason"], moved=n["moved"], correction=n["correction"], later_notices=v["notices"][1:],
                     url=n["url"], title=n["title"]))
rows.sort(key=lambda r: (r["meeting"], r["committee"]))
json.dump(rows, open("rows.json", "w"), indent=0, default=str)

print(f"advisory-committee notices: {len(ac)}; text missing {len(missing_text)} {missing_text}; no meeting date parsed {len(no_dates)}")
print(f"follow-up notices (corrections/revisions/moves, not counted as first notice): {sum(n['followup'] for n in notices)}; meetings dropped as cancelled: {sum(v == 'cancelled' for v in dropped.values())}, as moved: {sum(v == 'moved' for v in dropped.values())} (from {len(cancelled)} cancelled and {len(moved_from)} moved-from dates named in follow-ups); meetings (committee + date): {len(rows)}\n")
print(f"{'year':>5} {'mtgs':>5} | {'<15d':>5} {'%':>5} | {'<15d no reason':>14} {'%':>5} | {'<7d no reason':>13} | {'after mtg':>9}")
res = {}
for y in sorted({r["year"] for r in rows}):
    R = [r for r in rows if r["year"] == y]
    s15 = [r for r in R if r["lead"] < 15]
    nr = [r for r in s15 if not r["reason"]]
    nr7 = [r for r in nr if r["lead"] < 7]
    neg = [r for r in R if r["lead"] < 0]
    res[y] = dict(meetings=len(R), lt15=len(s15), lt15_no_reason=len(nr), lt7_no_reason=len(nr7), after=len(neg))
    print(f"{y:>5} {len(R):>5} | {len(s15):>5} {100*len(s15)/len(R):>4.0f}% | {len(nr):>14} {100*len(nr)/len(R):>4.0f}% | {len(nr7):>13} | {len(neg):>9}")
# 2026 split at GSA's change
post = [r for r in rows if r["meeting"] >= str(GSA_CHANGE)]
print(f"\nsince GSA's 7-day rule (meetings from {GSA_CHANGE}): {len(post)} meetings; under 15 days {sum(r['lead']<15 for r in post)}; "
      f"under 15 with no reason {sum(r['lead']<15 and not r['reason'] for r in post)}; under 7 with no reason {sum(r['lead']<7 and not r['reason'] for r in post)}")
# filed vs published: who made it late
late = [r for r in rows if r["lead"] < 15 and not r["reason"] and r["filed_lead"] is not None]
print(f"short, no reason, with a filing time: {len(late)}; already under 15 days when filed: {sum(r['filed_lead']<15 for r in late)}")
print(f"short-notice meetings whose first notice mentions rescheduling: {sum(r['lead']<15 and r['moved'] for r in rows)}")
A = [r for r in rows if 2020 <= r["year"] <= 2026]
S = [r for r in A if r["lead"] < 15 and not r["reason"]]
first = [r for r in S if not r["moved"]]
print(f"\n2020-2026: {len(A)} meetings; under 15 days, no reason: {len(S)} = {len([r for r in first])} first notices + {len(S)-len(first)} moved meetings")
print(f"  of the {len(first)} first notices: exactly 14 days (one day short) {sum(r['lead']==14 for r in first)}; 7-13 days {sum(7<=r['lead']<=13 for r in first)}; "
      f"0-6 days {sum(0<=r['lead']<=6 for r in first)}; after the meeting {sum(r['lead']<0 for r in first)}")
print(f"  short notices that state a reason: {sum(r['lead']<15 and r['reason'] for r in A)}")
firstdoc = {}
for r in A:
    firstdoc.setdefault(r["notice"], []).append(r)
per_notice = sum(any(x["lead"] < 15 for x in v) and not v[0]["reason"] for v in firstdoc.values())
print(f"per notice: {per_notice} of {len(firstdoc)} first notices announce at least one meeting under 15 days with no reason")
H = dict(per_notice_short=per_notice, per_notice_total=len(firstdoc), meetings=len(A), lt15=sum(r["lead"] < 15 for r in A), lt15_noreason=len(S),
         lt15_reason=sum(r["lead"] < 15 and r["reason"] for r in A),
         d14=sum(r["lead"] == 14 for r in first), d7_13=sum(7 <= r["lead"] <= 13 for r in first),
         d0_6=sum(0 <= r["lead"] <= 6 for r in first), lt7_noreason=sum(r["lead"] < 7 for r in S),
         after_all=sum(r["lead"] < 0 for r in A), after_noreason=sum(r["lead"] < 0 for r in S),
         filed_known=len(late), filed_already_short=sum(r["filed_lead"] < 15 for r in late),
         post_gsa_meetings=len(post), post_gsa_lt15_noreason=sum(r["lead"] < 15 and not r["reason"] for r in post),
         post_gsa_lt7_noreason=sum(r["lead"] < 7 and not r["reason"] for r in post),
         post_gsa_lt15_reason=sum(r["lead"] < 15 and r["reason"] for r in post),
         notices=len(ac), followups=sum(n["followup"] for n in notices), cancelled=sum(v == "cancelled" for v in dropped.values()), moved_from=sum(v == "moved" for v in dropped.values()), cancelled_dates=len(cancelled), moved_dates=len(moved_from), overrides=len(OV["add"]), no_dates=len(no_dates),
         measured=str(MEASURED))
json.dump(dict(headline=H, by_year=res, meetings=len(rows), missing_text=missing_text, no_dates=no_dates), open("summary.json", "w"), indent=1)
