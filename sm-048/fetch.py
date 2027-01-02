#!/usr/bin/env python3
"""Every Maven package that ecosyste.ms lists as depending on log4j-core in any release (latest=false; the default hides packages whose newest release dropped it), with what Google's deps.dev resolved for it: the newest stable release before
10 Dec 2021 (Log4Shell disclosure) and, where that one had an affected log4j-core, the newest release with a graph. Resumable: one JSON line per package in
data/rows.jsonl. Read-only, about 6 requests a second."""
import concurrent.futures as F, json, os, re, threading, time, urllib.error, urllib.parse, urllib.request
UA = {"User-Agent": "second-measurements/1.0"}; LC = "org.apache.logging.log4j:log4j-core"; D = "https://api.deps.dev/v3/systems/maven/packages/"
lock = threading.Lock(); nxt = [0.0]
def get(u, gap=.16):
    err = None
    for i in range(6):
        with lock:
            w = max(0, nxt[0] - time.time()); nxt[0] = max(nxt[0], time.time()) + gap
        time.sleep(w)
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            err = e
        except Exception as e: err = e
        time.sleep(3 * 2 ** i)
    raise RuntimeError(f"{u}: {err}")
q = lambda s: urllib.parse.quote(s, safe="")
def vuln(v):   # CVE-2021-44228 and CVE-2021-45046: 2.0-beta9 up to 2.15.0, apart from the back-ports 2.3.1+ and 2.12.2+ (Google's test: 2.16.0 or newer is fixed)
    if v in ("2.3.1", "2.3.2", "2.12.2", "2.12.3", "2.12.4") or re.match(r"2\.0-(alpha|beta[1-8]$)", v): return False
    m = re.match(r"2\.(\d+)", v); return bool(m) and int(m.group(1)) < 16
PRE = re.compile(r"(alpha|beta|rc\d*$|[-.]rc|snapshot|[-.]m\d|milestone|[-.]cr\d|preview|nightly)", re.I)
def names():
    fn = "data/list.json"
    if os.path.exists(fn): return json.load(open(fn))
    out = {}; p = 1
    while True:
        d = get(f"https://packages.ecosyste.ms/api/v1/registries/repo1.maven.org/packages/{LC}/dependent_packages?latest=false&per_page=100&page={p}", 1.0)
        if not d: break
        for x in d: out[x["name"]] = {k: x.get(k) for k in ("dependent_packages_count", "dependent_repos_count", "latest_release_published_at", "versions_count", "repository_url", "status")}
        p += 1
        if p % 20 == 0: print("list page", p, len(out), flush=True)
    json.dump(out, open(fn, "w")); return out
def core(n, v):
    g = get(D + q(n) + "/versions/" + q(v) + ":dependencies")
    if g is None: return "NA", None
    for x in g["nodes"][1:]:
        if x["versionKey"]["name"] == LC: return x["versionKey"]["version"], x.get("relation")
    return None, None
def one(n):
    d = get(D + q(n))
    if not d: return dict(n=n, st="not in deps.dev")
    V = sorted(((x.get("publishedAt") or "", x["versionKey"]["version"], bool(x.get("isDefault"))) for x in d["versions"]))
    S = [x for x in V if x[0] and not PRE.search(x[1])]; old = [x for x in S if x[0] < "2021-12-10"]
    r = dict(n=n, versions=len(V), last=max((x[0] for x in V), default=""), undated=sum(not x[0] for x in V))
    if not old: return dict(r, st="no stable release before disclosure")
    was, rel = core(n, old[-1][1]); r.update(oldv=old[-1][1], olddate=old[-1][0][:10], was=was, relation=rel)
    if was == "NA": return dict(r, st="no graph before disclosure")
    if was is None or not vuln(was): return dict(r, st="not affected at disclosure")
    r["releases_since"] = sum(x[0] > "2021-12-18" for x in V); r["stable_since"] = sum(x[0] > "2021-12-18" for x in S)
    new = [x for x in S if x[0] >= "2021-12-10"][::-1]; r["ever_checked"] = 0
    if not new: return dict(r, st="STILL", now=was, nowv=old[-1][1], nowdate=old[-1][0][:10], why="no stable release since")
    for x in new[:25]:
        c, _ = core(n, x[1]); r["ever_checked"] += 1
        if c != "NA": return dict(r, now=c, nowv=x[1], nowdate=x[0][:10], newest=new[0][1], newestdate=new[0][0][:10], st="removed" if c is None else "STILL" if vuln(c) else "updated")
    return dict(r, st="released since, no graph", newest=new[0][1], newestdate=new[0][0][:10])
N = names(); fn = "data/rows.jsonl"; done = {json.loads(l)["n"] for l in open(fn)} if os.path.exists(fn) else set(); todo = [n for n in sorted(N) if n not in done]
print("packages", len(N), "to do", len(todo), flush=True); k = 0; bad = 0
with open(fn, "a") as f, F.ThreadPoolExecutor(8) as ex:
    for fu in F.as_completed({ex.submit(one, n): n for n in todo}):
        try: f.write(json.dumps(fu.result()) + "\n")
        except Exception as e: bad += 1; print("skip", str(e)[:160], flush=True)
        k += 1
        if k % 500 == 0: f.flush(); print(time.strftime("%H:%M"), k, "failed", bad, flush=True)
print("finished", k, "failed", bad, flush=True)
