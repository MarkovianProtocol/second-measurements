#!/usr/bin/env python3
"""Ask both API hosts (api.securityscorecards.dev, read by the full pull; api.scorecard.dev, named in the README) about the same
repositories and compare status and result date. Usage: compare_hosts.py SAMPLE.jsonl N SEED OUT.json"""
import json, random, sys, urllib.request, urllib.error
rows = [json.loads(l) for l in open(sys.argv[1])]; random.Random(int(sys.argv[3])).shuffle(rows)
def get(host, repo):
    try:
        with urllib.request.urlopen(urllib.request.Request(f"https://{host}/projects/{repo}", headers={"User-Agent": "markovianprotocol.com research"}), timeout=30) as r:
            return [200, json.load(r).get("date")]
    except urllib.error.HTTPError as e: return [e.code, None]
out = [{"repo": x["repo"], "securityscorecards.dev": get("api.securityscorecards.dev", x["repo"]), "scorecard.dev": get("api.scorecard.dev", x["repo"])} for x in rows[:int(sys.argv[2])]]
json.dump(out, open(sys.argv[4], "w"), indent=0); print(len(out), "repos;", sum(o["securityscorecards.dev"] == o["scorecard.dev"] for o in out), "identical")
