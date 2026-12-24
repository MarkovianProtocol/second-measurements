# SM-040 main analysis: base-image update events vs .NET image rebuilds.
# usage: python3 -I scripts/analyze.py <sm040 dir>
import json,sys,re,csv,statistics,os
from datetime import datetime,timezone,timedelta
B=sys.argv[1]; D=B+'/data/'; O=B+'/out/'
NOW=datetime(2026,12,23,23,59,tzinfo=timezone.utc)
START=datetime(2025,1,1,tzinfo=timezone.utc)
def P(s):
    if s is None: return None
    s=s.replace('Z','+00:00')
    m=re.match(r'^(.*?\d\d:\d\d:\d\d)(\.\d+)?([+-]\d\d:\d\d)?$',s)
    base,frac,tz=m.group(1),(m.group(2) or ''),(m.group(3) or '+00:00')
    frac=frac[:7].ljust(7,'0') if frac else ''
    return datetime.fromisoformat(base+frac+tz).astimezone(timezone.utc)
H=lambda a,b:(a-b).total_seconds()/3600
J=lambda f:json.load(open(D+f))

# ---------------- .NET side ----------------
dn=J('dotnet_rows.json'); rows=dn['rows']; snaps=dn['snaps']
bydig={r['digest']:r for r in rows if r['digest']}
build_commit={(r['repo']+'|'+r['dockerfile'],r['created']):r['commit'] for r in rows}
build_commit_t={}; build_seen_t={}
for r in rows:
    build_commit_t[(r['repo']+'|'+r['dockerfile'],P(r['created']))]=r['commit']
    build_seen_t[(r['repo']+'|'+r['dockerfile'],P(r['created']))]=P(r['commit_time'])   # first image-info snapshot showing this build
def root(r):
    seen=0
    while ('mcr.microsoft.com/dotnet' in r['base'] or 'mcr.microsoft.com/aspire' in r['base']) and seen<10:
        r=bydig[r['base']]; seen+=1
    return r['base']
presence={}  # repo|dockerfile -> (first,last) snapshot time
for s in snaps:
    t=P(s['commit_time'])
    for k in s['present']:
        a,b=presence.get(k,(t,t)); presence[k]=(min(a,t),max(b,t))
snap_times=sorted(P(s['commit_time']) for s in snaps)

# ---------------- upstream families ----------------
fam={}   # key -> dict(source, events=[dict(t, arch:{a:digest}, ...)])
# Docker Hub via repo-info
rh=J('remote_hist.json'); lh=J('local_hist.json'); oi=J('oi_hist.json')
pk_by_iid={}
for p,seq in lh.items():
    for s in seq:
        if s['image_id']: pk_by_iid.setdefault(s['image_id'],(set(s['pkgs']),s['commit'],p))
def oi_changes(name,tag):
    out=[];prev=None
    for c in oi[name]:
        blk=[b for b in c['blocks'] if tag in b['tags']]
        sig=(blk[0]['gitcommit'],tuple(blk[0]['tags'])) if blk else None
        if sig!=prev and sig is not None: out.append((P(c['time']),c['commit']))
        prev=sig
    return out
HUBFAM={'repos/debian/remote/bookworm-slim.md':('debian:bookworm-slim','debian','bookworm-slim'),
        'repos/debian/remote/trixie-slim.md':('debian:trixie-slim','debian','trixie-slim'),
        'repos/debian/remote/bullseye-slim.md':('debian:bullseye-slim','debian','bullseye-slim')}
for v in ['3.20','3.21','3.22','3.23','3.24','3.25']: HUBFAM[f'repos/alpine/remote/{v}.md']=(f'alpine:{v}','alpine',v)
for path,(key,oname,otag) in HUBFAM.items():
    seq=rh[path]; ev=[]; prev={}
    oich=oi_changes(oname,otag)
    for s in seq:
        ch={a:x['digest'] for a,x in s['arch'].items() if x['digest'] and prev.get(a)!=x['digest']}
        if ch:
            t=P(s['time'])
            prev_t=ev[-1]['t'] if ev else None
            lms=[P(s['arch'][a]['layer_lm']) for a in ch if s['arch'][a]['layer_lm']]
            lm=max(lms) if lms else None
            if lm and prev_t and lm<=prev_t: lm=None   # layer reused from an older push: not a push time for this digest
            if lm and lm>t: lm=None
            m=[x for x in oich if x[0]<=t and (prev_t is None or x[0]>prev_t)]
            # package change (amd64 image id)
            new_iid=s['arch'].get('amd64',{}).get('image_id')
            old_iid=ev[-1]['iid'] if ev else None
            if old_iid is None: pkg=None
            elif new_iid==old_iid: pkg=False
            elif new_iid in pk_by_iid and old_iid in pk_by_iid: pkg=pk_by_iid[new_iid][0]!=pk_by_iid[old_iid][0]
            else: pkg=None
            pkdiff=None
            if pkg:
                a_,b_=pk_by_iid[old_iid][0],pk_by_iid[new_iid][0]
                pkdiff=sorted(x for x in (b_-a_) if not x.startswith('bin:'))[:8]
            ev.append(dict(t=t,arch=ch,commit=s['commit'],src_url=f"https://github.com/docker-library/repo-info/commit/{s['commit']}",
                           t_push=lm,t_merge=m[-1][0] if m else None,merge_commit=m[-1][1] if m else None,iid=new_iid or old_iid,pkg=pkg,pkdiff=pkdiff,content_same=(new_iid==old_iid)))
            prev.update(ch)
    fam[key]=dict(source='docker-library/repo-info',events=ev)
