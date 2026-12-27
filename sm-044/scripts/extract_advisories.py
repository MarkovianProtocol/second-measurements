#!/usr/bin/env python3
# SM-044 (added 27 Dec 2026, reproducibility fix): copy out of the four OSV dumps only the records the count uses,
# so the count reruns from the archive without the 1.13 GB of dumps (left out of the Zenodo archive).
#
#   python3 -I scripts/extract_advisories.py            write data/advisories_used.json (needs data/raw/osv_*.zip)
#   python3 -I scripts/extract_advisories.py --verify   re-read the dumps and check every stored record against them
#
# Records kept: for every candidate row in data/match_raw.json (all 199 matches, including the ones later dropped or
# excluded, so every exclusion stays checkable):
#   - the advisory record itself (USN-, DSA-, DLA-, UBUNTU-CVE-, DEBIAN-CVE-, ALPINE-CVE-, AZL- ...), from its distro's dump;
#   - for Debian/Ubuntu rows, the distro CVE record (UBUNTU-CVE-x / DEBIAN-CVE-x) of every CVE the row names.
#     scripts/finalize_v2.py reads these for the release test ("the distro's CVE record lists a fix for that release").
# Each record is stored as the exact text of the zip member, with its sha256; names looked up but not in a dump are listed
# under "absent" (finalize_v2.py treats those as "no record", as it did when it read the dumps directly).
# The sha256 and size of each dump are recorded under "sources".
import hashlib, json, os, sys, zipfile
S4 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
RAW = S4 + 'data/raw/'
OUT = S4 + 'data/advisories_used.json'
DUMP = {'Ubuntu': 'osv_Ubuntu.zip', 'Debian': 'osv_Debian.zip', 'Alpine': 'osv_Alpine.zip', 'Azure Linux': 'osv_Azure_Linux.zip'}
URL = 'https://osv-vulnerabilities.storage.googleapis.com/{}/all.zip'


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def wanted():
    M = json.load(open(S4 + 'data/match_raw.json'))
    need = {z: set() for z in DUMP.values()}
    for x in M['matches']:
        distro = x['ecosystem'].split(':')[0]
        z = DUMP[distro]
        need[z].add(x['advisory_id'] + '.json')
        if distro in ('Ubuntu', 'Debian'):
            for c in x['cve_ids'].split():
                need[z].add(distro.upper() + '-' + c + '.json')
    return need


def main():
    need = wanted()
    if '--verify' in sys.argv:
        E = json.load(open(OUT))
        bad = []
        for z, names in sorted(need.items()):
            src = E['sources'][z]
            if sha256_file(RAW + z) != src['sha256']:
                bad.append(z + ' (dump sha256 differs from the one recorded)')
                continue
            Z = zipfile.ZipFile(RAW + z); have = set(Z.namelist())
            for n in sorted(names):
                if n in have:
                    rec = E['records'][z].get(n)
                    if rec is None or rec['text'].encode('utf-8') != Z.read(n):
                        bad.append(z + ':' + n)
                elif n not in E['absent'][z]:
                    bad.append(z + ':' + n + ' (absent from dump, not listed as absent)')
        print('verify:', 'OK, every stored record is byte-identical to its dump member' if not bad else 'FAILED: ' + ', '.join(bad[:20]))
        return 1 if bad else 0
    retrieved = open(RAW + 'RETRIEVED_AT.txt').read().strip()
    out = dict(note='Only the OSV records SM-044 uses, copied byte-for-byte (as text) from the four dumps listed under sources. '
                    'Made by scripts/extract_advisories.py from data/match_raw.json; check with --verify against the dumps.',
               sources={}, records={}, absent={})
    for distro, z in sorted(DUMP.items(), key=lambda kv: kv[1]):
        p = RAW + z
        out['sources'][z] = dict(url=URL.format(distro.replace(' ', '%20')), retrieved_at=retrieved, bytes=os.path.getsize(p), sha256=sha256_file(p))
        Z = zipfile.ZipFile(p); have = set(Z.namelist())
        out['records'][z] = {}
        out['absent'][z] = sorted(n for n in need[z] if n not in have)
        for n in sorted(n for n in need[z] if n in have):
            b = Z.read(n)
            out['records'][z][n] = dict(sha256=hashlib.sha256(b).hexdigest(), text=b.decode('utf-8'))
    with open(OUT, 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write('\n')
    print('wrote', OUT, {z: (len(out['records'][z]), len(out['absent'][z])) for z in out['records']}, os.path.getsize(OUT), 'bytes')
    return 0


if __name__ == '__main__':
    sys.exit(main())
