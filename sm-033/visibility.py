"""Anonymous visibility of each bug: issues.chromium.org/action/issues/<id> answers 200 when public, 403 when restricted.
Resumable. Usage: python3 -I visibility.py data/fixes_2026.json data/visibility_<date>.jsonl"""
import json, sys, os, time, urllib.request, urllib.error, concurrent.futures as cf, datetime as dt
fixes, out = json.load(open(sys.argv[1])), sys.argv[2]
done = {json.loads(l)["bug"] for l in open(out)} if os.path.exists(out) else set()
UA = {"User-Agent": "second-measurements research (markovianprotocol.com/measurements)"}
def one(b):
    for k in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(f"https://issues.chromium.org/action/issues/{b}", headers=UA), timeout=60); code = r.status
        except urllib.error.HTTPError as e: code = e.code
        except Exception as e: code = None; time.sleep(5 + 10 * k); continue
        if code in (200, 403, 404): break
        time.sleep(5 + 10 * k)
    time.sleep(1)
    return dict(bug=b, http=code, read_at=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"))
todo = [f["bug"] for f in fixes if f["bug"] not in done]
with open(out, "a") as f, cf.ThreadPoolExecutor(3) as ex:
    for n, r in enumerate(ex.map(one, todo)):
        f.write(json.dumps(r) + "\n"); f.flush()
        if n % 500 == 0: print(n, len(todo), flush=True)
