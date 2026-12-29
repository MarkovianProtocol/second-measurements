import json,csv,re,sys,statistics as S,datetime as D,random
sys.path.insert(0,'scripts')
import images as I
P=I.P;H=lambda a,b:(a-b).total_seconds()/3600
# densified calibration: external tags + non-language cimg tags; suffix-min gives true upper bounds
cal=[(r['id'],P(r['p'][:19]+'Z')) for f in('ha','other') for r in map(json.loads,open(f'raw/calib/{f}.jsonl'))]
base=sorted(set(cal))
def bracket(i,own):
    """creation-time bracket of tag id i from OTHER repos' ids. ub: earliest push among later ids. lb/est: interpolation between suffix-min records"""
    return None
allp=sorted(set(cal+[(t[0],t[1]) for t in I.tags if t[2] not in I.L]))
import bisect
m=None;rec=[]
for i,p in reversed(sorted(set(cal+[(t[0],t[1]) for t in I.tags]))):
    if m is None or p<=m: m=p
    rec.append((i,m))
rec.reverse();ids=[r[0] for r in rec]
# lower bounds: a version tag cannot exist before the commit that introduced it, and ids only grow
sol=[]
for (l_,v_),h_ in I.hub.items():
    b_=[c for c in I.builds.get((l_,v_),[]) if c]
    if b_ and v_.count('.')==2 and 0<=H(h_['push'],b_[0][1])<=8: sol.append((h_['id'],b_[0][1],h_['push'],l_,v_))
for r_ in cal and map(json.loads,open('raw/calib/ha.jsonl')):
    d_=re.search(r'dev(\d{12})$',r_['name'])
    if d_: sol.append((r_['id'],D.datetime.strptime(d_[1],'%Y%m%d%H%M').replace(tzinfo=D.timezone.utc),P(r_['p'][:19]+'Z'),'ha',''))
sol.sort();sid=[x[0] for x in sol];pm=[];m=None
for x in sol:
    m=x[1] if m is None else max(m,x[1]);pm.append(m)
def br(i,l,v):
    """bracket on creation time of id i: (latest commit time among smaller ids, interpolation, earliest push among ids >= i)"""
    k=bisect.bisect_left(sid,i);lb=pm[k-1] if k else None
    ub=rec[bisect.bisect_left(ids,i)][1]
    lo=[x for x in sol[max(0,k-1):k]];hi=[x for x in sol[k:k+2] if x[0]>i][:1]
    est=lo[0][2]+(hi[0][2]-lo[0][2])*((i-lo[0][0])/(hi[0][0]-lo[0][0])) if lo and hi else None
    return lb,est,ub
ci={}
for l in I.L:
    for b in json.load(open(f'raw/ci/{l}.json')):
        if b['job']=='Deploy' and b['status']=='success' and b['stop']: ci.setdefault(b['sha'],P(b['stop'][:19]+'Z'))
for s,c in I.checks.items():
    ok=[x[2] for x in c if x[0]=='success' and x[2]]
    if ok and s not in ci: ci[s]=P(min(ok))
