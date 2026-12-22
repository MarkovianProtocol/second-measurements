#!/usr/bin/env python3
"""Build site/measurements/sm-038.html from body.html with the head, nav and footer of sm-026.html (house template)."""
import re, html
SITE = "../../site/measurements/"  # run from ~/second-measurements/binance-por/sm038
T = open(SITE + "sm-026.html").read(); body = open("body.html").read()
title = html.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1>(.*?)</h1>", body, re.S).group(1)))
plain = html.unescape(re.sub(r"<[^>]+>", "", re.search(r'<p class="plain">(.*?)</p>', body, re.S).group(1)))
esc = lambda x: html.escape(x, quote=True)
head = T[:T.find("</head>")].replace("sm-026", "sm-038")
head = re.sub(r"<title>.*?</title>", f"<title>SM-038 {esc(title)} — Markovian Protocol</title>", head, flags=re.S)
for prop in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
    head = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda m: m.group(1) + esc(plain), head)
for prop in ('property="og:title"', 'name="twitter:title"'):
    head = re.sub(r'(<meta ' + prop + r' content=")[^"]*', lambda m: m.group(1) + esc("SM-038 " + title), head)
head = re.sub(r'(<meta name="citation_doi" content=")[^"]*', r'\1', head)
nav = T[T.find("</head>"):T.find('<main class="paper">')]; foot = T[T.find("<footer>"):]
out = head + nav + body + "\n" + foot; open(SITE + "sm-038.html", "w").write(out); print("wrote sm-038.html", len(out))
