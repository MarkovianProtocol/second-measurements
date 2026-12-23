#!/usr/bin/env python3
"""SM-039 count: Docker Hardened Images version-update SLA, offline.

Reads only data/ (written by fetch.py) and mapping.csv. Writes out/rows.csv,
out/per_image.csv, out/escape.csv, out/summary.json and prints a table.
Standard library only. Deterministic: same data/ -> byte-identical outputs.

Usage: python3 -I count.py [--data DIR] [--out DIR]
"""
import bisect, collections, csv, datetime as D, json, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
UTC = D.timezone.utc

# ---- fixed parameters (state them on the page) -----------------------------
WINDOW_START = D.datetime(2026, 1, 1, tzinfo=UTC)          # upstream releases from
WINDOW_END = D.datetime(2026, 12, 22, 23, 59, tzinfo=UTC)  # ... to (also "as of" for missing)
ESCAPE_END_MISSING = D.datetime(2026, 12, 22, tzinfo=UTC)  # advisory cut-off for still-missing versions
LIMIT = {'major': 7, 'minor': 2, 'patch': 2}               # SLA §5.1 (patch: reading B)
# US federal holidays (OPM), observed dates, 25 Dec 2025 .. 25 Dec 2026.
US_HOLIDAYS = {D.date(*x) for x in [
    (2025, 12, 25), (2026, 1, 1), (2026, 1, 19), (2026, 2, 16), (2026, 5, 25), (2026, 6, 19),
    (2026, 7, 3), (2026, 9, 7), (2026, 10, 12), (2026, 11, 11), (2026, 11, 26), (2026, 12, 25)]}
EXCLUDED_IMAGES = ('neo4j', 'jenkins')
RECENT = D.datetime(2025, 1, 1, tzinfo=UTC)                 # validation: a matching release must be this recent                      # also blank in mapping.csv


def P(s):
    return D.datetime.fromisoformat(s.replace('Z', '+00:00'))


def bd(a, b, hol=False):
    """Business days: weekdays strictly after a's UTC date up to and including b's UTC date."""
    n = 0; x = a.date()
    while x < b.date():
        x += D.timedelta(days=1)
        if x.weekday() < 5 and not (hol and x in US_HOLIDAYS):
            n += 1
    return n


VRE = re.compile(r'^(?:[A-Za-z][A-Za-z0-9_.]*?[-_/@])?v?(\d+)\.(\d+)\.(\d+)$')


def relver(tag):
    m = VRE.match(tag.strip())
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def vs(v):
    return '.'.join(map(str, v))


# ---- loaders (also imported by fetch.py) ------------------------------------
def load_log_meta(data):
    return json.load(open(os.path.join(data, 'log_meta.json')))


def load_firsts(data, cutoff=None):
    """image -> {version tuple: (first_commit, first_author, pr, run_repo, run_id)}; bare dict.
    cutoff: ignore log commits after it (default: the census cutoff in log_meta.json)."""
    cutoff = cutoff or P(load_log_meta(data)['cutoff'])
    F = collections.defaultdict(dict); BARE = {}
    with open(os.path.join(data, 'log_firsts.tsv')) as f:
        next(f)
        for l in f:
            img, v, ct, at, pr, rrepo, rid, bare = l.rstrip('\n').split('\t')
            if P(ct) > cutoff:
                continue
            F[img][tuple(map(int, v.split('.')))] = (P(ct), P(at), pr, rrepo, rid)
            if bare and P(bare) <= cutoff:
                BARE[(img, v)] = P(bare)
    return F, BARE


def load_candidates(mapping_csv):
    cands = {}; source = {}
    for r in csv.DictReader(open(mapping_csv)):
        c = [r['repo']] if r['repo'] else []
        c += [k.rsplit(':', 1)[0] for k in r['candidates'].split(';') if k]
        seen = []
        [seen.append(x) for x in c if x and x not in seen]
        if r['image'] in EXCLUDED_IMAGES:
            seen = []
        cands[r['image']] = seen; source[r['image']] = r['source']
    return cands, source


def release_path(data, repo):
    return os.path.join(data, 'releases', repo.replace('/', '__') + '.json')


def load_releases(data, repo):
    """prefix -> {version: (published, tag)}; None if not cached."""
    fn = release_path(data, repo)
    if not os.path.exists(fn):
        return None
    d = json.load(open(fn)); R = {}
    for x in d['releases']:
        if x['draft'] or x['prerelease'] or not x['published_at']:
            continue
        v = relver(x['tag_name'])
        if not v:
            continue
        t = P(x['published_at'])
        pre = re.sub(r'v?\d+\.\d+(?:\.\d+)?$', '', x['tag_name'].strip())
        R.setdefault(pre, {})
        if v not in R[pre] or t < R[pre][v][0]:
            R[pre][v] = (t, x['tag_name'])
    return R


def validate(vers, RP):
    """Pick the tag-prefix line best matching DHI versions; accept if >=2 and >=50% of 2026 DHI versions match
    AND at least one matching upstream release was published on/after RECENT (guards against coincidental
    overlap with an unrelated repo's old tags, e.g. couchdb 3.4/3.5 vs erlang/rebar3's 2018 releases)."""
    V = {v for v, rec in vers.items() if rec[0] >= WINDOW_START}
    R = max(RP.values(), key=lambda d: len(V & set(d)), default={})
    M = V & set(R)
    m = len(M)
    recent = any(R[v][0] >= RECENT for v in M)
    return (len(V) > 0 and m >= 2 and m / len(V) >= 0.5 and recent), len(V), m, R


def choose_repo(img, vers, cands, data, on_missing=None):
    """First candidate whose releases validate. on_missing(repo) may fetch and return True to retry."""
    log = []
    for repo in cands.get(img, []):
        RP = load_releases(data, repo)
        if RP is None and on_missing and on_missing(repo):
            RP = load_releases(data, repo)
        if RP is None:
            log.append((repo, '', '', 'NOT_FETCHED')); continue
        ok, nv, m, R = validate(vers, RP)
        log.append((repo, nv, m, 'OK' if ok else 'REJECT'))
        if ok:
            return repo, R, log
    return None, None, log


