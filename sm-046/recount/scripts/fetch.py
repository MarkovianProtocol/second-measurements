import gzip,json,urllib.request,time,os
R='pdb_recount/raw/'
ids=sorted(k.upper() for k in json.load(gzip.open(R+'rel_now.json.gz')))
print(len(ids),flush=True)
Q='query($i:[String!]!){entries(entry_ids:$i){rcsb_id rcsb_accession_info{deposit_date initial_release_date} pdbx_deposit_group{group_id} rcsb_primary_citation{year pdbx_database_id_PubMed} exptl{method}}}'
out=R+'released.jsonl';done=set()
if os.path.exists(out): done={json.loads(l)['rcsb_id'] for l in open(out)}
ids=[i for i in ids if i not in done]
with open(out,'a') as f:
  for n in range(0,len(ids),800):
    b=json.dumps({'query':Q,'variables':{'i':ids[n:n+800]}}).encode()
    for t in range(6):
      try:
        r=json.load(urllib.request.urlopen(urllib.request.Request('https://data.rcsb.org/graphql',b,{'Content-Type':'application/json','User-Agent':'second-measurements/1.0'}),timeout=120));e=r['data']['entries'];break
      except Exception as x: print(n,x,flush=True);time.sleep(5*(t+1))
    else: raise SystemExit('fail')
    for x in e: f.write(json.dumps(x)+'\n')
    f.flush();time.sleep(0.7)
print('done',flush=True)
