#!/usr/bin/env python3
"""Census of CERT/CC vulnerability notes, 2024-2026: days from the earliest vendor contact date to first publication.
Saves every API response under data/raw/ so analyze.py runs offline. Sources:
  https://kb.cert.org/vuls/api/<year>/summary/   list of notes first published that year
  https://kb.cert.org/vuls/api/<id>/             note (datefirstpublished, cveids)
  https://kb.cert.org/vuls/api/<id>/vendors/     vendors with contact_date
  https://cveawg.mitre.org/api/cve/<CVE-ID>      CVE record (cveMetadata.datePublished)
Rerunnable: files already saved are not fetched again."""
import re, json, os, sys, time, urllib.request
norm_cve = lambda c: re.sub(r"\s+", "-", re.sub(r"[\u2010-\u2015\u2212]", "-", c.strip())).upper()  # CERT data has "CVE-2024 20659" and "CVE-2025\u201114302"
H = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(H, "data", "raw"); os.makedirs(RAW, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (second-measurements census)"}
def get(url, path):
    if os.path.exists(path): return json.load(open(path))
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r: d = json.load(r)
            json.dump(d, open(path, "w")); time.sleep(0.4); return d
        except urllib.error.HTTPError as e:
            if e.code == 404: json.dump({"_http": 404}, open(path, "w")); return {"_http": 404}
            err = str(e)
        except Exception as e: err = str(e)
        time.sleep(3 * (i + 1))
    print("FAILED", url, err, flush=True); return None
years = sys.argv[1:] or ["2024", "2025", "2026"]
for y in years:
    sp = os.path.join(RAW, f"summary_{y}.json")
    if os.environ.get("REFRESH") and os.path.exists(sp): os.remove(sp)   # REFRESH=1 for the monthly recheck: new notes appear in the year list
    s = get(f"https://kb.cert.org/vuls/api/{y}/summary/", sp)
    ids = [str(n).replace("VU#", "") for n in s["notes"]]
    print(y, len(ids), "notes", flush=True)
    for k, i in enumerate(ids):
        n = get(f"https://kb.cert.org/vuls/api/{i}/", os.path.join(RAW, f"note_{i}.json"))
        get(f"https://kb.cert.org/vuls/api/{i}/vendors/", os.path.join(RAW, f"vendors_{i}.json"))
        for c in (n or {}).get("cveids") or []:
            c = norm_cve(c)
            if c.upper().startswith("CVE-"): get(f"https://cveawg.mitre.org/api/cve/{c}", os.path.join(RAW, f"cve_{c}.json"))
        if k % 25 == 0: print(" ", y, k, flush=True)
print("done", flush=True)
