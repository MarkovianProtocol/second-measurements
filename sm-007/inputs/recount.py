#!/usr/bin/env python3
"""SM-007: attestation counts for every Docker Official Image, and the signing sample, from the saved census."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)) + '/data/'; R = json.load(open(H + 'census2.json'))['rows']; ok = [r for r in R if r.get('hub') == 'ok']
L = [r for r in ok if r['linux']]; W = [r for r in ok if r['windows']]
print('entries', len(R), 'repositories', len({r['repo'] for r in R})); print('linux entries', len(L), 'images', sum(r['linux'] for r in L), 'with attestation', sum(min(r['attestations'], r['linux']) for r in L))
print('windows entries', len(W), 'images', sum(r['windows'] for r in W), 'repositories', len({r['repo'] for r in W}), 'attestations on windows-only entries', sum(r['attestations'] for r in W if not r['linux'])); print('gaps', [(r['repo'], r['tag'], r['linux'] - r['attestations']) for r in L if r['attestations'] < r['linux']])
S = [s for s in json.load(open(H + 'signing_sample.json')) if not s['error']]; f = lambda s, w: any(w in p for p in s['predicates'])
print('sampled', len(S), 'DSSE', sum(any('dsse' in m for m in s['layer_media']) for s in S), 'with referrer', sum(isinstance(s['referrers'], int) and s['referrers'] > 0 for s in S), 'both', sum(f(s, 'spdx') and f(s, 'slsa') for s in S), 'provenance only', sum(f(s, 'slsa') and not f(s, 'spdx') for s in S), 'SBOM only', sum(f(s, 'spdx') and not f(s, 'slsa') for s in S))