# ---- census ----------------------------------------------------------------
def census(data, mapping_csv):
    F, BARE = load_firsts(data)
    cands, _ = load_candidates(mapping_csv)
    rows = []; vlog = []
    for img, vers in sorted(F.items()):
        repo, R, log = choose_repo(img, vers, cands, data)
        vlog += [(img,) + x for x in log]
        if not repo:
            continue
        allv = sorted(vers)
        allrel = sorted(R)
        lastpush = max(rec[0] for rec in vers.values())
        for v, (t, tag) in sorted(R.items(), key=lambda kv: kv[1][0]):
            if not (WINDOW_START <= t <= WINDOW_END):
                continue
            x, y, z = v
            kind = 'major' if (y == 0 and z == 0) else ('minor' if z == 0 else 'patch')
            i = bisect.bisect_left(allrel, v)
            prev = allrel[i - 1] if i > 0 else None
            kind_prev = ('first' if prev is None else 'major' if x > prev[0] else
                         'minor' if (x, y) != prev[:2] else 'patch')
            before = [w for w in allv if vers[w][0] < t]
            if not before:
                continue  # image not yet in the log
            if kind == 'patch':
                scope = any(w[:2] == (x, y) for w in before)
            elif kind == 'minor':
                scope = any(w[0] == x for w in before)
            else:
                scope = x > max(w[0] for w in before) or v in vers
            if not scope:
                continue
            limit = LIMIT[kind]
            exact = vers.get(v)
            if kind == 'patch':
                sup = [vers[w][0] for w in allv if w[:2] == (x, y) and w > v]
            elif kind == 'minor':
                sup = [vers[w][0] for w in allv if w[0] == x and w > v]
            else:
                sup = [vers[w][0] for w in allv if w > v]
            supt = min(sup) if sup else None
            pub = exact[0] if exact else None
            status = 'tagged' if exact else ('skipped_superseded' if supt else
                                             ('missing' if bd(t, WINDOW_END) > limit else 'pending'))
            b = bd(t, pub) if pub else None
            bh = bd(t, pub, True) if pub else None
            eff = min(p for p in (pub, supt) if p) if (pub or supt) else None
            bare = BARE.get((img, vs(v)))
            rows.append(dict(
                image=img, repo=repo, upstream_tag=tag, version=vs(v), kind=kind, kind_vs_prev=kind_prev,
                prev_release=vs(prev) if prev else '', calver=int(x >= 2000),
                upstream_published=t.isoformat(), dhi_first_tag=pub.isoformat() if pub else '',
                dhi_first_pr=exact[2] if exact else '', dhi_run_id=exact[4] if exact else '',
                days=f'{(pub - t).total_seconds() / 86400:.2f}' if pub else '',
                bdays=b if b is not None else '', bdays_ushol=bh if bh is not None else '',
                limit_bdays=limit, over=int(b > limit) if b is not None else '',
                over_ushol=int(bh > limit) if bh is not None else '',
                status=status, superseded_at=supt.isoformat() if supt else '',
                bdays_effective=bd(t, eff) if eff else '', bdays_to_asof=bd(t, WINDOW_END),
                image_last_push=lastpush.isoformat(), image_stale_30d=int((WINDOW_END - lastpush).days > 30),
                dhi_first_bare_tag=bare.isoformat() if bare else '', bdays_bare=bd(t, bare) if bare else ''))
    return rows, vlog


# ---- timing (run id -> run start) ------------------------------------------
def load_calib(data):
    cal = sorted((int(a), P(b)) for a, b in (l.split() for l in open(os.path.join(data, 'calib.tsv')) if l.strip()))
    return cal


def est_run_start(cal, ids, rid):
    i = bisect.bisect(ids, rid)
    if i == 0 or i == len(ids):
        return None
    (a, ta), (b, tb) = cal[i - 1], cal[i]
    return ta + (tb - ta) * ((rid - a) / (b - a))


def timing(rows, data):
    cal = load_calib(data); ids = [c[0] for c in cal]
    nonmono = sum(1 for i in range(1, len(cal)) if cal[i][1] < cal[i - 1][1])
    lags = []
    for r in rows:
        r['est_run_start'] = ''; r['log_lag_hours'] = ''; r['bdays_earliest_push'] = ''
        if not r['dhi_run_id']:
            continue
        e = est_run_start(cal, ids, int(r['dhi_run_id']))
        if not e:
            continue
        pub = P(r['dhi_first_tag'])
        lag = (pub - e).total_seconds() / 3600
        lags.append(lag)
        r['est_run_start'] = e.isoformat(); r['log_lag_hours'] = f'{lag:.1f}'
        r['bdays_earliest_push'] = bd(P(r['upstream_published']), min(e, pub))
    for r in rows:  # rows without a run estimate keep the log time
        if r['status'] == 'tagged' and r['bdays_earliest_push'] == '':
            r['bdays_earliest_push'] = r['bdays']
    lags.sort(); n = len(lags)
    return dict(calibration_points=len(cal), calibration_nonmonotonic=nonmono, first_tag_commits_with_run=n,
                lag_hours_median=round(statistics.median(lags), 1), lag_hours_p90=round(lags[int(.9 * n)], 1),
                lag_hours_p99=round(lags[int(.99 * n)], 1), lag_hours_max=round(lags[-1], 1),
                lag_over_24h=sum(l > 24 for l in lags), lag_over_72h=sum(l > 72 for l in lags))


# ---- escape clause ---------------------------------------------------------
def V(s):
    m = re.search(r'(\d+)\.(\d+)(?:\.(\d+))?', s or '')
    return tuple(int(x or 0) for x in m.groups()) if m else None


def inrange(v, rng):
    for part in (rng or '').split('||'):
        ok = True
        for c in part.split(','):
            c = c.strip()
            m = re.match(r'(<=|>=|<|>|=)?\s*v?([\d.]+)', c)
            if not m:
                continue
            op, w = m.group(1) or '=', V(m.group(2))
            if w is None:
                continue
            ok &= {'<': v < w, '<=': v <= w, '>': v > w, '>=': v >= w, '=': v == w}[op]
        if ok and part.strip():
            return True
    return False


def is_late(r):
    return r['kind'] in ('minor', 'major') and ((r['status'] == 'tagged' and r['over'] == 1) or r['status'] == 'missing')


def escape(rows, data):
    """Advisory known by the DHI tag (or by ESCAPE_END_MISSING) whose bounded range covers the version
    and whose patched version is later on the same major -> excused_candidate."""
    out = []
    ST = {}
    for d in ('advisories', 'gadv'):
        fn = os.path.join(data, d, '_status.json')
        ST[d] = json.load(open(fn)) if os.path.exists(fn) else {}
    for r in rows:
        r['escape'] = ''; r['escape_evidence'] = ''
        if not is_late(r):
            continue
        v = V(r['version'])
        end = P(r['dhi_first_tag']) if r['dhi_first_tag'] else ESCAPE_END_MISSING
        hits = []; src_any = False
        for d in ('advisories', 'gadv'):
            fn = os.path.join(data, d, r['repo'].replace('/', '__') + '.json')
            try:
                A = json.load(open(fn))
            except Exception:
                A = []
            if not isinstance(A, list):
                A = []
            if A:
                src_any = True
            for a in A:
                pub = a.get('published_at')
                if not pub or P(pub) > end:
                    continue
                for vv in a.get('vulnerabilities') or []:
                    rng = vv.get('vulnerable_version_range') or ''
                    pv = vv.get('patched_versions') or ''
                    if '<' not in rng:
                        continue
                    later = [q for q in (V(x) for x in re.split(r'[,;]| and ', pv)) if q and q > v and q[0] == v[0]]
                    if inrange(v, rng) and later:
                        hits.append(f"{a['ghsa_id']}|pub {pub[:10]}|range {rng}|patched {pv}")
        if hits:
            cls = 'excused_candidate'
        elif src_any:
            cls = 'no_public_advisory'          # advisories exist for the project; none supports the exemption
        elif all(ST[d].get(r['repo'], {}).get('result') == 'ok_empty' for d in ('advisories', 'gadv')):
            cls = 'no_advisories_returned'      # both endpoints answered HTTP 200 with an empty list
        else:
            cls = 'fetch_error_or_unverified'   # an endpoint errored, or no HTTP status was recorded
        r['escape'] = cls; r['escape_evidence'] = ' ; '.join(sorted(set(hits)))[:500]
        out.append(dict(image=r['image'], repo=r['repo'], version=r['version'], kind=r['kind'], status=r['status'],
                        bdays=r['bdays'], escape=cls, evidence=r['escape_evidence']))
    return out


