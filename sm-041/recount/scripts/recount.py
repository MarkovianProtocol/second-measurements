"""Independent recount: weekly cadence of GA GitHub-hosted runner images.

Inputs (data/): releases_all.json (GitHub releases API), readme_log.patch
(git log -p of images/*Readme.md since 2024-10-01).
Clock: UTC. Window: 2025-01-01T00:00Z .. 2026-12-24T00:00Z (through 23 Dec).
Weeks: ISO weeks (Mon 00:00Z - next Mon), counted only when the whole week
lies inside window AND inside the image's GA interval.
Two event clocks:
  deployed = first commit to the per-image Readme carrying that Image Version
  release  = GitHub release published_at for that tag
"""
import json, re, sys, csv, collections
from datetime import datetime, timedelta, timezone

D = sys.argv[1]
OUT = sys.argv[2]
UTC = timezone.utc
def P(s): return datetime.fromisoformat(s.replace('Z', '+00:00')).astimezone(UTC)
W0, W1 = P('2025-01-01T00:00:00Z'), P('2026-12-24T00:00:00Z')
REPO = 'https://github.com/actions/runner-images'

# image key -> (readme path, GA start, GA end) ; GA from README Available Images table
# None start = GA before window; None end = still GA. Times = README commit times.
GA = {
 'ubuntu20':          ('images/ubuntu/Ubuntu2004-Readme.md', None, '2025-04-23T12:46:13-06:00'),
 'ubuntu22':          ('images/ubuntu/Ubuntu2204-Readme.md', None, None),
 'ubuntu24':          ('images/ubuntu/Ubuntu2404-Readme.md', None, None),
 'ubuntu22-arm64':    ('images/ubuntu/Ubuntu2204-Arm64-Readme.md', '2026-06-10T11:46:26+02:00', None),
 'ubuntu24-arm64':    ('images/ubuntu/Ubuntu2404-Arm64-Readme.md', '2026-06-10T11:47:37+02:00', None),
 'ubuntu26':          ('images/ubuntu/Ubuntu2604-Readme.md', '2026-09-17T13:53:34+02:00', None),
 'ubuntu26-arm64':    ('images/ubuntu/Ubuntu2604-Arm64-Readme.md', '2026-09-17T13:53:34+02:00', None),
 'ubuntu-slim':       ('images/ubuntu-slim/ubuntu-slim-Readme.md', '2026-05-26T12:46:13+02:00', None),
 'win19':             ('images/windows/Windows2019-Readme.md', None, '2026-01-19T13:38:46+01:00'),
 'win22':             ('images/windows/Windows2022-Readme.md', None, None),
 'win25':             ('images/windows/Windows2025-Readme.md', '2025-04-07T15:09:44-06:00', '2026-07-06T16:14:41+02:00'),
 'win25-vs2026':      ('images/windows/Windows2025-VS2026-Readme.md', '2026-05-07T12:19:13Z', None),
 'win11-arm64':       ('images/windows/Windows11-Arm64-Readme.md', '2026-06-09T20:36:33+02:00', '2026-11-03T14:05:14+01:00'),
 'win11-vs2026-arm64':('images/windows/Windows11-VS2026-Arm64-Readme.md', '2026-08-20T20:04:35+02:00', None),
 'macos-12':          ('images/macos/macos-12-Readme.md', None, '2025-01-27T14:09:51+01:00'),
 'macos-13':          ('images/macos/macos-13-Readme.md', None, '2025-12-16T18:13:02+01:00'),
 'macos-13-arm64':    ('images/macos/macos-13-arm64-Readme.md', None, '2025-12-16T18:13:02+01:00'),
 'macos-14':          ('images/macos/macos-14-Readme.md', None, '2026-11-27T15:59:44+01:00'),
 'macos-14-arm64':    ('images/macos/macos-14-arm64-Readme.md', None, '2026-11-03T14:05:14+01:00'),
 'macos-15':          ('images/macos/macos-15-Readme.md', '2025-04-10T10:08:53-05:00', None),
 'macos-15-arm64':    ('images/macos/macos-15-arm64-Readme.md', '2025-04-10T10:08:53-05:00', None),
 'macos-26':          ('images/macos/macos-26-Readme.md', '2026-02-26T18:32:29+01:00', None),
 'macos-26-arm64':    ('images/macos/macos-26-arm64-Readme.md', '2026-02-26T18:32:29+01:00', None),
 'xcode-27-arm64':    ('images/macos/xcode-27-arm64-Readme.md', '2026-11-23T16:39:36+01:00', None),
}
# deprecation badge added to README row (sensitivity only)
DEPREC = {'win19': '2025-08-26T19:06:22+02:00', 'macos-13': '2025-09-22T11:30:13+02:00',
          'macos-13-arm64': '2025-09-22T11:30:13+02:00', 'macos-14': '2026-07-06T16:04:30+02:00',
          'macos-14-arm64': '2026-07-06T16:04:30+02:00'}
