"""Re-read the security.txt of the 60 domains that passed on 11 Dec (redirects followed, text/plain, Contact field)
and check RFC 9116's other required field, Expires. Saves every body to data/expires_<date>/ and the verdicts to
data/expires_<date>.json. python3 -I expires.py"""
import datetime, http.client, json, os, re, ssl, urllib.parse
from collections import Counter
UA = "second-measurements (markovianprotocol.com) security.txt recount"  # same as scan.py
ctx = ssl.create_default_context()
now = datetime.datetime.now(datetime.timezone.utc); day = now.strftime("%Y-%m-%d")
os.makedirs(f"data/expires_{day}", exist_ok=True)
doms = json.load(open("results.json"))["pass_follow_contact_hibp"]
def get(url):
    u = urllib.parse.urlsplit(url)
    C = http.client.HTTPSConnection if u.scheme == "https" else http.client.HTTPConnection
    c = C(u.netloc, timeout=20, **({"context": ctx} if u.scheme == "https" else {}))
    c.request("GET", (u.path or "/") + ("?" + u.query if u.query else ""), headers={"User-Agent": UA, "Accept": "text/plain, */*"})
    r = c.getresponse(); b = r.read(65536); c.close(); return r.status, r.getheader("Location"), b
def parse(s):
    m = re.match(r"(\d{4})-(\d\d)-(\d\d)[Tt](\d\d):(\d\d):(\d\d)(?:\.\d+)?([Zz]|[+-]\d\d:?\d\d)$", s)
    if not m: return None
    y, mo, d, h, mi, se, tz = m.groups()
    off = datetime.timedelta(0) if tz in "Zz" else (1 if tz[0] == "+" else -1) * datetime.timedelta(hours=int(tz[1:3]), minutes=int(tz[-2:]))
    return datetime.datetime(int(y), int(mo), int(d), int(h), int(mi), int(se), tzinfo=datetime.timezone(off))
out = []
for d in doms:
    url = f"https://{d}/.well-known/security.txt"; rec = {"domain": d, "chain": []}
    try:
        for _ in range(10):
            st, loc, body = get(url); rec["chain"].append([url, st])
            if st in (301, 302, 303, 307, 308) and loc: url = urllib.parse.urljoin(url, loc); continue
            break
        text = body.decode("utf-8", "replace")
        open(f"data/expires_{day}/{d}.txt", "wb").write(body)
        if st != 200 or not re.search(r"(?im)^\s*contact\s*:\s*\S", text):
            rec["verdict"] = f"no file now (HTTP {st})"
        else:
            ex = re.findall(r"(?im)^\s*expires\s*:\s*(\S+)", text); rec["expires"] = ex
            if not ex: rec["verdict"] = "no Expires"
            elif len(ex) > 1: rec["verdict"] = "Expires more than once"
            else:
                t = parse(ex[0])
                rec["verdict"] = "Expires unparseable" if t is None else ("expired" if t < now else "valid")
    except Exception as e:
        rec["verdict"] = f"no answer ({type(e).__name__})"
    out.append(rec)
json.dump({"read_at": now.isoformat(), "rows": out}, open(f"data/expires_{day}.json", "w"), indent=1)
c = Counter(r["verdict"] for r in out); print(dict(c))
for r in out:
    if r["verdict"] != "valid": print(r["verdict"], r["domain"], r.get("expires", ""))
