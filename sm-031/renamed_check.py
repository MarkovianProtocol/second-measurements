#!/usr/bin/env python3
"""For sampled no-result repositories that GitHub reports under a new name, ask the Scorecard API for a result under the new name.
Usage: renamed_check.py liveness.json OUT.json"""
import json, sys, urllib.request, urllib.error
d = json.load(open(sys.argv[1])); out = []
for old, v in d.items():
    if not v or v["nameWithOwner"].lower() == old.split("/", 1)[1].lower(): continue
    new = v["nameWithOwner"]
    try:
        with urllib.request.urlopen(urllib.request.Request(f"https://api.scorecard.dev/projects/github.com/{new}", headers={"User-Agent": "markovianprotocol.com research"}), timeout=30) as r:
            out.append((old, new, (json.load(r).get("date") or "")[:10]))
    except urllib.error.HTTPError as e:
        out.append((old, new, e.code))
json.dump(out, open(sys.argv[2], "w"), indent=0); print(len(out), "renamed;", sum(isinstance(x[2], str) for x in out), "with a result under the new name")
