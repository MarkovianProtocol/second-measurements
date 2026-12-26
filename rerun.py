#!/usr/bin/env python3
"""Rerun a Second Measurements paper in one command.

    python3 rerun.py sm-041              # snapshot: archived inputs, paper's own count, compare
    python3 rerun.py sm-041 --fresh      # refetch live sources, rerun, show how numbers moved
    python3 rerun.py --list              # papers that have a rerun.json manifest
    python3 rerun.py all                 # snapshot rerun of every paper with a manifest

Options:
    --workdir DIR   work here (default: a new temp directory, kept and printed at the end)

Snapshot mode downloads the paper's data archive from Zenodo (the exact files the published
numbers came from), checks every part and the whole archive against the checksums in
sm-0NN/rerun.json, checks every file inside against the archive's own SHA256SUMS, runs the
paper's count scripts from the archive, and prints each headline number next to the published
one. Exit code 0 only when every number matches.

Fresh mode starts from the same archive, deletes the inputs the paper's fetch scripts rebuild,
refetches them from the live sources, and reruns. Numbers are expected to move; the report
says by how much. Fresh mode needs network access and, for some papers, git and an
authenticated `gh`; rerun.json lists what each paper needs.

Standard library only. Python 3.8 or newer.
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile, time, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
UA = 'second-measurements-rerun/1 (read-only)'


def die(msg, code=2):
    print('error: ' + msg, file=sys.stderr)
    sys.exit(code)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def fetch(url, tries=6):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception as e:  # Zenodo drops connections now and then; retry
            last = e
            time.sleep(min(2 * (i + 1), 10))
    raise RuntimeError('download failed after %d tries: %s (%s)' % (tries, url, last))


def load_manifest(paper):
    fn = os.path.join(HERE, paper, 'rerun.json')
    if not os.path.exists(fn):
        have = ', '.join(list_papers()) or 'none'
        die('%s has no rerun.json yet. Papers with one: %s' % (paper, have))
    with open(fn) as f:
        return json.load(f)


def list_papers():
    return sorted(d for d in os.listdir(HERE) if d.startswith('sm-') and os.path.exists(os.path.join(HERE, d, 'rerun.json')))


# ---------------------------------------------------------------- snapshot inputs

def get_archive(m, work):
    """Download the Zenodo parts, verify each one, join them, verify the whole zip."""
    a = m['archive']
    dl = os.path.join(work, 'download')
    os.makedirs(dl, exist_ok=True)
    zpath = os.path.join(dl, a['name'])
    if os.path.exists(zpath) and sha256_file(zpath) == a['sha256']:
        print('  archive already here, checksum OK')
        return zpath
    total = sum(p['size'] for p in a['parts'])
    print('  downloading %s from Zenodo record %s (%d part%s, %.1f MB)' % (
        a['name'], a['zenodo_record'], len(a['parts']), '' if len(a['parts']) == 1 else 's', total / 1e6))
    h = hashlib.sha256()
    with open(zpath + '.tmp', 'wb') as out:
        for p in a['parts']:
            for attempt in range(4):
                b = fetch(p['url'])
                if len(b) == p['size'] and hashlib.sha256(b).hexdigest() == p['sha256']:
                    break
                print('    %s: checksum mismatch, retrying' % p['name'])
            else:
                die('%s never matched its checksum %s' % (p['name'], p['sha256']))
            h.update(b)
            out.write(b)
    if h.hexdigest() != a['sha256']:
        die('joined archive sha256 %s, manifest says %s' % (h.hexdigest(), a['sha256']))
    os.replace(zpath + '.tmp', zpath)
    print('  archive sha256 OK  %s' % a['sha256'])
    return zpath


def extract(zpath, m, work):
    root = m['archive']['root']
    dest = os.path.join(work, 'archive')
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(dest)
    with zipfile.ZipFile(zpath) as z:
        for n in z.namelist():
            norm = os.path.normpath(n)
            if os.path.isabs(n) or norm.startswith('..') or not (norm == root or norm.startswith(root + os.sep)):
                die('unexpected path in archive: %r' % n)
        z.extractall(dest)
    return os.path.join(dest, root)


def check_sums(paper_dir):
    fn = os.path.join(paper_dir, 'SHA256SUMS')
    if not os.path.exists(fn):
        print('  no SHA256SUMS inside the archive; relying on the archive checksum')
        return
    bad, n = [], 0
    for line in open(fn):
        line = line.rstrip('\n')
        if not line.strip():
            continue
        digest, name = line.split(None, 1)
        name = name.lstrip('*')
        n += 1
        p = os.path.join(paper_dir, name)
        if not os.path.exists(p):
            bad.append(name + ' (missing)')
        elif sha256_file(p) != digest:
            bad.append(name + ' (changed)')
    if bad:
        die('%d of %d files fail SHA256SUMS: %s' % (len(bad), n, ', '.join(bad[:10])))
    print('  SHA256SUMS inside the archive: %d of %d files OK' % (n, n))


def compare_code(m, paper_dir, paper):
    """Note when the repo's copy of a script differs from the archived one (the archived one runs)."""
    diff, absent = [], []
    for rel in m.get('code', []):
        mine = os.path.join(HERE, paper, rel)
        theirs = os.path.join(paper_dir, rel)
        if not os.path.exists(mine):
            absent.append(rel)
        elif not os.path.exists(theirs) or sha256_file(mine) != sha256_file(theirs):
            diff.append(rel)
    if absent:
        print('  note: not in this checkout, running the archived copy: ' + ', '.join(absent))
    if diff:
        print('  note: these scripts in this checkout differ from the archived ones; the archived ones run: ' + ', '.join(diff))
    elif not absent:
        print('  scripts in this checkout are identical to the archived ones (%d file%s)' % (len(m.get('code', [])), '' if len(m.get('code', [])) == 1 else 's'))


