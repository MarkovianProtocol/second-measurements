#!/usr/bin/env python3
"""For sampled no-result repositories whose GitHub name differs from the list only in letter case, ask the Scorecard API for a
result under both spellings. Usage: case_check.py liveness.json OUT.json"""
import json, sys, time, urllib.request, urllib.error
d = json.load(open(sys.argv[1])); out = []
def get(name):
    try:
        with urllib.request.urlopen(urllib.request.Request(f"https://api.scorecard.dev/projects/github.com/{name}", headers={"User-Agent": "markovianprotocol.com research"}), timeout=30) as r:
            return (json.load(r).get("date") or "")[:10]
    except urllib.error.HTTPError as e: return e.code
for old, v in d.items():
    if not v: continue
    listed, real = old.split("/", 1)[1], v["nameWithOwner"]
    if real != listed and real.lower() == listed.lower():
        out.append({"list": listed, "github": real, "as_listed": get(listed), "as_github": get(real)}); time.sleep(0.1)
json.dump(out, open(sys.argv[2], "w"), indent=0)
print(len(out), "differ only in case;", sum(isinstance(x["as_github"], str) for x in out), "have a result under GitHub's spelling")
