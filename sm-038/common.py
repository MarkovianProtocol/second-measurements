"""Shared helpers for the SM-038 pipeline (standard library only)."""
import json, os, socket, sys, time, urllib.request, datetime as dt

# Resolve IPv4 only, once per host, and keep only addresses that accept a TCP connection within 5 s. On this network
# some of a host's A/AAAA records are unreachable and urllib waits the 75 s kernel connect timeout on each one.
_gai, _dns = socket.getaddrinfo, {}


def _getaddrinfo(host, port, family=0, *a, **k):
    key = (host, port)
    if key not in _dns:
        res = _gai(host, port, socket.AF_INET, socket.SOCK_STREAM)
        ok = []
        for r in res:
            s = socket.socket(r[0], r[1], r[2])
            s.settimeout(5)
            try:
                s.connect(r[4]); ok.append(r)
            except OSError:
                pass
            finally:
                s.close()
        _dns[key] = ok or res
    return _dns[key]


socket.getaddrinfo = _getaddrinfo
socket.setdefaulttimeout(120)

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, 'data')
BIN = os.path.join(DATA, 'binance')
CHAIN = os.path.join(DATA, 'chain')

# 2026 monthly snapshots checked on-chain. Mar and Sep are the named controls.
CHAIN_AUDITS = ['PR01JAN26', 'PR01FEB26', 'PR01MAR26', 'PR01APR26', 'PR01MAY26', 'PR01JUN26',
                'PR01JUL26', 'PR01AUG26', 'PR01SEP26', 'PR01OCT26',
                'PR31OCT26', 'PR04NOV26', 'PR12NOV26', 'PR01DEC26']   # post-hack snapshots
CONTROLS = ['PR01MAR26', 'PR01SEP26']
WATCH_ADDR = 'bc1p7x4aaws8t8cmmccu39kun6cajglx6ntuta7lhyxjt2cwrw4k89zqn0wley'
BTCB = ('0x7130d2A12B9BCbFAe4f2634d864A1Ee1Ce3Ead9c', 18)   # BSC
BBTC = ('0x9BE89D2a4cd102D8Fecc6BF9dA793be995C22541', 8)    # ETH
RPC = {'BSC': ['https://bsc-mainnet.public.blastapi.io'],
       'ETH': ['https://eth-mainnet.public.blastapi.io', 'https://eth.drpc.org']}
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36'
MIN_INTERVAL = 1.0   # seconds between any two network requests: <= 1 req/s overall (mempool.space 429s, then drops
                     # connections for minutes, at 2 req/s)
_last = [0.0]


def now_utc():
    return dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def http(url, data=None, headers=None, method=None, timeout=120, tries=8):
    """Rate-limited request with retries. Returns (status, headers dict, body bytes)."""
    h = {'User-Agent': UA}
    h.update(headers or {})
    for t in range(tries):
        wait = _last[0] + MIN_INTERVAL - time.time()
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        try:
            req = urllib.request.Request(url, data=data, headers=h, method=method)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read()
        except Exception as e:
            log('retry', t + 1, url[:120], repr(e)[:160])
            time.sleep(60 if '429' in repr(e) else min(60, 3 * (t + 1)))
    raise SystemExit('failed: ' + url)


def get_json(url, **kw):
    return json.loads(http(url, **kw)[2])


def label_date(label):
    """'01/08/26 00:00:00 UTC | BTC Block Height 962079' -> (datetime of label, height)."""
    left, right = label.strip().split('|')
    d = dt.datetime.strptime(left.strip().replace(' UTC', ''), '%d/%m/%y %H:%M:%S').replace(tzinfo=dt.timezone.utc)
    return d, int(right.strip().split()[-1])


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(obj, f, indent=1, sort_keys=True)
    os.replace(tmp, path)


def load(path):
    with open(path) as f:
        return json.load(f)
