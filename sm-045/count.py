#!/usr/bin/env python3
"""Offline half of SM-045: reads data/, writes rows.csv and summary.json. Standard library only."""
import csv,html,json,os,re,statistics as st
from datetime import datetime as DT,timedelta as TD,timezone as TZ
H=os.path.dirname(os.path.abspath(__file__));D=os.path.join(H,'data')
J=lambda p:json.load(open(os.path.join(D,p)))
R=lambda p:open(os.path.join(D,p),encoding='utf8',errors='ignore').read()
P=lambda s:DT.fromisoformat(re.sub(r'\.\d+','',s).replace('Z','+00:00')).astimezone(TZ.utc)
EOD=lambda d:P(d[:10]+'T23:59:59Z')
Z=lambda t:t.strftime('%Y-%m-%dT%H:%M:%SZ') if t else ''
W0,W1=P('2025-01-01T00:00:00Z'),P('2026-12-26T23:59:59Z')
LANGS=['node','python','php','go','rust','ruby','elixir','openjdk','clojure']
vk=lambda v:tuple(int(x) for x in v.split('.'))
def line(l,v): return v.split('.')[0] if l in('node','openjdk') else '1' if l=='rust' else '.'.join(v.split('.')[:2])
text=lambda t:html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style|nav|header|footer).*?</\1>',' ',t)))
# ---------- upstream clock starts: version -> (time, source, security?)
def upstream():
    U={l:{} for l in LANGS}
    ix={x['version'][1:]:x for x in J('up/node_index.json')}
    for r in J('up/gh_node.json'):
        v=r['tag_name'].lstrip('v')
        if re.fullmatch(r'\d+\.\d+\.\d+',v) and not r['prerelease']:
            U['node'][v]=(P(r['published_at']),'GitHub release time',bool(ix.get(v,{}).get('security')))
    py={};t=None
    for l in R('up/pyenv_added.txt').splitlines():
        if l.startswith('@'): t=P(l.split(' ')[1])
        m=re.search(r'python-build/(3\.\d+\.\d+)$',l)
        if m: py[m[1]]=min(t,py.get(m[1],t))
    sec={}
    for f in ('3.9','3.10','3.11','3.12','3.13','3.14','3.15'):
        t=R(f'sec/python_{f}.html');hs=[(m.start(),m[1]) for m in re.finditer(r'<section id="python-(\d+-\d+-\d+)-final',t)]
        al=[m.start() for m in re.finditer(r'<section id="python-\d+-\d+-\d+-',t)]+[len(t)]
        for a,v in hs: sec[v.replace('-','.')]='CVE-' in t[a:min(x for x in al if x>a)]
    for r in J('up/python_releases.json'):
        m=re.fullmatch(r'Python (3\.\d+\.\d+)',r['name'])
        if m:
            v=m[1];d=P(r['release_date']);d=EOD(r['release_date']) if (d.hour,d.minute)==(0,0) else d
            U['python'][v]=(max(d,py[v]),'later of python.org release time and pyenv recipe merge',sec.get(v,False)) if v in py else (d,'python.org release time (no pyenv recipe found)',sec.get(v,False))
    for m in ('8.1','8.2','8.3','8.4','8.5','8.6'):
        for v,x in J(f'up/php_{m}.json').items():
            try: d=DT.strptime(x['date'],'%d %b %Y').strftime('%Y-%m-%d')
            except (ValueError,KeyError): continue
            U['php'][v]=(EOD(d),'end of php.net announcement day','security' in (x.get('tags') or []))
    t=re.sub(r'\s+',' ',re.sub(r'<(?!p id|h2 id)[^>]+>',' ',R('up/go_release.html')))
    for m in re.finditer(r'id="go(1\.\d+(?:\.\d+)?)">\s*go[\d.]+\s*\(released (\d{4}-\d\d-\d\d)\)(.*?)(?=<p id|<h2 id|$)',t):
        U['go'][m[1]]=(EOD(m[2]),'end of go.dev release day',bool(re.search(r'includes?\s+(a\s+)?(\w+\s+)?security\s+fix',m[3])))
    rm=J('up/rust_manifest.json')
    for r in J('up/gh_rust.json'):
        v=r['tag_name']
        if v in rm: U['rust'][v]=(min(P(r['published_at']),EOD(re.search(r'date = "(.*?)"',rm[v]['head'])[1])),'GitHub release time, capped at end of rustup manifest day','CVE-' in (r['body'] or ''))
    yd=dict(re.findall(r'- version: (\S+)\n  date: (\S+)',R('up/ruby_releases.yml')))
    gh={r['tag_name'].lstrip('v').replace('_','.'):r for r in J('up/gh_ruby.json')}
    for v,d in yd.items():
        if re.fullmatch(r'\d+\.\d+\.\d+',v) and d>='2024-12':
            t=min(P(gh[v]['published_at']),EOD(d)) if v in gh else EOD(d)
            p=f'sec/ruby_{v}.html';x=text(R(p)) if os.path.exists(os.path.join(D,p)) else ''
            i=x.find('Released');U['ruby'][v]=(t,'GitHub release time, capped at end of ruby-lang.org day','CVE-' in x[i:])
    for r in J('up/gh_elixir.json'):
        v=r['tag_name'].lstrip('v')
        if re.fullmatch(r'\d+\.\d+\.\d+',v) and not r['prerelease']: U['elixir'][v]=(P(r['published_at']),'GitHub release time','CVE-' in (r['body'] or ''))
    for r in J('up/gh_clojure.json'):
        m=re.fullmatch(r'(\d+\.\d+\.\d+)\.\d+',r['tag_name'])
        if m and not r['prerelease']:
            t=P(r['published_at'])
            if m[1] not in U['clojure'] or t<U['clojure'][m[1]][0]: U['clojure'][m[1]]=(t,'first stable Clojure CLI installer for the version',False)
    # OpenJDK security updates: every version named by an OpenJDK advisory's release (the quarterly and monthly updates)
    four={}
    for m in (8,11,17,21,23,24,25,26,27):
        for r in J(f'up/temurin{m}.json'):
            g=r['tag_name']
            if r['prerelease'] or 'beta' in g or 'ea' in g: continue
            q=re.match(r'jdk8u(\d+)-b\d+',g);v='8.0.'+q[1] if q else (re.match(r'jdk-([\d.]+)\+',g) or [None,None])[1]
            if not v: continue
            if '.' not in v: v+='.0'
            a=[P(x['created_at']) for x in r['assets']]
            t=max([P(r['published_at'])]+a);n=vk(v)
            s=not v.endswith('.0') and v not in('24.0.1',) or v=='24.0.1'
            tgt=four if len(n)>3 else U['openjdk']
            if v not in tgt or t<tgt[v][0]: tgt[v]=(t,'later of Temurin x64 and arm64 upload',s,len(a))
    return U,four
