#!/usr/bin/env python3
"""Second source: for every package that had an affected log4j-core at disclosure, the Maven Central build file (POM) of the release Google resolved for 'now', plus
Maven Central's own maven-metadata.xml (last release on Central). Resumable. Writes data/poms.jsonl."""
import json, os, re, sys, urllib.request, urllib.error, concurrent.futures as F
UA = {"User-Agent": "second-measurements/1.0"}; B = "https://repo1.maven.org/maven2/"
R = [json.loads(l) for l in open("data/rows.jsonl")]; A = [r for r in R if r["st"] in ("STILL", "updated", "removed")]
fn = "data/poms.jsonl"; done = {json.loads(l)["n"] for l in open(fn)} if os.path.exists(fn) else set()
def g(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
        except Exception: pass
    return "ERR"
def one(r):
    a, b = r["n"].split(":"); p = f"{B}{a.replace('.', '/')}/{b}/"; t = g(f"{p}{r['nowv']}/{b}-{r['nowv']}.pom"); m = g(p + "maven-metadata.xml")
    o = dict(n=r["n"], pom="404" if t is None else "ERR" if t == "ERR" else "ok")
    if o["pom"] == "ok":
        t = re.sub(r"<!--.*?-->", "", t, flags=re.S); body = re.sub(r"<dependencyManagement>.*?</dependencyManagement>", "", t, flags=re.S); pr = dict(re.findall(r"<([\w.\-]+)>([^<]*)</\1>", (re.search(r"<properties>(.*?)</properties>", t, re.S) or [0, ""])[1]))
        o["deps"] = [[pr.get(v[2:-1], v) if v.startswith("${") else v, s, opt] for v, s, opt in (((re.search(r"<version>\s*(.*?)\s*</version>", x) or [0, "managed"])[1], (re.search(r"<scope>\s*(.*?)\s*</scope>", x) or [0, "compile"])[1], "<optional>true" in x) for x in re.findall(r"<dependency>.*?</dependency>", body, re.S) if re.search(r"<artifactId>\s*log4j-core\s*<", x))]
        o["relocated"] = "<relocation>" in t; o["has_parent"] = "<parent>" in t; o["packaging"] = (re.search(r"<packaging>\s*(.*?)\s*<", t) or [0, "jar"])[1]
    if m and m != "ERR": o["central_last"] = (re.search(r"<lastUpdated>(\d+)", m) or [0, None])[1]; o["central_versions"] = re.findall(r"<version>([^<]+)</version>", m)[-3:]
    else: o["central_last"] = m
    return o
T = [r for r in A if r["n"] not in done]
with open(fn, "a") as f, F.ThreadPoolExecutor(16) as ex:
    for o in ex.map(one, T): f.write(json.dumps(o) + "\n")
print("done", len(A))
