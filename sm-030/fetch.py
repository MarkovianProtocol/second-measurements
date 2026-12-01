#!/usr/bin/env python3
"""Fetch every U.S. Commission on Civil Rights document in the Federal Register, 2020 to date, plus the full text
of each advisory-committee notice. Federal Register API (no key). Writes data/fr_docs.json and data/txt/<doc>.txt.
Re-running skips texts already saved."""
import json, os, sys, time, urllib.request, concurrent.futures as cf
API = "https://www.federalregister.gov/api/v1/documents.json"
F = "document_number,title,type,publication_date,raw_text_url,html_url,public_inspection_pdf_url,pdf_url"
def get(url, tries=4):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "markovianprotocol.com research"}), timeout=60).read()
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(2 + 3 * i)
docs = []
for y in range(2020, 2027):
    page = 1
    while True:
        q = (f"{API}?conditions[agencies][]=civil-rights-commission&conditions[publication_date][year]={y}"
             f"&per_page=100&page={page}&order=oldest&" + "&".join("fields[]=" + f for f in F.split(",")))
        d = json.loads(get(q))
        docs += d.get("results", [])
        if page >= d.get("total_pages", 1): break
        page += 1
    print(y, sum(1 for x in docs if x["publication_date"][:4] == str(y)), file=sys.stderr)
json.dump(docs, open("data/fr_docs.json", "w"), indent=0)
ac = [x for x in docs if "advisory committee" in x["title"].lower() and x.get("raw_text_url")]
todo = [x for x in ac if not os.path.exists(f"data/txt/{x['document_number']}.txt")]
print(f"{len(docs)} docs; {len(ac)} advisory-committee notices; fetching {len(todo)} texts", file=sys.stderr)
def one(x):
    open(f"data/txt/{x['document_number']}.txt", "wb").write(get(x["raw_text_url"]))
with cf.ThreadPoolExecutor(1) as ex:
    for i, _ in enumerate(ex.map(one, todo)):
        if i % 100 == 0: print(i, file=sys.stderr)
print("done", file=sys.stderr)
