#!/usr/bin/env python3
"""Cut wwPDB's status lists to id, status, deposit date, hold date (no author names), and add each entry's release date from the RCSB API."""
import csv,gzip,json,glob,re,os,datetime as D,urllib.request
def d8(s):
    m=re.match(r'([A-Z][a-z]{2})\s+(\d+) (\d{4})',s or '')
    return D.datetime.strptime(' '.join(m.groups()),'%b %d %Y').strftime('%Y-%m-%d') if m else ''
os.makedirs('lists',exist_ok=True);ids=set()
for f in sorted(glob.glob('data/sq_*.csv')):
    s=f[-12:-4];out=[]
    for l in open(f,encoding='latin1').read().splitlines()[1:]:
        p=l.strip().strip("'").split("','")
        if len(p)>9: out.append((p[1].upper(),p[2],d8(p[3]),d8(p[4])))
    csv.writer(open(f'lists/{s}.csv','w',newline='')).writerows([('id','status','deposited','hold_date')]+out);ids|={o[0] for o in out if o[1] in('HPUB','HOLD')};print(s,len(out),sum(o[1] in('HPUB','HOLD') for o in out),sum(not o[2] for o in out))
for f in sorted(glob.glob('data/un*.json.gz')):
    s=re.sub(r'\D','',os.path.basename(f))[:8];d=json.load(gzip.open(f));out=[(k.upper(),v.get('status_code'),(v.get('deposit_date')or'')[:10],(v.get('hold_date_coordinates')or'')[:10]) for k,v in d.items()]
    csv.writer(open(f'lists/{s}.csv','w',newline='')).writerows([('id','status','deposited','hold_date')]+sorted(out));ids|={o[0] for o in out if o[1] in('HPUB','HOLD')};print(s,len(out))
ids=sorted(ids);R=[]
def post(q): return json.load(urllib.request.urlopen(urllib.request.Request('https://data.rcsb.org/graphql',data=json.dumps({'query':q}).encode(),headers={'Content-Type':'application/json','User-Agent':'second-measurements/1.0'}),timeout=90))
import concurrent.futures as F
def g(b):
    for t in range(4):
        try:return [(e['rcsb_id'],e['rcsb_accession_info']['deposit_date'][:10],e['rcsb_accession_info']['initial_release_date'][:10]) for e in post('{entries(entry_ids:'+json.dumps(b)+'){rcsb_id rcsb_accession_info{deposit_date initial_release_date}}}')['data']['entries'] or []]
        except Exception as x:err=x
    raise err
with F.ThreadPoolExecutor(4) as x:
    for r in x.map(g,[ids[i:i+1000] for i in range(0,len(ids),1000)]):R+=r
csv.writer(open('releases.csv','w',newline='')).writerows([('id','deposited','released')]+sorted(R));print('held ids',len(ids),'released',len(R))
