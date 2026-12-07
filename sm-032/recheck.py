"""SM-032 monthly recheck: fetch any new register editions, recount, read the note for late entries only, add a row to sm-032.html.
Usage: python3 -I recheck.py <sm-032 folder> <sm-032.html> [--apply]   (dry run by default)"""
import json, os, subprocess, sys, re, datetime as dt
F, PAGE, APPLY = sys.argv[1], sys.argv[2], "--apply" in sys.argv
run = lambda *a: subprocess.run([sys.executable, "-I", *a], cwd=F, check=True, capture_output=True, text=True).stdout
run("pull_csv.py", "data"); run("to_items.py", "data/union.json", "data/items.json")
run("fetch_members.py", "data/items.json", "data/members.json"); run("fetch_history.py", "data/members.json", "data/history.json")
res = json.loads(run("analyze.py", "data/items.json", "ReceivedDate"))
late = json.load(open(os.path.join(F, "late_ReceivedDate.json")))
# read the note for every late entry without one on file (new late entries, and notes added since an earlier read)
have = {}
for l in open(os.path.join(F, "data/flags.jsonl")):
    r = json.loads(l); have[r["id"]] = r
todo = [{"id": x["id"], "category": {"number": x["cat"]}, "registrationDate": x["registered"]} for x in late if not have.get(x["id"], {}).get("rectified")]
stamp = dt.date.today().isoformat(); out = f"data/flags_refresh_{stamp}.jsonl"
json.dump(todo, open(os.path.join(F, "data/_todo.json"), "w")); run("fetch_flags.py", "data/_todo.json", out)
for l in open(os.path.join(F, out)):
    r = json.loads(l)
    if "error" not in r: have[r["id"]] = r
noted = sum(bool(have.get(x["id"], {}).get("rectified")) for x in late)
a = res["all"]; reg = dt.date.fromisoformat(res["last_register"]).strftime("%-d %b %Y")
row = f'<tr><td>{reg}</td><td class="n">{a["entries"]:,}</td><td class="n">{a["late"]:,} ({a["late_pct"]}%)</td><td class="n">{noted}</td></tr>'
s = open(PAGE).read()
if reg in s[s.index("<!--recount-->"):s.index("<!--/recount-->")]: print("row for", reg, "already there"); sys.exit(0)
new = s.replace("<!--/recount-->", row + "\n<!--/recount-->")
print(row)
if APPLY: open(PAGE, "w").write(new); print("written")
