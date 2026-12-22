"""Fetch the on-chain data SM-038 needs. Keyless public endpoints only; <= 4 requests/s overall (common.MIN_INTERVAL).

BTC (mempool.space):
  * blocks around every label height in the snapshot list (2024-2026) and around the last block before 00:00 UTC
    on each label date:  /api/v1/blocks/<h>  (15 blocks, h downwards),  /api/v1/mining/blocks/timestamp/<ts>
  * every BTC-network address in the 2026 Jan-Oct files: confirmed history via
    /api/address/<a>/txs/summary[/<last_txid>] (5,000 rows/page, newest first, net value per tx in sat), paged down
    to below the lowest height needed, plus /api/address/<a> chain_stats before and after (re-read until stable).
    balance(H) = confirmed balance now - sum(net value of txs with height > H)   [computed in count.py]
  * full tx objects for every tx of the watched address bc1p7x4a... (/api/tx/<txid>)
BSC / ETH (blastapi public, eth.drpc.org): BTCB / BBTC balanceOf every wrapped row at the file's height
  (eth_call), and timestamps of the file height and the next block.

Cache: data/chain/. Rerunning skips whatever is cached.  Usage: python3 fetch_chain.py [AUDIT ...]
No sampling is done: every address in every month is fetched in full (see 'coverage' in count.py output).
"""
import csv, json, os, sys
from common import (BIN, CHAIN, CHAIN_AUDITS, WATCH_ADDR, BTCB, BBTC, RPC, http, get_json, now_utc, dump, load, log,
                    label_date)

MP = 'https://mempool.space/api/'
audits = sys.argv[1:] or CHAIN_AUDITS


def rows_of(audit):
    with open(os.path.join(BIN, 'rows', audit + '.csv'), newline='') as f:
        return list(csv.DictReader(f))


# ---------- BTC blocks ----------
BP = os.path.join(CHAIN, 'btc_blocks.json')
blocks = load(BP) if os.path.exists(BP) else {'blocks': {}, 'ts_lookup': {}}


def block_window(h):
    """Ensure blocks h-1 .. h+1 are cached (one call to /v1/blocks/<h+1> returns h+1 down to h-13)."""
    if all(str(x) in blocks['blocks'] for x in (h - 1, h, h + 1)):
        return
    for b in get_json(MP + 'v1/blocks/%d' % (h + 1)):
        blocks['blocks'][str(b['height'])] = {'hash': b['id'], 'timestamp': b['timestamp']}
    blocks['retrieved_at'] = now_utc()
    dump(BP, blocks)


def fetch_blocks():
    cond = load(os.path.join(BIN, 'condition.json'))['body']['data']
    for label in cond:
        d, h = label_date(label)
        if d.year < 2024:
            continue
        ts = int(d.timestamp())
        block_window(h)
        if str(ts) not in blocks['ts_lookup']:
            blocks['ts_lookup'][str(ts)] = get_json(MP + 'v1/mining/blocks/timestamp/%d' % ts)
            dump(BP, blocks)
        block_window(blocks['ts_lookup'][str(ts)]['height'])
    log('btc blocks cached:', len(blocks['blocks']))


def label_block(audit):
    snap = [f for f in os.listdir(os.path.join(BIN, 'snapshots'))]
    for f in snap:
        s = load(os.path.join(BIN, 'snapshots', f))
        if s['body']['data']['auditId'] == audit:
            d, _ = label_date(s['request_body']['time'])
            return blocks['ts_lookup'][str(int(d.timestamp()))]['height']
    raise KeyError(audit)


# ---------- BTC addresses ----------
def chain_stats(a):
    return get_json(MP + 'address/' + a)['chain_stats']


