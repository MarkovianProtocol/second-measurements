#!/usr/bin/env python3
"""Do the repositories Scorecard has no result for (404) still exist on GitHub? GraphQL via `gh`, 50 repos per query.
Usage: liveness.py SAMPLE.jsonl OUT.json"""
import json, subprocess, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
miss = [r["repo"] for r in rows if r["status"] == 404 and r["repo"].startswith("github.com/")]
res = {}
for i in range(0, len(miss), 50):
    chunk = miss[i:i + 50]; parts = []
    for k, repo in enumerate(chunk):
        _, owner, name = repo.split("/", 2)
        parts.append(f'r{k}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) {{ nameWithOwner isArchived isFork isPrivate pushedAt stargazerCount }}')
    q = "query { " + " ".join(parts) + " }"
    out = subprocess.run(["gh", "api", "graphql", "-f", f"query={q}"], capture_output=True, text=True)
    data = (json.loads(out.stdout or "{}").get("data") or {})
    for k, repo in enumerate(chunk):
        res[repo] = data.get(f"r{k}")
json.dump(res, open(sys.argv[2], "w"), indent=0)
alive = [v for v in res.values() if v]; gone = sum(v is None for v in res.values())
renamed = sum(1 for r, v in res.items() if v and v["nameWithOwner"].lower() != r.split("/", 1)[1].lower())
print(f"404 repos checked: {len(res)}; exist on GitHub: {len(alive)}; not found (deleted or private): {gone}; renamed: {renamed}; "
      f"archived: {sum(v['isArchived'] for v in alive)}; pushed since 2026-01-01: {sum((v['pushedAt'] or '') >= '2026-01-01' for v in alive)}; "
      f"100+ stars: {sum(v['stargazerCount'] >= 100 for v in alive)}")