# MCR catalog (Azure Linux, CBL-Mariner, Windows)
digest_fam={}  # (registry repo, digest) -> (famkey, event index)
REPLACED=set()   # (repo, digest) of replacement digests on overwritten dated tags, clocked at lastModifiedDate
OVERWRITTEN={}  # MCR repo -> [(createdDate, lastModifiedDate, placeholder digest)] for overwritten dated tags
MCR=[('azurelinux_base_core','azurelinux/base/core'),('azurelinux_distroless_minimal','azurelinux/distroless/minimal'),('azurelinux_core','azurelinux/core'),
     ('cbl-mariner_base_core','cbl-mariner/base/core'),('cbl-mariner_distroless_minimal','cbl-mariner/distroless/minimal'),
     ('windows_servercore','windows/servercore'),('windows_nanoserver','windows/nanoserver')]
for f,repo in MCR:
    cat=J('mcr/'+f+'.json'); groups={}
    for x in cat:
        n=x['name']
        m=re.match(r'^(10\.0\.\d+)\.(\d+)(-amd64)$',n) or re.match(r'^(\d+(?:\.\d+)?)[.-](\d{8,10})((?:-[a-z]+)*)$',n)
        if not m: continue
        if repo.startswith('windows') and not m.group(3)=='-amd64': continue
        k=f'{repo}:{m.group(1)}{m.group(3)}'
        groups.setdefault(k,{}); g=groups[k]; t=P(x['createdDate'])
        tm=P(x.get('lastModifiedDate')) if x.get('lastModifiedDate') else t
        if tm!=t and t>=START-timedelta(days=60):
            # Dated tag overwritten (lastModifiedDate != createdDate): the catalog digest is the replacement,
            # published at lastModifiedDate. The original digest is gone from the catalog; it is a separate
            # base update at createdDate, and .NET builds on it are credited to it (see OVERWRITTEN mapping below).
            ph='overwritten:'+n
            g[ph]=(t,n+' (original digest, overwritten)')
            OVERWRITTEN.setdefault(repo,[]).append((t,tm,ph))
            REPLACED.add((repo,x['digest']))
            t=tm
        if x['digest'] not in g or t<g[x['digest']][0]: g[x['digest']]=(t,n)
    for k,g in groups.items():
        ev=[dict(t=t,arch={'all':dg},name=n,clock_src=('MCR catalog API lastModifiedDate (dated tag overwritten)' if (repo,dg) in REPLACED else 'MCR catalog API createdDate (original digest of an overwritten dated tag)' if dg.startswith('overwritten:') else None),src_url=f"https://mcr.microsoft.com/api/v1/catalog/{repo}/tags?reg=mar#{n.split(' ')[0]}",t_push=None,t_merge=None,pkg=None,pkdiff=None) for dg,(t,n) in sorted(g.items(),key=lambda z:z[1][0])]
        fam[k]=dict(source='MCR catalog API createdDate',events=ev)
        for i,e in enumerate(ev): digest_fam[(repo,e['arch']['all'])]=(k,i)
# Ubuntu ACR
acr=J('mcr/acr_ubuntu_index.json'); ug={}
for dg,v in acr.items():
    lab=((v.get('config') or {}).get('labels') or {})
    ver=lab.get('org.opencontainers.image.version')
    if not ver: continue
    ug.setdefault(f'ubuntu.azurecr.io/ubuntu:{ver}',[]).append((P(v['created_acr']),dg,(v.get('config') or {}).get('created')))
