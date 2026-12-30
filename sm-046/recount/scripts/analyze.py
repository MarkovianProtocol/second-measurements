import sys;sys.path.insert(0,'pdb_recount/scripts')
import json,pickle,csv,collections,statistics as st,datetime as D
from parse import R
from build_util import anniv
S,rel=pickle.load(open(R+'state.pkl','rb'));SD=sorted(S);NOW=SD[-1]
meta={}
for l in open(R+'heldmeta.jsonl'):
  i,a,site,t,j=json.loads(l);meta[i.upper()]=(a,site,t,j)
JAN=[s for s in SD if (s.month==1 or s==D.date(2009,3,16))]
HELD=('HPUB','HOLD');A=14
pct=lambda a,b:f'{a}/{b}={100*a/b:.1f}%' if b else '-'
def status(k,s): v=S[s].get(k);return v[0] if v else None
def outcome(k,dep,allow=A,clock=None):
  lim=anniv(clock or dep)+D.timedelta(allow)
  if k in rel:
    r=rel[k]['rel'];return 'on_time' if r<=lim else 'late'
  c=status(k,NOW)
  if c is None or c=='WDRN':
    # withdrawn: was it seen unreleased, not withdrawn, past limit?
    return 'wdrn_seen_late' if any(s>lim and status(k,s) not in(None,'WDRN') for s in SD) else 'withdrawn'
  return 'still_over' if NOW>lim else 'still_within'
# all held entries, first held sighting
first={}
for s in SD:
  for k,v in S[s].items():
    if v[0] in HELD: first.setdefault(k,(s,v))
rows={}
for k,(s,v) in first.items():
  dep=v[1];sight=[x for x in SD if status(k,x) in HELD]
  lastv=S[sight[-1]][k]
  lim=anniv(dep)+D.timedelta(A)
  hd=max([S[x][k][2] for x in sight if S[x][k][2]] or [None],key=lambda z:z or D.date.min) if any(S[x][k][2] for x in sight) else None
  rows[k]=dict(id=k,dep=dep,first=s,code=v[0],last=sight[-1],lastcode=lastv[0],hold_until=hd,out=outcome(k,dep),
    r=rel.get(k,{}).get('rel'),caught=[x for x in sight if x>lim],other_late=[status(k,x) for x in SD if x>lim and status(k,x) not in(None,'WDRN')+HELD],
    clock=max([dep]+[S[x][k][3] for x in SD if k in S[x] and S[x][k][3]]),hold_ext=bool(hd and hd>lim),first_on_time=s<=anniv(dep),nowst=status(k,NOW))
json_ok=0
print('A. JANUARY COHORTS: held (HPUB/HOLD) on list and not yet past one year; outcome, allowance',A)
tot=collections.Counter()
def cohort(s,filt=lambda k,v:True):
  for k,v in S[s].items():
    if v[0] in HELD and anniv(v[1])>=s and anniv(v[1])+D.timedelta(A)<NOW and filt(k,v): yield k,v
for s in JAN:
  c=collections.Counter();cl=collections.Counter()
  for k,v in cohort(s):
    o=outcome(k,v[1]);c[o]+=1
  n=sum(c.values());L=c['late']+c['still_over']+c['wdrn_seen_late'];tot.update(c)
  print(s,'n',n,dict(c),'PAST',pct(L,n),'| excl withdrawn-unknown',pct(L,n-c['withdrawn']))
n=sum(tot.values());L=tot['late']+tot['still_over']+tot['wdrn_seen_late'];print('ALL',n,dict(tot),pct(L,n),pct(L,n-tot['withdrawn']))
for code in HELD:
  c=collections.Counter(outcome(k,v[1]) for s in JAN for k,v in cohort(s) if v[0]==code);n=sum(c.values());print(code,dict(c),pct(c['late']+c['still_over']+c['wdrn_seen_late'],n))
