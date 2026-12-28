#!/usr/bin/env python3
"""SM-008: CISA's three answers per CVE, from the results saved on 2 October 2026. kernel_by_month.json holds only monthly
tallies (month, published, with answers, sampled); the CVE IDs behind those 13 samples were not saved."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)) + '/data/'; J = lambda f: json.load(open(H + f))
K = [r for r in J('kev_ssvc.json') if r['state'] == 'PUBLISHED']; print('known-exploited', sum(r['complete'] for r in K), 'of', len(K))
R = [r for r in J('recent_ssvc_assigner.json') if r['state'] == 'PUBLISHED']; k = [r for r in R if r['assigner'] == 'Linux']; o = [r for r in R if r['assigner'] != 'Linux']
print('recent, not kernel', sum(r['complete'] for r in o), 'of', len(o), '| kernel', sum(r['complete'] for r in k), 'of', len(k))
M = [m for m in J('kernel_by_month.json') if m[0] >= '2026-03']; print('kernel since March, tallies + sample', sum(m[2] for m in M) + sum(r['complete'] for r in k), 'of', sum(m[3] for m in M) + len(k)); print('kernel CVEs 10 June to 30 September', J('nvd_kernel_since_directive.json')['totalResults'])
