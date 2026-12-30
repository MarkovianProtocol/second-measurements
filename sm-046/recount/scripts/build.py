import sys;sys.path.insert(0,'pdb_recount/scripts')
import json,gzip,pickle,datetime as D
from parse import snaps,pd,R
S=snaps();SD=sorted(S)
rel={}
for l in open(R+'released.jsonl'):
  x=json.loads(l);a=x['rcsb_accession_info'];g=x.get('pdbx_deposit_group')
  if isinstance(g,list): g=g[0] if g else None
  c=x.get('rcsb_primary_citation') or {}
  rel[x['rcsb_id'].upper()]=dict(dep=pd(a['deposit_date']),rel=pd(a['initial_release_date']),grp=(g or {}).get('group_id'),pmid=c.get('pdbx_database_id_PubMed'),src='rcsb')
for k,v in json.load(gzip.open(R+'removed.json.gz')).items():
  if v.get('release_date') and v.get('deposit_date') and k.upper() not in rel:
    rel[k.upper()]=dict(dep=pd(v['deposit_date']),rel=pd(v['release_date']),grp=None,pmid=None,src='removed')
pickle.dump((S,rel),open(R+'state.pkl','wb'))
def anniv(d):
  try:return d.replace(year=d.year+1)
  except ValueError:return D.date(d.year+1,3,1)
seen={}
for s in SD:
  for k,v in S[s].items():
    if v[0] in('HPUB','HOLD'): seen.setdefault(k,[]).append((s,v))
print('ever seen held',len(seen),'released',sum(k in rel for k in seen))
last=S[SD[-1]]
import collections
print('not released: status now',collections.Counter(last[k][0] if k in last else 'absent' for k in seen if k not in rel))
print('dep mismatch',sum(rel[k]['dep']!=seen[k][-1][1][1] for k in seen if k in rel))
print('rel before last seen',sum(rel[k]['rel']<=seen[k][-1][0] for k in seen if k in rel))
print('released total',len(rel),'no rel date',sum(v['rel'] is None for v in rel.values()))
