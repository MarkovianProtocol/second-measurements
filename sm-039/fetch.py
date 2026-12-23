#!/usr/bin/env python3
"""SM-039 fetch: populate data/ and src/ from public, read-only endpoints. Resumable.

Steps (default: all, in this order):
  docs      SLA PDF (+ Last-Modified, sha256) and the docker/docs DHI pages quoted -> src/
  log       docker-hardened-images/log: partial clone (commits only) -> data/log_firsts.tsv, data/log_meta.json
  calib     GitHub Actions run-id -> time calibration from pytorch/pytorch runs -> data/calib.tsv
  releases  upstream GitHub releases for each image's candidate repos, in mapping.csv order,
            stopping at the first candidate that validates -> data/releases/<owner__repo>.json
  license   GitHub licence API for each upstream repo in the census -> data/license/
  escape    for late/missing minors+majors (computed with count.py): repo security advisories,
            GitHub global Go advisories, and DHI VEX documents -> data/advisories, data/gadv, data/vex

Needs: git, and `gh` logged in (GitHub API, 5,000 req/h). Nothing is posted anywhere.

Usage:
  python3 -I fetch.py [steps...] [--log-git PATH] [--cutoff ISO] [--adopt RAWDIR] [--refresh]
  --refresh       escape step: refetch advisories even if cached (records HTTP status in _status.json)
  --log-git PATH  reuse an existing clone of the log repo instead of cloning into data/log.git
  --cutoff ISO    census log cutoff (default: keep the one in data/log_meta.json, else the clone's HEAD time).
                  Re-running `log` updates head/head_time (the "fresh read") but keeps the census cutoff;
                  count.py reports both.
  --adopt RAWDIR  seed data/ from the scouting caches (dhi/raw, dhi/calib.tsv, dhi/saved) instead of
                  re-downloading; retrieved_at = file mtime. Then runs the log step on RAWDIR/log.git.
"""
import datetime as D, hashlib, json, os, re, shutil, subprocess, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data'); SRC = os.path.join(HERE, 'src')
sys.path.insert(0, HERE)
import count  # noqa: E402  (shared loaders/validation; offline functions only)

REFRESH = False  # --refresh: refetch escape-clause data even if cached

UA = 'sm039-measurement-fetch (read-only)'
SLEEP = 0.25           # between API calls
STOP = '2025-12-01'    # stop paging releases once a page reaches back past this date
MAX_PAGES = 7
SLA_URL = 'https://www.docker.com/static/support-service-level-agreement-for-dhi.pdf'
DOCS_COMMIT = '4649f6eccc5aa3c59bbf729ae828c4e64eaa2a58'
DOCS_PAGES = ['content/manuals/dhi/_index.md', 'content/manuals/dhi/how-to/mirror.md',
              'content/manuals/dhi/explore/build-process.md']


def now():
    return D.datetime.now(D.timezone.utc).replace(microsecond=0).isoformat()


def mtime(p):
    return D.datetime.fromtimestamp(os.path.getmtime(p), D.timezone.utc).replace(microsecond=0).isoformat()


def manifest_set(key, **kw):
    fn = os.path.join(DATA, 'manifest.json')
    m = json.load(open(fn)) if os.path.exists(fn) else {}
    m[key] = kw
    json.dump(dict(sorted(m.items())), open(fn, 'w'), indent=1); open(fn, 'a').write('\n')


def gh(path):
    """GET via gh api; returns parsed JSON or None. Backs off on rate limit."""
    for attempt in range(5):
        r = subprocess.run(['gh', 'api', '-H', 'Accept: application/vnd.github+json', path],
                           capture_output=True, text=True)
        time.sleep(SLEEP)
        if r.returncode == 0:
            try:
                return json.loads(r.stdout)
            except ValueError:
                return None
        if 'rate limit' in (r.stderr + r.stdout).lower():
            time.sleep(60 * (attempt + 1)); continue
        return None
    return None


def gh_status(path):
    """GET via gh api -i; returns (http_status:int|None, parsed JSON or None). Distinguishes empty from error."""
    for attempt in range(5):
        r = subprocess.run(['gh', 'api', '-i', '-H', 'Accept: application/vnd.github+json', path],
                           capture_output=True, text=True)
        time.sleep(SLEEP)
        head, _, body = r.stdout.partition('\r\n\r\n') if '\r\n\r\n' in r.stdout else r.stdout.partition('\n\n')
        m = re.match(r'HTTP/\S+ (\d+)', head)
        code = int(m.group(1)) if m else None
        if code in (403, 429) and 'rate limit' in (body + r.stderr).lower():
            time.sleep(60 * (attempt + 1)); continue
        try:
            return code, json.loads(body)
        except ValueError:
            return code, None
    return None, None


def http_get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(), dict(r.headers)


