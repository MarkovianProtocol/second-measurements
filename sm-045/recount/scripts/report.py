import json,statistics as S,datetime as D,random,re
R=json.load(open('raw/rows.json'));P=lambda s:D.datetime.fromisoformat(s) if s else None
for r in R:
    for k in('upstream_time','image_time','early','alt_image'):r[k]=P(r.get(k))
    r['y']=str(r['upstream_time'].year)
def pct(R,h=48,lag=lambda r:r['lag']):
    n=len(R);a=sum(lag(r) is not None and lag(r)<=h for r in R);nv=sum(lag(r) is None for r in R)
    return f"n={n} within={a} ({100*a/n:.1f}%) late={n-a-nv} ({100*(n-a-nv)/n:.1f}%) never={nv} ({100*nv/n:.1f}%)"
import sys
ALL=R
if 'all' not in sys.argv: R=[r for r in R if r['carried']]
print('not carried:',[(r['language'],r['version'],r['outcome'],r['lag'] and round(r['lag'])) for r in ALL if not r['carried']])
Y=lambda y:[r for r in R if r['y'] in y]
print('MAIN');
for y in(('2025',),('2026',),('2025','2026')):
    for h in(48,72,168):print(y,h,pct(Y(y),h))
print('LANG')
for l in sorted({r['language'] for r in R}):
    x=[r for r in R if r['language']==l];m=[r['lag'] for r in x if r['lag'] is not None]
    print(l,pct(x),'median pub',round(S.median(m),1),'med incl never',round(S.median([r['lag'] if r['lag'] is not None else 1e9 for r in x]),1),'72h',sum(v<=72 for v in m),'7d',sum(v<=168 for v in m),'| 2025',pct([r for r in x if r['y']=='2025']),'| 2026',pct([r for r in x if r['y']=='2026']))
m=[r['lag'] for r in R if r['lag'] is not None];print('median all published',S.median(m))
print('SENS')
early=lambda r:None if r['image_time'] is None else (r['image_time']-(r['early'] or r['upstream_time'])).total_seconds()/3600
alt=lambda r:None if r['image_time'] is None else (r['alt_image']-r['upstream_time']).total_seconds()/3600
print('early clock',pct(R,48,early));print('latest image time',pct(R,48,alt));print('both harsh',pct(R,48,lambda r:None if r['image_time'] is None else (r['alt_image']-(r['early'] or r['upstream_time'])).total_seconds()/3600))
print('php only early',pct(R,48,lambda r:early(r) if r['language']=='php' else r['lag']));print('python only early',pct(R,48,lambda r:early(r) if r['language']=='python' else r['lag']));print('jdk only early',pct(R,48,lambda r:early(r) if r['language']=='openjdk' else r['lag']))
print('49h grace',pct(R,49))
def wk(r):
    if r['lag'] is None:return None
    t=r['upstream_time'];e=r['image_time'];h=0
    while t<e:
        n=min(e,(t+D.timedelta(days=1)).replace(hour=0,minute=0,second=0,microsecond=0))
        if t.weekday()<5:h+=(n-t).total_seconds()/3600
        t=n
    return h
print('weekend hours not counted',pct(R,48,wk))
print('no openjdk',pct([r for r in R if r['language']!='openjdk']))
new=[r for r in R if (r['language'] in('python','ruby','php','go','elixir') and r['version'].endswith('.0')) or (r['language']=='node' and r['version'].endswith('.0.0')) or (r['language']=='openjdk' and r['version'].endswith('.0'))]
print('new-line first releases',[(r['language'],r['version'],r['lag'] and round(r['lag'])) for r in new]);print('without them',pct([r for r in R if r not in new]))
opn=[('rust','1.101.0'),('ruby','4.1.0')];print('without 2 open',pct([r for r in R if (r['language'],r['version']) not in opn]))
print('+11 four-part jdk as never n',len(R)+11, round(100*sum(r['lag'] is not None and r['lag']<=48 for r in R)/(len(R)+11),1))
def line(r):
    v=r['version'].split('.');return v[0] if r['language'] in('node','rust','openjdk') else '.'.join(v[:2])
key=lambda r:tuple(map(int,r['version'].split('.')))
sup=[]
for r in R:
    nx=[q for q in R if q['language']==r['language'] and line(q)==line(r) and key(q)>key(r)]
    if nx:
        n=min(nx,key=key);
        if (n['upstream_time']-r['upstream_time']).total_seconds()<=48*3600 :sup.append((r['language'],r['version'],r['outcome']))
print('superseded in 48h',sup)
ev={}
for r in R:ev.setdefault((r['language'],r['upstream_time'].date()),[]).append(r)
print('language-days',len(ev),'all within',sum(all(r['outcome']=='within_48h' for r in v) for v in ev.values()),'any never',sum(any(r['outcome']=='never' for r in v) for v in ev.values()))
print('TOP10');[print(r['language'],r['version'],round(r['lag']/24,1),'d') for r in sorted([r for r in R if r['lag'] is not None],key=lambda r:-r['lag'])[:10]]
random.seed(45);s=random.sample(R,15);json.dump([(r['language'],r['version']) for r in s],open('raw/sample15.json','w')) if 'all' not in sys.argv else None;print('SAMPLE',[(r['language'],r['version'],r['outcome']) for r in s])