def fetch_address(a, lo):
    """Page /txs/summary from the newest tx down to below height lo (lo=0: whole history)."""
    p = os.path.join(CHAIN, 'btc', a + '.json')
    if os.path.exists(p):
        c = load(p)
        if c['complete_history'] or c['reached_height'] < lo:
            return c
    for attempt in range(4):
        st = chain_stats(a)
        rows, last, pages, done = {}, None, 0, False
        while True:
            page = get_json(MP + 'address/%s/txs/summary%s' % (a, '/' + last if last else ''))
            pages += 1
            if not page:
                done = True
                break
            for r in page:
                rows[r['txid']] = r
            last = page[-1]['txid']
            if pages % 10 == 0:
                log('   ', a[:12], 'page', pages, 'height', page[-1]['height'], 'rows', len(rows))
            if len(page) < 5000:
                done = True
                break
            if page[-1]['height'] < lo - 10:
                break
        # re-read the head page and the stats; accept only when stats did not move across the head re-read
        for r in get_json(MP + 'address/%s/txs/summary' % a):
            rows[r['txid']] = r
        st2 = chain_stats(a)
        head2 = get_json(MP + 'address/%s/txs/summary' % a)
        st3 = chain_stats(a)
        if st2 == st3 and all(r['txid'] in rows for r in head2):
            break
        log('   ', a[:12], 'moved during fetch; retry', attempt + 1)
    else:
        raise SystemExit('address never stable: ' + a)
    R = sorted(([r['height'], r['txid'], r['value'], r['time']] for r in rows.values() if r.get('height')),
               key=lambda x: (x[0], x[1]))
    now = st3['funded_txo_sum'] - st3['spent_txo_sum']
    c = {'address': a, 'retrieved_at': now_utc(), 'chain_stats_start': st, 'chain_stats': st3, 'now_sat': now,
         'pages': pages, 'complete_history': done, 'reached_height': R[0][0] if R else None,
         'min_height_needed': lo, 'unconfirmed_rows_dropped': sum(1 for r in rows.values() if not r.get('height')),
         'rows': R}
    if done:
        c['history_sum_equals_balance'] = sum(x[2] for x in R) == now
    dump(p, c)
    return c


def fetch_btc_addresses():
    need = {}
    for A in audits:
        lb = label_block(A)
        for r in rows_of(A):
            if r['network'] == 'BTC':
                need.setdefault(r['address'], []).append(min(int(r['height']), lb))
    need[WATCH_ADDR] = [0]
    order = sorted(need, key=lambda a: (a == 'bc1qm34lsc65zpw79lxes69zkqmk6ee3ewf0j77s3h', a))
    for i, a in enumerate(order):
        c = fetch_address(a, min(need[a]))
        log('btc %d/%d %s tx_count=%d pages=%d complete=%s reached=%s' % (
            i + 1, len(order), a, c['chain_stats']['tx_count'], c['pages'], c['complete_history'], c['reached_height']))
    # full tx objects for the watched address
    for h, txid, v, t in load(os.path.join(CHAIN, 'btc', WATCH_ADDR + '.json'))['rows']:
        p = os.path.join(CHAIN, 'btc_tx', txid + '.json')
        if not os.path.exists(p):
            dump(p, {'retrieved_at': now_utc(), 'tx': get_json(MP + 'tx/' + txid)})


# ---------- BSC / ETH ----------
def rpc(net, method, params):
    for t in range(8):
        u = RPC[net][t % len(RPC[net])]
        try:
            r = json.loads(http(u, data=json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params}).encode(),
                                headers={'Content-Type': 'application/json'}, timeout=60, tries=2)[2])
            if 'result' in r and r['result'] is not None:
                return r['result'], u
            log('rpc error', u, r.get('error'))
        except SystemExit as e:
            log('rpc fail', u, e)
    raise SystemExit('rpc failed %s %s %s' % (net, method, params))


def fetch_evm(audit):
    p = os.path.join(CHAIN, 'evm', audit + '.json')
    if os.path.exists(p):
        return
    out = {'audit': audit, 'retrieved_at': now_utc(), 'blocks': {}, 'rows': []}
    rows = [r for r in rows_of(audit) if r['network'] in ('BSC', 'ETH')]
    for net in ('BSC', 'ETH'):
        for h in sorted({int(r['height']) for r in rows if r['network'] == net}):
            for hh in (h, h + 1):
                b, u = rpc(net, 'eth_getBlockByNumber', [hex(hh), False])
                out['blocks']['%s:%d' % (net, hh)] = {'timestamp': int(b['timestamp'], 16), 'hash': b['hash'], 'rpc': u}
    for r in rows:
        c, dec = BTCB if r['network'] == 'BSC' else BBTC
        v, u = rpc(r['network'], 'eth_call', [{'to': c, 'data': '0x70a08231' + r['address'][2:].lower().rjust(64, '0')},
                                              hex(int(r['height']))])
        out['rows'].append({'network': r['network'], 'address': r['address'], 'height': int(r['height']),
                            'token': c, 'decimals': dec, 'raw': str(int(v, 16)), 'rpc': u})
    dump(p, out)
    log('evm', audit, len(out['rows']), 'rows')


if __name__ == '__main__':
    fetch_blocks()
    for A in audits:
        fetch_evm(A)
    fetch_btc_addresses()
    log('done')
