import json, glob, csv, re, statistics, sys
from datetime import datetime, timezone
B='/Users/colinwinter/second-measurements/runner/sm043_recount'
CUTOFF=datetime(2026,12,23,23,59,59,tzinfo=timezone.utc)
POST=datetime(2026,12,15,tzinfo=timezone.utc)

# --- dpkg version comparison (Debian policy 5.6.12) ---
def _order(c):
    if c=='~': return -1
    if c.isdigit(): return 0
    if c.isalpha(): return ord(c)
    return ord(c)+256
def _cmp_part(a,b):
    i=j=0
    while i<len(a) or j<len(b):
        fd=0
        while (i<len(a) and not a[i].isdigit()) or (j<len(b) and not b[j].isdigit()):
            ac=_order(a[i]) if i<len(a) and not a[i].isdigit() else 0
            bc=_order(b[j]) if j<len(b) and not b[j].isdigit() else 0
            if ac!=bc: return (ac>bc)-(ac<bc)
            i+=1; j+=1
        while i<len(a) and a[i]=='0': i+=1
        while j<len(b) and b[j]=='0': j+=1
        while i<len(a) and a[i].isdigit() and j<len(b) and b[j].isdigit():
            if not fd: fd=ord(a[i])-ord(b[j])
            i+=1; j+=1
        if i<len(a) and a[i].isdigit(): return 1
        if j<len(b) and b[j].isdigit(): return -1
        if fd: return (fd>0)-(fd<0)
    return 0
def _split(v):
    v=v.strip(); e=0
    if ':' in v: e,v=v.split(':',1); e=int(e)
    if '-' in v: u,r=v.rsplit('-',1)
    else: u,r=v,''
    return e,u,r
def vcmp(a,b):
    ea,ua,ra=_split(a); eb,ub,rb=_split(b)
    if ea!=eb: return (ea>eb)-(ea<eb)
    return _cmp_part(ua,ub) or _cmp_part(ra,rb)
assert vcmp('1.0~rc1','1.0')<0 and vcmp('1:0.1','2.0')>0 and vcmp('1.2-3ubuntu0.1','1.2-3')>0 and vcmp('2.42-4ubuntu2.10','2.42-4ubuntu2.9')>0 and vcmp('1.0a','1.0+')<0

def pt(s):
    d=datetime.fromisoformat(s.replace('Z','+00:00'))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)

REL={'ubuntu22':'jammy','ubuntu22-arm64':'jammy','ubuntu24':'noble','ubuntu24-arm64':'noble','ubuntu-slim':'noble','ubuntu26':'resolute','ubuntu26-arm64':'resolute'}
ga=json.load(open('/Users/colinwinter/second-measurements/runner/sm041/out/summary.json'))['ga_windows']
hist=json.load(open(f'{B}/readmes/history.json'))

# --- notices ---
notices={}
for f in sorted(glob.glob(f'{B}/raw/notices_*.json')):
    for n in json.load(open(f))['notices']: notices[n['id']]=n
skipped={'regression':0,'no_cve':0}
vuln=[]
for n in notices.values():
    p=pt(n['published'])
    if p<datetime(2025,1,1,tzinfo=timezone.utc) or p>CUTOFF: continue
    if re.search(r'regression',n['title'],re.I): skipped['regression']+=1; continue
    if not n.get('cves_ids'): skipped['no_cve']+=1; continue
    vuln.append(n)

rows=[]; esm_skipped=0
for img,rel in REL.items():
    w=ga[img]; ws=pt(w['start']+'T00:00:00'); we=pt(w['end']+'T00:00:00') if w['end'] else CUTOFF
    vers=[dict(v,t=pt(v['time'])) for v in hist[img]]
    for n in vuln:
        p=pt(n['published'])
        if not (ws<=p<we): continue
        cur=[v for v in vers if v['t']<=p]
        if not cur: continue
        cur=cur[-1]
        fixes={}
        for bp in n.get('release_packages',{}).get(rel,[]):
            if bp.get('is_source'): continue
            nm=bp['name']
            if nm not in cur['packages']: continue
            pocket=bp.get('pocket','')
            fixes.setdefault(nm,[]).append((bp['version'],pocket))
        for nm,fl in fixes.items():
            pub=[x for x in fl if x[1] in ('security','updates')]
            if not pub: esm_skipped+=1; continue
            fv=max((x[0] for x in pub),key=__import__('functools').cmp_to_key(vcmp)) if len(pub)>1 else pub[0][0]
            fv=min((x[0] for x in pub),key=__import__('functools').cmp_to_key(vcmp))
            have=cur['packages'][nm]
            r=dict(image=img,release=rel,usn=n['id'],title=n['title'],published=p.isoformat(),package=nm,fixed_version=fv,
                   version_at_pub=have,image_at_pub=cur['version'])
            if vcmp(have,fv)>=0:
                r.update(status='fixed_at_pub',fix_image='',fix_deploy='',exposure_days=0.0)
            else:
                fx=None
                for v in vers:
                    if v['t']<=p or v['t']>CUTOFF: continue
                    hv=v['packages'].get(nm)
                    if hv is None: fx=(v,'package_removed'); break
                    if vcmp(hv,fv)>=0: fx=(v,'fixed'); break
                if fx:
                    r.update(status=fx[1],fix_image=fx[0]['version'],fix_deploy=fx[0]['t'].isoformat(),
                             exposure_days=round((fx[0]['t']-p).total_seconds()/86400,2))
                else:
                    r.update(status='open',fix_image='',fix_deploy='',exposure_days=round((CUTOFF-p).total_seconds()/86400,2))
            rows.append(r)

flds=list(rows[0].keys())
with open(f'{B}/rows.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=flds); w.writeheader(); w.writerows(rows)
ex=[r['exposure_days'] for r in rows]
last={img:hist[img][-1]['time'] for img in REL}
lastv={img:hist[img][-1]['version'] for img in REL}
openrows=[r for r in rows if r['status']=='open']
post=[dict(image=r['image'],usn=r['usn'],package=r['package'],published=r['published'][:10],fixed_version=r['fixed_version'],image_version=r['version_at_pub']) for r in openrows if pt(r['published'])>=POST]
top=sorted(rows,key=lambda r:-r['exposure_days'])[:5]
S=dict(notices_fetched=len(notices),vuln_notices_in_period=len(vuln),skipped=skipped,esm_only_pairs_skipped=esm_skipped,
  pairs=len(rows),by_image={i:sum(r['image']==i for r in rows) for i in REL},
  fixed_at_pub=sum(r['status']=='fixed_at_pub' for r in rows),open=len(openrows),removed=sum(r['status']=='package_removed' for r in rows),
  median_days=statistics.median(ex),gt7=sum(e>7 for e in ex),gt14=sum(e>14 for e in ex),gt28=sum(e>28 for e in ex),
  top5=[{k:r[k] for k in ('image','package','usn','published','fix_deploy','status','exposure_days')} for r in top],
  open_all=[{k:r[k] for k in ('image','package','usn','published','fixed_version','version_at_pub','exposure_days')} for r in openrows],
  post_dec15_unfixed=post,last_deploy={i:(last[i],lastv[i]) for i in REL})
json.dump(S,open(f'{B}/summary.json','w'),indent=1)
print(json.dumps(S,indent=1))