for k,l in ug.items():
    ev=[dict(t=t,arch={'all':dg},name=dg[:19],src_url=f"https://ubuntu.azurecr.io/acr/v1/ubuntu/_manifests (digest {dg})",t_push=None,t_merge=None,cfg_created=P(cc) if cc else None,pkg=None,pkdiff=None) for t,dg,cc in sorted(l)]
    fam[k]=dict(source='ubuntu.azurecr.io ACR manifest createdTime',events=ev)
    for i,e in enumerate(ev): digest_fam[('ubuntu.azurecr.io/ubuntu',e['arch']['all'])]=(k,i)

# Hub digest index per family/arch
hub_rank={}
for key,F in fam.items():
    if F['source']!='docker-library/repo-info': continue
    for i,e in enumerate(F['events']):
        for a,dg in e['arch'].items(): hub_rank.setdefault((key,a),{})[dg]=i
hub_idx=J('hub_idx.json')

# ---------------- map every .NET build row to (family, archkey, event index) ----------------
uses={}   # dfkey -> list of (created, famkey, archkey, idx)
dffam={}; unmatched={}
# Original digests of overwritten MCR dated tags: a base digest that is not in the catalog, whose first .NET
# build falls between the tag's createdDate and lastModifiedDate, is credited to the original publication.
first_use={}
for r in rows:
    if r['base'] and '@' in r['base']:
        c=P(r['created']); first_use[r['base']]=min(first_use.get(r['base'],c),c)
overwrite_map={}
for b,c in first_use.items():
    repo,dg=b.split('@')
    if not repo.startswith('mcr.microsoft.com/'): continue
    rr=repo.replace('mcr.microsoft.com/','')
    if (rr,dg) in digest_fam: continue
    cands=[ph for (t0,t1,ph) in OVERWRITTEN.get(rr,[]) if t0<=c<t1]
    if len(cands)==1: overwrite_map[(rr,dg)]=digest_fam[(rr,cands[0])]
for (rr,dg),(k,i) in overwrite_map.items(): fam[k]['events'][i]['arch']['all']=dg   # show the real original digest in outputs
print('overwritten originals credited',{f'{k[0]}@{k[1][:19]}':v for k,v in overwrite_map.items()})
for r in rows:
    b=root(r)
    if not b or '@' not in b: continue    # chiseled: FROM scratch
    repo,dg=b.split('@'); c=P(r['created']); dfk=r['repo']+'|'+r['dockerfile']
    hit=None
    if repo.startswith('mcr.microsoft.com/') or repo.startswith('ubuntu.azurecr.io'):
        rr=repo.replace('mcr.microsoft.com/','')
        if (rr,dg) in digest_fam: k,i=digest_fam[(rr,dg)]; hit=(k,'all',i)
        elif (rr,dg) in overwrite_map: k,i=overwrite_map[(rr,dg)]; hit=(k,'all',i)
    else:
        osv=r['os']; key=None
        if osv.startswith('alpine'): key='alpine:'+osv[6:]
        elif osv.endswith('-slim'): key='debian:'+osv
        a=r['arch']
        if key:
            kids=hub_idx.get(b); kids=kids if isinstance(kids,list) else [dg]
            for kd in kids:
                if kd in hub_rank.get((key,a),{}): hit=(key,a,hub_rank[(key,a)][kd])
    if hit:
        uses.setdefault(dfk,[]).append((c,)+hit+(r.get('ver'),)); dffam.setdefault(dfk,set()).add(hit[0])
    else:
        unmatched.setdefault(repo,set()).add(dg)

for k in uses: uses[k].sort(key=lambda x:x[0])
CORE={'dotnet/runtime-deps','dotnet/runtime','dotnet/aspnet','dotnet/sdk'}
EOL={'6.0':'2024-11-12','7.0':'2024-05-14','8.0':'2026-11-10','9.0':'2026-11-10'}   # .NET end of support (dotnet.microsoft.com/platform/support/policy/dotnet-core)
def eol_at(df,T):
    m=re.match(r'^dotnet/(?:runtime-deps|runtime|aspnet|sdk)\|src/[a-z-]+/(\d+\.\d+)/',df)
    return bool(m and m.group(1) in EOL and T>=P(EOL[m.group(1)]+'T00:00:00+00:00'))
# ---------------- events x dockerfiles ----------------
def famclass(k):
    if k.startswith('debian'): return 'Debian'
    if k.startswith('alpine'): return 'Alpine'
    if 'azurelinux' in k: return 'Azure Linux'
    if 'cbl-mariner' in k: return 'CBL-Mariner'
    if 'ubuntu' in k: return 'Ubuntu'
    if 'windows' in k: return 'Windows'
