"""Every security fix listed in 2026 Chrome Releases posts: bug id, severity, CVE, component, reporter, report date, first post that listed it.
Usage: python3 -I parse.py data/posts_2026.json data/fixes_2026.json"""
import json, re, html, sys, collections
P = json.load(open(sys.argv[1]))
RX = re.compile(r"\[\s*(\$?[\d,]+|N/A|TBD|\$TBD|NA)\s*\]((?:\s*\[\s*\d{6,}\s*\])+)\s*(Critical|High|Medium|Low)\s+(CVE-\d{4}-\d+)\s*:\s*(.+?)\.\s*Reported by\s+(.+?)\s+on\s+(\d{4}-\d{2}-\d{2})")   # one line can name several issues
fixes = {}
for p in sorted(P, key=lambda p: p["published"]):
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", p["html"])))
    for m in RX.finditer(t):
        reward, bugs, sev, cve, desc, who, rep = m.groups()
        comp = re.sub(r"^.*? in ", "", desc) if " in " in desc else desc
        for bug in re.findall(r"\d{6,}", bugs):
          if bug not in fixes:
            fixes[bug] = dict(bug=bug, severity=sev, cve=cve, desc=desc.strip(), component=comp.strip(), reporter=who.strip(), reported=rep, reward=reward,
                              first_post=p["published"][:10], first_post_title=p["title"], first_post_url=p["url"], posts=[])
          fixes[bug]["posts"].append(p["published"][:10] + " " + p["title"])
out = sorted(fixes.values(), key=lambda f: f["first_post"])
json.dump(out, open(sys.argv[2], "w"), indent=0)
print(len(out), "bugs;", collections.Counter(f["severity"] for f in out), collections.Counter(f["first_post"][:7] for f in out))
print(collections.Counter(f["first_post_title"].split(" for ")[-1][:30] for f in out).most_common(8))