now=P('2026-12-29T13:00:00Z');A,B=P('2025-01-01T00:00:00Z'),P('2026-12-27T00:00:00Z')
rows=[];excl=[]
for u in json.load(open('raw/up/upstream.json')):
    l,v=u['language'],u['version']
    if l=='clojure':continue
    g=u.get('gh_release') and P(u['gh_release']);s=u.get('source_time') and P(u['source_time']);t=u.get('tag_time') and P(u['tag_time'])
    if l=='openjdk':
        m=re.fullmatch(r'jdk8u(\d+)-b\d+',v) ; n=re.fullmatch(r'jdk-(\d+(?:\.\d+)*)\+\d+(?:\.\d+)?',v)
        w='8.0.'+m[1] if m else n[1]
        if w.count('.')>2: excl.append((l,v,'four-part version'));continue
        if '.' not in w:w+='.0'
        v=w;up,src,early=s,'Adoptium temurin-binaries: later of x64 and aarch64 JDK asset upload',g
    elif l=='node':up,src,early=max(g,s) if H(s,g)<24 else g,'later of nodejs.org/dist SHASUMS256.txt Last-Modified and GitHub release',t
    elif l=='python':up,src,early=s,'pyenv master commit adding the version',t
    elif l=='ruby':up,src,early=s,'cache.ruby-lang.org tarball Last-Modified',s
    elif l=='php':up,src,early=g,'GitHub release publication (php-src)',t
    elif l=='go':up,src,early=s,'dl.google.com tarball Last-Modified, later arch',s
    elif l=='rust':up,src,early=s,'static.rust-lang.org channel manifest Last-Modified',s
    elif l=='elixir':up,src,early=g,'GitHub release publication',t
    if not(A<=up<B):excl.append((l,v,'outside window'));continue
    h=I.hub.get((l,v));note=''
    if l=='openjdk' and v=='24.0' : h=None;note='tag 24.0 first created with 24.0.2; never held 24 GA'
    if l=='openjdk' and v=='26.0' : h=None;note='tag 26.0 first created with 26.0.1; never held 26 GA'
    r=dict(language=l,version=v,upstream_time=up,upstream_source=src,early=early,note=note)
    if not h: r.update(image_time=None,image_source='no Hub tag as of 2026-12-29',lag=None)
    else:
        lb,est,ub=br(h['id'],l,v)
        cand=[c for c in I.builds.get((l,v),[])]
        # the creation id must be consistent with the commit: skip commits whose deploy evidently never pushed
        pick=None
        rel=[c for c in cand if '[release]' in c[2]]
        if rel and 0<=H(h['push'],rel[0][1])<=8: pick=rel[0]
        else:
            for c in rel:
                if c[1]<=ub and H(lb,c[1])<=8: pick=c;break
        if pick is None: r['note']+=' id/commit mismatch'
        if pick and 0<=H(h['push'],pick[1])<=8: it,isrc=h['push'],'Hub push time (not re-pushed since first release deploy)'
        elif pick and pick[0] in ci and ci[pick[0]]<=ub+D.timedelta(hours=3): it,isrc=min(ci[pick[0]],ub,h['push']),'end of successful Deploy job (tag later re-pushed)'
        elif pick: it,isrc=pick[1],'release commit time (tag later re-pushed; Hub tag id agrees)'
        else: it,isrc=h['push'],'Hub push time (no matching commit)'
        r.update(image_time=it,image_source=isrc,lag=H(it,up),idlb=lb,idest=est,idub=ub,commit=pick and pick[1],hubpush=h['push'],alt_image=min(h['push'],ub) if ub else h['push'])
    rows.append(r)
if __name__=='__main__':
    import subprocess
    trees={}
    def carried(l,v,t):
        """was the line's directory on main when upstream released? node/rust: any directory of that major"""
        c=subprocess.run(['git','-C',f'repos/{l}','log','--first-parent','-1','--format=%H','--before='+t.isoformat(),'origin/main'],capture_output=True,text=True).stdout.strip()
        if (l,c) not in trees: trees[l,c]=subprocess.run(['git','-C',f'repos/{l}','ls-tree','--name-only',c],capture_output=True,text=True).stdout.split()
        p=v.split('.')
        if l in('node','rust','openjdk'): return any(d.split('.')[0]==p[0] and d[0].isdigit() for d in trees[l,c])
        return '.'.join(p[:2]) in trees[l,c]
    for r in rows: r['carried']=carried(r['language'],r['version'],min(r['early'] or r['upstream_time'],r['upstream_time']))
    rows.sort(key=lambda r:(r['language'],r['upstream_time']))
    for r in rows:
        r['outcome']='never' if r['lag'] is None else 'within_48h' if r['lag']<=48 else 'late'
    json.dump(rows,open('raw/rows.json','w'),default=str,indent=0)
    f=lambda t:t.strftime('%Y-%m-%dT%H:%M:%SZ') if t else ''
    with open('rows.csv','w',newline='') as o:
        w=csv.writer(o);w.writerow('language version upstream_time upstream_source image_time image_source lag_hours outcome upstream_time_early_alt image_time_latest_possible line_carried_at_release note'.split())
        for r in rows:w.writerow([r['language'],r['version'],f(r['upstream_time']),r['upstream_source'],f(r['image_time']),r['image_source'],'' if r['lag'] is None else round(r['lag'],2),r['outcome'],f(r['early']),f(r.get('alt_image')),'yes' if r['carried'] else 'no',r['note']])
    print(len(rows));print('EXCL',excl)
    for r in rows:
        if r['note'] or 'no matching' in r['image_source']:print(r['language'],r['version'],r['note'],r['image_source'])
    print('--- bracket disagreement')
    for r in rows:
        if r.get('idub') and not(r['idlb']-D.timedelta(hours=1)<=r['image_time']<=r['idub']+D.timedelta(minutes=5)):print(r['language'],r['version'],'img',f(r['image_time']),'lb',f(r['idlb']),'est',f(r['idest'] or r['idub']),'ub',f(r['idub']),'commit',r['commit'] and f(r['commit']),'push',f(r['hubpush']))