FAMILY = lambda k: 'Ubuntu' if k.startswith('ubuntu') else ('Windows' if k.startswith('win') else 'macOS')

def vkey(v):  # normalise version: YYYYMMDD.N (drop trailing .1 doc suffix)
    p = v.split('.')
    return p[0] + '.' + str(int(p[1])) if len(p) > 1 else p[0]

# ---- releases
rel = collections.defaultdict(dict)
for r in json.load(open(f'{D}/releases_all.json')):
    if r.get('draft'): continue  # prereleases kept: several did reach a Readme (deployed)
    pre, ver = r['tag_name'].split('/', 1)
    k = vkey(ver)
    t = P(r['published_at'])
    if k not in rel[pre] or t < rel[pre][k]['t']:
        rel[pre][k] = {'t': t, 'url': r['html_url'], 'pre': r['prerelease']}

# ---- readme history: walk patch, record Image Version added per commit per file
dep = collections.defaultdict(dict)
reverted = collections.defaultdict(set)
cur = None; path = None; is_revert = False
path2key = {v[0]: k for k, v in GA.items()}
for line in open(f'{D}/readme_log.patch', errors='replace'):
    if line.startswith('@@C '):
        _, h, date, rest = line.rstrip('\n').split(' ', 3); cur = (h, P(date))
        is_revert = rest.split('|', 1)[-1].startswith('Revert "'); continue
    if line.startswith('+++ '):
        path = line[6:].strip() if line.startswith('+++ b/') else None; continue
    if is_revert and path in path2key and line.startswith('-') and 'Image Version' in line:
        m = re.search(r'Image Version:\s*([0-9]+\.[0-9]+)', line)
        if m: reverted[path2key[path]].add(vkey(m.group(1)))
        continue
    if is_revert: continue
    if path in path2key and line.startswith('+') and 'Image Version' in line:
        m = re.search(r'Image Version:\s*([0-9]+\.[0-9]+)', line)
        if m and m.group(1).startswith('20'):
            k = vkey(m.group(1)); img = path2key[path]
            if k not in dep[img] or cur[1] < dep[img][k]['t']:
                dep[img][k] = {'t': cur[1], 'url': f'{REPO}/commit/{cur[0]}'}

for img, vs in reverted.items():
    for v in vs: dep[img].pop(v, None)
REVERTED = {k: sorted(v) for k, v in reverted.items()}

# optional: GA windows as chosen by the compared run (announcement-based)
if len(sys.argv) > 3 and sys.argv[3] == 'alt':
    ALT = {'ubuntu20': (None, '2025-02-01'), 'ubuntu22': (None, '2026-09-17'), 'ubuntu22-arm64': ('2026-06-03', '2026-09-17'),
           'ubuntu24-arm64': ('2026-06-03', None), 'ubuntu-slim': ('2026-07-29', None), 'win19': (None, '2025-06-01'),
           'win25': ('2025-04-08', '2026-06-08'), 'win11-arm64': ('2026-04-22', '2026-09-21'),
           'win11-vs2026-arm64': ('2026-08-19', None), 'macos-12': (None, '2025-01-01'),
           'macos-13': (None, '2025-09-22'), 'macos-13-arm64': (None, '2025-09-22'),
           'macos-14': (None, '2026-07-06'), 'macos-14-arm64': (None, '2026-07-06')}
    for k, (a, b) in ALT.items():
        GA[k] = (GA[k][0], a and a + 'T00:00:00Z', b and b + 'T00:00:00Z')

def weeks(a, b):
    m = (a + timedelta(days=(7 - a.weekday()) % 7)).replace(hour=0, minute=0, second=0, microsecond=0)
    if m < a: m += timedelta(days=7)
    out = []
    while m + timedelta(days=7) <= b:
        out.append(m); m += timedelta(days=7)
    return out

