import sys;sys.path.insert(0,'pdb_recount/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('pdb_recount/scripts/analyze2.py').read())
def L30(k,**kw): return outcome(k,rows[k]['dep'],AL) in LATE
C={}
for s in JAN:
  for k,v in S[s].items():
    if v[0] in HELD and anniv(v[1])>=s and anniv(v[1])+D.timedelta(AL)<NOW: C.setdefault(k,s)
for nm,f in(('all',lambda k:1),('dep2019-2025',lambda k:rows[k]['dep'].year>=2019)):
  I=[k for k in C if f(k)];l=[k for k in I if L30(k)];g=groups(I)
  print(nm,'entries',pct(len(l),len(I)),'groups any',pct(sum(any(L30(k) for k in m) for m in g.values()),len(g)),'mean grp %.1f%%'%(100*sum(sum(L30(k) for k in m)/len(m) for m in g.values())/len(g)),'wdrn unknown',sum(outcome(k,rows[k]['dep'],AL)=='withdrawn' for k in I),'if all those late',pct(len(l)+sum(outcome(k,rows[k]['dep'],AL)=='withdrawn' for k in I),len(I)))
  sz=sorted((sum(L30(k) for k in m) for m in g.values()),reverse=True);print('  late groups',sum(x>0 for x in sz),'singletons',sum(x==1 for x in sz),'top10',sz[:10],'top1% share',pct(sum(sz[:len([x for x in sz if x])//100]),sum(sz)))
  s18=[k for k in I if anniv(rows[k]['dep'])+D.timedelta(213)<NOW];print('  past 18mo+30d',pct(sum(outcome(k,rows[k]['dep'],213) in LATE for k in s18),len(s18)))
  fl=[]
  for k in I:
    r=rows[k];lim=anniv(r['clock'])+D.timedelta(30)
    if r['other_late'] or r['nowst'] in('WDRN',None) and not r['r'] or outcome(k,r['dep'],30,r['clock']) not in LATE: continue
    if any(x>lim for x in r['caught']) or(r['hold_until'] and r['hold_until']>lim): fl.append(k)
  F=set(fl);print('  FLOOR entries',pct(len(fl),len(I)),'groups',pct(sum(any(k in F for k in m) for m in g.values()),len(g)))
  dn=[k for k,d in allids.items() if (nm=='all' and 2004<=d.year<=2025 or d.year in range(2019,2026)) and anniv(d)+D.timedelta(30)<NOW];ds=set(dn);print('  FLOOR over all depositions',pct(len(F&ds),len(dn)),'plain late over all depositions',pct(sum(L30(k) for k in rows if k in ds),len(dn)))
# reached the anniversary unreleased: how resolved (released only)
for lo in(2004,2019):
  z=[(rows[k]['r']-anniv(rows[k]['dep'])).days for k in C if rows[k]['r'] and rows[k]['dep'].year>=lo];w=[x for x in z if x>=0]
  print('dep>=',lo,'released on/after anniversary',len(w),'by30',pct(sum(x<=30 for x in w),len(w)),'before anniv',len(z)-len(w))
  q=[x for x in w if x>30];print('  >30d: 170-214:',pct(sum(170<=x<=214 for x in q),len(q)),'80-120:',pct(sum(80<=x<=120 for x in q),len(q)),'>214',sum(x>214 for x in q),'median',sorted(q)[len(q)//2])
h=[(k,v) for k,v in S[NOW].items() if v[0] in HELD]
und=[v for k,v in h if NOW<=anniv(v[1])];e=[v for v in und if v[2] and v[2]>anniv(v[1])+D.timedelta(30)]
print('today under one year with hold date already >1y+30d',len(e),'of',len(und),'age days now',sorted((NOW-v[1]).days for v in e)[::40])
ov=[(k,v) for k,v in h if NOW>anniv(v[1])+D.timedelta(30)];b=collections.Counter((v[1],v[2],v[0]) for k,v in ov);print('today batches',len(b),'top10',sum(x for _,x in b.most_common(10)),'of',len(ov),'not covered by unexpired listed date',sum(not v[2] or v[2]<NOW for k,v in ov))
print('distinct authors-title visible',sum(1 for _ in ov))
for code in HELD:
  I=[k for k in C if rows[k]['code']==code];print(code,pct(sum(L30(k) for k in I),len(I)))
site=collections.defaultdict(list)
for k in C:
  if rows[k]['r'] and k in meta and rows[k]['dep'].year>=2019: site[meta[k][1]].append(L30(k))
print('released only, by processing site 2019+',{a:pct(sum(b),len(b)) for a,b in site.items()})
print('wdrn ids total now',sum(v[0]=='WDRN' for v in S[NOW].values()),'ever held',sum(r['nowst']=='WDRN' for r in rows.values()),'proven past 30d',sum(outcome(k,rows[k]['dep'],30)=='wdrn_seen_late' for k in rows))
