import json,sys,decimal,importlib.util
spec=importlib.util.spec_from_file_location('s','/Users/colinwinter/second-measurements/binance-por/recount/scripts/spot_lib.py')
s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
D=decimal.Decimal
rows=[r for r in json.load(open('spot.json')) if r['m']=='AUG']
for r in rows:
    out=[]
    for H in (960481,961000,961500,962079):
        b,_=s.bal_at(r['a'],H); out.append((H,str(D(b)/D(10**8)) if b is not None else None))
    print(r['a'],'listed',D(r['listed']).normalize(),out,flush=True)
for a in ('bc1q9n7j6a5wwru6tad9xrlncnagresvyjt96pl3en','bc1qwzcyf09xc7prjhfn9jvl8g7wukx8yf5kur22gv'):
    st=s.get(f'{s.B}/address/{a}'); print(a,st['chain_stats'])
    txs=s.get(f'{s.B}/address/{a}/txs')
    for t in txs: print('  ',t['txid'],t['status'].get('block_height'),s.net(t,a))
