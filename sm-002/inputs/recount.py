#!/usr/bin/env python3
"""SM-002: AIDev's Claude Code pull requests against a random sample of all of them, from the saved per-PR data.
compare_raw.json: c commits, l lines added+deleted, merged, state."""
import json, os, math, statistics as st
R = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/data/compare_raw.json'))
def mw(a, b):
    v = sorted([(x, 0) for x in a] + [(x, 1) for x in b]); r1 = i = 0
    while i < len(v):
        j = i
        while j < len(v) and v[j][0] == v[i][0]: j += 1
        r1 += sum((i + j + 1) / 2 for k in range(i, j) if v[k][1] == 0); i = j
    n, m = len(a), len(b); return math.erfc(abs((r1 - n * (n + 1) / 2 - n * m / 2) / math.sqrt(n * m * (n + m + 1) / 12)) / math.sqrt(2))
def prop(a, n, b, m): p = (a + b) / (n + m); return math.erfc(abs(a / n - b / m) / math.sqrt(p * (1 - p) * (1 / n + 1 / m)) / math.sqrt(2))
q = {}
for k, r in R.items():
    c = [x for x in r if x['state'] == 'closed']; q[k] = (sum(x['c'] == 1 for x in r), len(r), sum(x['merged'] for x in c), len(c))
    print(k, 'n', len(r), 'median commits', st.median(x['c'] for x in r), 'median lines', st.median(x['l'] for x in r), 'one commit %.1f%%' % (100 * q[k][0] / len(r)), 'merged %.1f%%' % (100 * q[k][2] / len(c)))
a, b = R['aidev'], R['union']; print('p: commits %.4f lines %.4f one-commit %.3f merge %.2f' % (mw([x['c'] for x in a], [x['c'] for x in b]), mw([x['l'] for x in a], [x['l'] for x in b]), prop(*q['aidev'][:2], *q['union'][:2]), prop(*q['aidev'][2:], *q['union'][2:])))
