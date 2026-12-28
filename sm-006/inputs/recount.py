#!/usr/bin/env python3
"""SM-006: both days' payment counts and values from the saved Base events. The wallet-group shares are in components*.json
(results: they need each transaction's sender, which these files do not hold)."""
import gzip, json, os, collections, statistics as st
H = os.path.dirname(os.path.abspath(__file__)); tops = []
for d in ('2026-08-05-replay', '2026-10-01'):
    p = collections.Counter(json.loads(l)['authorizer'] for l in gzip.open(f'{H}/data/{d}/authorizations.jsonl.gz')); n = sum(p.values()); t = p.most_common(40); tops.append(t)
    S = [json.loads(l) for l in gzip.open(f'{H}/data/{d}/settlements.jsonl.gz')]; pr = collections.Counter((s['payer'], s['payee']) for s in S)
    print(d, 'payments', n, 'payers', len(p), 'busiest %.1f%%' % (100 * t[0][1] / n), 'top 40 %.1f%%' % (100 * sum(k for _, k in t) / n), 'busiest pair %.1f%%' % (100 * pr.most_common(1)[0][1] / len(S)), 'matched', len(S), 'value $%.2f' % sum(s['usdc'] for s in S), 'median', st.median(s['usdc'] for s in S)); last = p
print("August's busiest payer in October:", last[tops[0][0][0]], '| top 40 in both:', len({a for a, _ in tops[0]} & {a for a, _ in tops[1]}))