events=[]
for key,F in fam.items():
    evs=F['events']
    dfs=[d for d,fs in dffam.items() if key in fs]
    for i,e in enumerate(evs):
        T=e['t']
        if T<START: continue
        nxt=evs[i+1]['t'] if i+1<len(evs) else None
        per=[]
        for d in dfs:
            u=uses[d]   # all builds of this dockerfile, any family, sorted by created
            mine=[x for x in u if x[1]==key]
            a=mine[0][2]
            if a not in e['arch']: continue
            pf,pl=presence.get(d,(None,None))
            if pl is None or T>pl: continue
            before=[x for x in u if x[0]<=T]
            if not before: continue                      # dockerfile did not exist yet at T (new image, not a rebuild)
            if before[-1][1]!=key: continue              # dockerfile was on another base family at T
            later=[x[0] for x in u if (x[1]==key and x[3]>=i) or (x[1]!=key and x[0]>T)]
            got=min(later) if later else None
            prev=before[-1] if before else u[0]
            if eol_at(d,T): continue                     # .NET major version out of support at T
            per.append(dict(df=d,arch=a,rebuilt=got,core=d.split('|')[0] in CORE,preview=bool(re.search(r'preview|rc',str(prev[4]),re.I)),ver=prev[4]))
        if not per: continue
        lag=lambda T0,p:(H(p['rebuilt'],T0) if p['rebuilt'] else None)
        def agg(T0):
            if T0 is None: return None,None
            ls=[lag(T0,p) for p in per]
            if any(l is None for l in ls): return (min([l for l in ls if l is not None],default=None)), None
            return min(ls),max(ls)
        first,allr=agg(T)
        open_h=H(NOW,T)
        last_rebuilt=max((p['rebuilt'] for p in per if p['rebuilt']),default=None)
        complete=all(p['rebuilt'] for p in per)
        ev=dict(family=key,cls=famclass(key),source=e.get('clock_src') or F['source'],digest=';'.join(f'{a}={dg}' for a,dg in sorted(e['arch'].items())),
                t=T,t_push=e.get('t_push'),t_merge=e.get('t_merge'),merge_commit=e.get('merge_commit'),
                n_images=len(per),n_repos=len({p['df'].split('|')[0] for p in per}),
                first_rebuild=min((p['rebuilt'] for p in per if p['rebuilt']),default=None),
                all_rebuilt=last_rebuilt if complete else None,
                lag_first=first,lag_all=allr if complete else None,open_h=None if complete else open_h,
                superseded_h=H(nxt,T) if nxt else None,pkg=e.get('pkg'),pkdiff=e.get('pkdiff'),content_same=e.get('content_same'),
                src_url=e['src_url'],name=e.get('name'),cfg_created=e.get('cfg_created'),
                per=per)
        for nm,T0 in [('push',ev['t_push']),('merge',ev['t_merge'])]:
            f_,a_=agg(T0) if T0 else (None,None)
            ev['lag_all_'+nm]=a_ if complete else None; ev['lag_first_'+nm]=f_
        events.append(ev)
events.sort(key=lambda e:e['t'])
# package-change flags for MCR/ACR late events (scripts/fetch_pkgs.py pulled amd64 layers and diffed dpkg/rpm lists)
try: PKD=json.load(open(D+'mcr_pkg_diff.json'))
except Exception: PKD={}
for e in events:
    if e['cls'] in ('Ubuntu','Azure Linux','CBL-Mariner'):
        k=e['family']+'@'+e['digest'].split('=')[1]
        if k in PKD and PKD[k].get('pkg_change') is not None:
            e['pkg']=PKD[k]['pkg_change']; e['pkdiff']=(PKD[k].get('added') or [])[:8]

def eff_lag(e,which='all',clock=''):
    k=f'lag_{which}'+('_'+clock if clock else '')
    if e.get(k) is not None: return e[k]
    if which=='all' and not clock and e['open_h'] is not None: return float('inf')
    return None
def superseded(e,thr=12): return e['superseded_h'] is not None and e['superseded_h']<thr and (e['lag_all'] is None or e['lag_all']>e['superseded_h'])

json.dump(dict(events=events),open(O+'events_debug.json','w'),default=str,indent=0)
print('families',{k:len(v['events']) for k,v in fam.items()})
print('unmatched',{k:len(v) for k,v in unmatched.items()})
print('events',len(events))

