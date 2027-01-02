#!/usr/bin/env python3
"""Correct rows.jsonl where deps.dev's answer was a failed or empty graph (found by regraph.py). Rule: a graph with an error and no nodes beneath the package is no graph: step to the
next older release. An empty graph without an error is checked against the package's own build file: log4j-core there with normal scope and not optional counts, at the version written
or set in its properties or its parents' files. Rewrites data/rows.jsonl and writes data/fixups.json."""
import json, re, urllib.request, concurrent.futures as F
src = open("fetch.py").read(); exec(src[:src.index("N = names()")])
def pom(g, a, v):
    try: t = urllib.request.urlopen(urllib.request.Request(f"https://repo1.maven.org/maven2/{g.replace('.', '/')}/{a}/{v}/{a}-{v}.pom", headers=UA), timeout=30).read().decode("utf-8", "replace")
    except Exception: return None
    return re.sub(r"<!--.*?-->", "", t, flags=re.S)
f1 = lambda t, k: (re.search(rf"<{k}>\s*(.*?)\s*</{k}>", t, re.S) or [0, None])[1]
def frompom(n, v):
    """-> (version, 'pom') | (None, 'pom') when no shipped log4j-core | ('?', why)"""
    g, a = n.split(":"); t = pom(g, a, v); chain = []
    if t is None: return "?", "no build file"
    while t is not None and len(chain) < 8:
        chain.append(t); p = re.search(r"<parent>(.*?)</parent>", t, re.S)
        t = pom(f1(p[1], "groupId"), f1(p[1], "artifactId"), f1(p[1], "version")) if p else None
    props = {}
    for t in chain[::-1]: props.update(re.findall(r"<([\w.\-]+)>([^<]*)</\1>", " ".join(re.findall(r"<properties>(.*?)</properties>", t, re.S))))
    def res(x):
        for _ in range(5):
            m = re.fullmatch(r"\$\{(.+?)\}", x or ""); 
            if not m: return x
            x = props.get(m[1], "?")
        return x
    mg = lambda t: re.sub(r"<(dependencyManagement|build|profiles)>.*?</\1>", "", t, flags=re.S); pick = lambda t: [x for x in re.findall(r"<dependency>.*?</dependency>", t, re.S) if re.search(r"<artifactId>\s*log4j-core\s*<", x)]
    man = [x for t in chain for y in re.findall(r"<dependencyManagement>(.*?)</dependencyManagement>", t, re.S) for x in pick(y)]
    for t in chain:
        for x in pick(mg(t)):
            sc = f1(x, "scope") or next((f1(y, "scope") for y in man if f1(y, "scope")), None) or "compile"
            if sc in ("test", "provided") or f1(x, "optional") == "true": continue
            return res(f1(x, "version") or next((f1(y, "version") for y in man if f1(y, "version")), "?")) or "?", "pom"
    return None, "pom"
def look(n, v):
    g = get(D + q(n) + "/versions/" + q(v) + ":dependencies")
    if g is None: return "NA", None
    N = g.get("nodes") or []
    for x in N[1:]:
        if x["versionKey"]["name"] == LC: return x["versionKey"]["version"], x.get("relation")
    if len(N) <= 1:
        c, why = frompom(n, v)
        if c and re.match(r"\d", c): return c, "DIRECT"
        if g.get("error") or c == "?" or why != "pom": return "NA", None
    return None, None
core = look   # one() below now uses the corrected reading
R = {r["n"]: r for r in map(json.loads, open("data/rows.jsonl"))}; X = [json.loads(l) for l in open("data/regraph.jsonl")]
T = [x["n"] for x in X if x.get("flag")] + [r["n"] for r in R.values() if r["st"] == "released since, no graph"]
one.__globals__["core"] = look
src2 = open("fetch.py").read(); body = src2[src2.index("def one(n):"):src2.index("N = names()")].replace("new[:25]", "new[:60]"); exec(body)
ch = []
def go(n):
    try: return n, one(n)
    except Exception as e: return n, dict(n=n, st="ERR", why=str(e)[:100])
with F.ThreadPoolExecutor(8) as ex:
    for n, r in ex.map(go, T):
        if r["st"] == "ERR": print("ERR", n, r["why"]); continue
        if (r["st"], r.get("now")) != (R[n]["st"], R[n].get("now")): ch.append([n, R[n]["st"], r["st"], r.get("was"), r.get("now"), r.get("nowv")])
        R[n] = r
open("data/rows.jsonl", "w").writelines(json.dumps(r) + "\n" for r in R.values()); json.dump(ch, open("data/fixups.json", "w"), indent=0)
import collections; print("rechecked", len(T), "changed", len(ch)); print(collections.Counter((a, b) for _, a, b, *_ in ch))
for c in ch: print(*c, sep=" | ")