ESC_CLASSES = ('excused_candidate', 'no_public_advisory', 'no_advisories_returned', 'fetch_error_or_unverified')


def vex_summary(data):
    d = os.path.join(data, 'vex'); c = collections.Counter(); n = 0
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if not f.endswith('.json'):
                continue
            try:
                doc = json.load(open(os.path.join(d, f)))
            except Exception:
                continue
            n += 1
            for s in doc.get('statements', []):
                c[s.get('status', '')] += 1
    return dict(vex_documents=n, vex_statement_status=dict(sorted(c.items())))


# ---- day-counting variants (skeptic gate) ------------------------------------
def _nth_sunday(y, m, n):
    d = D.date(y, m, 1)
    d += D.timedelta(days=(6 - d.weekday()) % 7)
    return d + D.timedelta(weeks=n - 1)


def pacific(dt):
    """UTC datetime -> naive US Pacific local time (US DST rule since 2007; no tz database needed)."""
    y = dt.year
    start = D.datetime.combine(_nth_sunday(y, 3, 2), D.time(10), UTC)   # 02:00 PST
    end = D.datetime.combine(_nth_sunday(y, 11, 1), D.time(9), UTC)     # 02:00 PDT
    off = -7 if start <= dt < end else -8
    return (dt + D.timedelta(hours=off)).replace(tzinfo=None)


def bd_dates(a, b, hol=False):
    """Same rule as bd() on plain dates."""
    n = 0; x = a
    while x < b:
        x += D.timedelta(days=1)
        if x.weekday() < 5 and not (hol and x in US_HOLIDAYS):
            n += 1
    return n


def weekday_hours(a, b):
    """Elapsed hours between naive datetimes a<b that fall on Mon-Fri."""
    if b <= a:
        return 0.0
    tot = 0.0; x = a
    while x < b:
        nxt = min(b, D.datetime.combine(x.date() + D.timedelta(days=1), D.time()))
        if x.weekday() < 5:
            tot += (nxt - x).total_seconds() / 3600
        x = nxt
    return tot


def day_rules(rows):
    """Per tagged row: Pacific-date bd, earliest-push variants, weekday hours, 0.y.0-as-major limit, all-favourable."""
    for r in rows:
        zero = r['kind'] == 'minor' and r['version'].startswith('0.')
        r['limit_zero_as_major'] = 7 if (r['kind'] == 'major' or zero) else 2
        for k in ('bdays_pt', 'bdays_fav', 'wkh_utc', 'wkh_pt', 'over_fav'):
            r[k] = ''
        if r['status'] != 'tagged':
            continue
        t = P(r['upstream_published']); pub = P(r['dhi_first_tag'])
        early = min(pub, P(r['est_run_start'])) if r['est_run_start'] else pub
        r['bdays_pt'] = bd_dates(pacific(t).date(), pacific(pub).date())
        r['bdays_fav'] = bd_dates(pacific(t).date(), pacific(early).date(), hol=True)
        r['wkh_utc'] = round(weekday_hours(t.replace(tzinfo=None), pub.replace(tzinfo=None)), 2)
        r['wkh_pt'] = round(weekday_hours(pacific(t), pacific(pub)), 2)
        r['over_fav'] = int(r['bdays_fav'] > r['limit_zero_as_major'])


# (label, value(row), limit(row)); late when value > limit. Dedup: late when every image of the release is late.
def _lim(r):
    return r['limit_bdays']


RULES = [
    ('headline: UTC dates', lambda r: r['bdays'], _lim),
    ('US holidays removed', lambda r: r['bdays_ushol'], _lim),
    ('Pacific dates', lambda r: r['bdays_pt'], _lim),
    ('earliest push (est. run start)', lambda r: r['bdays_earliest_push'], _lim),
    ('bare x.y.z tag only (rows that have one)', lambda r: r['bdays_bare'], _lim),
    ('elapsed weekday hours > 48 / 168, UTC', lambda r: r['wkh_utc'], lambda r: 24 * r['limit_bdays']),
    ('elapsed weekday hours > 48 / 168, Pacific', lambda r: r['wkh_pt'], lambda r: 24 * r['limit_bdays']),
    ('Pacific + US holidays + earliest push', lambda r: r['bdays_fav'], _lim),
    ('0.y.0 treated as major (7 bd)', lambda r: r['bdays'], lambda r: r['limit_zero_as_major']),
    ('all Docker-favourable at once (Pacific, holidays, earliest push, 0.y.0 at 7)', lambda r: r['bdays_fav'], lambda r: r['limit_zero_as_major']),
    ('over 7 bd', lambda r: r['bdays'], lambda r: 7),
]


def rule_counts(rows, kind, rule, keep=lambda r: True):
    lab, val, lim = rule
    t = [r for r in rows if r['kind'] == kind and r['status'] == 'tagged' and val(r) != '' and keep(r)]
    late = [r for r in t if val(r) > lim(r)]
    g = collections.defaultdict(list)
    for r in t:
        g[(r['repo'], r['version'])].append(val(r) > lim(r))
    dl = sum(all(x) for x in g.values())
    return dict(rule=lab, tagged=len(t), late=len(late), pct=pct(len(late), len(t)),
                dedup_tagged=len(g), dedup_late=dl, dedup_pct=pct(dl, len(g)))


# ---- dedup (distinct upstream repo+version) ------------------------------------
def dedup_block(rows, kind, keep=lambda r: True):
    g = collections.defaultdict(list)
    for r in rows:
        if r['kind'] == kind and keep(r):
            g[(r['repo'], r['version'])].append(r)
    tagged = {k: v for k, v in g.items() if any(r['status'] == 'tagged' for r in v)}
    best = {k: min((r for r in v if r['status'] == 'tagged'), key=lambda r: (r['bdays'], r['dhi_first_tag'], r['image']))
            for k, v in tagged.items()}
    miss = {k: v for k, v in g.items() if k not in tagged and any(r['status'] == 'missing' for r in v)}
    lim = LIMIT[kind]
    out = dict(in_scope=len(g), tagged=len(tagged), over_2bd=sum(b['bdays'] > 2 for b in best.values()),
               over_7bd=sum(b['bdays'] > 7 for b in best.values()),
               over_limit=sum(b['bdays'] > lim for b in best.values()),
               median_bdays=statistics.median([b['bdays'] for b in best.values()]) if best else None,
               missing=len(miss),
               missing_on_active_image=sum(any(r['status'] == 'missing' and r['image_stale_30d'] == 0 for r in v)
                                           for v in miss.values()))
    out['over_limit_pct'] = pct(out['over_limit'], out['tagged'])
    late = sorted((b for b in best.values() if b['bdays'] > lim), key=lambda b: (-b['bdays'], b['repo']))
    out['late'] = [f"{b['repo']} {b['version']}: {b['bdays']} bd, first shipped as {b['image']} "
                   f"({b['upstream_published'][:10]} -> {b['dhi_first_tag'][:10]}; "
                   f"{len(tagged[(b['repo'], b['version'])])} image(s) tagged)" for b in late] if kind == 'major' else len(late)
    return out