# ---- docs -------------------------------------------------------------------
def step_docs():
    os.makedirs(SRC, exist_ok=True)
    pdf = os.path.join(SRC, 'docker_dhi_sla.pdf')
    if not os.path.exists(pdf):
        body, hdr = http_get(SLA_URL)
        open(pdf, 'wb').write(body)
        manifest_set('src/docker_dhi_sla.pdf', retrieved_at=now(), source=SLA_URL,
                     last_modified=hdr.get('Last-Modified'), sha256=hashlib.sha256(body).hexdigest())
    for p in DOCS_PAGES:
        out = os.path.join(SRC, 'docker-docs@' + DOCS_COMMIT[:7] + '__' + p.replace('/', '__'))
        if os.path.exists(out):
            continue
        url = f'https://raw.githubusercontent.com/docker/docs/{DOCS_COMMIT}/{p}'
        body, _ = http_get(url); open(out, 'wb').write(body)
        manifest_set('src/' + os.path.basename(out), retrieved_at=now(), source=url)


# ---- log --------------------------------------------------------------------
TAG = re.compile(r'^v?(\d+)\.(\d+)\.(\d+)(?=$|[-_+])')
PUSH = re.compile(r'log: push for dhi/([A-Za-z0-9._-]+) \(#(\d+)\)')
RUN = re.compile(r'github\.com/([^/\s]+/[^/\s]+)/actions/runs/(\d+)')


def git_records(gitdir):
    p = subprocess.Popen(['git', '-C', gitdir, 'log', '--format=%x1e%H%x1f%cI%x1f%aI%x1f%B'],
                         stdout=subprocess.PIPE)
    buf = b''
    while True:
        chunk = p.stdout.read(1 << 22)
        if not chunk:
            break
        buf += chunk
        *recs, buf = buf.split(b'\x1e')
        for r in recs:
            yield r.decode('utf-8', 'replace')
    if buf:
        yield buf.decode('utf-8', 'replace')
    p.wait()


def step_log(gitdir=None, cutoff=None, retrieved_at=None):
    os.makedirs(DATA, exist_ok=True)
    if gitdir is None:
        gitdir = os.path.join(DATA, 'log.git')
        if not os.path.exists(gitdir):
            subprocess.run(['git', 'clone', '-q', '--filter=tree:0', '--no-checkout', '--bare',
                            'https://github.com/docker-hardened-images/log.git', gitdir], check=True)
        else:
            subprocess.run(['git', '-C', gitdir, 'fetch', '-q', 'origin', '+refs/heads/*:refs/heads/*'], check=True)
        retrieved_at = now()
    head, head_time = subprocess.run(['git', '-C', gitdir, 'log', '-1', '--format=%H %cI'],
                                     capture_output=True, text=True, check=True).stdout.split()
    first = {}; bare = {}; runs = {}; npush = nother = ncommits = 0
    for rec in git_records(gitdir):
        if not rec.strip():
            continue
        h, ct, at, body = rec.split('\x1f', 3); ncommits += 1
        m = PUSH.search(body)
        if not m:
            nother += 1; continue
        npush += 1; pr = m.group(2)
        u = RUN.search(body)
        runs[pr] = (u.group(1), u.group(2)) if u else ('', '')
        for tl in (l for l in body.split('\n') if l.startswith('dhi/')):
            for ref in tl.split(','):
                ref = ref.strip()
                if ':' not in ref:
                    continue
                i2, tag = ref.split(':', 1)
                t = TAG.match(tag)
                if not t:
                    continue
                k = (i2.split('/', 1)[1], '.'.join(t.groups()))
                if k not in first or ct < first[k][0]:
                    first[k] = (ct, at, pr)
                if tag == '.'.join(t.groups()) and (k not in bare or ct < bare[k]):
                    bare[k] = ct
    with open(os.path.join(DATA, 'log_firsts.tsv'), 'w') as f:
        f.write('image\tversion\tfirst_commit\tfirst_author\tfirst_pr\trun_repo\trun_id\tfirst_bare_commit\n')
        for (img, v), (ct, at, pr) in sorted(first.items()):
            rr, rid = runs.get(pr, ('', ''))
            f.write(f'{img}\t{v}\t{ct}\t{at}\t{pr}\t{rr}\t{rid}\t{bare.get((img, v), "")}\n')
    old = os.path.join(DATA, 'log_meta.json')
    prev = json.load(open(old)) if os.path.exists(old) else {}
    prev_cut = prev.get('cutoff')
    meta = dict(source='https://github.com/docker-hardened-images/log', head=head, head_time=head_time,
                cutoff=cutoff or prev_cut or head_time,
                cutoff_commit=(prev.get('cutoff_commit') if (prev_cut and not cutoff) else None) or (head if not cutoff else None), commits=ncommits, push_commits=npush, other_commits=nother,
                exact_version_firsts=len(first), images=len({k[0] for k in first}))
    json.dump(meta, open(os.path.join(DATA, 'log_meta.json'), 'w'), indent=1)
    manifest_set('log', retrieved_at=retrieved_at or now(), source=meta['source'], head=head)
    print('log:', meta)


