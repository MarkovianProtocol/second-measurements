#!/usr/bin/env python3
"""Read the latest Scorecard result date for EVERY repository in the weekly-scan inventory (scorecard-infra projects.csv)
from the public REST API, throttled to RATE requests/second (the API is metered per request; the operator is a non-profit).
Resumable: skips repos already in OUT. Usage: pull_all.py projects.csv OUT.jsonl [RATE]"""
import csv, json, sys, time, threading, urllib.request, urllib.error, concurrent.futures as cf, datetime as dt
inv, out = sys.argv[1], sys.argv[2]; RATE = float(sys.argv[3]) if len(sys.argv) > 3 else 15
done = set()
try:
    for l in open(out):
        try: done.add(json.loads(l)["repo"])
        except Exception: pass
except FileNotFoundError: pass
repos = [r["repo"] for r in csv.DictReader(open(inv)) if r["repo"] not in done]
print(f"{len(done)} done, {len(repos)} to go at {RATE}/s", flush=True)
lock = threading.Lock(); nxt = [time.monotonic()]
def slot():
    with lock:
        t = max(nxt[0], time.monotonic()); nxt[0] = t + 1 / RATE
    time.sleep(max(0, t - time.monotonic()))
def one(repo):
    url = "https://api.securityscorecards.dev/projects/" + repo
    for i in range(4):
        slot()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "markovianprotocol.com research (throttled, contact hello@markovianprotocol.com)"}), timeout=30) as r:
                d = json.load(r); res = {"repo": repo, "status": 200, "date": d.get("date"), "commit": (d.get("repo") or {}).get("commit")}; break
        except urllib.error.HTTPError as e:
            if e.code == 404: res = {"repo": repo, "status": 404}; break
            res = {"repo": repo, "status": e.code}; time.sleep(5 * (i + 1))
        except Exception as e:
            res = {"repo": repo, "status": "error", "err": str(e)[:80]}; time.sleep(5 * (i + 1))
    res["read_at"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return res
# Bounded window: ex.map queued all 1.3M jobs at once and the OOM killer took the 21 Nov run at 2.9 GB.
with cf.ThreadPoolExecutor(12) as ex, open(out, "a") as f:
    it = iter(repos); pend = set(); k = 0
    for r in it:
        pend.add(ex.submit(one, r))
        if len(pend) >= 240:
            fin, pend = cf.wait(pend, return_when=cf.FIRST_COMPLETED)
            for fu in fin:
                row = fu.result(); f.write(json.dumps(row) + "\n"); k += 1
                if k % 20000 == 0: f.flush(); print(k, row["read_at"], flush=True)
    for fu in cf.as_completed(pend):
        row = fu.result(); f.write(json.dumps(row) + "\n"); k += 1
print("done", flush=True)
