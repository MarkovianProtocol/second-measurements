#!/usr/bin/env python3
"""SM-035 monthly recheck: refetch CERT/CC's note lists for this year and last (REFRESH), count every note since 2024 the same
way as the paper (earliest vendor contact -> datefirstpublished; retraction notices and notes with no vendor contact date left
out), and add a row to the recount table on sm-035.html.
Usage: python3 -I recheck.py <folder with census.py and data/raw> <sm-035.html> [--apply]   (dry run by default)"""
import json, os, re, sys, subprocess, statistics, datetime as dt
F, PAGE, APPLY = sys.argv[1], sys.argv[2], "--apply" in sys.argv
now = dt.datetime.now(dt.timezone.utc); years = [str(y) for y in range(2024, now.year + 1)]
subprocess.run([sys.executable, "-I", "census.py", str(now.year - 1), str(now.year)], cwd=F, check=True,
               env={**os.environ, "REFRESH": "1"}, capture_output=True)
RAW = os.path.join(F, "data", "raw"); load = lambda p: json.load(open(p)) if os.path.exists(p) else None
P = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00")[:32])
rows = []
for y in years:
    s = load(os.path.join(RAW, f"summary_{y}.json"))
    for i in ([str(n).replace("VU#", "") for n in s["notes"]] if s else []):
        n = load(os.path.join(RAW, f"note_{i}.json")); v = load(os.path.join(RAW, f"vendors_{i}.json"))
        if not n or "_http" in n or (n.get("name") or "").startswith("Retraction"): continue
        c = sorted(P(x["contact_date"]) for x in (v if isinstance(v, list) else []) if x.get("contact_date"))
        if not c or not n.get("datefirstpublished"): continue
        pub = P(n["datefirstpublished"]); rows.append((pub, (pub - c[0]).total_seconds() / 86400))
late = sum(d > 45 for _, d in rows); last = [d for p, d in rows if p >= now - dt.timedelta(days=365)]
read = now.strftime("%-d %b %Y")
row = (f'<tr><td>{read}</td><td class="n">{len(rows)}</td><td class="n">{late} ({100*late/len(rows):.1f}%)</td>'
       f'<td class="n">{len(last)}</td><td class="n">{sum(d > 45 for d in last)}</td><td class="n">{round(statistics.median(last))}</td></tr>')
s = open(PAGE).read()
if read in s[s.index("<!--recount-->"):s.index("<!--/recount-->")]: print("row for", read, "already there"); sys.exit(0)
print(row)
if APPLY: open(PAGE, "w").write(s.replace("<!--/recount-->", row + "\n<!--/recount-->")); print("written")
