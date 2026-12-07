"""Commons membership history for every MP in data/members.json (members-api /Members/History). Usage: python3 -I fetch_history.py data/members.json data/history.json"""
import json, sys, time, urllib.request
ids = [m["id"] for m in json.load(open(sys.argv[1]))]; out = {}
UA = {"User-Agent": "second-measurements (markovianprotocol.com/measurements) research pull"}
for i in range(0, len(ids), 20):
    q = "&".join(f"ids={x}" for x in ids[i:i + 20])
    for k in range(4):
        try: d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://members-api.parliament.uk/api/Members/History?{q}", headers=UA), timeout=60)); break
        except Exception: time.sleep(3 + 5 * k)
    for m in d: out[m["value"]["id"]] = [h for h in m["value"]["houseMembershipHistory"] if h["house"] == 1]
    time.sleep(0.5)
json.dump(out, open(sys.argv[2], "w"), indent=0); print(len(out))
