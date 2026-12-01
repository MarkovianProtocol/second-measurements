#!/usr/bin/env python3
"""Re-read the sampled no-result repositories from the public API after a later run. Usage: reread_no_result.py SAMPLE.jsonl OUT.jsonl"""
import json, sys, time, urllib.request, urllib.error, datetime
out = open(sys.argv[2], "w")
for line in open(sys.argv[1]):
    repo = json.loads(line)["repo"]
    try:
        with urllib.request.urlopen(urllib.request.Request(f"https://api.securityscorecards.dev/projects/{repo}", headers={"User-Agent": "markovianprotocol.com research"}), timeout=30) as r:
            st, dt = 200, (json.load(r).get("date") or "")
    except urllib.error.HTTPError as e: st, dt = e.code, ""
    except Exception as e: st, dt = "error", str(e)[:80]
    out.write(json.dumps({"repo": repo, "status": st, "date": dt, "read_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}) + "\n"); out.flush()
    time.sleep(0.07)
