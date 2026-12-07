"""SM-033 daily re-read: visibility of the 547 bugs hidden on 7 Dec 2026; appends a row to the page's recount table.
Usage: python3 -I reread.py <sm-033 folder> <sm-033.html> [--apply]"""
import json, os, sys, time, urllib.request, urllib.error, datetime as dt
F, PAGE, APPLY = sys.argv[1], sys.argv[2], "--apply" in sys.argv
base = json.load(open(os.path.join(F, "hidden_over_60d_20261207.json")))
UA = {"User-Agent": "second-measurements research (markovianprotocol.com/measurements)"}
def code(b):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(f"https://issues.chromium.org/action/issues/{b}", headers=UA), timeout=60).status
        except urllib.error.HTTPError as e:
            if e.code in (403, 404): return e.code
        except Exception: pass
        time.sleep(5 + 10 * k)
    return None
today = dt.datetime.now(dt.timezone.utc).date()
res = []
for r in base:
    res.append(dict(bug=r["bug"], severity=r["severity"], first_post=r["first_post"], http=code(r["bug"]))); time.sleep(1)
os.makedirs(os.path.join(F, "data", "reread"), exist_ok=True)
json.dump(res, open(os.path.join(F, "data", "reread", f"{today}.json"), "w"), indent=0)
hidden = sum(1 for x in res if x["http"] == 403); unk = sum(1 for x in res if x["http"] not in (200, 403))
low = sum(1 for x in res if x["http"] == 403 and x["severity"] == "Low" and x["first_post"] >= "2026-06-30")
row = f'<tr><td>{today.strftime("%-d %b %Y")}</td><td class="n">{hidden}</td><td class="n">{low}</td></tr>'
print(row, "unreadable", unk)
s = open(PAGE).read(); seg = s[s.index("<!--recount-->"):s.index("<!--/recount-->")]
if today.strftime("%-d %b %Y") in seg or unk: print("not written (already there, or unreadable answers)"); sys.exit(0)
if APPLY: open(PAGE, "w").write(s.replace("<!--/recount-->", row + "\n<!--/recount-->")); print("written")
