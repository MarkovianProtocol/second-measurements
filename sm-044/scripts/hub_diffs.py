# Full package diffs (old -> new) for SM-040's late Docker Hub events (Debian, Alpine), amd64,
# from docker-library/repo-info local/<tag>.md package lists already saved in SM-040 data/.
import json,csv,sys,re
from datetime import datetime
S=sys.argv[1]; out=sys.argv[2]
P=lambda s:datetime.fromisoformat(s.replace('Z','+00:00'))
rh=json.load(open(S+'/data/remote_hist.json')); lh=json.load(open(S+'/data/local_hist.json'))
pk={}
for p,seq in lh.items():
    for s in seq:
        if s['image_id']: pk.setdefault(s['image_id'],set(s['pkgs']))
rows=[r for r in csv.DictReader(open(S+'/out/rows.csv')) if r['late_12h']=='True' and r['class'] in('Debian','Alpine')]
res={}
for r in rows:
    fam=r['family']; name,tag=fam.split(':'); path=f'repos/{name}/remote/{tag}.md'
    prev={}; last_iid=None; found=None
    for s in rh[path]:
        ch={a:x['digest'] for a,x in s['arch'].items() if x['digest'] and prev.get(a)!=x['digest']}
        if ch:
            new_iid=s['arch'].get('amd64',{}).get('image_id') or last_iid
            if abs((P(s['time'])-P(r['base_update_time'])).total_seconds())<1:
                found=(last_iid,new_iid); break
            last_iid=new_iid; prev.update(ch)
    key=fam+'@'+r['base_update_time']
    if not found: res[key]=dict(error='no match'); continue
    o,n=found
    if o not in pk or n not in pk: res[key]=dict(error='no pkg list',old=o,new=n); continue
    A,B=pk[o],pk[n]
    def split(xs):
        d={}
        for x in xs:
            if '=' in x: k,v=x.rsplit('=',1)
            else: k,v=re.match(r'^(.+)-([^-]+-r\d+)$',x).groups()
            d[k]=v
        return d
    a,b=split(A),split(B)
    ch=[dict(pkg=k,old=a.get(k),new=b.get(k)) for k in sorted(set(a)|set(b)) if a.get(k)!=b.get(k)]
    res[key]=dict(family=fam,old_iid=o,new_iid=n,changes=ch)
json.dump(res,open(out,'w'),indent=1)
for k,v in res.items(): print(k, v.get('error') or [f"{c['pkg']}:{c['old']}->{c['new']}" for c in v['changes'] if not c['pkg'].startswith('bin:')])
