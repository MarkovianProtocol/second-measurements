"""SM-038 count: every number the paper cites, from cached data only (no network).

Reads data/binance/ and data/chain/ (written by fetch_binance.py and fetch_chain.py) and writes
  out/rows.csv      one line per BTC row per checked snapshot: file value vs on-chain value
  out/summary.json  every figure, deterministic (same cache -> byte-identical file)
and prints a readable table.   Usage: python3 count.py [OUTDIR]   (default: out/)

Definitions
  label block   last BTC block before 00:00 UTC on the label date (mempool.space timestamp lookup, checked
                against the next block's timestamp)
  on-chain      BTC network: confirmed balance at the label block (also given at the file's own height).
                BSC / ETH rows: BTCB / BBTC balanceOf at the file's height (those heights are 23:59:59 the day before).
  match         |file - on-chain| <= 0.001 BTC; otherwise a mismatch, classed as
                  timing     the file value is the address's exact balance 1-6 blocks from the label block
                  small      < 1 BTC and not timing (fee/rounding size)
                  misstated  >= 1 BTC and not timing
  round-number overstatement   file - on-chain is within 0.001 BTC of a positive multiple of 100 BTC.
  timing-adjusted ratio uses the file value for 'timing' rows (it was a real balance of that address).
  recomputed ratio = on-chain sum of all BTC rows / Binance customerLiability (BTC);  margin = numerator - liability.
"""
import csv, datetime as dt, json, os, sys
from decimal import Decimal as D, ROUND_HALF_EVEN
from common import ROOT, BIN, CHAIN, CHAIN_AUDITS, CONTROLS, WATCH_ADDR, load, label_date

OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, 'out')
TOL = D('0.001')
SAT = D(100000000)
Q8, Q6 = D('0.00000001'), D('0.000001')
NEAR = 6          # a mismatch that matches the file exactly within +-6 blocks of the label block is 'timing'
WATCH2 = 'bc1q9n7j6a5wwru6tad9xrlncnagresvyjt96pl3en'   # same pattern as bc1p7x4a, found in the Sep/Oct full run


def q(x, e=Q8):
    return None if x is None else float(x.quantize(e, ROUND_HALF_EVEN))


