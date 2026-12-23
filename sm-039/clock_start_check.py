"""SM-039: for 40 late minor releases (random, seed 39), compare the upstream GitHub release published_at (our clock
start) with the tag's own date (annotated tag tagger date, else the tagged commit's committer date).
Writes data/clock_start_check.tsv. Needs network (GitHub API via `gh api`)."""
import csv, json, random, subprocess, sys
rows = [r for r in csv.DictReader(open('out/rows.csv')) if r['kind'] == 'minor' and r['over'] == '1']
seen = {}; 
for r in rows: seen.setdefault((r['repo'], r['version']), r)
pick = sorted(seen.values(), key=lambda r: (r['repo'], r['version']))
random.seed(39); pick = random.sample(pick, 40)
def gh(path):
    out = subprocess.run(['gh', 'api', path], capture_output=True, text=True)
    return json.loads(out.stdout) if out.returncode == 0 else None
w = csv.writer(open('data/clock_start_check.tsv', 'w', newline=''), delimiter='\t')
w.writerow(['repo', 'version', 'tag', 'tag_date', 'tag_date_source', 'release_published_at', 'published_minus_tag_hours'])
import datetime as D
P = lambda s: D.datetime.fromisoformat(s.replace('Z', '+00:00'))
n_after = 0
for r in pick:
    tag = r['upstream_tag']; ref = gh(f"repos/{r['repo']}/git/ref/tags/{tag}")
    td, src = None, ''
    if ref:
        o = ref['object']
        if o['type'] == 'tag':
            t = gh(f"repos/{r['repo']}/git/tags/{o['sha']}"); td = t and t['tagger']['date']; src = 'annotated tag'
        else:
            c = gh(f"repos/{r['repo']}/commits/{o['sha']}"); td = c and c['commit']['committer']['date']; src = 'commit'
    pub = r['upstream_published']
    h = round((P(pub) - P(td)).total_seconds() / 3600, 1) if td else ''
    n_after += (h != '' and h >= 0)
    w.writerow([r['repo'], r['version'], tag, td or '', src, pub, h])
print('checked', len(pick), 'published at or after tag:', n_after)