print('\nB. allowance sensitivity (all cohorts / 2020+ cohorts)')
for al in(0,7,14,30,60,90,180,200):
  a=[outcome(k,v[1],al) for s in JAN for k,v in cohort(s)];b=[outcome(k,v[1],al) for s in JAN if s.year>=2020 for k,v in cohort(s)]
  f=lambda z:pct(sum(x in('late','still_over','wdrn_seen_late') for x in z),len(z));print(al,f(a),f(b))
print('\nC. ALL late held entries by deposit year; denominator = every deposition of that year (released+unreleased list)')
alld=collections.Counter();late_any=collections.Counter()
allids={}
for k,v in rel.items(): allids[k]=v['dep']
for s in SD:
  for k,v in S[s].items(): allids.setdefault(k,v[1])
latest=NOW-D.timedelta(A)
for k,d in allids.items():
  if anniv(d)+D.timedelta(A)<NOW:
    alld[d.year]+=1
    if k in rel and rel[k]['rel']>anniv(d)+D.timedelta(A): late_any[d.year]+=1
LATE=('late','still_over','wdrn_seen_late')
heldlate=collections.Counter(r['dep'].year for r in rows.values() if r['out'] in LATE)
direct=collections.Counter(r['dep'].year for r in rows.values() if r['caught'])
ext=collections.Counter(r['dep'].year for r in rows.values() if r['hold_ext'])
print('year all | released late any status | ever-seen-held & late | caught on list held past limit | list hold date past limit')
for y in range(2003,2026): print(y,alld[y],pct(late_any[y],alld[y]),pct(heldlate[y],alld[y]),pct(direct[y],alld[y]),ext[y])
print('\nD. lateness of released late held entries: days after anniversary')
for lo,hi in((2004,2010),(2011,2015),(2016,2019),(2020,2025),(2004,2025)):
  z=sorted((r['r']-anniv(r['dep'])).days for r in rows.values() if r['out']=='late' and lo<=r['dep'].year<=hi)
  if not z: continue
  q=[z[int(len(z)*p)] for p in(.1,.25,.5,.75,.9,.99)]
  b=collections.Counter(min(x//30,24) for x in z)
  print(lo,hi,len(z),'pctl10/25/50/75/90/99',q,'max',z[-1],'30d bins',[b[i] for i in range(25)],'days 170-200:',pct(sum(170<=x<=200 for x in z),len(z)),'80-105:',pct(sum(80<=x<=105 for x in z),len(z)))
z=collections.Counter(((r['r']-anniv(r['dep'])).days)//7 for r in rows.values() if r['out'] in('late','on_time') and r['r'] and r['dep'].year>=2020)
print('2020+ released: weeks relative to anniversary -8..40',[(w,z[w]) for w in range(-8,41)])
zz=collections.Counter(((r['r']-anniv(r['dep'])).days)//7 for r in rows.values() if r['r'] and r['dep'].year<2020)
print('pre2020',[(w,zz[w]) for w in range(-8,41)])
print('\nE. each January list: held entries past limit on that day, share')
for s in SD:
  h=[v for v in S[s].values() if v[0] in HELD];o=[v for v in h if s>anniv(v[1])+D.timedelta(A)]
  oth=[v for v in S[s].values() if v[0] in('AUTH','PROC','WAIT','REPL','AUCO') and s>anniv(v[1])+D.timedelta(A)]
  e=[v for v in o if v[2] and v[2]>anniv(v[1])+D.timedelta(A)]
  print(s,pct(len(o),len(h)),'HPUB',sum(v[0]=='HPUB' for v in o),'HOLD',sum(v[0]=='HOLD' for v in o),'with extended hold date',len(e),'hold date itself passed',sum(v[2] is not None and v[2]<s for v in o),'| >18mo+14d',sum((s-v[1]).days>562 for v in o),'| not-held statuses past limit',len(oth))
print('\nF. withdrawals')
for s in JAN:
  c=collections.Counter(outcome(k,v[1]) for k,v in cohort(s));print(s,'withdrawn/absent',c['withdrawn'],'seen past limit then withdrawn',c['wdrn_seen_late'],'of',sum(c.values()))
print('\nG. late held: status evidence')
lr=[r for r in rows.values() if r['out'] in LATE]
print('late',len(lr),'caught held',sum(bool(r['caught']) for r in lr),'hold date ext',sum(r['hold_ext'] for r in lr),'either',sum(bool(r['caught']) or r['hold_ext'] for r in lr),'seen in other status past limit only',sum(bool(r['other_late']) and not r['caught'] for r in lr),'other statuses',collections.Counter(x for r in lr for x in r['other_late']).most_common(6))
print('clock moved (later data date)',sum(r['clock']>r['dep'] for r in lr),'late even under later clock',sum(outcome(r['id'],r['dep'],A,r['clock']) in LATE for r in lr))
# groups
par={}
def find(x):
  while par.setdefault(x,x)!=x: par[x]=par[par[x]];x=par[x]
  return x
def groups(ids):
  par.clear();by=collections.defaultdict(list)
  for k in ids:
    find(k);m=meta.get(k)
    if k in rel and rel[k]['grp']: par[find(k)]=find('G'+rel[k]['grp'])
    if k in rel and rel[k]['pmid']: par[find(k)]=find('P'+str(rel[k]['pmid']))
    if m and m[0]: by[m[0]].append(k)
    elif not m: by[('d',rows[k]['dep'],rows[k]['lastcode'])].append(k)
  for l in by.values():
    l.sort(key=lambda k:rows[k]['dep'])
    for a,b in zip(l,l[1:]):
      if (rows[b]['dep']-rows[a]['dep']).days<=30: par[find(a)]=find(b)
  g=collections.defaultdict(list)
  for k in ids: g[find(k)].append(k)
  return g
print('\nH. groups per cohort')
for s in JAN:
  ids=[k for k,v in cohort(s)];g=groups(ids)
  o={k:outcome(k,S[s][k][1]) in LATE for k in ids}
  anyl=sum(any(o[k] for k in m) for m in g.values());frac=sum(sum(o[k] for k in m)/len(m) for m in g.values())
  sz=sorted((sum(o[k] for k in m) for m in g.values()),reverse=True);L=sum(sz)
  print(s,'entries',pct(L,len(ids)),'groups any-late',pct(anyl,len(g)),'mean group share %.1f%%'%(100*frac/len(g)),'top groups late',sz[:5],'top10 share',pct(sum(sz[:10]),L))
print('\nI. kind floor per cohort: caught HPUB/HOLD on a public list past limit under latest data date, allowance 30d, or released late with list hold date past limit; never in other status past limit; once per group')
for s in JAN:
  ids=[k for k,v in cohort(s)];g=groups(ids);kk=set()
  for k in ids:
    r=rows[k];lim=anniv(r['clock'])+D.timedelta(30)
    if r['other_late'] or status(k,NOW)=='WDRN' or outcome(k,r['dep'],30,r['clock']) not in LATE: continue
    if any(x>lim for x in r['caught']) or (r['hold_until'] and r['hold_until']>lim): kk.add(k)
  print(s,'entries',pct(len(kk),len(ids)),'groups',pct(sum(any(k in kk for k in m) for m in g.values()),len(g)),'over all depositions of prior year',pct(len(kk),alld[s.year-1]))
print('\nJ. sites, late released',collections.Counter(meta[r['id']][1] for r in lr if r['id'] in meta).most_common(6),'all held',collections.Counter(m[1] for m in meta.values()).most_common(6))
with open('pdb_recount/rows.csv','w') as f:
  w=csv.writer(f);w.writerow('id deposit_date status_source release_or_current_status days outcome held_code hold_until_on_list caught_held_past_limit_on'.split())
  for k,r in sorted(rows.items()):
    e=r['r'] or (r['nowst'] or 'ABSENT');d=(r['r']-r['dep']).days if r['r'] else ((NOW-r['dep']).days if r['nowst'] not in('WDRN',None) else '')
    w.writerow([k,r['dep'],'list_'+str(r['first']),e,d,r['out'],r['code'],r['hold_until'] or '',';'.join(map(str,r['caught']))])
pickle.dump(rows,open(R+'rows.pkl','wb'))
