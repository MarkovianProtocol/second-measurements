#!/usr/bin/env python3
"""deps.dev sometimes answers 200 with a failed or empty graph. Refetch every graph we read as 'no log4j-core' and flag those with an error or only one node;
for the flagged ones read the build file on Maven Central. Writes data/regraph.jsonl."""
import json, os, re, urllib.request, concurrent.futures as F
src = open("fetch.py").read(); exec(src[:src.index("N = names()")])
R = [json.loads(l) for l in open("data/rows.jsonl")]; T = [(r["n"], r["nowv"], r["st"]) for r in R if r["st"] == "removed"] + [(r["n"], r["oldv"], r["st"]) for r in R if r["st"] == "not affected at disclosure" and r.get("was") is None]
fn = "data/regraph.jsonl"; done = {json.loads(l)["n"] for l in open(fn)} if os.path.exists(fn) else set()
def chk(t):
    n, v, st = t; g = get(D + q(n) + "/versions/" + q(v) + ":dependencies"); o = dict(n=n, v=v, st=st)
    if g is None: return dict(o, flag="404")
    N = g.get("nodes") or []; has = any(x["versionKey"]["name"] == LC for x in N[1:])
    o.update(nodes=len(N), error=(g.get("error") or "")[:160], has=has)
    if o["error"] or len(N) <= 1:
        o["flag"] = "error" if o["error"] else "single"; a, b = n.split(":")
        try:
            t = urllib.request.urlopen(urllib.request.Request(f"https://repo1.maven.org/maven2/{a.replace('.', '/')}/{b}/{v}/{b}-{v}.pom", headers=UA), timeout=30).read().decode("utf-8", "replace")
            t = re.sub(r"<dependencyManagement>.*?</dependencyManagement>", "", re.sub(r"<!--.*?-->", "", t, flags=re.S), flags=re.S); X = re.findall(r"<dependency>.*?</dependency>", t, re.S)
            o["pom_deps"] = sum(not re.search(r"<scope>\s*test", x) for x in X); o["pom_log4j"] = [[(re.search(r"<version>\s*(.*?)\s*<", x) or [0, "managed"])[1], (re.search(r"<scope>\s*(.*?)\s*<", x) or [0, "compile"])[1]] for x in X if re.search(r"<artifactId>\s*log4j-core\s*<", x)]
        except Exception as e: o["pom_deps"] = "ERR " + str(e)[:40]
    return o
T = [t for t in T if t[0] not in done]; print("to check", len(T), flush=True)
with open(fn, "a") as f, F.ThreadPoolExecutor(8) as ex:
    for o in ex.map(chk, T): f.write(json.dumps(o) + "\n")
print("done")
