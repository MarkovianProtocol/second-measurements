#!/usr/bin/env python3
"""SM-001: every Pixel 6+ factory image against Google's log, offline. The log only grows, so its first 1,109 entries are the
log of 15 September 2026 and its first 1,163 the log of 30 September. Google's image list as read on those days was not
saved; this uses the list read on 28 December 2026, cut to builds dated 5 September 2026 or earlier."""
import collections, os, re
H = os.path.dirname(os.path.abspath(__file__)) + '/data/'
P = set('oriole raven bluejay panther cheetah lynx tangorpro felix shiba husky akita tokay caiman komodo comet tegu frankel blazer mustang rango stallion cubs grizzly kodiak yogi'.split())
log = [re.match(r'google/[^/]+/([^:]+):[^/]+/([^/]+)/', e.split('\n')[1]).groups() for e in open(H + 'image_info.txt').read().strip().split('\n\n')]
im = {(d, b.upper()) for d, b in re.findall(r'^([a-z0-9_]+)-([a-z0-9.]+)-factory-', open(H + 'factory_images_2026-12-28.txt').read(), re.M) if d in P}
date = lambda b: (re.search(r'\.(\d{6})(?=\.|$)', b) or [0, '999999'])[1]; im = {x for x in im if date(x[1]) <= '260905'}
for n, day in ((1109, '15 September'), (1163, '30 September')):
    L = collections.defaultdict(set); [L[d].add(b.upper()) for d, b in log[:n]]
    k = {x: 'own name' if x[1] in L[x[0]] else 'generic label' if x[1] in L['generic'] else 'missing' for x in im}; c = collections.Counter(k.values())
    print(day, 'log size', n, 'images', len(im), dict(c), dict(collections.Counter(re.sub(r'(\.\d{6}\.\d+).*', r'\1', b) for (d, b), v in k.items() if v == 'missing')))