# ---- licences --------------------------------------------------------------------
OSI = {'0BSD', 'AFL-3.0', 'AGPL-3.0', 'AGPL-3.0-only', 'AGPL-3.0-or-later', 'Apache-2.0', 'Artistic-2.0', 'BSD-2-Clause',
       'BSD-3-Clause', 'BSD-3-Clause-Clear', 'BSL-1.0', 'CDDL-1.0', 'ECL-2.0', 'EPL-1.0', 'EPL-2.0', 'EUPL-1.1', 'EUPL-1.2',
       'GPL-2.0', 'GPL-2.0-only', 'GPL-2.0-or-later', 'GPL-3.0', 'GPL-3.0-only', 'GPL-3.0-or-later', 'ISC', 'LGPL-2.1',
       'LGPL-2.1-only', 'LGPL-2.1-or-later', 'LGPL-3.0', 'LGPL-3.0-only', 'LGPL-3.0-or-later', 'MIT', 'MIT-0', 'MPL-2.0',
       'MS-PL', 'MS-RL', 'NCSA', 'OSL-3.0', 'PostgreSQL', 'UPL-1.0', 'Unlicense', 'Zlib', 'BlueOak-1.0.0', 'Python-2.0',
       'OFL-1.1', 'Vim', 'PHP-3.01', 'W3C', 'MulanPSL-2.0'}
NON_OSI = {'BUSL-1.1', 'SSPL-1.0', 'Elastic-2.0', 'CC-BY-NC-4.0', 'CC-BY-NC-SA-4.0', 'Commons-Clause', 'RSAL-1.0'}


def licences(data, repos):
    """repo -> dict(spdx, oss: 'yes'|'no'|'unknown', basis). license_review.csv (checked in) overrides the API."""
    rev = {}
    fn = os.path.join(HERE, 'license_review.csv')
    if os.path.exists(fn):
        for r in csv.DictReader(open(fn)):
            rev[r['repo']] = r
    out = {}
    for repo in sorted(repos):
        api = {}
        p = os.path.join(data, 'license', repo.replace('/', '__') + '.json')
        if os.path.exists(p):
            api = json.load(open(p))
        sp = api.get('spdx_id') or ''
        if repo in rev:
            r = rev[repo]
            out[repo] = dict(spdx=r['spdx_ids'], oss=r['oss'], basis='review: ' + r['note'], api_spdx=sp)
        elif sp in OSI:
            out[repo] = dict(spdx=sp, oss='yes', basis='GitHub licence API, OSI-approved id', api_spdx=sp)
        elif sp in NON_OSI:
            out[repo] = dict(spdx=sp, oss='no', basis='GitHub licence API, non-OSI id', api_spdx=sp)
        else:
            out[repo] = dict(spdx=sp or 'none', oss='unknown', basis='GitHub licence API: ' + (sp or f"http {api.get('http')}"), api_spdx=sp)
    return out


# ---- fresh log read ------------------------------------------------------------
def fresh_status(rows, data, mapping_csv):
    """Re-evaluate untagged rows against the log as of its current HEAD (log_meta head_time), same releases."""
    meta = load_log_meta(data)
    fresh = P(meta['head_time'])
    F, _ = load_firsts(data, cutoff=fresh)
    for r in rows:
        v = tuple(map(int, r['version'].split('.'))); x, y, z = v
        vers = F.get(r['image'], {})
        if r['status'] == 'tagged':
            r['status_fresh'] = 'tagged'; r['dhi_first_tag_fresh'] = r['dhi_first_tag']; r['bdays_fresh'] = r['bdays']
            continue
        t = P(r['upstream_published']); exact = vers.get(v)
        if r['kind'] == 'patch':
            sup = [vers[w][0] for w in vers if w[:2] == (x, y) and w > v]
        elif r['kind'] == 'minor':
            sup = [vers[w][0] for w in vers if w[0] == x and w > v]
        else:
            sup = [vers[w][0] for w in vers if w > v]
        if exact:
            r['status_fresh'] = 'tagged'; r['dhi_first_tag_fresh'] = exact[0].isoformat(); r['bdays_fresh'] = bd(t, exact[0])
        else:
            r['status_fresh'] = 'skipped_superseded' if sup else ('missing' if bd(t, fresh) > r['limit_bdays'] else 'pending')
            r['dhi_first_tag_fresh'] = ''; r['bdays_fresh'] = ''
        r['bdays_to_fresh'] = bd(t, fresh)
    for r in rows:
        r.setdefault('bdays_to_fresh', bd(P(r['upstream_published']), fresh))
    return fresh


# ---- recount comparison ----------------------------------------------------------
def recount_match(rows, data):
    fn = os.path.join(data, 'recount', 'recount.csv')
    if not os.path.exists(fn):
        return None
    R = {}
    for r in csv.DictReader(open(fn)):
        if r['dhi_first'] and r['bd'] != '':
            R[(r['image'], r['version'])] = int(r['bd'])
    shared = [(r, R[(r['image'], r['version'])]) for r in rows
              if r['status'] == 'tagged' and (r['image'], r['version']) in R]
    out = dict(source='data/recount/recount.csv (independent 25-image recount; its rule removes US federal holidays)',
               shared_tagged=len(shared), shared_minor=sum(r['kind'] == 'minor' for r, _ in shared),
               shared_major=sum(r['kind'] == 'major' for r, _ in shared))
    for lab, col in (('headline_rule', 'bdays'), ('us_holidays_removed_rule', 'bdays_ushol')):
        out[lab] = dict(identical=sum(r[col] == b for r, b in shared),
                        identical_minor=sum(r[col] == b for r, b in shared if r['kind'] == 'minor'),
                        differ=[f"{r['image']} {r['version']}: ours {r[col]} vs recount {b}" for r, b in shared if r[col] != b])
    return out


# ---- summary ---------------------------------------------------------------
def pct(a, b):
    return round(100 * a / b, 1) if b else None


