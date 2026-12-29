#!/usr/bin/env python3
"""The page's tables and robustness counts, from rows.csv and the second count's rows (second_count.csv). Standard library only."""
import csv,importlib.util,json,os,sys
from datetime import timedelta as TD
H=os.path.dirname(os.path.abspath(__file__))
_s=importlib.util.spec_from_file_location('count',os.path.join(H,'count.py'));C=importlib.util.module_from_spec(_s);_s.loader.exec_module(C)
P=C.P
rows=[r for r in csv.DictReader(open(os.path.join(H,'rows.csv')))]
sp=next(p for p in (os.path.join(H,'second_count.csv'),os.path.join(H,'..','recount','rows.csv')) if os.path.exists(p))
second={(r['language'],r['version']):r for r in csv.DictReader(open(sp))}
missed=lambda r:r['outcome'] in('late','never')
judged=[r for r in rows if r['outcome']!='too_recent'];head=[r for r in judged if r['new_line']=='0']
def t(rs,m=missed):
    k=sum(map(m,rs));return dict(releases=len(rs),missed=k,pct=round(100*k/len(rs),1))
O={'headline':{**t(head),**{o:sum(r['outcome']==o for r in head) for o in('on_time','late','never')}},'with_lines_not_yet_carried':t(judged)}
O['by_language']={l:t([r for r in head if r['lang']==l]) for l in C.LANGS}
HY=lambda r:r['upstream'][:4]+('H1' if r['upstream'][5:7]<'07' else 'H2')
O['by_half_year']={h:{'all':t([r for r in head if HY(r)==h]),'without_openjdk':t([r for r in head if HY(r)==h and r['lang']!='openjdk'])} for h in('2025H1','2025H2','2026H1','2026H2')}
# release events: one image's releases chained by gaps of up to 3 days, 21 for Java
ev=[]
for l in C.LANGS:
    last=None
    for r in sorted((r for r in head if r['lang']==l),key=lambda r:r['upstream']):
        u=P(r['upstream'])
        if last is None or u-last>TD(days=21 if l=='openjdk' else 3): ev.append([])
        ev[-1].append(r);last=u
k=sum(any(map(missed,e)) for e in ev);O['release_events']=dict(events=len(ev),with_a_miss=k,pct=round(100*k/len(ev),1))
# every CircleCI-favourable choice listed on the page, together
up={(r['lang'],r['version']):P(r['upstream']) for r in rows}
def fav_missed(r):
    if not r['published']: return True
    pairs=[(P(r['upstream']),P(r['published']))];s=second.get((r['lang'],r['version']))
    if s and s['image_time']: pairs.append((P(s['upstream_time']),P(s['image_time'])))
    return all(b>C.deadline(a,wk=True,hol=True)+TD(hours=1) for a,b in pairs)
def replaced(r):
    v=[up[k] for k in up if k[0]==r['lang'] and C.line(*k)==r['line'] and C.vk(k[1])>C.vk(r['version'])]
    return bool(v) and min(v)-P(r['upstream'])<=TD(days=7)
fav=[r for r in head if r['lang']!='clojure'];O['favourable_before_dropping']=t(fav,fav_missed)
fav=[r for r in fav if r['stall']=='0' and not replaced(r)]
O['favourable']=t(fav,fav_missed);O['favourable_without_openjdk']=t([r for r in fav if r['lang']!='openjdk'],fav_missed)
both=[(r,second[r['lang'],r['version']]) for r in rows if (r['lang'],r['version']) in second]
# the second count writes its outcomes its own way; compare missed or not
sm=lambda s:s['outcome'] not in('on_time','within_48h','within 48 h','on time')
d=[(r['lang'],r['version'],r['outcome'],s['outcome']) for r,s in both if r['outcome']=='too_recent' or missed(r)!=sm(s)]
O['second_count']=dict(shared=len(both),agree=len(both)-len(d),differ=d)
json.dump(O,open(os.path.join(H,'tables.json'),'w'),indent=1);print(json.dumps(O,indent=1))
