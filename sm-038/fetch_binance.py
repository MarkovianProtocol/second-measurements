"""Fetch Binance proof-of-reserves data for SM-038 (read-only public endpoints; no login, no key).

  1. snapshot list      GET  .../query/auditProofSnapshotCondition
  2. per-snapshot data  POST .../query/userReserveAuditProofSnapshot  body {"time": "<full label string>"}
  3. wallet-file URL    GET  .../por/getDownloadUrl?auditId=<auditId>
  4. CDN headers        HEAD <zip url>  (Last-Modified, ETag, Content-Length)
  5. the zip itself     GET  <zip url>  (skipped when a local copy has the CDN's MD5 ETag; see --reuse)
  6. BTC rows of each zip -> data/binance/rows/<auditId>.csv (+ .meta.json with sha256 and zip member mtimes)

Every raw response is saved under data/binance/ with retrieved_at. Snapshots fetched: every 2026 label.
Usage: python3 fetch_binance.py [--reuse DIR_WITH_<auditId>.zip] [--refresh]
"""
import csv, hashlib, io, json, os, sys, zipfile
from common import BIN, http, now_utc, dump, load, log, label_date

B = 'https://www.binance.com/bapi/apex/v1/public/apex/market/'
args = sys.argv[1:]
REUSE = args[args.index('--reuse') + 1] if '--reuse' in args else None
REFRESH = '--refresh' in args


def saved(path, url, fn):
    if os.path.exists(path) and not REFRESH:
        return load(path)
    rec = fn()
    rec.update({'url': url, 'retrieved_at': rec.get('retrieved_at') or now_utc()})
    dump(path, rec)
    return rec


def get_api(url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    t = now_utc()
    st, hd, raw = http(url, data=data, headers={'Content-Type': 'application/json'}, method='POST' if data else 'GET')
    return {'retrieved_at': t, 'status': st, 'request_body': body, 'body': json.loads(raw)}


def file_md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 22), b''):
            h.update(c)
    return h.hexdigest()


def file_sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 22), b''):
            h.update(c)
    return h.hexdigest()


def extract_btc_rows(zpath, audit):
    """All rows with coin == BTC from every CSV in the zip (HotCold, Deposit, New_Wallet_Address...)."""
    out, members = [], []
    with zipfile.ZipFile(zpath) as z:
        for i in z.infolist():
            members.append({'name': i.filename, 'size': i.file_size, 'mtime': '%04d-%02d-%02dT%02d:%02d:%02d' % i.date_time})
            if not i.filename.endswith('.csv') or '__MACOSX' in i.filename:
                continue
            kind = os.path.basename(i.filename)[len(audit) + 1:-4]
            with z.open(i) as f:
                r = csv.reader(io.TextIOWrapper(f, encoding='utf-8-sig', newline=''))
                hdr = [h.strip().lower() for h in next(r)]
                ix = {h: hdr.index(h) for h in hdr}
                hcol = ix.get('height', ix.get('block_height'))
                ccol = next((ix[k] for k in ('third party custodian name', 'third_party_custodian_name', 'custodian') if k in ix), None)
                for row in r:
                    row = [c.strip() for c in row]
                    if row and row[ix['coin']] == 'BTC':
                        out.append([row[ix['network']], row[ix['address']], row[ix['balance']],
                                    row[hcol], kind, row[ccol] if ccol is not None and ccol < len(row) else ''])
    return out, members


def main():
    cond = saved(os.path.join(BIN, 'condition.json'), B + 'query/auditProofSnapshotCondition',
                 lambda: get_api(B + 'query/auditProofSnapshotCondition'))
    labels = [l for l in cond['body']['data'] if label_date(l)[0].year == 2026]
    log(len(cond['body']['data']), 'labels;', len(labels), 'in 2026')
    for label in labels:
        d, h = label_date(label)
        tag = d.strftime('%Y%m%d')
        snap = saved(os.path.join(BIN, 'snapshots', tag + '.json'), B + 'query/userReserveAuditProofSnapshot',
                     lambda: get_api(B + 'query/userReserveAuditProofSnapshot', {'time': label}))
        audit = snap['body']['data']['auditId']
        assert audit and snap['body']['data']['snapshotTime'] == label.split('|')[0].strip(), label
        u = B + 'por/getDownloadUrl?auditId=' + audit
        url = saved(os.path.join(BIN, 'urls', audit + '.json'), u, lambda: get_api(u))['body']['data']
        hp = os.path.join(BIN, 'headers', audit + '.json')

        def head():
            t = now_utc()
            st, hd, _ = http(url, method='HEAD')
            return {'retrieved_at': t, 'status': st, 'headers': hd}
        hd = saved(hp, url, head)['headers']
        etag = hd['etag'].strip('"')
        fp = os.path.join(BIN, 'files', os.path.basename(url))
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        if not (os.path.exists(fp) and os.path.getsize(fp) == int(hd['content-length'])):
            cand = os.path.join(REUSE, audit + '.zip') if REUSE else None
            if cand and os.path.exists(cand) and os.path.getsize(cand) == int(hd['content-length']) and file_md5(cand) == etag:
                log(audit, 'reusing', cand, '(size and MD5 equal the CDN ETag)')
                os.link(cand, fp)
            else:
                log(audit, 'downloading', url)
                st, h2, raw = http(url, timeout=1800)
                open(fp, 'wb').write(raw)
        md5 = file_md5(fp)
        assert md5 == etag, (audit, md5, etag)
        rp = os.path.join(BIN, 'rows', audit + '.csv')
        os.makedirs(os.path.dirname(rp), exist_ok=True)
        if not os.path.exists(rp) or REFRESH:
            rows, members = extract_btc_rows(fp, audit)
            with open(rp + '.tmp', 'w', newline='') as f:
                w = csv.writer(f)
                w.writerow(['network', 'address', 'balance', 'height', 'file', 'custodian'])
                w.writerows(rows)
            os.replace(rp + '.tmp', rp)
            dump(os.path.join(BIN, 'rows', audit + '.meta.json'),
                 {'audit': audit, 'zip': os.path.basename(url), 'sha256': file_sha256(fp), 'md5': md5,
                  'bytes': os.path.getsize(fp), 'members': members, 'btc_rows': len(rows)})
        log(audit, label, 'Last-Modified', hd.get('last-modified'))


if __name__ == '__main__':
    main()
