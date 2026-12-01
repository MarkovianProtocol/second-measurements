#!/usr/bin/env python3
"""SM-030 monthly recount: refresh the Federal Register pull (fetch.py fetches only notice texts it doesn't have), rerun analyze.py,
and add one row to the recount table on the page (between <!--recount--> and <!--/recount-->).
Usage: recount.py WORKDIR PAGE   (WORKDIR holds fetch.py, analyze.py, overrides.json and data/)"""
import datetime as dt, json, os, subprocess, sys
W, PAGE = sys.argv[1:3]
today = dt.datetime.now(dt.timezone.utc)
subprocess.run([sys.executable, "-I", "fetch.py"], cwd=W, check=True)
open(os.path.join(W, "data/retrieved_at.txt"), "w").write(today.strftime("%Y-%m-%dT%H:%M:%SZ\n"))
subprocess.run([sys.executable, "-I", "analyze.py"], cwd=W, check=True, stdout=open(os.path.join(W, f"output_{today:%Y-%m-%d}.txt"), "w"))
h = json.load(open(os.path.join(W, "summary.json")))["headline"]
label = today.strftime("%-d %b %Y")
row = (f'<tr><td>{label}</td><td class="n">{h["post_gsa_meetings"]}</td><td class="n">{h["post_gsa_lt15_noreason"]}</td>'
       f'<td class="n">{h["post_gsa_lt7_noreason"]}</td></tr>')
p = open(PAGE, encoding="utf-8").read()
a, b = p.index("<!--recount-->"), p.index("<!--/recount-->")
if today.strftime("%b %Y") in p[a:b]:
    print(today.date(), "row for this month already present"); sys.exit(0)
p = p[:b] + row + "\n" + p[b:]
open(PAGE, "w", encoding="utf-8").write(p)
print(today.date(), "recount row added:", h["post_gsa_meetings"], h["post_gsa_lt15_noreason"], h["post_gsa_lt7_noreason"])