def summarize(rows, vlog, tim, esc, data, mapping_csv):
    S = collections.OrderedDict()
    meta = load_log_meta(data)
    manifest = json.load(open(os.path.join(data, 'manifest.json')))
    cands, source = load_candidates(mapping_csv)
    S['parameters'] = dict(
        window_start=WINDOW_START.isoformat(), window_end_and_as_of=WINDOW_END.isoformat(),
        log_cutoff=meta['cutoff'], log_cutoff_commit=meta.get('cutoff_commit'),
        log_fresh_head=meta.get('head'), log_fresh_head_time=meta.get('head_time'),
        business_day_rule='weekdays strictly after the upstream publish date up to and including the DHI first-tag date, both as UTC calendar dates; *_ushol also removes US federal holidays (observed)',
        us_holidays=sorted(d.isoformat() for d in US_HOLIDAYS),
        reading_A='semver form: major = x.0.0, minor = x.y.0 (y>0), patch = x.y.z (z>0); limits 7/2 bd',
        reading_B='all non-major updates fall under the 2-bd Minor row',
        dhi_tag_rule='first docker-hardened-images/log commit of ANY tag whose version is x.y.z (FIPS/dev/alpine included); sensitivity: first bare x.y.z tag',
        clock_start='upstream GitHub release published_at (non-draft, non-prerelease, tag matches x.y.z)',
        data_retrieved=dict(sorted((k, v['retrieved_at']) for k, v in manifest.items()))
    )
    imgs_rows = {r['image'] for r in rows}
    S['universe'] = dict(
        catalog_images=len(cands), images_with_candidate_repo=sum(1 for v in cands.values() if v),
        images_with_candidates_tried=len({x[0] for x in vlog}),
        images_validated=len({x[0] for x in vlog if x[4] == 'OK'}),
        images_with_in_window_releases=len(imgs_rows), upstream_repos=len({r['repo'] for r in rows}), rows=len(rows))
    K = {}
    for kind in ('major', 'minor', 'patch'):
        k = [r for r in rows if r['kind'] == kind]
        t = [r for r in k if r['status'] == 'tagged']
        b = [r['bdays'] for r in t]; lim = LIMIT[kind]
        miss = [r for r in k if r['status'] == 'missing']
        K[kind] = dict(in_scope=len(k), tagged=len(t), median_bdays=statistics.median(b) if b else None,
                       over_limit=sum(x > lim for x in b), over_limit_pct=pct(sum(x > lim for x in b), len(t)),
                       over_limit_ushol=sum(r['over_ushol'] for r in t),
                       over_limit_earliest_push=sum(r['bdays_earliest_push'] > lim for r in t),
                       over_2bd=sum(x > 2 for x in b), over_7bd=sum(x > 7 for x in b),
                       skipped_superseded=sum(r['status'] == 'skipped_superseded' for r in k),
                       missing=len(miss), missing_active_image=sum(r['image_stale_30d'] == 0 for r in miss),
                       missing_stale_image=sum(r['image_stale_30d'] == 1 for r in miss),
                       pending=sum(r['status'] == 'pending' for r in k), calver=sum(r['calver'] for r in k))
        dd = {}
        for r in t:
            key = (r['repo'], r['version']); dd[key] = min(dd.get(key, 99999), r['bdays'])
        K[kind]['dedup_repo_version_tagged'] = len(dd)
        K[kind]['dedup_repo_version_over_limit'] = sum(x > lim for x in dd.values())
        tb = [r for r in t if r['bdays_bare'] != '']
        K[kind]['bare_tag_subset'] = len(tb)
        K[kind]['bare_tag_over_limit'] = sum(r['bdays_bare'] > lim for r in tb)
        K[kind]['any_variant_over_limit_same_subset'] = sum(r['bdays'] > lim for r in tb)
    S['reading_A'] = K
    mt = [r for r in rows if r['kind'] == 'minor' and r['status'] == 'tagged']
    late = [r for r in mt if r['over'] == 1]
    S['minor_detail'] = dict(
        by_half={h: dict(tagged=len(x), over=sum(r['over'] for r in x), pct=pct(sum(r['over'] for r in x), len(x)))
                 for h, x in (('2026H1', [r for r in mt if r['upstream_published'][:7] < '2026-07']),
                              ('2026H2', [r for r in mt if r['upstream_published'][:7] >= '2026-07']))},
        late_spread={'3': sum(r['bdays'] == 3 for r in late), '4-5': sum(4 <= r['bdays'] <= 5 for r in late),
                     '6-10': sum(6 <= r['bdays'] <= 10 for r in late), '>10': sum(r['bdays'] > 10 for r in late)},
        late_zero_major=sum(r['version'].startswith('0.') for r in late),
        late_on_borderline_3bd=sum(r['bdays'] == 3 for r in late))
    nm = [r for r in rows if r['kind'] != 'major' and r['status'] == 'tagged']
    dd = {}
    for r in nm:
        key = (r['repo'], r['version']); dd[key] = min(dd.get(key, 99999), r['bdays'])
    S['reading_B_non_major'] = dict(tagged=len(nm), over_2bd=sum(r['over'] for r in nm),
                                    pct=pct(sum(r['over'] for r in nm), len(nm)),
                                    over_2bd_ushol=sum(r['over_ushol'] for r in nm),
                                    dedup_tagged=len(dd), dedup_over_2bd=sum(x > 2 for x in dd.values()))
    S['classification_check'] = dict(
        in_scope_rows_where_form_and_prev_release_disagree=sum(
            1 for r in rows if r['kind_vs_prev'] not in ('first', r['kind'])),
        minor_if_classified_vs_prev_release=dict(
            in_scope=sum(1 for r in rows if r['kind_vs_prev'] == 'minor'),
            tagged=sum(1 for r in rows if r['kind_vs_prev'] == 'minor' and r['status'] == 'tagged'),
            over_2bd=sum(1 for r in rows if r['kind_vs_prev'] == 'minor' and r['status'] == 'tagged' and r['bdays'] > 2)),
        examples=[f"{r['image']} {r['version']} form={r['kind']} prev={r['prev_release']}"
                  for r in rows if r['kind_vs_prev'] not in ('first', r['kind'])][:10])
    S['timing_source'] = tim
    ec = collections.Counter((e['status'] if e['status'] == 'missing' else 'late_tagged', e['escape']) for e in esc)
    S['escape_clause'] = dict(
        classes=dict(excused_candidate='an advisory published by the DHI date (or 22 Dec if missing) covers the version, has an upper bound, and names a later patched version on the same major',
                     no_public_advisory='the project has advisories in at least one source, none supports the exemption',
                     no_advisories_returned='both endpoints answered HTTP 200 with an empty list',
                     fetch_error_or_unverified='an endpoint errored, or no HTTP status was recorded for it'),
        sources_used=['GitHub repository security advisories: GET /repos/{repo}/security-advisories?state=published',
                      "GitHub global advisory database, reviewed, ecosystem go: GET /advisories?ecosystem=go&affects=github.com/{repo}"],
        caveat='advisory version ranges and patched versions are as GitHub shows them at fetch time; an advisory edited after publication (e.g. GHSA-qm8v-g4f9-qhjx, published 27 Aug before istio 1.31.0 existed, updated 4 Dec) may have gained its range after Docker shipped',
        sources_not_used=['DHI VEX documents (docker-hardened-images/advisories vex/): read and summarised below, not used to classify; they are current statements, not as of each release',
                          'Go vulndb (vuln.go.dev) directly', 'OSV.dev', 'NVD'],
        late_tagged=dict(total=sum(v for (s, _), v in ec.items() if s == 'late_tagged'),
                         **{c: ec[('late_tagged', c)] for c in ESC_CLASSES}),
        missing=dict(total=sum(v for (s, _), v in ec.items() if s == 'missing'),
                     **{c: ec[('missing', c)] for c in ESC_CLASSES}),
        repos_by_class={c: len({e['repo'] for e in esc if e['escape'] == c}) for c in ESC_CLASSES},
        excused_candidates=[f"{e['image']} {e['version']} ({e['status']}): {e['evidence'][:120]}" for e in esc if e['escape'] == 'excused_candidate'],
        **vex_summary(data))
    seen = {}
    for r in sorted(late, key=lambda r: (-r['bdays'], r['upstream_published'], r['image'])):
        seen.setdefault((r['repo'], r['version']), r)
    S['worst_minors_worst_image_all_projects'] = [f"{r['image']} {r['version']}: {r['bdays']} bd ({r['upstream_published'][:10]} -> {r['dhi_first_tag'][:10]})"
                               for r in list(seen.values())[:15]]
    S['majors_over_7bd'] = [f"{r['image']} {r['version']}: {r['bdays']} bd" for r in
                            sorted((r for r in rows if r['kind'] == 'major' and r['over'] == 1), key=lambda r: -r['bdays'])]
    S['still_missing'] = {k: [f"{r['image']} {r['version']} (published {r['upstream_published'][:10]}, {r['bdays_to_asof']} bd, {'stale image' if r['image_stale_30d'] else 'active image'})"
                              for r in rows if r['kind'] == k and r['status'] == 'missing'] for k in ('major', 'minor')}
    return S


