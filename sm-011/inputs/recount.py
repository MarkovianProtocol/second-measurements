#!/usr/bin/env python3
"""SM-011: how many top sites' certificates carry no timestamp Firefox's filters cover. Reads each saved certificate's embedded
CT timestamps and checks them against the coverage intervals in ../exhibits/coverage_all. Needs the `cryptography` package.
The 'not enrolled' and 'expired' verdicts come from Mozilla's tool and are read from ../exhibits/topsites_results.json."""
import glob, re, json, csv, io, base64, collections, os, tarfile, datetime as dt
from cryptography import x509
H = os.path.dirname(os.path.abspath(__file__)); E = H + '/../exhibits/'; iv = collections.defaultdict(list)
for f in glob.glob(E + 'coverage_all/*.txt'):
    for l in open(f):
        m = re.match(r'\s*(\S+)=,\s*(\d+),\s*(\d+)', l)
        if m: iv[m[1] + '='].append((int(m[2]), int(m[3])))
pub = {r['host']: r.get('crlite_default') for r in json.load(open(E + 'topsites_results.json'))}; hosts = [r[1] for r in csv.reader(open(E + 'tranco-top-5000.csv'))]
T = tarfile.open(H + '/data/topsites_certs.tar.gz'); C = {os.path.basename(m.name)[:-4]: T.extractfile(m).read() for m in T if m.name.endswith('.der')}; cov = {}
for h in hosts:
    if h not in C: continue
    try: s = x509.load_der_x509_certificate(C[h]).extensions.get_extension_for_class(x509.PrecertificateSignedCertificateTimestamps).value
    except x509.ExtensionNotFound: s = []
    cov[h] = any(a <= round(t.timestamp.replace(tzinfo=dt.timezone.utc).timestamp() * 1000) <= b for t in s for a, b in iv.get(base64.b64encode(t.log_id).decode(), []))
for n in (1000, 5000):
    L = [h for h in hosts[:n] if h in cov]; nc = [h for h in L if not cov[h] and pub[h] not in ('NotEnrolled', 'Expired')]
    print('top', n, 'certificates', len(L), 'not covered', len(nc), '(%.1f%%)' % (100 * len(nc) / len(L)), '| by our reading any verdict', sum(not cov[h] for h in L), '| published', dict(collections.Counter(pub[h] for h in L)))