# ======================= summary =======================
WINDOWS_ANN=[  # announced pipeline/publishing problems (dotnet/dotnet-docker discussions/issues)
 ('2025-04-09T00:00:00+00:00','2025-04-24T23:59:00+00:00','Windows only','https://github.com/dotnet/dotnet-docker/discussions/6367'),
 ('2025-07-08T00:00:00+00:00','2025-07-10T16:00:00+00:00','all','https://github.com/dotnet/dotnet-docker/discussions/6527'),
 ('2026-06-09T00:00:00+00:00','2026-06-10T06:00:00+00:00','all','https://github.com/dotnet/dotnet-docker/discussions/7233'),
 ('2026-06-22T00:00:00+00:00','2026-06-28T23:59:00+00:00','all','https://github.com/dotnet/dotnet-docker/issues/7258'),
]
def iso_(x): return x.isoformat() if x else None
def in_window(e):
    for a,b,scope,url in WINDOWS_ANN:
        if scope=='Windows only' and e['cls']!='Windows': continue
        A,Bb=P(a),P(b)
        if e['t']<=Bb and e['t']+timedelta(hours=12)>=A: return url
    return None
def lag_for(e,ga_only=True,which='all',clock='repo',core_only=True):
    T0={'repo':e['t'],'push':e['t_push'],'merge':e['t_merge']}[clock]
    if T0 is None: return None
    per=[p for p in e['per'] if (not ga_only or not p['preview']) and (not core_only or p['core'])]
    if not per: return 'noimages'
    ls=[(H(p['rebuilt'],T0) if p['rebuilt'] else H(NOW,T0)+1e-9*0) if True else None for p in per]
    openflag=any(p['rebuilt'] is None for p in per)
    if which=='first':
        done=[H(p['rebuilt'],T0) for p in per if p['rebuilt']]
        return min(done) if done else H(NOW,T0)
    return max(ls)   # still-open images count with their age so far (a lower bound)
LINUX=['Debian','Alpine','Ubuntu','Azure Linux','CBL-Mariner']
def cohort(classes,ga_only=True,excl_windows=False,which='all',clock='repo',thr=(12,24,48),drop_superseded=True,core_only=True,filt=None):
    out=[]
    for e in events:
        if e['cls'] not in classes: continue
        if filt and not filt(e): continue
        if drop_superseded and e['superseded_h'] is not None and e['superseded_h']<12: continue
        if excl_windows and in_window(e): continue
        l=lag_for(e,ga_only,which,clock,core_only)
        if l is None or l=='noimages': continue
        out.append((l,e))
    ls=sorted(x[0] for x in out)
    r=dict(n_events=len(ls))
    for t in thr: r[f'late_{t}h']=sum(x>t for x in ls)
    if ls:
        r['median_h']=round(statistics.median(ls),2); r['p90_h']=round(ls[min(len(ls)-1,int(.9*len(ls)))],1); r['max_h']=round(ls[-1],1)
        r['share_late_12h']=round(r['late_12h']/len(ls),3)
    return r,out
S={}
S['meta']=dict(period='2025-01-01 to 2026-12-23',promise='"Images are re-built within 12 hours of any updates to their base images (e.g. ubuntu:noble, windows/nanoserver:ltsc2025, etc.)" — https://github.com/dotnet/dotnet-docker#image-update-policy',
  unit='base update event = one new digest published for one upstream base tag (e.g. debian:bookworm-slim, alpine:3.23, azurelinux/base/core:3.0, ubuntu 24.04). Lag = hours from publication to the moment every GA .NET image in the four core repos (runtime-deps, runtime, aspnet, sdk) on that base had been rebuilt on it or a newer digest. Events superseded by a newer digest within 12 h are dropped (their successor carries the obligation).',
  clocks=dict(dockerhub='docker-library/repo-info commit time (upper bound on availability, so lags are minimums); alternatives: newest layer Last-Modified on Docker Hub (push time) and docker-library/official-images merge commit',
              mcr='MCR catalog API createdDate of the dated tag (Azure Linux, CBL-Mariner, Windows). Where a dated tag was overwritten (lastModifiedDate != createdDate; in the period only azurelinux/base/core 3.0.20261120), the replacement digest is a separate base update clocked at lastModifiedDate, and .NET builds on the original digest are credited to the original publication at createdDate',
              ubuntu='ubuntu.azurecr.io ACR metadata API manifest createdTime of the image index'),
  rebuild_time='image-info "created" of each platform in dotnet/versions build-info/docker/image-info.dotnet-dotnet-docker-main.json history')
