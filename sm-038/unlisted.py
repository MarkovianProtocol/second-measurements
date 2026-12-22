"""SM-038: the last column of the table. Balance of the two unlisted addresses at each snapshot's checked bitcoin
height (from out/rows.csv), added to the listed-address reserves, over Binance's published customer liability.
Offline: reads data/chain/unlisted/<address>.json (blockstream.info /address/<a>/txs/chain, saved 21 Dec 2026)."""
import csv, json, os
UNL = ['bc1pe2dd6yl4q8uywyx2wd4r3vq2tzzs4ujayzdzmfsky0w743g3rf3qm7cyu8', 'bc1pjcruxng04dqwry7szl348ez4u7zhd9vq98cs8edndjeqerkyq2dsqk3tur']
def flows(a):
    out = []
    for t in json.load(open(os.path.join('data/chain/unlisted', a + '.json'))):
        i = sum(o['value'] for o in t['vout'] if o.get('scriptpubkey_address') == a)
        o_ = sum(x['prevout']['value'] for x in t['vin'] if x['prevout'].get('scriptpubkey_address') == a)
        out.append((t['status']['block_height'], i - o_))
    return out
F = {a: flows(a) for a in UNL}
bal = lambda a, h: sum(v for hh, v in F[a] if hh <= h) / 1e8
S = json.load(open('out/summary.json'))['months']
items = S if isinstance(S, list) else list(S.items())
H = {}
for r in csv.DictReader(open('out/rows.csv')):
    if r['network'] == 'BTC': H[r['audit']] = int(r['checked_at_height'] or r['file_height'])
res = {}
for k, m in items:
    L = m['published']['customerLiability']; mg = m.get('margin_btc_timing_adjusted', m['margin_btc']); h = H[k]
    u = {a[:12]: round(bal(a, h), 8) for a in UNL}
    m2 = mg + sum(u.values())
    res[k] = {'height': h, 'unlisted': u, 'ratio_listed': round((L + mg) / L, 6), 'ratio_with_unlisted': round((L + m2) / L, 6),
              'published_ratio': m['published'].get('ratio'), 'margin_with_unlisted_btc': round(m2, 3)}
    print(k, h, u, '%.3f%% -> %.3f%%' % (100 * (L + mg) / L, 100 * (L + m2) / L))
json.dump(res, open('out/unlisted.json', 'w'), indent=1, sort_keys=True)