def extra_summary(S, rows, data, fresh):
    # 1. dedup headline
    S['headline_dedup'] = dict(
        unit='distinct upstream (repo, version); a release counts as shipped at its earliest image; late only if every image tagging it was late',
        minor=dedup_block(rows, 'minor'), major=dedup_block(rows, 'major'))
    # 2. licences
    L = licences(data, {r['repo'] for r in rows})
    for r in rows:
        r['oss'] = L[r['repo']]['oss']; r['license_spdx'] = L[r['repo']]['spdx']
    oss = lambda r: r['oss'] != 'no'
    def block(keep):
        out = {}
        for kind in ('minor', 'major'):
            t = [r for r in rows if r['kind'] == kind and r['status'] == 'tagged' and keep(r)]
            d = dedup_block(rows, kind, keep)
            out[kind] = dict(per_image=dict(tagged=len(t), over_limit=sum(r['over'] for r in t),
                                            over_limit_pct=pct(sum(r['over'] for r in t), len(t)),
                                            over_7bd=sum(r['bdays'] > 7 for r in t),
                                            missing=sum(1 for r in rows if r['kind'] == kind and r['status'] == 'missing' and keep(r))),
                             dedup={k: d[k] for k in ('tagged', 'over_limit', 'over_limit_pct', 'over_7bd', 'missing', 'late')})
        return out
    imgs = collections.defaultdict(set)
    for r in rows:
        imgs[r['repo']].add(r['image'])
    S['licence'] = dict(
        rule='OSI-approved SPDX id -> open source; dual/tri-licensed with any OSI option -> open source; BUSL/SSPL/Elastic-2.0-only/RSAL/Commons Clause etc. -> not open source. GitHub licence API, overridden by license_review.csv (checked in, with the basis for each).',
        repos=len(L), open_source=sum(v['oss'] == 'yes' for v in L.values()),
        not_open_source=sum(v['oss'] == 'no' for v in L.values()), unknown=sum(v['oss'] == 'unknown' for v in L.values()),
        excluded=[f"{k} ({v['spdx']}): images {', '.join(sorted(imgs[k]))}; {v['basis']}" for k, v in sorted(L.items()) if v['oss'] == 'no'],
        unknown_repos=[f"{k} ({v['basis']})" for k, v in sorted(L.items()) if v['oss'] == 'unknown'],
        excluded_rows=dict(minor_late=sum(1 for r in rows if r['oss'] == 'no' and r['kind'] == 'minor' and r['over'] == 1),
                           major_late=sum(1 for r in rows if r['oss'] == 'no' and r['kind'] == 'major' and r['over'] == 1)),
        headline_open_source_only=block(oss))
    # 3. day-counting rules
    S['day_rules'] = dict(
        minor=[rule_counts(rows, 'minor', R) for R in RULES],
        major=[rule_counts(rows, 'major', R) for R in RULES if '0.y.0' not in R[0] or 'all' in R[0]],
        pacific_time='US Pacific local dates (PST/PDT by the post-2007 US DST rule)',
        weekday_hours='elapsed hours from upstream publish to first DHI tag, counting only Mon-Fri hours; limit 48 h (minor) / 168 h (major); no holidays')
    b3 = [r for r in rows if r['kind'] == 'minor' and r['status'] == 'tagged' and r['bdays'] == 3]
    S['day_rules']['minor_late_at_exactly_3bd'] = dict(
        rows=len(b3), over_48_weekday_hours_utc=sum(r['wkh_utc'] > 48 for r in b3),
        on_time_under_pacific_dates=sum(r['bdays_pt'] <= 2 for r in b3),
        dedup=len({(r['repo'], r['version']) for r in b3}))
    # 5. superseded
    sup = {}
    for kind in ('minor', 'major'):
        k = [r for r in rows if r['kind'] == kind and r['status'] == 'skipped_superseded']
        sup[kind] = dict(superseded=len(k), later_version_after_2bd=sum(r['bdays_effective'] > 2 for r in k),
                         later_version_after_7bd=sum(r['bdays_effective'] > 7 for r in k))
    sup['note'] = 'excluded from the late rate; bdays_effective = business days to the first later DHI version on the same major (minor) / any later version (major)'
    S['superseded'] = sup
    # 4. still missing: 22 Dec and fresh log read
    def miss_lists(col, todays):
        out = {}
        for kind in ('major', 'minor'):
            m = [r for r in rows if r['kind'] == kind and r[col] == 'missing']
            g = {(r['repo'], r['version']) for r in m}
            tagged_any = {(r['repo'], r['version']) for r in rows if r['kind'] == kind and r[col] == 'tagged'}
            act = [r for r in m if r['image_stale_30d'] == 0]
            out[kind] = dict(per_image=len(m), active_image=len(act), stale_image=len(m) - len(act),
                             dedup=len(g - tagged_any),
                             active_image_list=[f"{r['image']} {r['version']} (published {r['upstream_published'][:10]}, {r[todays]} bd)"
                                                for r in sorted(act, key=lambda r: (r['image'], r['version']))])
        return out
    S['still_missing_22dec'] = dict(as_of=WINDOW_END.isoformat(), log_cutoff=load_log_meta(data)['cutoff'],
                                    active_rule='image had a log push in the 30 days before 22 Dec', **miss_lists('status', 'bdays_to_asof'))
    landed = [r for r in rows if r['status'] in ('missing', 'pending') and r['status_fresh'] == 'tagged']
    S['still_missing_fresh'] = dict(
        log_head=load_log_meta(data)['head'], log_head_time=fresh.isoformat(),
        note='same releases (published by 22 Dec); DHI tags read up to log_head_time; missing = untagged, nothing later in the line, past the limit at log_head_time',
        **miss_lists('status_fresh', 'bdays_to_fresh'),
        landed_since_22dec=[f"{r['image']} {r['version']} ({r['kind']}): tagged {r['dhi_first_tag_fresh'][:16]}, {r['bdays_fresh']} bd"
                            for r in sorted(landed, key=lambda r: (r['image'], r['version']))])
    # 7. recount
    S['recount_match'] = recount_match(rows, data)