S['headline_linux']=cohort(LINUX)[0]
for c in LINUX+['Windows']: S['by_class_'+c.replace(' ','_')]=cohort([c])[0]
S['sens']=dict(
  first_rebuild=cohort(LINUX,which='first')[0],
  include_preview_images=cohort(LINUX,ga_only=False)[0],
  exclude_announced_windows=cohort(LINUX,excl_windows=True)[0],
  keep_superseded=cohort(LINUX,drop_superseded=False)[0],
  include_monitor_aspire_yarp=cohort(LINUX,core_only=False)[0],
  include_monitor_aspire_and_previews=cohort(LINUX,core_only=False,ga_only=False)[0],
  hub_only_repoinfo_clock=cohort(['Debian','Alpine'])[0],
  hub_only_push_clock=cohort(['Debian','Alpine'],clock='push')[0],
  hub_only_merge_clock=cohort(['Debian','Alpine'],clock='merge')[0],
  mcr_and_acr_only=cohort(['Ubuntu','Azure Linux','CBL-Mariner'])[0],
)
S['windows_note']='Automatic base-image rebuilds are not enabled for Windows images on main (dotnet/dotnet-docker#5062, open since 2023-12-14); Windows images are rebuilt manually on the Patch Tuesday schedule. Timings reported for reference, not counted as failures of the automatic promise.'
S['announced_windows']=WINDOWS_ANN
# kill check: package change among late Linux events (Docker Hub families have package lists)
hl,hl_ev=cohort(LINUX)
late=[(l,e) for l,e in hl_ev if l>12]
S['kill_check']=dict(late_events=len(late),
   hub_late=sum(1 for l,e in late if e['cls'] in ('Debian','Alpine')),
   hub_late_with_package_change=sum(1 for l,e in late if e['cls'] in ('Debian','Alpine') and e['pkg'] is True),
   hub_late_no_package_change=sum(1 for l,e in late if e['cls'] in ('Debian','Alpine') and e['pkg'] is False),
   hub_late_unknown=sum(1 for l,e in late if e['cls'] in ('Debian','Alpine') and e['pkg'] is None),
   all_late_with_package_change=sum(1 for l,e in late if e['pkg'] is True),
   all_late_no_package_change=sum(1 for l,e in late if e['pkg'] is False),
   all_late_unknown=sum(1 for l,e in late if e['pkg'] is None),
   late_change_is_release_marker_only=sum(1 for l,e in late if e['cls'] in ('Azure Linux','CBL-Mariner') and (e['family']+'@'+e['digest'].split('=')[1]) in PKD and PKD[e['family']+'@'+e['digest'].split('=')[1]].get('pkg_change') and all(re.match(r'^(azurelinux|mariner)-release',x) for x in PKD[e['family']+'@'+e['digest'].split('=')[1]].get('added',[])+PKD[e['family']+'@'+e['digest'].split('=')[1]].get('removed',[]))),
   unknown_note='Azure Linux 4.0 images carry no rpm database or rpmmanifest; layers differ from the previous digest in every case',
   method='Docker Hub: repo-info local/<tag>.md package lists keyed by amd64 Image ID before/after; MCR/ACR: amd64 layers pulled and dpkg status / rpmdb.sqlite / rpmmanifest diffed against the previous digest in the family')
# ---- gate fixes 24 Dec 2026: package-change split, Microsoft-favourable sequence, AL4, snapshot-provable ----
def pk_key(e): return e['family']+'@'+e['digest'].split('=',1)[1]
def marker_only(e):
    d=PKD.get(pk_key(e)) if e['cls'] in ('Azure Linux','CBL-Mariner') else None
    return bool(d and d.get('pkg_change') and all(re.match(r'^(azurelinux|mariner)-release',x) for x in (d.get('added') or [])+(d.get('removed') or [])))
def is_al4(e): return e['family'].startswith('azurelinux/core:4')
kc=S['kill_check']
kc['late_with_real_package_update']=sum(1 for l,e in late if e['pkg'] is True and not marker_only(e))
kc['late_release_marker_only']=sum(1 for l,e in late if marker_only(e))
kc['late_no_package_change']=sum(1 for l,e in late if e['pkg'] is False)
kc['late_unknown_azurelinux4']=sum(1 for l,e in late if e['pkg'] is None and is_al4(e))
kc['late_unknown_other']=sum(1 for l,e in late if e['pkg'] is None and not is_al4(e))
kc['one_sided_note']='The package diff was run only on late MCR/ACR events (Docker Hub families have package lists for every event). Dropping marker-only events therefore shrinks the late count but not the total.'
def row(r):
    r=dict(r); r.pop('p90_h',None); return r
steps=[('as_counted',None),
       ('drop_no_package_change_repushes',lambda e:e['pkg'] is not False),
       ('drop_release_marker_only',lambda e:not marker_only(e)),
       ('drop_azurelinux_4',lambda e:not is_al4(e)),
       ('drop_announced_outage_windows',lambda e:not in_window(e))]
seq=[]; fs=[]
for nm,f in steps:
    if f: fs.append(f)
    ff=(lambda e,fs=tuple(fs):all(g(e) for g in fs))
    r,o=cohort(LINUX,filt=ff)
    lt_=sorted([e for l,e in o if l>12],key=lambda e:e['t']); ne=0; last=None
    for e in lt_:
        if last is None or H(e['t'],last)>24: ne+=1
        last=e['t']
    r['episodes']=ne; seq.append(dict(step=nm,**row(r)))
