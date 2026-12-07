"""SM-032: download the CSV export (zip) of every Commons Register published since 1 Jul 2024, then build
data/union.json: one row per interest ID (categories 1.1, 2, 3, 5), latest version seen, plus the registers it appeared in.
Usage: python3 -I pull_csv.py data"""
import json, sys, os, time, zipfile, csv, io, urllib.request
OUT = sys.argv[1]; API = "https://interests-api.parliament.uk/api/v1"
UA = {"User-Agent": "second-measurements (markovianprotocol.com/measurements) research pull"}
def get(u):
    for i in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=300).read()
        except Exception as e: err = e; time.sleep(5 + 10 * i)
    raise err
regs = json.loads(get(f"{API}/Registers?Take=200"))["items"]
json.dump(regs, open(f"{OUT}/registers.json", "w"), indent=1)
os.makedirs(f"{OUT}/registers", exist_ok=True)
union = {}
for r in sorted(regs, key=lambda r: r["publishedDate"]):
    if r["type"] != "Commons" or r["publishedDate"] < "2024-07-01": continue
    fn = f"{OUT}/registers/register_{r['id']}_{r['publishedDate']}.zip"
    if not os.path.exists(fn):
        open(fn, "wb").write(get(f"{API}/Interests/csv?RegisterId={r['id']}")); time.sleep(1)
    z = zipfile.ZipFile(fn); n = 0
    for name in z.namelist():
        cat = name.split("Category_")[-1].removesuffix(".csv")
        if cat not in ("1.1", "2", "3", "5"): continue
        for row in csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8-sig")):
            n += 1; row["_cat"] = cat
            prev = union.get(row["ID"]); row["_seen_in"] = (prev["_seen_in"] if prev else []) + [r["publishedDate"]]
            union[row["ID"]] = row
    print(r["publishedDate"], r["id"], n, "union", len(union), flush=True)
json.dump(list(union.values()), open(f"{OUT}/union.json", "w"))