# ---------- CircleCI side: version -> list of [release] commits naming it
def published():
    C=J('cimg_commits.json');out={}
    for l in LANGS:
        ck=J(f'gh/checks_{l}.json') if os.path.exists(os.path.join(D,f'gh/checks_{l}.json')) else {}
        o=out[l]={}
        for c in C[l]:
            if '[release]' not in c['subject'].lower(): continue
            w=[x for x in (ck.get(c['sha'],{}).get('checks') or []) if x['name']=='main-wf'] if isinstance(ck.get(c['sha'],{}).get('checks'),list) else []
            ci='pass' if any(x['conclusion']=='success' for x in w) else 'fail' if w else 'expired'
            for t in c['tags']:
                m=re.match(r'\d+(?:\.\d+)+',t)
                if m and '-node' not in t and '-browsers' not in t:
                    e=o.setdefault(m[0],[])
                    if not e or e[-1]['sha']!=c['sha']: e.append({'sha':c['sha'],'time':DT.fromtimestamp(c['time'],TZ.utc),'ci':ci,'subject':c['subject'],'tag':t,
                        'ci_end':min([x['completed_at'] for x in w if x['conclusion']=='success'],default=None)})
    return out
# ---------- clocks and exclusions
def nth(y,m,wd,n):
    d=DT(y,m,1,tzinfo=TZ.utc);d+=TD(days=(wd-d.weekday())%7);return (d+TD(days=7*(n-1))).date()