# ---- calibration --------------------------------------------------------------
def step_calib():
    fn = os.path.join(DATA, 'calib.tsv')
    have = set()
    if os.path.exists(fn):
        have = {l.split()[1][:13] for l in open(fn) if l.strip()}
    out = open(fn, 'a'); d = D.date(2025, 12, 20)
    end = D.date(2026, 12, 22)
    while d <= end:
        for hh in ('00', '12'):
            key = f'{d}T{hh}'
            if any(h.startswith(key) for h in have):
                continue
            q = f'repos/pytorch/pytorch/actions/runs?created={d}T{hh}:00:00Z..{d}T{hh}:20:00Z&per_page=1'
            j = gh(q)
            for x in (j or {}).get('workflow_runs', []):
                out.write(f"{x['id']}\t{x['created_at']}\n"); out.flush()
        d += D.timedelta(days=1)
    manifest_set('calib.tsv', retrieved_at=now(), source='https://api.github.com/repos/pytorch/pytorch/actions/runs')


# ---- releases -----------------------------------------------------------------
def fetch_release(repo):
    fn = count.release_path(DATA, repo)
    if os.path.exists(fn):
        return True
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    out = []; ok = True
    for page in range(1, MAX_PAGES + 1):
        d = gh(f'repos/{repo}/releases?per_page=100&page={page}')
        if not isinstance(d, list):
            ok = page > 1; break
        out += [{k: x.get(k) for k in ('tag_name', 'name', 'published_at', 'created_at', 'prerelease', 'draft')} for x in d]
        if len(d) < 100 or any((x.get('published_at') or '9') < STOP for x in d):
            break
    json.dump({'ok': ok, 'retrieved_at': now(), 'releases': out}, open(fn, 'w'))
    return True


def step_releases():
    F, _ = count.load_firsts(DATA)
    cands, _ = count.load_candidates(os.path.join(HERE, 'mapping.csv'))
    n = 0
    for img, vers in sorted(F.items()):
        repo, _, _ = count.choose_repo(img, vers, cands, DATA, on_missing=fetch_release)
        n += bool(repo)
    manifest_set('releases/', retrieved_at=now(), source='https://api.github.com/repos/{repo}/releases')
    print('releases: images validated', n)


# ---- licences -------------------------------------------------------------------
def step_license():
    """GitHub licence API for every upstream repo in the census -> data/license/<owner__repo>.json."""
    import base64
    rows, _ = count.census(DATA, os.path.join(HERE, 'mapping.csv'))
    d = os.path.join(DATA, 'license'); os.makedirs(d, exist_ok=True)
    for repo in sorted({r['repo'] for r in rows}):
        fn = os.path.join(d, repo.replace('/', '__') + '.json')
        if os.path.exists(fn):
            continue
        code, j = gh_status(f'repos/{repo}/license')
        rec = dict(repo=repo, http=code, retrieved_at=now())
        if isinstance(j, dict) and code == 200:
            lic = j.get('license') or {}
            rec.update(spdx_id=lic.get('spdx_id'), key=lic.get('key'), name=lic.get('name'), path=j.get('path'),
                       html_url=j.get('html_url'))
            try:
                rec['text_head'] = base64.b64decode(j.get('content') or '').decode('utf-8', 'replace')[:1500]
            except Exception:
                rec['text_head'] = ''
        json.dump(rec, open(fn, 'w'), indent=1)
    manifest_set('license/', retrieved_at=now(), source='https://api.github.com/repos/{repo}/license')