# ---------------------------------------------------------------- running

def needs(m, mode):
    req = list(m.get('requires', {}).get('tools', []))
    if mode == 'fresh':
        req += m['fresh'].get('requires', {}).get('tools', [])
    missing = [t for t in req if shutil.which(t) is None]
    if missing:
        die('%s needs these programs on PATH: %s' % (m['paper'], ', '.join(missing)))
    for mod in m.get('requires', {}).get('python_packages', []):
        try:
            __import__(mod)
        except ImportError:
            die('%s needs the Python package %r: pip install %s' % (m['paper'], mod, mod))
    if mode == 'fresh' and 'gh' in req:
        r = subprocess.run(['gh', 'auth', 'status'], capture_output=True, text=True)
        if r.returncode != 0:
            die('fresh mode for %s needs `gh` logged in (gh auth login); it only makes read-only API calls' % m['paper'])


def run_step(step, cwd):
    if isinstance(step, list):
        step = {'argv': step}
    if 'download' in step:
        dest = os.path.join(cwd, step['to'])
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        print('    GET ' + step['download'])
        with open(dest, 'wb') as f:
            f.write(fetch(step['download']))
        return
    argv = [sys.executable if a == '{python}' else a for a in step['argv']]
    if argv[0] == sys.executable and '-I' not in argv[1:2]:
        argv.insert(1, '-I')
    print('    $ ' + ' '.join(step['argv']))
    out = open(os.path.join(cwd, step['stdout']), 'w') if step.get('stdout') else subprocess.DEVNULL
    t = time.time()
    r = subprocess.run(argv, cwd=cwd, stdout=out, stderr=subprocess.PIPE, text=True)
    if step.get('stdout'):
        out.close()
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        die('step failed (exit %d): %s' % (r.returncode, ' '.join(step['argv'])))
    if time.time() - t > 5:
        print('      (%.0f s)' % (time.time() - t))


def get_path(d, path):
    for k in path:
        if isinstance(d, list):
            k = int(k)
        d = d[k]
    return d


def safe_get(d, path):
    try:
        return get_path(d, path)
    except (KeyError, IndexError, ValueError, TypeError):
        return None


def fmt(v):
    return json.dumps(v) if not isinstance(v, str) else v


def report(m, run_dir, mode):
    S = json.load(open(os.path.join(run_dir, m['summary'])))
    rows, ok = [], True
    for h in m['headline']:
        pub = h['published']
        got = safe_get(S, h['path'])
        same = got == pub
        if mode == 'snapshot':
            verdict = 'MATCH' if same else 'DIFFER'
        else:
            verdict = 'same' if same else 'MOVED'
            if not same and isinstance(got, (int, float)) and isinstance(pub, (int, float)):
                verdict += ' (%+g)' % round(got - pub, 6)
        ok &= same
        rows.append((h['label'], fmt(pub), fmt(got) if got is not None else 'missing', verdict))
    w = [max(len(r[i]) for r in rows + [('number', 'published', 'rerun', '')]) for i in range(4)]
    print()
    print('  %-*s  %*s  %*s  %s' % (w[0], 'number', w[1], 'published', w[2], 'rerun', 'result'))
    for r in rows:
        print('  %-*s  %*s  %*s  %s' % (w[0], r[0], w[1], r[1], w[2], r[2], r[3]))
    return ok