S['sens']['microsoft_favourable_sequence']=dict(steps=seq,note='Cumulative. Biased toward Microsoft: the package check covered only late MCR/ACR events, so marker-only on-time events stay in the denominator. Announced windows: #6527, #7233, #7258.')
S['sens']['without_azurelinux_4']=cohort(LINUX,filt=lambda e:not is_al4(e))[0]
S['sens']['azurelinux_4_scope_note']='.NET 11 GA (11.0.0) images on azurelinux/core:4 were first built 10 Nov 2026; earlier AL4 images were RC builds and are out of scope. Azure Linux 4.0 images carry no rpm database, so package change is unknown.'
# snapshot-provable: a committed image-info snapshot taken more than 12 h after the base update still shows
# in-scope images that have not been rebuilt (their qualifying rebuild first appears in a later snapshot, or never).
snap_list=[(P(x['commit_time']),set(x['present'])) for x in snaps]
def seen_at(p): return build_seen_t.get((p['df'],p['rebuilt'])) if p['rebuilt'] else None
def proof(e):
    ga=[p for p in e['per'] if not p['preview'] and p['core']]
    T12=e['t']+timedelta(hours=12)
    any_=all_=False
    for ts,pres in snap_list:
        if ts<=T12: continue
        stale=[p for p in ga if p['df'] in pres and (seen_at(p) is None or seen_at(p)>ts)]
        if stale: any_=True
        if stale and len(stale)==len([p for p in ga if p['df'] in pres]): all_=True
    return any_,all_
pr=[(e,)+proof(e) for l,e in late]
S['sens']['snapshot_provable']=dict(late_events=len(late),
   provable_some_image_stale=sum(1 for e,a,b in pr if a),
   provable_every_image_stale=sum(1 for e,a,b in pr if b),
   events_every_image_stale=[dict(family=e['family'],t=iso_(e['t']),lag_h=round(lag_for(e),1)) for e,a,b in pr if b],
   events_some_image_stale_only=[dict(family=e['family'],t=iso_(e['t']),lag_h=round(lag_for(e),1)) for e,a,b in pr if a and not b],
   note='Provable from snapshots alone: a dotnet/versions image-info commit taken more than 12 h after the base update still lists in-scope images whose qualifying rebuild had not yet appeared. The remaining late events rely on no build being overwritten between snapshot commits; an overwrite could only make a lag look longer.')
# per (event x .NET image family) secondary unit
pf=[]
for l,e in hl_ev:
    groups={}
    for p in e['per']:
        if p['preview'] or not p['core']: continue
        repo,df=p['df'].split('|'); g=repo+'|'+re.sub(r'/(amd64|arm64v8|arm32v7)/Dockerfile$','',df)
        groups.setdefault(g,[]).append(p)
    for g,ps in groups.items():
        lg=max((H(p['rebuilt'],e['t']) if p['rebuilt'] else H(NOW,e['t'])) for p in ps)
        pf.append(lg)
S['secondary_unit_event_x_image_family']=dict(n=len(pf),late_12h=sum(x>12 for x in pf),late_24h=sum(x>24 for x in pf),late_48h=sum(x>48 for x in pf))
BK=[(-1e9,0,'<0 h (rebuilt before repo-info/registry clock)'),(0,3,'0-3 h'),(3,6,'3-6 h'),(6,12,'6-12 h'),(12,24,'12-24 h'),(24,48,'24-48 h'),(48,168,'2-7 days'),(168,1e9,'>7 days')]
S['lag_distribution_linux']={lab:sum(1 for l,e in hl_ev if a<=l<b) for a,b,lab in BK}
S['lag_distribution_windows']={lab:sum(1 for l,e in cohort(['Windows'])[1] if a<=l<b) for a,b,lab in BK}
# issue #7448 cross-check: alpine:3.24 events between 2 Oct and 13 Nov 2026, lag for the composite images
c7448=[]
for e in events:
    if e['family']=='alpine:3.24' and P('2026-10-01T00:00:00+00:00')<=e['t']<=P('2026-11-14T00:00:00+00:00'):
        comp=[p for p in e['per'] if 'composite' in p['df'] and p['df'].startswith('dotnet/aspnet|src/aspnet/10.0/')]
        c7448.append(dict(base_update=iso_(e['t']),composite_images=len(comp),max_lag_h=round(max(H(p['rebuilt'],e['t']) for p in comp),1) if comp and all(p['rebuilt'] for p in comp) else None))
