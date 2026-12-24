# Extract every platform record from the git history of dotnet/versions image-info (all repos).
# usage: dotnet_hist.py <versions repo> <out.json> [since]
import json,subprocess,sys
repo=sys.argv[1]; out=sys.argv[2]; since=sys.argv[3] if len(sys.argv)>3 else '2024-11-01'
F='build-info/docker/image-info.dotnet-dotnet-docker-main.json'
log=subprocess.run(['git','-C',repo,'log','--since='+since,'--reverse','--format=%H %cI','--',F],capture_output=True,text=True).stdout.split('\n')
seen=set(); rows=[]; snaps=[]
for line in log:
    if not line.strip(): continue
    h,t=line.split()
    try: d=json.loads(subprocess.run(['git','-C',repo,'show',f'{h}:{F}'],capture_output=True,text=True).stdout)
    except Exception as e: print('fail',h,e,file=sys.stderr); continue
    present=[]
    for r in d['repos']:
        for im in r.get('images',[]):
            for p in im.get('platforms',[]):
                present.append(r['repo']+'|'+p['dockerfile'])
                k=(r['repo'],p['dockerfile'],p.get('digest'),p['created'])
                if k in seen: continue
                seen.add(k)
                rows.append(dict(commit=h,commit_time=t,repo=r['repo'],ver=im.get('productVersion'),os=p.get('osVersion'),ostype=p.get('osType'),arch=p['architecture'],
                  base=p.get('baseImageDigest',''),digest=p.get('digest',''),created=p['created'],dockerfile=p['dockerfile'],tags=p.get('simpleTags',[])[:6]))
    snaps.append(dict(commit=h,commit_time=t,present=sorted(set(present))))
json.dump(dict(rows=rows,snaps=snaps),open(out,'w'))
print(len(rows),len(snaps))