def holidays():
    h=set()
    for y in (2024,2025,2026,2027):
        mem=DT(y,5,31,tzinfo=TZ.utc);mem-=TD(days=mem.weekday())
        h|={nth(y,1,0,3),nth(y,2,0,3),mem.date(),nth(y,9,0,1),nth(y,10,0,2),nth(y,11,3,4)}
        for m,d in ((6,19),(7,4),(11,11)):
            x=DT(y,m,d).date();h.add(x)
            if x.weekday()==5: h.add(x-TD(days=1))
            if x.weekday()==6: h.add(x+TD(days=1))
        h|={DT(y,12,d).date() for d in range(24,32)}|{DT(y,1,1).date()}
    h.add(DT(2025,1,9).date()) # national day of mourning, federal offices closed
    return h
HOL=holidays()
def deadline(t,hours=48,wk=False,hol=False):
    left=TD(hours=hours)
    while left>TD(0):
        nd=(t+TD(days=1)).replace(hour=0,minute=0,second=0,microsecond=0)
        if (wk and t.weekday()>=5) or (hol and t.date() in HOL): t=nd;continue
        x=min(left,nd-t);t+=x;left-=x
    return t
STALL=(P('2026-04-01T00:00:00Z'),P('2026-05-18T23:59:59Z'))
def build():
    U,four=upstream();C=published();rows=[];extra=[]
    for l in LANGS:
        hubj=J(f'hub/{l}.json');names={t['name']:t for t in hubj['tags']};read=P(hubj['read_at'])
        lines={};allc=J('cimg_commits.json')[l]
        for v,e in C[l].items(): lines[line(l,v)]=min(lines.get(line(l,v),e[0]['time']),e[0]['time'])
        extra+=[(l,v,Z(e[0]['time'])) for v,e in C[l].items() if v not in U[l] and W0<=e[0]['time']<=W1 and v not in four and v.count('.')==2]
        for v in sorted(U[l],key=vk):
            t,src,sec=U[l][v][:3]
            if not W0<=t<=W1: continue
            ev=[x for x in C[l].get(v,[]) if x['ci']!='fail' or l=='go'] # cimg-go pushes image by image, so a failed run can still have published; Hub times confirm it did
            if ev:
                e=ev[0];lag=(e['time']-t).total_seconds()/3600;out='on_time' if lag<=48 else 'late'
            else:
                e=None;lag=None;out='never' if read>t+TD(days=7) else 'too_recent'
            later=sorted([x for x in C[l] if line(l,x)==line(l,v) and vk(x)>vk(v)],key=vk)
            n=sum(any(x==v or x.startswith(v+'-') for x in c['tags']) for c in allc)
            hb=[x for k,x in names.items() if k==v or re.match(re.escape(v)+r'-(erlang|openjdk)-[\d.]+$',k)]
            hp=min((P(x['tag_last_pushed']) for x in hb),default=None)
            rows.append(dict(lang=l,line=line(l,v),version=v,upstream=Z(t),upstream_source=src,security=int(sec),outcome=out,
                published=Z(e['time']) if e else '',lag_h=round(lag,1) if e else '',commit=e['sha'][:10] if e else '',commit_subject=e['subject'] if e else '',ci=e['ci'] if e else '',
                hub_last_push=Z(hp),hub_is_first_push=int(bool(hp) and n==1),main_commits_naming=n,
                next_in_line=later[0] if later else '',next_published=Z(C[l][later[0]][0]['time']) if later else '',
                new_line=int(line(l,v) not in lines or lines[line(l,v)]>t),dot_zero=int(v.endswith('.0') if l!='openjdk' else v.count('.')==1),
                late_weekday=int(bool(e) and e['time']>deadline(t,wk=True)),late_wk_hol=int(bool(e) and e['time']>deadline(t,wk=True,hol=True)),
                late_hol=int(bool(e) and e['time']>deadline(t,hol=True)),stall=int(STALL[0]<=t<=STALL[1])))
    return rows,four,extra
def tally(rs,late=lambda r:r['outcome']=='late'):
    rs=[r for r in rs if r['outcome']!='too_recent'];n=len(rs);lt=sum(late(r) for r in rs if r['published']);nv=sum(r['outcome']=='never' for r in rs)
    L=[r['lag_h'] for r in rs if r['published']]
    return dict(n=n,on_time=n-lt-nv,late=lt,never=nv,missed=lt+nv,missed_pct=round(100*(lt+nv)/n,1) if n else None,median_lag_h=round(st.median(L),1) if L else None,over_7d=sum(x>168 for x in L))
