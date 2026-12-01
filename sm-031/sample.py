#!/usr/bin/env python3
"""OpenSSF Scorecard weekly-scan check: draw a random sample of the scan inventory (scorecard-infra projects.csv) and
read each repo's latest result date from the public REST API. Usage: sample.py SEED N OUT.jsonl"""
import csv, json, random, sys, time, urllib.request, concurrent.futures as cf, datetime as dt
seed, n, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
repos = [r["repo"] for r in csv.DictReader(open("data/projects.csv"))]
pick = random.Random(seed).sample(repos, n)
def one(repo):
    url = "https://api.securityscorecards.dev/projects/" + repo
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "markovianprotocol.com research"}), timeout=30) as r:
                d = json.load(r); return {"repo": repo, "status": 200, "date": d.get("date"), "commit": (d.get("repo") or {}).get("commit")}
        except urllib.error.HTTPError as e:
            if e.code == 404: return {"repo": repo, "status": 404}
            time.sleep(2 + 3 * i)
        except Exception:
            time.sleep(2 + 3 * i)
    return {"repo": repo, "status": "error"}
with cf.ThreadPoolExecutor(8) as ex, open(out, "w") as f:
    for row in ex.map(one, pick):
        row["read_at"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"); f.write(json.dumps(row) + "\n")