def _groups(rows, kinds, keep):
    g = collections.defaultdict(list)
    for r in rows:
        if r['kind'] in kinds and keep(r):
            g[(r['repo'], r['version'])].append(r)
    return g


def _best(v, col='status'):
    t = [r for r in v if r[col] == 'tagged']
    return min(t, key=lambda r: (r['bdays'], r['dhi_first_tag'], r['image'])) if t else None


def distinct_missing(rows, kind, keep, col, todays):
    """Distinct releases no image has tagged (per `col`), with at least one image row past the limit."""
    out = []
    for (repo, ver), v in sorted(_groups(rows, (kind,), keep).items()):
        if any(r[col] == 'tagged' for r in v) or not any(r[col] == 'missing' for r in v):
            continue
        m = [r for r in v if r[col] == 'missing']
        act = sorted(r['image'] for r in m if r['image_stale_30d'] == 0)
        out.append(dict(key=f"{repo} {ver}", published=m[0]['upstream_published'][:10], bd=max(r[todays] for r in m),
                        images=sorted(r['image'] for r in m), active_images=act,
                        escape=m[0]['escape']))
    return dict(count=len(out), on_active_image=sum(bool(x['active_images']) for x in out),
                stale_images_only=sum(not x['active_images'] for x in out),
                active_list=[f"{x['key']} (published {x['published']}, {x['bd']} bd; active image(s): {', '.join(x['active_images'])})"
                             for x in out if x['active_images']],
                stale_list=[f"{x['key']} (published {x['published']}, {x['bd']} bd; images: {', '.join(x['images'])})"
                            for x in out if not x['active_images']],
                escape={c: sum(x['escape'] == c for x in out) for c in ESC_CLASSES})


def headline(rows, fresh):
    """Every number on the headline base: distinct open-source upstream releases (repo, version).
    A release ships at its earliest image; it is late only if every image that tagged it was late."""
    oss = lambda r: r['oss'] != 'no'
    H = collections.OrderedDict(base='distinct open-source upstream releases (repo, version); shipped = earliest image tag; '
                                     'late under a rule only if every image that tagged it is late under that rule; '
                                     'missing = no image tagged it and at least one image row is past the limit')
    for kind in ('minor', 'major'):
        g = _groups(rows, (kind,), oss)
        best = {k: _best(v) for k, v in g.items()}
        best = {k: b for k, b in best.items() if b}
        bd_ = {k: b['bdays'] for k, b in best.items()}
        lim = LIMIT[kind]
        late = sorted((b for b in best.values() if b['bdays'] > lim), key=lambda b: (-b['bdays'], b['repo'], b['version']))
        x = collections.OrderedDict(
            in_scope=len(g), tagged=len(best), median_bdays=statistics.median(bd_.values()) if bd_ else None,
            over_2bd=sum(b > 2 for b in bd_.values()), over_2bd_pct=pct(sum(b > 2 for b in bd_.values()), len(bd_)),
            over_7bd=sum(b > 7 for b in bd_.values()), over_7bd_pct=pct(sum(b > 7 for b in bd_.values()), len(bd_)))
        m22 = distinct_missing(rows, kind, oss, 'status', 'bdays_to_asof')
        mfr = distinct_missing(rows, kind, oss, 'status_fresh', 'bdays_to_fresh')
        x['missing_22dec'] = m22['count']; x['missing_fresh'] = mfr['count']
        sup = [v for k, v in g.items() if k not in best and all(r['status'] == 'skipped_superseded' for r in v)]
        x['superseded'] = dict(count=len(sup),
                               docker_first_later_tag_after_2bd=sum(min(r['bdays_effective'] for r in v) > 2 for v in sup),
                               docker_first_later_tag_after_7bd=sum(min(r['bdays_effective'] for r in v) > 7 for v in sup))
        x['sensitivities'] = [rule_counts(rows, kind, R, oss) for R in RULES
                              if kind == 'minor' or '0.y.0' not in R[0] or 'all' in R[0]]
        x['escape_late'] = {c: sum(b['escape'] == c for b in late) for c in ESC_CLASSES}
        x['escape_late_list'] = [f"{b['repo']} {b['version']}: {b['escape_evidence'][:140]}" for b in late if b['escape'] == 'excused_candidate']
        x['escape_missing'] = m22['escape']
        x['late_list' if kind == 'major' else 'worst'] = [
            f"{b['repo']} {b['version']}: {b['bdays']} bd, first in {b['image']} ({b['upstream_published'][:10]} -> {b['dhi_first_tag'][:10]})"
            for b in (late if kind == 'major' else late[:15])]
        if kind == 'minor':
            x['bands'] = {'3': sum(b['bdays'] == 3 for b in late), '4-5': sum(4 <= b['bdays'] <= 5 for b in late),
                          '6-10': sum(6 <= b['bdays'] <= 10 for b in late), '>10': sum(b['bdays'] > 10 for b in late)}
            x['halves'] = {h: dict(tagged=len(bs), over_2bd=sum(b['bdays'] > 2 for b in bs), pct=pct(sum(b['bdays'] > 2 for b in bs), len(bs)))
                           for h, bs in (('2026H1 (published Jan-Jun)', [b for b in best.values() if b['upstream_published'][:7] < '2026-07']),
                                         ('2026H2 (published Jul-22 Dec)', [b for b in best.values() if b['upstream_published'][:7] >= '2026-07']))}
            x['late_zero_major_0y0'] = sum(b['version'].startswith('0.') for b in late)
            gb = _groups(rows, ('minor', 'patch'), oss)
            bb = [b for b in (_best(v) for v in gb.values()) if b]
            x['patches_included_reading_B'] = dict(tagged=len(bb), over_2bd=sum(b['bdays'] > 2 for b in bb),
                                                   pct=pct(sum(b['bdays'] > 2 for b in bb), len(bb)))
            OPEN_CORE = {r['repo'] for r in csv.DictReader(open(os.path.join(HERE, 'license_review.csv'))) if r.get('open_core') == 'yes'}
            oc = lambda r: oss(r) and r['repo'] not in OPEN_CORE
            go = _groups(rows, ('minor',), oc)
            bo = [b for b in (_best(v) for v in go.values()) if b]
            x['without_open_core'] = dict(definition='license_review.csv open_core=yes: open-core, or dual/tri-licensed with a non-OSI option', open_core_repos=sorted(OPEN_CORE), tagged=len(bo), over_2bd=sum(b['bdays'] > 2 for b in bo),
                                          pct=pct(sum(b['bdays'] > 2 for b in bo), len(bo)))
        x['missing_22dec_detail'] = m22
        x['missing_fresh_detail'] = dict(log_head_time=fresh.isoformat(), **mfr)
        H[kind] = x
    return H


