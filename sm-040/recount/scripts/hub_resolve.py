import json,sys,os,urllib.request
D=sys.argv[1]; os.makedirs(D+'/hub',exist_ok=True)
toks={}
ACC='application/vnd.docker.distribution.manifest.list.v2+json,application/vnd.oci.image.index.v1+json,application/vnd.oci.image.manifest.v1+json,application/vnd.docker.distribution.manifest.v2+json'
out=open(D+'/hub_map.csv','w'); out.write('ref,mediatype,amd64_child\n')
for ref in open(D+'/hub_bases.txt').read().split():
    repo,dg=ref.split('@'); repo=repo if '/' in repo else 'library/'+repo
    if repo not in toks:
        toks[repo]=json.load(urllib.request.urlopen('https://auth.docker.io/token?service=registry.docker.io&scope=repository:%s:pull'%repo))['token']
    p=D+'/hub/'+dg.replace(':','_')+'.json'
    if not os.path.exists(p):
        r=urllib.request.Request('https://registry-1.docker.io/v2/%s/manifests/%s'%(repo,dg),headers={'Authorization':'Bearer '+toks[repo],'Accept':ACC})
        try: open(p,'wb').write(urllib.request.urlopen(r,timeout=60).read())
        except Exception as e: print(ref,e); continue
    j=json.load(open(p)); mt=j.get('mediaType','')
    ch=''
    for q in j.get('manifests',[]):
        pl=q.get('platform',{})
        if pl.get('architecture')=='amd64' and pl.get('os')=='linux': ch=q['digest']
    if 'manifests' not in j: ch=dg
    out.write(f'{ref},{mt},{ch}\n')
