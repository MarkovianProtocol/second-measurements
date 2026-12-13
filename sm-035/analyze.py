#!/usr/bin/env python3
"""Every number in the CERT/CC 45-day paper, from data/raw/ (saved by census.py). Offline; writes summary.json.
Clock: earliest vendor contact_date on the note -> datefirstpublished. The policy's clock starts at the initial report,
which is earlier and not public, so these day counts are lower bounds on CERT/CC's own clock."""
import re, json, os, glob, statistics, collections, datetime as dt
norm_cve = lambda c: re.sub(r"\s+", "-", re.sub(r"[\u2010-\u2015\u2212]", "-", c.strip())).upper()  # CERT data has "CVE-2024 20659" and "CVE-2025\u201114302"
H = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(H, "data", "raw")
P = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00")[:32]) if s else None
def load(p): return json.load(open(p)) if os.path.exists(p) else None
rows, skipped = [], collections.Counter()
for y in ("2024", "2025", "2026"):
    s = load(os.path.join(RAW, f"summary_{y}.json"))
    if not s: continue
    for i in [str(n).replace("VU#", "") for n in s["notes"]]:
        n = load(os.path.join(RAW, f"note_{i}.json")); v = load(os.path.join(RAW, f"vendors_{i}.json"))
        if not n or "_http" in n: skipped["note missing"] += 1; continue
        if (n.get("name") or "").startswith("Retraction"): skipped["retraction notice (corrects an earlier note)"] += 1; continue
        pub = P(n.get("datefirstpublished"))
        contacts = sorted(P(x["contact_date"]) for x in (v if isinstance(v, list) else []) if x.get("contact_date"))
        if not pub or not contacts: skipped["no vendor contact date"] += 1; continue
        cves = [norm_cve(c) for c in (n.get("cveids") or []) if norm_cve(c).startswith("CVE-")]
        cvepub = []
        for c in cves:
            r = load(os.path.join(RAW, f"cve_{c}.json"))
            d = (r or {}).get("cveMetadata", {}).get("datePublished")
            if d: cvepub.append(P(d if d.endswith("Z") or "+" in d[10:] else d + "+00:00"))
        first_cve = min(cvepub) if cvepub else None
        rows.append({"id": i, "year": y, "name": n.get("name"), "published": pub.isoformat(), "first_contact": contacts[0].isoformat(),
                     "days": (pub - contacts[0]).total_seconds() / 86400, "vendors": len(v), "vendors_contacted": len(contacts),
                     "cves": cves, "first_cve_published": first_cve.isoformat() if first_cve else None,
                     "cve_public_first": bool(first_cve and first_cve < pub - dt.timedelta(days=1))})
out = {"skipped": dict(skipped), "by_year": {}}
for y in ("2024", "2025", "2026", "all"):
    R = [r for r in rows if y == "all" or r["year"] == y]
    if not R: continue
    d = [r["days"] for r in R]
    late = [r for r in R if r["days"] > 45]
    out["by_year"][y] = {
        "notes": len(R), "over_45": len(late), "over_45_pct": round(100 * len(late) / len(R), 1),
        "over_90": sum(x > 90 for x in d), "over_180": sum(x > 180 for x in d), "median_days": round(statistics.median(d), 1),
        "max_days": round(max(d), 1),
        "late_single_vendor": sum(r["vendors"] == 1 for r in late),
        "late_with_cve_public_first": sum(r["cve_public_first"] for r in late),
        "late_first_public_word": sum(not r["cve_public_first"] for r in late),
        "buckets": {k: sum(lo < r["days"] <= hi for r in R) for k, (lo, hi) in {"<=45": (-1e9, 45), "46-60": (45, 60), "61-90": (60, 90), "91-180": (90, 180), ">180": (180, 1e9)}.items()}}
json.dump({"summary": out, "rows": rows}, open(os.path.join(H, "summary.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
for r in sorted(rows, key=lambda r: -r["days"])[:12]:
    print(f'{r["days"]:7.1f}  VU#{r["id"]}  vendors={r["vendors"]}  cve_first={r["cve_public_first"]}  {r["name"][:70]}')