# ---- escape-clause data ---------------------------------------------------------
def step_escape():
    rows, _ = count.census(DATA, os.path.join(HERE, 'mapping.csv'))
    late = [r for r in rows if count.is_late(r)]
    repos = sorted({r['repo'] for r in late}); imgs = sorted({r['image'] for r in late})
    for sub, path in (('advisories', 'repos/{repo}/security-advisories?per_page=100&state=published&page={page}'),
                      ('gadv', 'advisories?ecosystem=go&affects=github.com/{repo}&per_page=100&page={page}')):
        os.makedirs(os.path.join(DATA, sub), exist_ok=True)
        sfn = os.path.join(DATA, sub, '_status.json')
        status = json.load(open(sfn)) if os.path.exists(sfn) else {}
        for repo in repos:
            fn = os.path.join(DATA, sub, repo.replace('/', '__') + '.json')
            if os.path.exists(fn) and os.path.getsize(fn) and not REFRESH and repo in status:
                continue
            A = []; codes = []
            for page in range(1, 11):
                code, d = gh_status(path.format(repo=repo, page=page))
                codes.append(code)
                if code != 200 or not isinstance(d, list):
                    break
                A += d
                if len(d) < 100:
                    break
            json.dump(A, open(fn, 'w'))
            ok = bool(codes) and all(c == 200 for c in codes)
            status[repo] = dict(http=codes, result=('ok_empty' if ok and not A else 'ok' if ok else 'fetch_error'),
                                retrieved_at=now())
            json.dump(dict(sorted(status.items())), open(sfn, 'w'), indent=1)
        manifest_set(sub + '/', retrieved_at=now(), source='https://api.github.com/' + path.split('?')[0])
    os.makedirs(os.path.join(DATA, 'vex'), exist_ok=True)
    listing = gh('repos/docker-hardened-images/advisories/contents/vex') or []
    have = {x['name'] for x in listing if isinstance(x, dict)}
    for img in imgs:
        fn = os.path.join(DATA, 'vex', img + '.json')
        if os.path.exists(fn) or img not in have:
            continue
        url = f'https://raw.githubusercontent.com/docker-hardened-images/advisories/main/vex/{img}/dhi-{img}.vex.json'
        try:
            body, _ = http_get(url); open(fn, 'wb').write(body)
        except Exception as e:
            print('vex', img, e)
        time.sleep(SLEEP)
    manifest_set('vex/', retrieved_at=now(), source='https://github.com/docker-hardened-images/advisories/tree/main/vex')
    print('escape: late rows', len(late), 'repos', len(repos), 'images', len(imgs))


# ---- adopt scouting caches ------------------------------------------------------
def adopt(raw):
    dhi = os.path.dirname(os.path.abspath(raw))
    os.makedirs(DATA, exist_ok=True); os.makedirs(SRC, exist_ok=True)
    for sub in ('releases', 'advisories', 'gadv', 'vex'):
        s = os.path.join(raw, sub); d = os.path.join(DATA, sub)
        os.makedirs(d, exist_ok=True); ts = []
        for f in sorted(os.listdir(s)):
            shutil.copy2(os.path.join(s, f), os.path.join(d, f)); ts.append(mtime(os.path.join(s, f)))
        manifest_set(sub + '/', retrieved_at=f'{min(ts)} .. {max(ts)}', source=f'adopted from {s}', files=len(ts))
    shutil.copy2(os.path.join(dhi, 'calib.tsv'), os.path.join(DATA, 'calib.tsv'))
    manifest_set('calib.tsv', retrieved_at=mtime(os.path.join(dhi, 'calib.tsv')),
                 source='adopted; https://api.github.com/repos/pytorch/pytorch/actions/runs')
    pdf = os.path.join(dhi, 'saved', 'docker_dhi_sla.pdf')
    shutil.copy2(pdf, os.path.join(SRC, 'docker_dhi_sla.pdf'))
    shutil.copy2(os.path.join(dhi, 'saved', 'sla.txt'), os.path.join(SRC, 'docker_dhi_sla.txt'))
    manifest_set('src/docker_dhi_sla.pdf', retrieved_at=mtime(pdf), source=SLA_URL,
                 last_modified='Mon, 08 Dec 2025 17:51:55 GMT', sha256=hashlib.sha256(open(pdf, 'rb').read()).hexdigest())
    for p in DOCS_PAGES:
        s = os.path.join(raw, 'docsrepo', p)
        if os.path.exists(s):
            out = os.path.join(SRC, 'docker-docs@' + DOCS_COMMIT[:7] + '__' + p.replace('/', '__'))
            shutil.copy2(s, out)
            manifest_set('src/' + os.path.basename(out), retrieved_at=mtime(s),
                         source=f'https://github.com/docker/docs/blob/{DOCS_COMMIT}/{p}')
    clone_done = os.path.join(raw, 'log_clone.txt')
    step_log(os.path.join(raw, 'log.git'), retrieved_at=mtime(clone_done))


def main():
    a = sys.argv[1:]
    def opt(name):
        if name in a:
            i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
    global REFRESH
    if '--refresh' in a:
        a.remove('--refresh'); REFRESH = True
    gitdir = opt('--log-git'); cutoff = opt('--cutoff'); raw = opt('--adopt')
    if raw:
        adopt(raw); return
    steps = a or ['docs', 'log', 'calib', 'releases', 'license', 'escape']
    for s in steps:
        print('==', s)
        if s == 'docs': step_docs()
        elif s == 'log': step_log(gitdir, cutoff)
        elif s == 'calib': step_calib()
        elif s == 'releases': step_releases()
        elif s == 'license': step_license()
        elif s == 'escape': step_escape()
        else: sys.exit('unknown step ' + s)


if __name__ == '__main__':
    main()
