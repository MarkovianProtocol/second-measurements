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
