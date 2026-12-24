# Fetch ACR manifest lists (2024-12..2026) and amd64 child configs to label Ubuntu version.
import json,glob,sys,os,urllib.request,concurrent.futures as cf
D=sys.argv[1]
def tok():
    u='https://ubuntu.azurecr.io/oauth2/token?scope=repository:ubuntu:metadata_read,pull&service=ubuntu.azurecr.io'
    return json.load(urllib.request.urlopen(u))['access_token']
T=tok()
ACC='application/vnd.docker.distribution.manifest.list.v2+json,application/vnd.oci.image.index.v1+json,application/vnd.docker.distribution.manifest.v2+json,application/vnd.oci.image.manifest.v1+json'
def get(path,acc=ACC):
    r=urllib.request.Request('https://ubuntu.azurecr.io'+path,headers={'Authorization':'Bearer '+T,'Accept':acc})
    for _ in range(3):
        try: return json.load(urllib.request.urlopen(r,timeout=60))
        except Exception as e: err=e
    return {'_err':str(err)}
ms=[m for f in glob.glob(D+'/acr/m*.json') for m in json.load(open(f)).get('manifests',[])]
lists=[m for m in ms if m.get('architecture') is None and m['createdTime']>='2024-11']
out={}
with cf.ThreadPoolExecutor(16) as ex:
    res=dict(zip([m['digest'] for m in lists],ex.map(lambda m:get('/v2/ubuntu/manifests/'+m['digest']),lists)))
child={}
for dg,j in res.items():
    for p in j.get('manifests',[]):
        if p.get('platform',{}).get('architecture')=='amd64' and p['platform'].get('os')=='linux': child[dg]=p['digest']
kids=sorted(set(child.values()))
def cfg(k):
    m=get('/v2/ubuntu/manifests/'+k)
    c=m.get('config',{}).get('digest')
    if not c: return {}
    b=get('/v2/ubuntu/blobs/'+c,'*/*')
    return (b.get('config') or {}).get('Labels') or {}
with cf.ThreadPoolExecutor(16) as ex:
    labels=dict(zip(kids,ex.map(cfg,kids)))
meta={m['digest']:m for m in ms}
w=open(D+'/acr_lists.csv','w'); w.write('list_digest,list_created,amd64_digest,amd64_created,version\n')
for m in lists:
    k=child.get(m['digest'],'')
    v=labels.get(k,{}).get('org.opencontainers.image.version','')
    w.write(f"{m['digest']},{m['createdTime']},{k},{meta.get(k,{}).get('createdTime','')},{v}\n")
print(len(lists),len(kids),sum(1 for k in kids if labels.get(k)))
