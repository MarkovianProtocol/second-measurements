"""All Chrome Releases blog posts from 1 Jan 2026 (Blogger JSON feed, paged). Usage: python3 -I fetch_releases.py data/posts_2026.json"""
import json, sys, time, urllib.request
out, start = [], 1
while True:
    u = f"https://chromereleases.googleblog.com/feeds/posts/default?alt=json&max-results=150&start-index={start}&published-min=2026-01-01T00:00:00Z"
    d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "second-measurements research (markovianprotocol.com/measurements)"}), timeout=60))
    e = d["feed"].get("entry", [])
    if not e: break
    out += [{"id": x["id"]["$t"], "title": x["title"]["$t"], "published": x["published"]["$t"], "updated": x["updated"]["$t"],
             "url": next((l["href"] for l in x["link"] if l["rel"] == "alternate"), None), "html": x["content"]["$t"]} for x in e]
    start += len(e); time.sleep(1)
json.dump(out, open(sys.argv[1], "w")); print(len(out), min(p["published"] for p in out), max(p["published"] for p in out))
