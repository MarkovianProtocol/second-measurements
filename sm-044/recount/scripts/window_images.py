# For each late Debian/Ubuntu event, list .NET images (runtime-deps + sdk, amd64) live during the window,
# traced to their external base digest.
import json,csv,sys,datetime as D
sm040=sys.argv[1]; outp=sys.argv[2]
P=lambda s:D.datetime.fromisoformat(s.replace('Z','+00:00')[:26]+('+00:00' if '+' not in s.replace('Z','+00:00')[19:] else s.replace('Z','+00:00')[-6:])) if False else D.datetime.fromisoformat(s.replace('Z','+00:00'))
def p(s):
    s=s.replace('Z','+00:00')
    main,tz=s[:-6],s[-6:]
    if '.' in main:
        a,b=main.split('.'); main=a+'.'+(b[:6]).ljust(6,'0')
    return D.datetime.fromisoformat(main+tz)
rows=json.load(open(sm040+'/data/dotnet_rows.json'))['rows']
bydig={}
for r in rows: bydig.setdefault(r['digest'].split('@')[1],r)
def ext(r,depth=0):
    b=r['base']
    if b.startswith('mcr.microsoft.com/dotnet/'):
        d=b.split('@')[1]
        if d in bydig and depth<6: return ext(bydig[d],depth+1)
        return 'UNRESOLVED:'+b
    return b
OS={'debian:bookworm-slim':'bookworm-slim','ubuntu.azurecr.io/ubuntu:22.04':'jammy','ubuntu.azurecr.io/ubuntu:24.04':'noble','ubuntu.azurecr.io/ubuntu:26.04':'resolute'}
ev=[x for x in csv.DictReader(open(sm040+'/out/rows.csv')) if x['late_12h']=='True' and x['family'] in OS]
res=[]
for e in ev:
    os_=OS[e['family']]; T0=p(e['base_update_time']); T1=p(e['all_core_ga_rebuilt'])
    sel=[r for r in rows if r['os']==os_ and r['arch']=='amd64' and r['repo'] in('dotnet/runtime-deps','dotnet/sdk','dotnet/runtime','dotnet/aspnet')]
    # unique builds per dockerfile
    per={}
    for r in sel:
        per.setdefault(r['dockerfile'],{})[r['digest']]=r
    imgs=[]
    for df,dd in per.items():
        b=sorted(dd.values(),key=lambda r:p(r['created']))
        before=[r for r in b if p(r['created'])<=T0]
        if not before: continue
        live=before[-1]; oldbase=ext(live)
        # was this dockerfile still being built at T0? require a build after T0 (rebuild) to count as in scope
        after=[r for r in b if p(r['created'])>T0]
        if not after: continue
        inwin=[r for r in after if ext(r)==oldbase and p(r['created'])<=T1]
        reb=[r for r in after if ext(r)!=oldbase]
        imgs.append({'dockerfile':df,'repo':live['repo'],'ver':live['ver'],'live_at_T0':live['digest'],'live_created':live['created'],
                     'oldbase':oldbase,'old_base_builds_in_window':[(r['digest'],r['created']) for r in inwin],
                     'rebuild':(reb[0]['digest'],reb[0]['created'],ext(reb[0])) if reb else None})
    res.append({'family':e['family'],'T0':e['base_update_time'],'T1':e['all_core_ga_rebuilt'],'base_digest':e['base_digest'],'images':imgs})
json.dump(res,open(outp,'w'),indent=1)
for r in res:
    print(r['family'],r['T0'],r['T1'],len(r['images']))
    for i in r['images']:
        print('   ',i['repo'],i['ver'],i['live_created'][:16],'inwin',len(i['old_base_builds_in_window']),'reb',i['rebuild'][1][:16] if i['rebuild'] else None, i['oldbase'][-20:])
