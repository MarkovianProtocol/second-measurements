import csv,json,random,time,urllib.request,os,sys,decimal
D=decimal.Decimal
B='https://blockstream.info/api'
T='bc1p7x4aaws8t8cmmccu39kun6cajglx6ntuta7lhyxjt2cwrw4k89zqn0wley'
MAXPAGES=60
def get(u):
    for i in range(5):
        try:
            time.sleep(0.35)
            return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'recount/1.0'}),timeout=60))
        except Exception as e:
            time.sleep(3*(i+1)); err=e
    raise err
def net(tx,a):
    o=sum(v['value'] for v in tx['vout'] if v.get('scriptpubkey_address')==a)
    i=sum(v['prevout']['value'] for v in tx['vin'] if v.get('prevout') and v['prevout'].get('scriptpubkey_address')==a)
    return o-i
def bal_at(a,H):
    st=get(f'{B}/address/{a}')
    if st['mempool_stats']['tx_count']: pass
    cur=st['chain_stats']['funded_txo_sum']-st['chain_stats']['spent_txo_sum']
    after=0; last=None; pages=0
    while True:
        u=f'{B}/address/{a}/txs/chain' + (f'/{last}' if last else '')
        txs=get(u); pages+=1
        if not txs: return cur-after,pages
        for tx in txs:
            h=tx['status']['block_height']
            if h<=H: return cur-after,pages
            after+=net(tx,a)
        last=txs[-1]['txid']
        if pages>=MAXPAGES: return None,pages
rng=random.Random(20261221)
out=[]
for m in sys.argv[1:]:
    rows=[]
    with open(f'raw/{m}/PR01{m}26_HotCold.csv',newline='') as f:
        rd=csv.reader(f);next(rd)
        rows=[r for r in rd if r[0]=='BTC' and r[1]=='BTC' and r[2]!=T]
    pool=rows[:]; rng.shuffle(pool); done=0
    for r in pool:
        if done>=10: break
        H=int(r[4]); a=r[2]
        b,p=bal_at(a,H)
        if b is None:
            out.append(dict(m=m,a=a,listed=r[3],onchain=None,note=f'skipped >{MAXPAGES} pages',cust=r[5])); print(m,a,'SKIP',flush=True); continue
        oc=D(b)/D(10**8); ls=D(r[3])
        out.append(dict(m=m,a=a,H=H,listed=str(ls),onchain=str(oc),diff=str(ls-oc),cust=r[5]))
        print(m,a,H,ls,oc,ls-oc,r[5],flush=True); done+=1
    json.dump(out,open('spot.json','w'),indent=1)
