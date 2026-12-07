"""Convert data/union.json (CSV rows) to the API item shape analyze.py reads. Usage: python3 -I to_items.py data/union.json data/items.json"""
import json, sys
SKIP = {"ID", "Summary", "Parent Interest ID", "Registered", "Published", "Category", "MNIS ID", "Member", "Link", "_cat", "_seen_in"}
# earliest registration date each ID shows across all editions (a date can move when an entry is updated)
import zipfile, csv, io, glob, os
first = {}
for fn in glob.glob(os.path.join(os.path.dirname(sys.argv[1]), "registers", "*.zip")):
    z = zipfile.ZipFile(fn)
    for n in z.namelist():
        for row in csv.DictReader(io.TextIOWrapper(z.open(n), encoding="utf-8-sig")):
            if row.get("Registered") and (row["ID"] not in first or row["Registered"] < first[row["ID"]]): first[row["ID"]] = row["Registered"]
out = []
for r in json.load(open(sys.argv[1])):
    f = []
    for k, v in r.items():
        if k in SKIP or k.startswith("Updated"): continue
        val = {"True": True, "False": False, "": None}.get(v, v)
        f.append({"name": k, "value": val})
    out.append({"id": int(r["ID"]), "summary": r["Summary"], "parentInterestId": r["Parent Interest ID"] or None,
                "registrationDate": first.get(r["ID"], r["Registered"]), "registrationDateLatest": r["Registered"], "publishedDate": r["Published"],
                "updatedDates": [r[k] for k in r if k.startswith("Updated") and r[k]],
                "category": {"number": r["_cat"], "type": "Commons"}, "member": {"id": int(r["MNIS ID"]), "nameDisplayAs": r["Member"]},
                "fields": f, "rectified": None, "seen_in": r["_seen_in"]})
json.dump(out, open(sys.argv[2], "w")); print(len(out))