def rerun(paper, mode, workdir):
    m = load_manifest(paper)
    print('%s: %s' % (m['paper'].upper(), m['title']))
    print('  paper %s · data DOI %s' % (m['page'], m['archive']['doi']))
    if mode == 'fresh' and not m.get('fresh', {}).get('supported'):
        print('\n  --fresh is not available for %s yet.' % paper)
        print('  What is missing: ' + m.get('fresh', {}).get('missing', 'no fresh recipe in rerun.json'))
        return 2
    needs(m, mode)
    work = workdir or tempfile.mkdtemp(prefix='rerun-%s-' % paper)
    work = os.path.join(os.path.abspath(work), paper) if workdir else work
    os.makedirs(work, exist_ok=True)
    print('  working in ' + work)
    print('\n1. archived inputs')
    zpath = get_archive(m, work)
    arch = extract(zpath, m, work)
    check_sums(arch)
    compare_code(m, arch, paper)

    run_dir = os.path.join(work, 'run-' + mode)
    if os.path.exists(run_dir):
        shutil.rmtree(run_dir)
    shutil.copytree(arch, run_dir, symlinks=True)
    for rel in m.get('outputs_to_clear', []) + m.get('derived_inputs', []):
        p = os.path.join(run_dir, rel)
        if os.path.isdir(p):
            shutil.rmtree(p); os.makedirs(p)
        elif os.path.exists(p):
            os.remove(p)
    if mode == 'fresh':
        f = m['fresh']
        print('\n2. refetch live sources (%s)' % f.get('expect', 'this can take a while'))
        if f.get('note'):
            print('  ' + f['note'])
        for rel in f.get('remove', []):
            p = os.path.join(run_dir, rel)
            if os.path.isdir(p):
                shutil.rmtree(p)
            elif os.path.exists(p):
                os.remove(p)
        for step in f['steps']:
            run_step(step, run_dir)
        print('\n3. the paper\'s count')
    else:
        print('\n2. the paper\'s count, from the archived inputs only')
    for step in m['run']:
        run_step(step, run_dir)

    ok = report(m, run_dir, mode)
    pub_summary = os.path.join(arch, m['summary'])
    new_summary = os.path.join(run_dir, m['summary'])
    ident = sha256_file(pub_summary) == sha256_file(new_summary)
    print()
    if mode == 'snapshot':
        print('  %s byte-identical to the published one: %s' % (m['summary'], 'yes' if ident else 'no'))
        print('  RESULT: %s' % ('all %d numbers MATCH' % len(m['headline']) if ok else 'some numbers DIFFER from the published ones'))
    else:
        S = json.load(open(new_summary))
        moved = sum(1 for h in m['headline'] if safe_get(S, h['path']) != h['published'])
        print('  RESULT: %d of %d headline numbers moved since publication (movement is expected with live data)' % (moved, len(m['headline'])))
    print('  outputs: ' + os.path.join(run_dir, os.path.dirname(m['summary'])))
    return 0 if (ok or mode == 'fresh') else 1


def main():
    a = sys.argv[1:]
    if not a or '-h' in a or '--help' in a:
        print(__doc__); return 0
    if '--list' in a:
        for p in list_papers():
            m = load_manifest(p)
            print('%s  %s%s' % (p, m['title'], '' if m.get('fresh', {}).get('supported') else '  (snapshot only)'))
        return 0
    mode = 'fresh' if '--fresh' in a else 'snapshot'
    workdir = None
    if '--workdir' in a:
        i = a.index('--workdir'); workdir = a[i + 1]; del a[i:i + 2]
    papers = [x for x in a if not x.startswith('--')]
    if papers == ['all']:
        papers = list_papers()
    rc = 0
    for p in papers:
        p = p.lower().rstrip('/')
        if p.startswith('sm') and not p.startswith('sm-'):
            p = 'sm-' + p[2:]
        rc = max(rc, rerun(p, mode, workdir))
        print()
    return rc


if __name__ == '__main__':
    sys.exit(main())
