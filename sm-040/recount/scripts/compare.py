import csv,sys,re
mine=list(csv.DictReader(open(sys.argv[1]))); theirs=list(csv.DictReader(open(sys.argv[2])))
fmap={'debian:bookworm-slim':'bookworm-slim','ubuntu.azurecr.io/ubuntu:24.04':'noble','azurelinux/base/core:3.0':'azurelinux3.0','azurelinux/distroless/minimal:3.0':'azurelinux3.0-distroless'}
for v in ['3.20','3.21','3.22','3.23','3.24','3.25']: fmap['alpine:'+v]='alpine'+v
T={}
for r in theirs:
    f=fmap.get(r['family'])
    if not f: continue
    ds=dict(x.split('=',1) for x in r['base_digest'].split(';'))
    d=ds.get('amd64') or ds.get('all') or ('NOAMD64:'+r['base_digest'][:40])
    T[(f,d)]=r
M={(r['family'],r['digest']):r for r in mine}
def fl(x):
    try: return float(x)
    except: return None
out=[]
for k in sorted(set(T)|set(M),key=lambda k:(k[0],M[k]['base_time'] if k in M else T[k]['base_update_time'])):
    m=M.get(k); t=T.get(k)
    if not m or not t:
        out.append((k[0],k[1][:19],'ONLY_MINE' if m else 'ONLY_THEIRS',m['base_time'] if m else t['base_update_time'],m['lag_all_h'] if m else t['lag_all_core_ga_h'],'' if m else 'superseded=%s still_open=%s'%(t['superseded_within_12h'],t['still_open'])))
        continue
    ml=float(m['lag_all_h']); tl=fl(t['lag_all_core_ga_h']); tp=fl(t['lag_all_push_h'])
    tcmp=tp if (k[0].startswith(('alpine','bookworm')) and tp is not None) else tl
    flag=[]
    if tl is None or (ml>12)!=(tl>12): flag.append('LATE_DIFF(primary)')
    if tcmp is None or abs(ml-tcmp)>2: flag.append('LAG_DIFF>2h(same clock)')
    if flag: out.append((k[0],k[1][:19],'+'.join(flag),m['base_time'],ml,'their_primary=%s their_sameclock=%s still_open=%s superseded=%s their_time=%s'%(tl,tcmp,t['still_open'],t['superseded_within_12h'],t['base_update_time'])))
for o in out: print(' | '.join(map(str,o)))
print(len(M),len(T),len(out))
