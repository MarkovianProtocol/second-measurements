"""Fetch /Interests/{id} JSON for every in-window entry (rectified flag, rectifiedDetails, party). Resumable.
Usage: python3 -I fetch_flags.py data/items.json data/flags.jsonl"""
import json, sys, os, time, urllib.request, concurrent.futures as cf, datetime as dt
items, out = json.load(open(sys.argv[1])), sys.argv[2]
done = {json.loads(l)["id"] for l in open(out)} if os.path.exists(out) else set()
ids = [x["id"] for x in items if x["category"]["number"] in ("1.1", "2", "3", "5") and x["registrationDate"] >= "2024-08-05" and x["id"] not in done]
UA = {"User-Agent": "second-measurements (markovianprotocol.com/measurements) research pull"}
def one(i):
    for k in range(4):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://interests-api.parliament.uk/api/v1/Interests/{i}", headers=UA), timeout=120))
            return dict(id=i, rectified=d.get("rectified"), rectifiedDetails=d.get("rectifiedDetails"), party=d["member"].get("party"),
                        registrationDate=d.get("registrationDate"), read_at=dt.datetime.utcnow().isoformat() + "Z")
        except Exception as e: err = str(e); time.sleep(5 + 10 * k)
    return dict(id=i, error=err)
with open(out, "a") as f, cf.ThreadPoolExecutor(4) as ex:
    for n, r in enumerate(ex.map(one, ids)):
        f.write(json.dumps(r) + "\n"); f.flush()
        if n % 200 == 0: print(n, len(ids), flush=True)
