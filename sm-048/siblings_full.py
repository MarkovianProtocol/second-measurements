#!/usr/bin/env python3
"""Is the ecosyste.ms list missing packages? Take random Maven Central groups from our exposed set, list every artifact folder Central serves under each group,
and ask deps.dev (same test as fetch.py) about the ones NOT on the list. A direct, affected one is a package the list missed."""
import json, random, re, urllib.request, concurrent.futures as F
src = open("fetch.py").read(); exec(src[:src.index("N = names()")])   # shares the lookup in fetch.py
R = [json.loads(l) for l in open("data/rows.jsonl")]; L = {r["n"] for r in R}; A = [r for r in R if r["st"] in ("STILL", "updated", "removed")]
random.seed(20270102); G = random.sample(sorted({r["n"].split(":")[0] for r in A}), 120)
def ls(g):
    try: t = urllib.request.urlopen(urllib.request.Request("https://repo1.maven.org/maven2/" + g.replace(".", "/") + "/", headers=UA), timeout=30).read().decode()
    except Exception: return []
    return [f"{g}:{a}" for a in re.findall(r'href="([^"/]+)/"', t) if a != ".."]
with F.ThreadPoolExecutor(8) as p: arts = {n for x in p.map(ls, G) for n in x}
off = sorted(arts - L); random.shuffle(off); pick = off; inl = [r for r in A if r["n"].split(":")[0] in G]
print("groups", len(G), "artifacts", len(arts), "off the list", len(off), "testing", len(pick), "| exposed on list in these groups", len(inl), "direct", sum(r["relation"] == "DIRECT" for r in inl), flush=True)
def t(n):
    try: return one(n)
    except Exception as e: return dict(n=n, st="ERR " + str(e)[:60])
with F.ThreadPoolExecutor(8) as p: O = list(p.map(t, pick))
json.dump(dict(groups=G, off=len(off), tested=O), open("data/siblings_full.json", "w"))
import collections; print(collections.Counter((r["st"], r.get("relation")) for r in O)); print([(r["n"], r["was"], r["oldv"]) for r in O if r.get("relation") == "DIRECT"][:12])
