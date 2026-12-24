# For each index manifest in ubuntu.azurecr.io (from fetch_acr.py output), fetch children + amd64 config labels/created
# so every index digest can be assigned to an Ubuntu release (noble/jammy/resolute...).
import json,sys,urllib.request
ms=json.load(open(sys.argv[1])); out=sys.argv[2]
import time
class NoAuthRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,hdrs,newurl):
        return urllib.request.Request(newurl)   # drop Authorization when following the blob-storage redirect
opener=urllib.request.build_opener(NoAuthRedirect)
TOK=[None,0]
def get(path,accept=None):
    if time.time()-TOK[1]>120:
        TOK[0]=json.load(urllib.request.urlopen("https://ubuntu.azurecr.io/oauth2/token?service=ubuntu.azurecr.io&scope=repository:ubuntu:pull"))['access_token']; TOK[1]=time.time()
    h={'Authorization':'Bearer '+TOK[0]}
    if accept: h['Accept']=accept
    return json.load(opener.open(urllib.request.Request("https://ubuntu.azurecr.io/v2/ubuntu/"+path,headers=h)))
res={}
for m in ms:
    if 'index' not in m.get('mediaType','') and 'list' not in m.get('mediaType',''): continue
    dg=m['digest']
    if m['createdTime']<'2024-09': continue
    try:
        idx=get('manifests/'+dg,'application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json')
        kids={(c.get('platform',{}).get('architecture'),c.get('platform',{}).get('variant')):c['digest'] for c in idx.get('manifests',[])}
        amd=kids.get(('amd64',None))
        cfg=None
        if amd:
            man=get('manifests/'+amd,'application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json')
            c=get('blobs/'+man['config']['digest'])
            cfg=dict(created=c.get('created'),labels=c.get('config',{}).get('Labels'))
        res[dg]=dict(created_acr=m['createdTime'],tags=m.get('tags'),kids={f'{a}/{v}':d for (a,v),d in kids.items()},config=cfg)
    except Exception as ex:
        res[dg]=dict(error=str(ex),created_acr=m['createdTime'])
json.dump(res,open(out,'w'),indent=0)
print(len(res),sum('error' in v for v in res.values()))
