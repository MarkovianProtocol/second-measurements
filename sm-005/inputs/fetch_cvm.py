#!/usr/bin/env python3
"""Save every server-software (CVM) entry timestamp from Meta's three namespaces on Cloudflare Plexi: data/cvm_timestamps.json"""
import json, urllib.request, urllib.error, time, datetime as dt, os
P = 'https://plexi.key-transparency.cloudflare.com/namespaces/'; out = {'read_at': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')}
def g(u):
    for i in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'second-measurements/1.0 (markovianprotocol.com)'}), timeout=30))
        except urllib.error.HTTPError as x:
            if x.code == 404: return None
        except Exception: pass
        time.sleep(2 * (i + 1))
    raise SystemExit('fetch failed ' + u)
for ns in ('prod.pc.orchestrator.cvm', 'prod.pc.predictor.cvm', 'prod.pc.cvm'):
    e = 1; out[ns] = []
    while (a := g(f'{P}{ns}/audits/{e}')): out[ns].append([e, a['timestamp'] / 1000]); e += 1; time.sleep(.1)
json.dump(out, open(os.path.dirname(os.path.abspath(__file__)) + '/data/cvm_timestamps.json', 'w'))