S['issue_7448_check']=dict(events=c7448,note='The floating shared tag 10.0-alpine-composite is absent from every image-info snapshot from at least 26 Aug 2026 until 6 Nov 2026, while the alpine3.24-composite platform images kept being rebuilt. #7448 is a tag-mapping/publishing defect, not a late rebuild, so it does not appear in the build-log count.')
# late episodes: late Linux events whose base updates fall within 24 h of each other count as one Microsoft-side miss
lt=sorted([e for l,e in late],key=lambda e:e['t']); eps=[]
for e in lt:
    if eps and H(e['t'],eps[-1][-1]['t'])<=24: eps[-1].append(e)
    else: eps.append([e])
S['late_episodes_linux']=dict(n=len(eps),episodes=[dict(start=iso_(g[0]['t']),families=sorted({x['family'] for x in g}),max_lag_h=round(max(lag_for(x) for x in g),1)) for g in eps])
# acknowledgement check (searched dotnet/dotnet-docker issues + discussions; see README)
ACK={('alpine:3.23','2026-06-22'):'https://github.com/dotnet/dotnet-docker/issues/7258 (maintainer: missed during migration to a new base-image tracking system)'}
ANN_NOTE={'2025-07-08':'https://github.com/dotnet/dotnet-docker/discussions/6527 (MAR publishing issue announced for manifest-list tags; not framed as a base-image delay)',
          '2026-06-22':'https://github.com/dotnet/dotnet-docker/issues/7258 (tracking-system migration week)',
          '2026-06-23':'https://github.com/dotnet/dotnet-docker/issues/7258 (tracking-system migration week)'}
def ack_for(e):
    d=e['t'].strftime('%Y-%m-%d')
    return ACK.get((e['family'],d)) or ANN_NOTE.get(d) or ''
S['acknowledged']=dict(n_late=len(lt),n_acknowledged_specifically=sum(1 for e in lt if (e['family'],e['t'].strftime('%Y-%m-%d')) in ACK),
    n_in_announced_window=sum(1 for e in lt if in_window(e)))
json.dump(S,open(O+'summary.json','w'),indent=1,default=str)

# rows.csv: every event in period (all classes), with flags
def iso(x): return x.isoformat() if x else ''
with open(O+'rows.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['family','class','base_digest','base_update_time','clock_source','first_net_rebuild','all_core_ga_rebuilt','lag_first_h','lag_all_core_ga_h','still_open','late_12h','late_24h','late_48h',
                'superseded_within_12h','n_images_in_scope_all_repos','n_core_ga_images','package_change','package_examples','push_time','lag_all_push_h','merge_time','lag_all_merge_h','announced_window','acknowledgement','source_url','merge_commit_url','straggler_example','straggler_rebuild_record_url'])
    for e in events:
        la=lag_for(e,True,'all','repo'); lf=lag_for(e,True,'first','repo')
        ga=[p for p in e['per'] if not p['preview'] and p['core']]
        if la=='noimages': la=None
        if lf=='noimages': lf=None
        isopen=any(p['rebuilt'] is None for p in ga)
        doneg=[p['rebuilt'] for p in ga if p['rebuilt']]
        sup=e['superseded_h'] is not None and e['superseded_h']<12
        lp=lag_for(e,True,'all','push'); lm=lag_for(e,True,'all','merge')
        strag=max(ga,key=lambda p:(p['rebuilt'] is None,p['rebuilt'] or NOW))['df'] if ga else ''
        w.writerow([e['family'],e['cls'],e['digest'],iso(e['t']),e['source'],iso(e['first_rebuild']),'' if isopen or not doneg else iso(max(doneg)),
                    '' if lf is None else round(lf,2),'' if la is None else round(la,2),isopen,
                    '' if la is None else la>12,'' if la is None else la>24,'' if la is None else la>48,sup,len(e['per']),len(ga),
                    '' if e['pkg'] is None else e['pkg'],' '.join(e['pkdiff'] or []),iso(e['t_push']),'' if lp in (None,'noimages') else round(lp,2),
                    iso(e['t_merge']),'' if lm in (None,'noimages') else round(lm,2),in_window(e) or '',ack_for(e) if (la is not None and la>12) else '',e['src_url'],
                    f"https://github.com/docker-library/official-images/commit/{e['merge_commit']}" if e.get('merge_commit') else '',strag,
                    (lambda c: f"https://github.com/dotnet/versions/blob/{c}/build-info/docker/image-info.dotnet-dotnet-docker-main.json" if c else '')(build_commit_t.get((strag,max(ga,key=lambda p:(p['rebuilt'] is None,p['rebuilt'] or NOW))['rebuilt'])) if ga else None)])
print(json.dumps(S['headline_linux']),json.dumps(S['kill_check']))