def main():
    rows,four,extra=build();S={}
    with open(os.path.join(H,'rows.csv'),'w',newline='') as f:
        w=csv.DictWriter(f,rows[0].keys());w.writeheader();w.writerows(rows)
    yr=lambda y:[r for r in rows if r['upstream'][:4]==y];sets={'both':rows,'2025':yr('2025'),'2026':yr('2026')}
    S['headline']={k:tally(v) for k,v in sets.items()}
    S['too_recent']=[(r['lang'],r['version'],r['upstream']) for r in rows if r['outcome']=='too_recent']
    S['by_language']={l:{k:tally([r for r in v if r['lang']==l]) for k,v in sets.items()} for l in LANGS}
    F={'weekend hours excluded':(None,lambda r:r['late_weekday']),'holidays excluded':(None,lambda r:r['late_hol']),'weekends and holidays excluded':(None,lambda r:r['late_wk_hol']),
       'over 72 h':(None,lambda r:r['lag_h']>72),'over 7 days':(None,lambda r:r['lag_h']>168),
       'x.y.0 releases only':(lambda r:r['dot_zero'],None),'without openjdk':(lambda r:r['lang']!='openjdk',None),'without clojure':(lambda r:r['lang']!='clojure',None),
       'without openjdk and clojure':(lambda r:r['lang'] not in('openjdk','clojure'),None),
       'security releases only':(lambda r:r['security'],None),'security, without openjdk':(lambda r:r['security'] and r['lang']!='openjdk',None),
       'without upstream releases of 1 Apr-18 May 2026':(lambda r:not r['stall'],None),'only 1 Apr-18 May 2026':(lambda r:r['stall'],None),
       'lines already carried at release':(lambda r:not r['new_line'],None),
       'without openjdk, weekends and holidays excluded':(lambda r:r['lang']!='openjdk',lambda r:r['late_wk_hol'])}
    S['sensitivities']={n:{k:tally([r for r in v if not a or a(r)],b or (lambda r:r['outcome']=='late')) for k,v in sets.items()} for n,(a,b) in F.items()}
    f4=[v for v,x in four.items() if W0<=x[0]<=W1];tagged=[v for v in f4 if v in {t['name'] for t in J('hub/openjdk.json')['tags']}]
    h=S['headline']['both'];S['with_four_part_temurin']=dict(four_part=len(f4),tagged=len(tagged),n=h['n']+len(f4),missed=h['missed']+len(f4)-len(tagged),missed_pct=round(100*(h['missed']+len(f4)-len(tagged))/(h['n']+len(f4)),1))
    HY=lambda r:r['upstream'][:4]+('H1' if r['upstream'][5:7]<'07' else 'H2')
    S['by_half_year']={k:{'all':tally([r for r in rows if HY(r)==k]),'without_openjdk':tally([r for r in rows if HY(r)==k and r['lang']!='openjdk'])} for k in('2025H1','2025H2','2026H1','2026H2')}
    S['never']=[(r['lang'],r['version'],r['upstream'],'security' if r['security'] else '',r['next_in_line'],r['next_published']) for r in rows if r['outcome']=='never']
    S['four_part_temurin']={v:Z(x[0]) for v,x in sorted(four.items()) if W0<=x[0]<=W1}
    S['published_by_cimg_not_in_upstream_list']=extra
    single=[r for r in rows if r['hub_is_first_push'] and r['published']]
    d=[(P(r['hub_last_push'])-P(r['published'])).total_seconds()/3600 for r in single]
    S['hub_check']=dict(versions_pushed_once=len(single),median_h_commit_to_hub=round(st.median(d),2),max_h=round(max(d),1),min_h=round(min(d),2),
        flips_to_late_on_hub_time=[(r['lang'],r['version']) for r in single if r['outcome']=='on_time' and (P(r['hub_last_push'])-P(r['upstream'])).total_seconds()>48*3600],
        far=[(r['lang'],r['version'],round(x,1)) for r,x in zip(single,d) if x>4 or x<0])
    S['ci']={k:sum(r['ci']==k for r in rows) for k in('pass','fail','expired','')}
    json.dump(S,open(os.path.join(H,'summary.json'),'w'),indent=1)
    print(json.dumps(S,indent=None,default=str)[:200]);return rows,S
if __name__=='__main__': main()