def recount_only(rows, data):
    """Classify recount minor releases (in catalog window) that are absent from our rows."""
    fn = os.path.join(data, 'recount', 'recount.csv')
    if not os.path.exists(fn):
        return None
    ours = {(r['image'], r['version']) for r in rows}
    census_imgs = {r['image'] for r in rows}
    out = collections.defaultdict(list)
    for r in csv.DictReader(open(fn)):
        if r['kind'] != 'minor' or r['before_catalog'] == 'True' or (r['image'], r['version']) in ours:
            continue
        tagged = bool(r['dhi_first'])
        if not tagged:
            c = 'not_yet_shipped'
        elif 'chart' in r['image']:
            c = 'helm_chart_excluded_by_design'
        elif r['image'] not in census_imgs:
            c = 'matching_miss'
        elif r['source'] != 'release':
            c = 'no_github_release_excluded_by_design'
        else:
            c = 'classification_or_version_list_difference'
        out[c].append(f"{r['image']} {r['version']}" + (f" ({r['bd']} bd{', late' if int(r['bd']) > 2 else ''})" if tagged else ''))
    return dict(total=sum(map(len, out.values())),
                shipped=sum(len(v) for k, v in out.items() if k != 'not_yet_shipped'),
                late_shipped=sum('late' in x for v in out.values() for x in v),
                **{k: dict(count=len(v), late=sum('late' in x for x in v), rows=v) for k, v in sorted(out.items())})


def per_image(rows):
    out = []
    by = collections.defaultdict(list)
    for r in rows:
        by[r['image']].append(r)
    for img in sorted(by):
        rr = by[img]; d = dict(image=img, repo=rr[0]['repo'])
        for kind in ('major', 'minor', 'patch'):
            k = [r for r in rr if r['kind'] == kind]; t = [r for r in k if r['status'] == 'tagged']
            d[f'{kind}_in_scope'] = len(k); d[f'{kind}_tagged'] = len(t)
            d[f'{kind}_over'] = sum(r['over'] for r in t)
            d[f'{kind}_max_bdays'] = max((r['bdays'] for r in t), default='')
            d[f'{kind}_missing'] = sum(r['status'] == 'missing' for r in k)
        d['image_last_push'] = rr[0]['image_last_push']; d['image_stale_30d'] = rr[0]['image_stale_30d']
        out.append(d)
    return out


def write_csv(fn, rows):
    with open(fn, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)


def main():
    a = sys.argv[1:]
    data = a[a.index('--data') + 1] if '--data' in a else os.path.join(HERE, 'data')
    out = a[a.index('--out') + 1] if '--out' in a else os.path.join(HERE, 'out')
    mapping = os.path.join(HERE, 'mapping.csv')
    os.makedirs(out, exist_ok=True)
    rows, vlog = census(data, mapping)
    tim = timing(rows, data)
    day_rules(rows)
    fresh = fresh_status(rows, data, mapping)
    esc = escape(rows, data)
    S = summarize(rows, vlog, tim, esc, data, mapping)
    extra_summary(S, rows, data, fresh)
    S['recount_match']['recount_only_minors'] = recount_only(rows, data)
    H = headline(rows, fresh)
    S = collections.OrderedDict([('parameters', S['parameters']), ('headline', H)] +
                                [(k, v) for k, v in S.items() if k != 'parameters'])
    write_csv(os.path.join(out, 'rows.csv'), rows)
    write_csv(os.path.join(out, 'escape.csv'), esc)
    write_csv(os.path.join(out, 'per_image.csv'), per_image(rows))
    with open(os.path.join(out, 'validation.tsv'), 'w') as f:
        f.write('image\trepo\tdhi_versions_2026\tmatched\tstatus\n')
        for x in vlog:
            f.write('\t'.join(map(str, x)) + '\n')
    with open(os.path.join(out, 'summary.json'), 'w') as f:
        json.dump(S, f, indent=1, sort_keys=False, default=str); f.write('\n')
    A = S['reading_A']
    print(f"SM-039 DHI version-update SLA | window {WINDOW_START.date()}..{WINDOW_END.date()} | log cutoff {S['parameters']['log_cutoff']}")
    print(f"images {S['universe']['images_with_in_window_releases']} / repos {S['universe']['upstream_repos']} / rows {len(rows)}")
    print(f"{'kind':6} {'scope':>6} {'tagged':>6} {'med':>4} {'>lim':>5} {'%':>5} {'ushol':>5} {'early':>5} {'>7':>4} {'dedup':>11} {'skip':>5} {'miss':>5}")
    for k in ('major', 'minor', 'patch'):
        x = A[k]
        print(f"{k:6} {x['in_scope']:>6} {x['tagged']:>6} {x['median_bdays']:>4} {x['over_limit']:>5} {x['over_limit_pct']:>5} "
              f"{x['over_limit_ushol']:>5} {x['over_limit_earliest_push']:>5} {x['over_7bd']:>4} "
              f"{str(x['dedup_repo_version_over_limit']) + '/' + str(x['dedup_repo_version_tagged']):>11} {x['skipped_superseded']:>5} {x['missing']:>5}")
    B = S['reading_B_non_major']
    print(f"reading B (non-major, 2 bd): {B['over_2bd']}/{B['tagged']} ({B['pct']}%), dedup {B['dedup_over_2bd']}/{B['dedup_tagged']}")
    E = S['escape_clause']
    print(f"escape late-tagged {E['late_tagged']} | missing {E['missing']}")
    print(f"timing lag h: median {tim['lag_hours_median']} p90 {tim['lag_hours_p90']} p99 {tim['lag_hours_p99']} max {tim['lag_hours_max']} (n={tim['first_tag_commits_with_run']})")
    H = S['headline']
    print('HEADLINE (distinct open-source releases):', json.dumps({k: H['minor'][k] for k in ('tagged', 'over_2bd', 'over_2bd_pct', 'over_7bd', 'missing_22dec', 'missing_fresh')}),
          '| major', json.dumps({k: H['major'][k] for k in ('tagged', 'over_7bd', 'missing_22dec')}))
    for x in H['minor']['sensitivities']:
        print(f"  {x['rule']}: {x['dedup_late']}/{x['dedup_tagged']} ({x['dedup_pct']}%)")
    print('  worst:', '; '.join(H['minor']['worst'][:6]))


if __name__ == '__main__':
    main()
