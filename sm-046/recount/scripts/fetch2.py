import gzip,json,urllib.request,time,pickle,hashlib
R='pdb_recount/raw/'
S,rel=pickle.load(open(R+'state.pkl','rb'))
seen={k for o in S.values() for k,v in o.items() if v[0] in('HPUB','HOLD')}
ids=sorted(k for k in seen if k in rel and rel[k]['src']=='rcsb')
print(len(ids),flush=True)
Q='query($i:[String!]!){entries(entry_ids:$i){rcsb_id audit_author{name} pdbx_database_status{status_code process_site} rcsb_primary_citation{title rcsb_journal_abbrev}}}'
with open(R+'heldmeta.jsonl','w') as f:
  for n in range(0,len(ids),800):
    b=json.dumps({'query':Q,'variables':{'i':ids[n:n+800]}}).encode()
    for t in range(6):
      try: r=json.load(urllib.request.urlopen(urllib.request.Request('https://data.rcsb.org/graphql',b,{'Content-Type':'application/json','User-Agent':'second-measurements/1.0'}),timeout=120));e=r['data']['entries'];break
      except Exception as x: print(n,x,flush=True);time.sleep(5*(t+1))
    else: raise SystemExit('fail')
    for x in e:
      a='|'.join(y['name'] for y in x.get('audit_author') or [])
      c=x.get('rcsb_primary_citation') or {}
      f.write(json.dumps([x['rcsb_id'],hashlib.sha256(a.encode()).hexdigest()[:12] if a else None,(x.get('pdbx_database_status') or {}).get('process_site'),hashlib.sha256((c.get('title') or '').encode()).hexdigest()[:12],c.get('rcsb_journal_abbrev')])+'\n')
    time.sleep(0.7)
print('done')
