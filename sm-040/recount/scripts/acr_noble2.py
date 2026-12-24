import json,glob,sys,os,re,urllib.request,concurrent.futures as cf
D=sys.argv[1]; R=D+'/acr/raw'; os.makedirs(R,exist_ok=True)
T=json.load(urllib.request.urlopen('https://ubuntu.azurecr.io/oauth2/token?scope=repository:ubuntu:metadata_read,pull&service=ubuntu.azurecr.io'))['access_token']
ACC='application/vnd.docker.distribution.manifest.list.v2+json,application/vnd.oci.image.index.v1+json,application/vnd.oci.artifact.manifest.v1+json,application/vnd.oci.image.manifest.v1+json,application/vnd.docker.distribution.manifest.v2+json'
def get(dg):
    p=R+'/'+dg.replace(':','_')+'.json'
    if os.path.exists(p): return
    r=urllib.request.Request('https://ubuntu.azurecr.io/v2/ubuntu/manifests/'+dg,headers={'Authorization':'Bearer '+T,'Accept':ACC})
    for _ in range(3):
        try: open(p,'wb').write(urllib.request.urlopen(r,timeout=60).read()); return
        except Exception: pass
ms=[m for f in glob.glob(D+'/acr/m*.json') for m in json.load(open(f)).get('manifests',[])]
meta={m['digest']:m for m in ms}
sel=[m['digest'] for m in ms if m.get('architecture') is None and m['createdTime']>='2024-11']
with cf.ThreadPoolExecutor(16) as ex: list(ex.map(get,sel))
lab={}; lists=[]
for dg in sel:
    p=R+'/'+dg.replace(':','_')+'.json'
    if not os.path.exists(p): continue
    j=json.load(open(p))
    if 'subject' in j:
        for b in j.get('blobs',[])+j.get('layers',[]):
            t=(b.get('annotations') or {}).get('org.opencontainers.image.title','')
            if t: lab[j['subject']['digest']]=t
    elif 'manifests' in j:
        for q in j['manifests']:
            pl=q.get('platform',{})
            if pl.get('architecture')=='amd64' and pl.get('os')=='linux': lists.append((dg,q['digest']))
w=open(D+'/acr_lists.csv','w'); w.write('list_digest,list_created,amd64_digest,amd64_created,sbom_title\n')
for dg,k in lists:
    w.write(f"{dg},{meta[dg]['createdTime']},{k},{meta.get(k,{}).get('createdTime','')},{lab.get(k,'')}\n")
print(len(sel),len(lists),sum(1 for _,k in lists if k in lab))
