"""For a random sample of hidden bugs listed more than 60 days ago: search chromium/chromium (GitHub mirror) commits naming the bug,
and record whether any is a revert. Usage: python3 -I revert_check.py hidden_over_30d.json data/revert_sample.json 60 20261207"""
import json, sys, random, subprocess, time
H = [r for r in json.load(open(sys.argv[1])) if r["age"] > 60 and not r["third_strict"]]
random.seed(int(sys.argv[4])); S = random.sample(H, min(int(sys.argv[3]), len(H)))
out = []
for r in S:
    q = f'repo:chromium/chromium "{r["bug"]}"'
    res = subprocess.run(["gh", "api", "-X", "GET", "search/commits", "-f", f"q={q}", "-f", "per_page=20", "--jq", "[.items[] | {sha: .sha[0:10], date: .commit.committer.date, title: (.commit.message | split(\"\\n\")[0])}]"], capture_output=True, text=True)
    try: commits = json.loads(res.stdout or "[]")
    except Exception: commits = [{"error": res.stderr[:200]}]
    reverts = [c for c in commits if c.get("title", "").lower().startswith(("revert", "reland")) ]
    out.append(dict(bug=r["bug"], severity=r["severity"], reporter=r["reporter"], first_post=r["first_post"], commits=commits, reverts_or_relands=reverts))
    time.sleep(2.5)
json.dump(out, open(sys.argv[2], "w"), indent=0)
n = len(out); nc = sum(1 for o in out if o["commits"] and "error" not in o["commits"][0]); rv = sum(1 for o in out if any(c["title"].lower().startswith("revert") for c in o["reverts_or_relands"]))
print("sample", n, "with commits naming the bug", nc, "with a revert", rv, "errors", sum(1 for o in out if o["commits"] and "error" in o["commits"][0]))
