# Recount: per base-image update, lag until every in-support GA .NET major's
# runtime-deps (amd64) image in that family was rebuilt onto that base or a newer one.
import csv,json,sys,os,statistics,re
from datetime import datetime,timezone
D=sys.argv[1]; OUT=sys.argv[2]
def P(s):
    s=s.replace('Z','+00:00')
    if '.' in s:
        a,b=s.split('.'); frac=b[:b.index('+')] if '+' in b else b; tz=b[len(frac):]
        s=a+'.'+frac[:6].ljust(6,'0')+tz
    return datetime.fromisoformat(s).astimezone(timezone.utc)
START=P('2025-01-01T00:00:00Z'); END=P('2026-12-23T00:00:00Z')
SUPPORT={'8':(P('2023-11-14T00:00:00Z'),P('2026-11-10T23:59:59Z')),
         '9':(P('2024-11-12T00:00:00Z'),P('2026-11-10T23:59:59Z')),
         '10':(P('2025-11-11T00:00:00Z'),P('2028-11-14T00:00:00Z'))}
HUB={r['ref']:r['amd64_child'] for r in csv.DictReader(open(D+'/hub_map.csv'))}
builds=[r for r in csv.DictReader(open(D+'/platforms.csv')) if r['repo']=='dotnet/runtime-deps' and r['arch']=='amd64']
def streams():
    S={}
    for name,f in [('bookworm-slim','ri_debian_remote_bookworm-slim.csv')]+[('alpine'+v,'ri_alpine_remote_%s.csv'%v) for v in ['3.20','3.21','3.22','3.23','3.24','3.25']]:
        L=[]
        for r in csv.DictReader(open(D+'/'+f)):
            t=P(r['layer_last_modified']) if r['layer_last_modified'] else P(r['commit_date'])
            L.append(dict(t=t,t_alt=P(r['commit_date']),digest=r['amd64_digest'],
              url='https://github.com/docker-library/repo-info/commit/'+r['commit']))
        S[name]=L
    L=[]
    for r in csv.DictReader(open(D+'/acr_lists.csv')):
        if r['sbom_title'].startswith('noble-oci-amd64'):
            L.append(dict(t=P(r['list_created']),t_alt=P(r['amd64_created']),digest=r['list_digest'],
              url='https://ubuntu.azurecr.io/acr/v1/ubuntu/_manifests/'+r['list_digest']+' ('+r['sbom_title'].replace('.sbom.spdx','')+')'))
    S['noble']=L
    for name,f,repo in [('azurelinux3.0','mcr_azl_core.json','azurelinux/base/core'),('azurelinux3.0-distroless','mcr_azl_min.json','azurelinux/distroless/minimal')]:
        L=[]
        for x in json.load(open(D+'/'+f)):
            if re.fullmatch(r'3\.0\.\d{8}(\.\d+)?',x['name']):
                L.append(dict(t=P(x['lastModifiedDate']),t_alt=P(x['createdDate']),digest=x['digest'],
                  url='https://mcr.microsoft.com/api/v1/catalog/%s/tags?reg=mar (tag %s)'%(repo,x['name'])))
        S[name]=L
    for k in S:
        L=sorted(S[k],key=lambda e:e['t']); seen=set(); M=[]
        for e in L:
            if e['digest'] in seen: continue
            seen.add(e['digest']); M.append(e)
        S[k]=M
    return S
S=streams()
rows=[]
for fam,L in S.items():
    idx={e['digest']:i for i,e in enumerate(L)}
    fb=[]
    for b in builds:
        if b['os']!=fam: continue
        dg=HUB.get(b['base'],b['base']).split('@')[-1]
        fb.append(dict(t=P(b['created']),M=b['pv'].split('.')[0],i=idx.get(dg),digest=b['digest'],v=b['vcommit']))
    unknown=sum(1 for b in fb if b['i'] is None)
    for i,e in enumerate(L):
        if not (START<=e['t']<END): continue
        per={}
        for M,(ga,eol) in SUPPORT.items():
            if not (ga<=e['t']<=eol): continue
            mine=[b for b in fb if b['M']==M]
            if not any(b['t']<e['t'] for b in mine): continue  # major not shipping this family yet
            if not any(b['t']>=e['t'] for b in mine): continue # family dropped for this major
            hit=[b for b in mine if b['i'] is not None and b['i']>=i]
            if not hit: per[M]=None; continue
            first=min(hit,key=lambda b:b['t'])
            per[M]=first
        if not per: continue
        done=[b for b in per.values() if b]
        cens=any(b is None for b in per.values())
        last=max(done,key=lambda b:b['t']) if done else None
        lag_all=(END-e['t']).total_seconds()/3600 if cens or not last else (last['t']-e['t']).total_seconds()/3600
        lag_first=(min(b['t'] for b in done)-e['t']).total_seconds()/3600 if done else None
        alt=(e['t_alt']-e['t']).total_seconds()/3600
        lag_alt=None if cens or not last else round((last['t']-e['t_alt']).total_seconds()/3600,2)
        rows.append(dict(family=fam,digest=e['digest'],base_time=e['t'].isoformat(),alt_minus_base_h=round(alt,2),
            majors=' '.join(sorted(per,key=int)),lag_first_h=None if lag_first is None else round(lag_first,2),
            lag_all_h=round(lag_all,2),lag_all_altclock_h=lag_alt,censored=cens,
            last_build=last['t'].isoformat() if last else '',last_major=[M for M,b in per.items() if b is last][0] if last else '',
            last_build_vcommit=('https://github.com/dotnet/versions/commit/'+last['v']) if last else '',
            exact_digest_rebuilt=all(b['i']==i for b in done) if done else False,
            base_url=e['url']))
    print(fam,'unmatched .NET builds:',unknown,'of',len(fb),file=sys.stderr)
w=csv.DictWriter(open(OUT,'w'),fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