def analyse(events, img, clockname, ga_a, ga_b):
    a, b = max(W0, ga_a), min(W1, ga_b)
    ev = sorted(events.items(), key=lambda kv: kv[1]['t'])
    ts = [e['t'] for _, e in ev]
    wk = weeks(a, b)
    empty = [w for w in wk if not any(w <= t < w + timedelta(days=7) for t in ts)]
    gaps = []
    for (v0, e0), (v1, e1) in zip(ev, ev[1:]):
        if ga_a <= e0['t'] and a <= e1['t'] < b:  # gap ends in window; starts after GA start (pre-GA straddles dropped)
            gaps.append({'image': img, 'clock': clockname, 'from_version': v0, 'to_version': v1,
                         'from': e0['t'].isoformat(), 'to': e1['t'].isoformat(),
                         'days': round((e1['t'] - e0['t']).total_seconds() / 86400, 2),
                         'from_url': e0['url'], 'to_url': e1['url']})
    prior = [e for e in ev if e[1]['t'] < b]
    live = None
    if prior:
        v, e = prior[-1]
        live = {'image': img, 'last_version': v, 'last': e['t'].isoformat(), 'url': e['url'],
                'to': b.isoformat(), 'days': round((b - e['t']).total_seconds() / 86400, 2),
                'kind': 'live' if ga_b >= W1 else 'terminal (to GA-list removal)'}
    n_in = sum(1 for t in ts if a <= t < b)
    return {'weeks': len(wk), 'empty_weeks': len(empty), 'empty_list': [w.date().isoformat() for w in empty],
            'versions_in_window': n_in, 'gaps': gaps, 'live': live}

res = {}
for clock, src in (('deployed', dep), ('release', rel)):
    for img, (path, s, e) in GA.items():
        ga_a = P(s) if s else P('2000-01-01T00:00:00Z'); ga_b = P(e) if e else W1
        if ga_b <= W0: continue
        res[(clock, img)] = analyse(src.get(img, {}), img, clock, ga_a, ga_b)
        # sensitivity: exclude deprecated phase
        if img in DEPREC:
            res[(clock + '_nodeprec', img)] = analyse(src.get(img, {}), img, clock, ga_a, min(ga_b, P(DEPREC[img])))

# ---- output
def summarize(clock):
    rows = []; tot = collections.Counter(); allg = []; lives = []
    for img in GA:
        r = res.get((clock, img))
        if not r: continue
        g = r['gaps']; allg += g
        row = {'image': img, 'family': FAMILY(img), 'weeks': r['weeks'], 'empty_weeks': r['empty_weeks'],
               'versions': r['versions_in_window'], 'gaps_gt14': sum(x['days'] > 14 for x in g),
               'gaps_gt28': sum(x['days'] > 28 for x in g),
               'max_gap': max([x['days'] for x in g], default=0),
               'trailing_days': r['live']['days'] if r['live'] else None,
               'trailing_kind': r['live']['kind'] if r['live'] else None}
        rows.append(row); lives.append(r['live'])
        for f in ('weeks', 'empty_weeks', 'versions', 'gaps_gt14', 'gaps_gt28'): tot[f] += row[f]
    return rows, tot, sorted(allg, key=lambda x: -x['days']), lives

summary = {}
for clock in ('deployed', 'release'):
    rows, tot, allg, lives = summarize(clock)
    summary[clock] = {'totals': dict(tot), 'per_image': rows, 'top_gaps': allg[:8],
                      'trailing': [l for l in lives if l]}
    with open(f'{OUT}/gaps_{clock}.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(allg[0].keys())); w.writeheader(); w.writerows(allg)
# no-deprecation sensitivity
for clock in ('deployed', 'release'):
    s = {}
    for img in DEPREC:
        r = res.get((clock + '_nodeprec', img))
        if r: s[img] = {'weeks': r['weeks'], 'empty': r['empty_weeks']}
    summary[clock + '_deprecated_phase_excluded'] = s
# version-set agreement between clocks
agree = {}
for img in GA:
    a, b = set(dep.get(img, {})), set(rel.get(img, {}))
    agree[img] = {'readme_only': sorted(a - b)[-5:], 'release_only': sorted(b - a)[-5:],
                  'n_readme': len(a), 'n_release': len(b)}
summary['clock_version_agreement'] = agree
summary['reverted_readme_versions_excluded'] = REVERTED
summary['empty_week_lists_deployed'] = {img: res[('deployed', img)]['empty_list'] for img in GA if ('deployed', img) in res}
json.dump(summary, open(f'{OUT}/summary.json', 'w'), indent=1, default=str)
for clock in ('deployed', 'release'):
    print('==', clock, summary[clock]['totals'])
    for r in summary[clock]['per_image']: print('  ', r)
    print('  top:'); [print('   ', g['image'], g['from'][:16], '->', g['to'][:16], g['days']) for g in summary[clock]['top_gaps']]