def iso(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


# ---------- load caches ----------
cond = load(os.path.join(BIN, 'condition.json'))
labels = cond['body']['data']
snaps = {}
for f in sorted(x for x in os.listdir(os.path.join(BIN, 'snapshots')) if x.endswith('.json')):
    s = load(os.path.join(BIN, 'snapshots', f))
    snaps[s['body']['data']['auditId']] = s
blocks = load(os.path.join(CHAIN, 'btc_blocks.json'))
BTS = {int(h): v['timestamp'] for h, v in blocks['blocks'].items()}
addr_cache = {}


def addr(a):
    if a not in addr_cache:
        p = os.path.join(CHAIN, 'btc', a + '.json')
        addr_cache[a] = load(p) if os.path.exists(p) else None
    return addr_cache[a]


def bal_at(a, h):
    """BTC (Decimal) held by address a at the end of block h, or None if the cache does not reach below h."""
    c = addr(a)
    if c is None or not (c['complete_history'] or c['reached_height'] <= h):
        return None
    return D(c['now_sat'] - sum(v for hh, _, v, _ in c['rows'] if hh > h)) / SAT


def near_match(a, h, fb, span=NEAR):
    """Smallest block offset k (|k| <= span, k != 0) at which address a held the file value, else None."""
    for k in sorted(range(-span, span + 1), key=lambda k: (abs(k), k)):
        b = bal_at(a, h + k) if k else None
        if b is not None and abs(b - fb) <= TOL:
            return k
    return None


def rows_of(audit):
    with open(os.path.join(BIN, 'rows', audit + '.csv'), newline='') as f:
        return list(csv.DictReader(f))


def label_block(d):
    return blocks['ts_lookup'][str(int(d.timestamp()))]['height']


def btc_fig(audit):
    s = snaps[audit]['body']['data']
    return next(x for x in s['snapshotDataList'] if x['coin'] == 'BTC'), s


# ---------- per-snapshot on-chain check ----------
os.makedirs(OUT, exist_ok=True)
csv_rows, months = [], {}
for A in CHAIN_AUDITS:
    fig, s = btc_fig(A)
    d, label_h = label_date(next(l for l in labels if l.split('|')[0].strip() == s['snapshotTime']))
    lb = label_block(d)
    evm = load(os.path.join(CHAIN, 'evm', A + '.json'))
    evm_by = {(r['network'], r['address'], r['height']): D(r['raw']) / (D(10) ** r['decimals']) for r in evm['rows']}
    rows = rows_of(A)
    file_heights = {}
    agg = {k: D(0) for k in ('file', 'file_ceffu', 'oc', 'oc_ceffu', 'oc_fh', 'oc_fh_ceffu', 'file_unchecked', 'oc_adj')}
    n_match = n_checked = 0
    mism, watch, roundn = [], None, []
    for r in rows:
        net, a, fb, fh = r['network'], r['address'], D(r['balance']), int(r['height'])
        ceffu = r['custodian'].strip().lower() == 'ceffu'
        file_heights.setdefault(net, set()).add(fh)
        if net == 'BTC':
            oc, ocf = bal_at(a, lb), bal_at(a, fh)
        else:
            oc = ocf = evm_by.get((net, a, fh))
        agg['file'] += fb
        agg['file_ceffu'] += fb if ceffu else 0
        if oc is None:   # not checked: carry the file value so totals stay comparable
            agg['file_unchecked'] += fb
            oc_used, ocf_used = fb, fb
        else:
            n_checked += 1
            oc_used, ocf_used = oc, ocf
            if abs(oc - fb) <= TOL:
                n_match += 1
            else:
                k = near_match(a, lb, fb) if net == 'BTC' else None
                mism.append({'network': net, 'address': a, 'custodian': r['custodian'], 'file': q(fb), 'onchain': q(oc),
                             'diff_onchain_minus_file': q(oc - fb), 'matches_at_block_offset': k,
                             'class': 'timing' if k is not None else ('misstated' if abs(oc - fb) >= 1 else 'small')})
                if k is not None:
                    oc_used = fb   # the file value is a real balance of this address 1-6 blocks from the label block
        if oc is not None:
            over = fb - oc
            mult = (over / 100).to_integral_value(ROUND_HALF_EVEN) * 100
            if mult > 0 and abs(over - mult) <= TOL:
                roundn.append({'network': net, 'address': a, 'file': q(fb), 'onchain': q(oc),
                               'file_minus_onchain': q(over), 'round_amount': int(mult)})
        agg['oc_adj'] += oc_used
        if oc is not None and oc_used is fb and abs(oc - fb) > TOL:
            oc_used = oc
        agg['oc'] += oc_used
        agg['oc_ceffu'] += oc_used if ceffu else 0
        agg['oc_fh'] += ocf_used
        agg['oc_fh_ceffu'] += ocf_used if ceffu else 0
        if a == WATCH_ADDR:
            watch = {'file': q(fb), 'onchain_at_label_block': q(oc), 'onchain_at_file_height': q(ocf),
                     'diff_onchain_minus_file': None if oc is None else q(oc - fb)}
        csv_rows.append([A, net, a, r['file'], r['custodian'], r['balance'], fh,
                         lb if net == 'BTC' else fh,
                         '' if oc is None else '%.8f' % oc, '' if ocf is None else '%.8f' % ocf,
                         '' if oc is None else '%.8f' % (oc - fb),
                         '' if oc is None else ('match' if abs(oc - fb) <= TOL else 'MISMATCH')])
    if watch is None:
        oc = bal_at(WATCH_ADDR, lb)
        watch = {'file': None, 'onchain_at_label_block': q(oc), 'listed': False}
    else:
        watch['listed'] = True
    liab, binl = D(str(fig['customerLiability'])), D(str(fig['binanceLiability']))
    btc_rows = [r for r in rows if r['network'] == 'BTC']
    months[A] = {
        'label': s['snapshotTime'], 'label_btc_height': label_h, 'label_block': lb,
        'label_block_time': iso(BTS[lb]),
        'control': A in CONTROLS,
        'file_heights': {k: sorted(v) for k, v in sorted(file_heights.items())},
        'rows': len(rows), 'rows_by_network': {n: sum(1 for r in rows if r['network'] == n) for n in ('BTC', 'BSC', 'ETH')},
        'rows_checked': n_checked, 'coverage_of_file_btc': q(1 - agg['file_unchecked'] / agg['file'], Q6),
        'sampled': n_checked < len(rows),
        'matches': n_match, 'mismatches': mism,
        'round_number_overstatements': roundn,
        'round_number_overstatement_total': sum(x['round_amount'] for x in roundn),
        'mismatches_timing': sum(1 for x in mism if x['class'] == 'timing'),
        'mismatches_misstated': sum(1 for x in mism if x['class'] == 'misstated'),
        'mismatches_small': sum(1 for x in mism if x['class'] == 'small'),
        'misstated_sum_onchain_minus_file': q(sum((D(str(x['diff_onchain_minus_file'])) for x in mism if x['class'] == 'misstated'), D(0))),
        'file_sum': q(agg['file']), 'file_sum_minus_binanceLiability': q(agg['file'] - binl),
        'file_ceffu_sum': q(agg['file_ceffu']),
        'onchain_total': q(agg['oc']), 'onchain_ceffu': q(agg['oc_ceffu']), 'onchain_exchange': q(agg['oc'] - agg['oc_ceffu']),
        'onchain_total_at_file_height': q(agg['oc_fh']),
        'published': {'customerLiability': q(liab), 'binanceLiability': q(binl),
                      'exchangeBalance': q(D(str(fig['exchangeBalance']))),
                      'thirdPartyCustody': q(D(str(fig['thirdPartyCustody']))), 'ratio': q(D(fig['ratio']), Q6),
                      'margin': q(binl - liab), 'merkleRootHash': s['merkleRootHash']},
        'recomputed_ratio': q(agg['oc'] / liab, Q6), 'margin_btc': q(agg['oc'] - liab),
        'recomputed_ratio_timing_adjusted': q(agg['oc_adj'] / liab, Q6), 'margin_btc_timing_adjusted': q(agg['oc_adj'] - liab),
        'recomputed_ratio_at_file_height': q(agg['oc_fh'] / liab, Q6), 'margin_btc_at_file_height': q(agg['oc_fh'] - liab),
        'onchain_minus_published_exchange': q(agg['oc'] - agg['oc_ceffu'] - D(str(fig['exchangeBalance']))),
        'bc1p7x4a': watch,
    }
    # BTC-network rows that match at the file's own height (differs from the label block only when they differ)
    months[A]['matches_btc_network_at_label_block'] = sum(
        1 for r in btc_rows if bal_at(r['address'], lb) is not None and abs(bal_at(r['address'], lb) - D(r['balance'])) <= TOL)
    months[A]['matches_btc_network_at_file_height'] = sum(
        1 for r in btc_rows if bal_at(r['address'], int(r['height'])) is not None
        and abs(bal_at(r['address'], int(r['height'])) - D(r['balance'])) <= TOL)
    months[A]['btc_network_rows'] = len(btc_rows)
    months[A]['evm_block_times'] = {k: iso(v['timestamp']) for k, v in sorted(evm['blocks'].items())}

with open(os.path.join(OUT, 'rows.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['audit', 'network', 'address', 'file', 'custodian', 'file_balance', 'file_height', 'checked_at_height',
                'onchain', 'onchain_at_file_height', 'onchain_minus_file', 'verdict'])
    w.writerows(csv_rows)

# ---------- label height vs label date, 2024-2026 ----------
heights = []
for l in labels:
    d, h = label_date(l)
    if d.year < 2024:
        continue
    mid = int(d.timestamp())
    lb = label_block(d)
    t, tn = BTS[h], BTS[h + 1]
    heights.append({'label': l.strip(), 'label_height': h, 'block_time': iso(t), 'next_block_time': iso(tn),
                    'seconds_from_label_midnight': t - mid, 'last_block_before_midnight': lb,
                    'last_block_before_midnight_time': iso(BTS[lb]), 'next_after_that_time': iso(BTS[lb + 1]),
                    'blocks_off': h - lb, 'ok': h == lb})

# ---------- CDN Last-Modified vs "by the 7th" ----------
cdn = []
for A in sorted(snaps, key=lambda a: label_date(next(l for l in labels if l.split('|')[0].strip() == snaps[a]['body']['data']['snapshotTime']))[0]):
    hd = load(os.path.join(BIN, 'headers', A + '.json'))
    meta = load(os.path.join(BIN, 'rows', A + '.meta.json'))
    d = label_date(next(l for l in labels if l.split('|')[0].strip() == snaps[A]['body']['data']['snapshotTime']))[0]
    lm = dt.datetime.strptime(hd['headers']['last-modified'], '%a, %d %b %Y %H:%M:%S GMT').replace(tzinfo=dt.timezone.utc)
    monthly = d.day == 1
    cdn.append({'audit': A, 'url': hd['url'], 'last_modified': lm.strftime('%Y-%m-%dT%H:%M:%SZ'),
                'days_after_label': round((lm - d).total_seconds() / 86400, 2),
                'by_7th': (lm < d.replace(day=8)) if monthly else None,
                'zip_member_mtimes_max': max(m['mtime'] for m in meta['members']),
                'sha256': meta['sha256'], 'bytes': meta['bytes'], 'btc_rows': meta['btc_rows'],
                'headers_retrieved_at': hd['retrieved_at']})

# ---------- bc1p7x4a timeline ----------
wc = addr(WATCH_ADDR) or {'rows': [], 'complete_history': False, 'retrieved_at': None}
bal, tl = 0, []
for h, txid, v, t in wc['rows']:
    bal += v
    tx = load(os.path.join(CHAIN, 'btc_tx', txid + '.json'))['tx']
    ins = sorted({i['prevout']['scriptpubkey_address'] for i in tx['vin'] if i.get('prevout') and i['prevout'].get('scriptpubkey_address')})
    outs = sorted({o['scriptpubkey_address'] for o in tx['vout'] if o.get('scriptpubkey_address')})
    tl.append({'height': h, 'time': iso(t), 'txid': txid, 'amount_btc': q(D(v) / SAT), 'balance_after_btc': q(D(bal) / SAT),
               'counterparties': [x for x in (outs if v < 0 else ins) if x != WATCH_ADDR]})
listed_in = {A: months[A]['bc1p7x4a']['file'] for A in CHAIN_AUDITS}

# ---------- the two round-number rows across every 2026 snapshot (both histories are complete) ----------
cross = {}
for w_ in (WATCH_ADDR, WATCH2):
    cross[w_] = {'complete_history': addr(w_)['complete_history'], 'by_snapshot': {}}
    for A in sorted(snaps, key=lambda a: label_date(next(l for l in labels if l.split('|')[0].strip() == snaps[a]['body']['data']['snapshotTime']))[0]):
        d = label_date(next(l for l in labels if l.split('|')[0].strip() == snaps[A]['body']['data']['snapshotTime']))[0]
        lbk = label_block(d)
        fv = [D(r['balance']) for r in rows_of(A) if r['address'] == w_]
        oc = bal_at(w_, lbk)
        cross[w_]['by_snapshot'][A] = {'label_block': lbk, 'file': q(fv[0]) if fv else None, 'onchain': q(oc),
                                       'onchain_minus_file': q(oc - fv[0]) if fv else None}

summary = {
    'sm': 'SM-038', 'method': __doc__.strip().split('\n\n')[1],
    'tolerance_btc': float(TOL),
    'sources': {'binance_condition_retrieved_at': cond['retrieved_at'],
                'chain_btc_blocks_retrieved_at': blocks.get('retrieved_at')},
    'months': months,
    'label_height_check': heights,
    'label_height_check_failures': [x['label'] for x in heights if not x['ok']],
    'cdn_last_modified': cdn,
    'round_number_rows_all_2026': cross,
    'bc1p7x4a': {'address': WATCH_ADDR, 'tx_count': len(tl), 'complete_history': wc['complete_history'],
                 'history_sum_equals_balance': wc.get('history_sum_equals_balance'),
                 'retrieved_at': wc['retrieved_at'], 'file_value_by_snapshot': listed_in, 'timeline': tl},
}
with open(os.path.join(OUT, 'summary.json'), 'w') as f:
    json.dump(summary, f, indent=1, sort_keys=True)
    f.write('\n')

# ---------- readable table ----------
print('%-10s %4s %5s %4s %13s %13s %10s %10s %9s %10s %9s %9s %10s %9s' % (
    'audit', 'rows', 'match', 'mis', 'on-chain', 'cust.liab', 'margin', 'margin_adj', 'pub ratio', 'recomp',
    'recomp_adj', 'cover', 'bc1p7x4a', 'lbl=blk'))
for A, m in months.items():
    print('%-10s %4d %5d %4d %13.3f %13.3f %10.3f %10.3f %9.6f %10.6f %9.6f %9.4f %10s %9s' % (
        A + ('*' if m['control'] else ''), m['rows'], m['matches'], len(m['mismatches']), m['onchain_total'],
        m['published']['customerLiability'], m['margin_btc'], m['margin_btc_timing_adjusted'], m['published']['ratio'],
        m['recomputed_ratio'], m['recomputed_ratio_timing_adjusted'],
        m['coverage_of_file_btc'], '-' if m['bc1p7x4a'].get('diff_onchain_minus_file') is None else '%+.3f' % m['bc1p7x4a']['diff_onchain_minus_file'],
        'yes' if m['label_btc_height'] == m['label_block'] else 'NO %+d' % (m['label_btc_height'] - m['label_block'])))
    for x in m['mismatches']:
        print('     %s %s %s file %.8f on-chain %.8f (%+.8f) %s' % (
            x['network'], x['address'], x['custodian'] or '', x['file'], x['onchain'], x['diff_onchain_minus_file'],
            'timing: file = balance at label block %+d' % x['matches_at_block_offset'] if x['class'] == 'timing'
            else 'MISSTATED' if x['class'] == 'misstated' else 'small (<1 BTC)'))
for A, m in months.items():
    if m['round_number_overstatements']:
        print('Round-number overstatements %s: %s' % (A, ', '.join('%s %+d' % (x['address'][:12], x['round_amount'])
                                                                    for x in m['round_number_overstatements'])))
print('* control.  Label-height failures 2024-2026:', summary['label_height_check_failures'] or 'none')
for c in cdn:
    print('CDN %-10s Last-Modified %s  +%.2f d  by 7th: %s' % (c['audit'], c['last_modified'], c['days_after_label'], c['by_7th']))
for w_, c_ in cross.items():
    print('Round-number row %s across 2026:' % w_[:12])
    for A, x in c_['by_snapshot'].items():
        if x['file'] is not None:
            print('   %-10s file %14.8f on-chain %14.8f  (%+.8f)' % (A, x['file'], x['onchain'], x['onchain_minus_file']))
print('bc1p7x4a timeline:')
for t in tl:
    print('  %d %s %+.8f -> %.8f %s' % (t['height'], t['time'], t['amount_btc'], t['balance_after_btc'], t['txid'][:12]))
