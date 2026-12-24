# Resolve Docker Hub per-arch-repo index digests (amd64/debian@sha256:...) used by .NET to their child image manifest digests.
# usage: resolve_hub.py <dotnet_rows.json> <out.json>
import json,sys,urllib.request
d=json.load(open(sys.argv[1])); out=sys.argv[2]
try: res=json.load(open(out))
except Exception: res={}
tok={}
def token(repo):
    if repo not in tok:
        tok[repo]=json.load(urllib.request.urlopen(f"https://auth.docker.io/token?service=registry.docker.io&scope=repository:{repo}:pull"))['token']
    return tok[repo]
bases=sorted({r['base'] for r in d['rows'] if ('/alpine@' in r['base'] or '/debian@' in r['base']) and not r['base'].startswith('mcr.')})
for b in bases:
    if b in res and not isinstance(res[b],str): continue
    repo,dg=b.split('@')
    req=urllib.request.Request(f"https://registry-1.docker.io/v2/{repo}/manifests/{dg}",headers={'Authorization':'Bearer '+token(repo),'Accept':'application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json, application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json'})
    try:
        m=json.load(urllib.request.urlopen(req))
        if 'manifests' in m: res[b]=[x['digest'] for x in m['manifests'] if x.get('platform',{}).get('architecture')!='unknown']
        else: res[b]=[dg]
    except Exception as ex: res[b]=str(ex)
json.dump(res,open(out,'w'),indent=0)
print(len(bases),sum(isinstance(v,str) for v in res.values()))
