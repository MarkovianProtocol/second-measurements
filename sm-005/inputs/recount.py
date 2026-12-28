#!/usr/bin/env python3
"""SM-005, revocation list: gaps between every list Meta published, from the saved timestamps (epoch, unix seconds)."""
import json, os, statistics as st, collections, datetime as dt
T = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/data/pp_revocation_timestamps.json'))
print('lists', len(T), 'numbered', T[0][0], 'to', T[-1][0], 'missing', T[-1][0] - T[0][0] + 1 - len(T)); M = collections.defaultdict(list); n = collections.Counter(); mon = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime('%Y-%m')
for _, t in T: n[mon(t)] += 1
for (_, a), (_, b) in zip(T, T[1:]): M[mon(b)].append((b - a) / 3600)
for m in sorted(n): print(m, n[m], round(st.median(M[m]), 1), round(max(M[m]), 1))
print('longest gap, hours', round(max(max(v) for v in M.values()), 1))
C = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/data/cvm_timestamps.json')); end = dt.datetime(2026, 10, 1, tzinfo=dt.timezone.utc).timestamp(); W = set()
for ns in list(C)[1:]:
    t = [x for _, x in C[ns] if x < end]; W |= {dt.datetime.fromtimestamp(x, dt.timezone.utc).strftime('%G-W%V') for x in t}; print(ns, len(t), 'entries to 30 September')
d = dt.date(2025, 6, 2); A = []
while d <= dt.date(2026, 9, 28): A.append(d.strftime('%G-W%V')); d += dt.timedelta(7)
run = best = 0
for w in A: run = 0 if w in W else run + 1; best = max(best, run)
print('weeks with new server software', sum(w in W for w in A), 'of', len(A), '| longest stretch without', best, 'weeks | read', C['read_at'])
