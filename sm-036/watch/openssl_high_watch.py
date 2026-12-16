#!/usr/bin/env python3
"""SM-036 follow-through: read OpenSSL's advisory index once a day, save any advisory not seen before, and email when one
carries a High. Never edits the page. A failed read or an index that shrank emails too.
openssl_high_watch.py STATE_DIR [--dry]     STATE_DIR/adv holds the advisories already counted (seed: the paper's 111)
An advisory is saved only after its email went out, so a failed send is retried the next day."""
import datetime as dt, os, re, sys, urllib.request
BASE = "https://openssl-library.org/news/secadv/"
DEAD = {"20230419.txt"}   # linked by the index, 404; the real file is 20230420.txt
MON = {m: i for i, m in enumerate("january february march april may june july august september october november december".split(), 1)}

def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()

def pdate(s):
    s = s.replace(",", " ")
    m = re.search(r"(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?([A-Za-z]+)\s+(\d{4})", s)
    if m and m.group(2).lower() in MON: return dt.date(int(m.group(3)), MON[m.group(2).lower()], int(m.group(1)))
    m = re.search(r"([A-Za-z]+)\s+(\d{1,2})(?:st|nd|rd|th)?\s+(\d{4})", s)
    if m and m.group(1).lower() in MON: return dt.date(int(m.group(3)), MON[m.group(1).lower()], int(m.group(2)))

def parse(name, t):
    """(number of CVE sections, number with a severity, [High/Critical rows])"""
    t = t.replace("\r\n", "\n"); adate = dt.datetime.strptime(name[:8], "%Y%m%d").date(); rows = []; rated = 0
    heads = list(re.finditer(r"^(.*\((CVE-\d{4}-\d+)\).*)\n=+\s*$", t, re.M))
    for i, h in enumerate(heads):
        blk = t[h.end(): heads[i + 1].start() if i + 1 < len(heads) else len(t)]
        m = re.search(r"Severity:\s*(\w+)", blk); rated += bool(m)
        if not m or m.group(1).lower() not in ("high", "critical"): continue
        flat = re.sub(r"\s+", " ", blk)
        rep = re.search(r"reported (?:to (?:OpenSSL|us|the OpenSSL project) )?(?:on |by .{0,200}? on )(.{0,40})", flat, re.I)
        rd = pdate(rep.group(1)) if rep else None
        rows.append(dict(cve=h.group(2), severity=m.group(1), advisory=adate, reported=rd, days=(adate - rd).days if rd else None,
                         text=rep.group(0) if rep else ""))
    return len(heads), rated, rows

def message(name, n, rated, rows):
    """(subject, body), or None when the advisory has nothing for the table."""
    if rows:
        lines = []
        for r in rows:
            if r["days"] is None: lines.append(f'{r["cve"]} ({r["severity"]}): report date not parsed, read it by hand')
            else: lines.append(f'{r["cve"]} ({r["severity"]}): reported {r["reported"]}, published {r["advisory"]}, {r["days"]} days, '
                               + ("within" if r["days"] <= 30 else "over") + f' a month\n  "{r["text"]}"')
        return (f"[sm-036] new OpenSSL {rows[0]['severity']}: {rows[0]['cve']}" + (f" and {len(rows) - 1} more" if len(rows) > 1 else ""),
                "\n".join(lines) + f"\n\n{n} vulnerabilities in the advisory: {BASE}{name}\n\nThe page promises a table row for each new High. "
                "A High within a month closes the paper. Nothing was edited. Critical rows are not part of the one-month aim.")
    if n == 0 or rated < n:
        return (f"[sm-036] read by hand: OpenSSL advisory {name}", f"{n} CVE sections found, {rated} with a severity: {BASE}{name}\nThe format may have changed.")

def main():
    state = sys.argv[1]; dry = "--dry" in sys.argv; adv = os.path.join(state, "adv")
    if dry: send = lambda s, b: print("WOULD SEND:", s, "\n" + b)
    else:
        sys.path.insert(0, "/home/mkv/mtcwatch"); import mtcwatch; send = mtcwatch.send
    try:
        known = {f for f in os.listdir(adv) if f.endswith(".txt")}
        if not known: raise RuntimeError("no seeded advisories in " + adv)
        names = set(re.findall(r"\b(\d{8}[A-Za-z0-9_-]*\.txt)", get(BASE).decode("utf-8", "replace"))) - DEAD
        if len(names) < len(known) - 2: raise RuntimeError(f"index lists {len(names)} advisories, we hold {len(known)}")
        new = sorted(names - known); high = 0
        for name in new:
            raw = get(BASE + name); n, rated, rows = parse(name, raw.decode("utf-8", "replace")); high += len(rows)
            msg = message(name, n, rated, rows)
            if msg: send(*msg)
            if not dry: open(os.path.join(adv, name), "wb").write(raw)
    except Exception as e:
        send("[sm-036] OpenSSL advisory watch FAILED", f"{type(e).__name__}: {e}"); raise SystemExit(1)
    print(dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), f"index {len(names)}, new {len(new)}, high {high}", flush=True)

if __name__ == "__main__": main()
