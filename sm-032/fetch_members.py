"""Commons membership start date for every MP in data/items.json (members-api). Usage: python3 -I fetch_members.py data/items.json data/members.json"""
import json, sys, time, urllib.request, concurrent.futures as cf
ids = sorted({x["member"]["id"] for x in json.load(open(sys.argv[1]))})
UA = {"User-Agent": "second-measurements (markovianprotocol.com/measurements) research pull"}
def one(i):
    for k in range(4):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://members-api.parliament.uk/api/Members/{i}", headers=UA), timeout=60))["value"]
            m = d.get("latestHouseMembership") or {}
            return dict(id=i, name=d.get("nameDisplayAs"), party=(d.get("latestParty") or {}).get("name"), house=m.get("house"),
                        start=m.get("membershipStartDate"), end=m.get("membershipEndDate"), constituency=m.get("membershipFrom"))
        except Exception as e: err = str(e); time.sleep(3 + 5 * k)
    return dict(id=i, error=err)
with cf.ThreadPoolExecutor(6) as ex: out = list(ex.map(one, ids))
json.dump(out, open(sys.argv[2], "w"), indent=0); print(len(out), sum("error" in o for o in out))
