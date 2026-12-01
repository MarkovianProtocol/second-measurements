#!/usr/bin/env python3
"""Build site/measurements/sm-030.html from body.html + summary.json, with the head, nav and footer of sm-026.html (house template)."""
import re, html, json, datetime as dt
SITE = "../site/measurements/"
T = open(SITE + "sm-026.html").read()
body = open("body.html").read()
s = json.load(open("summary.json")); H = dict(s["headline"])
m = dt.date.fromisoformat(H["measured"])
H["measured_short"] = m.strftime("%-d %b %Y"); H["measured_long"] = m.strftime("%-d %B %Y")
by = s["by_year"]
H["per_notice_pct"] = round(100 * H["per_notice_short"] / H["per_notice_total"])
H["pct_2026"] = round(100 * by["2026"]["lt15_no_reason"] / by["2026"]["meetings"])
f = lambda n: f"{n:,}" if isinstance(n, int) else str(n)
for k, v in H.items():
    body = body.replace("{{" + k + "}}", f(v))
rows = [f'<tr><td>{y}{" (to " + H["measured_short"] + ")" if y == str(m.year) else ""}</td><td class="n">{v["meetings"]}</td><td class="n">{v["lt15"]}</td>'
        f'<td class="n">{v["lt15_no_reason"]} ({round(100*v["lt15_no_reason"]/v["meetings"])}%)</td><td class="n">{v["lt7_no_reason"]}</td><td class="n">{v["after"]}</td></tr>' for y, v in by.items()]
tot = {k: sum(v[k] for v in by.values()) for k in ("meetings", "lt15", "lt15_no_reason", "lt7_no_reason", "after")}
rows.append(f'<tr><td><b>All</b></td><td class="n"><b>{tot["meetings"]:,}</b></td><td class="n"><b>{tot["lt15"]}</b></td><td class="n"><b>{tot["lt15_no_reason"]} ({round(100*tot["lt15_no_reason"]/tot["meetings"])}%)</b></td><td class="n"><b>{tot["lt7_no_reason"]}</b></td><td class="n"><b>{tot["after"]}</b></td></tr>')
body = body.replace("<!--BYYEAR-->", "\n".join(rows))
left = re.findall(r"\{\{\w+\}\}", body)
assert not left, left
assert "<!--" not in body.replace("<!--glance-->", "").replace("<!--/glance-->", "").replace("<!--recount-->", "").replace("<!--/recount-->", "")
title = html.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1>(.*?)</h1>", body, re.S).group(1)))
plain = html.unescape(re.sub(r"<[^>]+>", "", re.search(r'<p class="plain">(.*?)</p>', body, re.S).group(1)))
esc = lambda x: html.escape(x, quote=True)
head = T[:T.find("</head>")].replace("sm-026", "sm-030")
head = re.sub(r"<title>.*?</title>", f"<title>SM-030 {esc(title)} — Markovian Protocol</title>", head, flags=re.S)
for prop in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
    head = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda mm: mm.group(1) + esc(plain), head)
for prop in ('property="og:title"', 'name="twitter:title"'):
    head = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda mm: mm.group(1) + esc("SM-030 " + title), head)
head = re.sub(r'(<meta name="citation_doi" content=")[^"]*', r'\1', head)
nav = T[T.find("</head>"):T.find('<main class="paper">')]
foot = T[T.find("<footer>"):]
open(SITE + "sm-030.html", "w").write(head + nav + body + "\n" + foot)
print("wrote sm-030.html")
