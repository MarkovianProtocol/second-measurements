import sys;sys.path.insert(0,'pdb_recount/scripts')
import io,contextlib,collections,datetime as D,csv,random
b=io.StringIO()
with contextlib.redirect_stdout(b): exec(open('pdb_recount/scripts/analyze.py').read())
# drop stale sightings (listed on/after its release date)
for r in rows.values():
  r['caught']=[x for x in r['caught'] if not(r['r'] and r['r']<=x)]
print('1. day after anniversary, 2020+ depositions, released held entries')
z=collections.Counter((r['r']-anniv(r['dep'])).days for r in rows.values() if r['r'] and r['dep'].year>=2020)
print([(d,z[d]) for d in range(-7,46)])
print('around 6 months',[(d,z[d]) for d in range(170,215)])
print('release weekday',collections.Counter(r['r'].strftime('%a') for r in rows.values() if r['r'] and r['dep'].year>=2006).most_common())
AL=30
print('\n2. PRIMARY allowance 30 d. Per January cohort')
T=collections.Counter();ids_all=[]
for s in JAN:
  ids=[k for k,v in S[s].items() if v[0] in HELD and anniv(v[1])>=s and anniv(v[1])+D.timedelta(AL)<NOW]
  ids_all+=ids;o={k:outcome(k,S[s][k][1],AL) for k in ids};c=collections.Counter(o.values());T.update(c)
  L=c['late']+c['still_over']+c['wdrn_seen_late'];g=groups(ids)
  late18=sum((outcome(k,S[s][k][1],183+30) in LATE) for k in ids if anniv(S[s][k][1])+D.timedelta(213)<NOW);n18=sum(anniv(S[s][k][1])+D.timedelta(213)<NOW for k in ids)
  print(s,'n',len(ids),dict(c),'PAST',pct(L,len(ids)),'groups',pct(sum(any(o[k] in LATE for k in m) for m in g.values()),len(g)),'| past 18mo+30d',pct(late18,n18))
L=T['late']+T['still_over']+T['wdrn_seen_late'];print('ALL',dict(T),pct(L,sum(T.values())),'dups',len(ids_all)-len(set(ids_all)))
print('\n3. over all depositions of year (30 d)')
for y in range(2004,2026):
  den=sum(1 for d in allids.values() if d.year==y and anniv(d)+D.timedelta(AL)<NOW)
  num=sum(1 for r in rows.values() if r['dep'].year==y and outcome(r['id'],r['dep'],AL) in LATE);print(y,pct(num,den))
print('\n4. selection check: only entries deposited within 60 days before the January list')
for s in JAN:
  if s.year<2019: continue
  ids=[k for k,v in S[s].items() if v[0] in HELD and 0<=(s-v[1]).days<=60 and anniv(v[1])+D.timedelta(AL)<NOW]
  print(s,pct(sum(outcome(k,S[s][k][1],AL) in LATE for k in ids),len(ids)))
print('\n5. today')
h=[(k,v) for k,v in S[NOW].items() if v[0] in HELD]
for al in(0,14,30,60,90):print(al,sum(NOW>anniv(v[1])+D.timedelta(al) for k,v in h),'of',len(h))
ov=[(k,v) for k,v in h if NOW>anniv(v[1])+D.timedelta(AL)]
print('codes',collections.Counter(v[0] for k,v in ov),'dep dates distinct',len({v[1] for k,v in ov}),'(date,hold) distinct',len({(v[1],v[2],v[0]) for k,v in ov}),'biggest',collections.Counter((str(v[1]),str(v[2])) for k,v in ov).most_common(6))
print('hold date beyond limit',sum(bool(v[2] and v[2]>anniv(v[1])+D.timedelta(AL)) for k,v in ov),'none listed',sum(v[2] is None for k,v in ov),'passed',sum(bool(v[2] and v[2]<NOW) for k,v in ov))
print('oldest',[(k,v[0],str(v[1]),str(v[2])) for k,v in sorted(ov,key=lambda x:x[1][1])[:12]])
print('no hold date: days past',sorted((NOW-anniv(v[1])).days for k,v in ov if v[2] is None)[:200:8])
print('\n6. extended hold dates: gap hold-deposit months by deposit year, and compliance with own date')
for y in range(2008,2026):
  r=[x for x in rows.values() if x['dep'].year==y and x['hold_until'] and (x['hold_until']-x['dep']).days>380]
  rr=[x for x in r if x['r']]
  print(y,len(r),collections.Counter(round((x['hold_until']-x['dep']).days/30.44) for x in r).most_common(3),'released by listed date+30d',pct(sum(x['r']<=x['hold_until']+D.timedelta(30) for x in rr),len(rr)),'withdrawn',sum(x['nowst'] in('WDRN',None) and not x['r'] for x in r))
json_rows=[r for r in rows.values() if outcome(r['id'],r['dep'],AL) in LATE and r['dep'].year>=2004]
random.seed(20261229);smp=random.sample(sorted(json_rows,key=lambda r:r['id']),15)
print('\n7. sample');[print(r['id'],r['dep'],r['r'],r['out'],r['code'],r['hold_until'],[str(x) for x in r['caught']]) for r in smp]
import os
with open('pdb_recount/rows.csv','w') as f:
  w=csv.writer(f);w.writerow('id deposit_date status_source release_or_current_status days outcome outcome_14d held_code hold_until_on_list caught_held_past_limit_on'.split())
  for k,r in sorted(rows.items()):
    e=r['r'] or (r['nowst'] or 'ABSENT');d=(r['r']-r['dep']).days if r['r'] else ((NOW-r['dep']).days if r['nowst'] not in('WDRN',None) else '')
    w.writerow([k,r['dep'],'list_'+str(r['first']),e,d,outcome(k,r['dep'],AL),r['out'],r['code'],r['hold_until'] or '',';'.join(map(str,r['caught']))])
print('rows',len(rows))
