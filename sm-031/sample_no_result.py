#!/usr/bin/env python3
"""Draw the 600 repositories with no result whose existence on GitHub we checked: every status-404 row of the full read, in
file order, then random.Random(20261123).sample(rows, 600). Usage: sample_no_result.py PULL.jsonl OUT.jsonl"""
import json, random, sys
rows = [json.loads(l) for l in open(sys.argv[1]) if json.loads(l)["status"] == 404]
open(sys.argv[2], "w").write("".join(json.dumps(x) + "\n" for x in random.Random(20261123).sample(rows, 600)))
print(len(rows), "no-result rows; 600 drawn")
