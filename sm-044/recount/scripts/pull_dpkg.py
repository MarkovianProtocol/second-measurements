# Read-only: fetch manifest/config/layers from MCR, read var/lib/dpkg/status from the topmost layer that has it.
import json,sys,os,urllib.request,tarfile,gzip,io,hashlib
cache=sys.argv[2]; os.makedirs(cache,exist_ok=True)
H={'User-Agent':'research-client','Accept':'application/vnd.docker.distribution.manifest.v2+json, application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.list.v2+json, application/vnd.oci.image.index.v1+json'}
def get(url,accept=True):
    r=urllib.request.urlopen(urllib.request.Request(url,headers=H if accept else {'User-Agent':'research-client'}),timeout=300)
    return r.read()
def blob(repo,d):
    fn=os.path.join(cache,d.replace(':','_'))
    if not os.path.exists(fn):
        data=get(f'https://mcr.microsoft.com/v2/{repo}/blobs/{d}',False)
        assert 'sha256:'+hashlib.sha256(data).hexdigest()==d
        open(fn,'wb').write(data)
    return open(fn,'rb').read()
def parse_status(txt):
    pk={};cur={}
    for line in txt.split('\n')+['']:
        if not line.strip():
            if cur.get('Package') and 'installed' in cur.get('Status',''):
                src=cur.get('Source',cur['Package']).split(' ')[0]
                pk[cur['Package']]={'version':cur.get('Version'),'source':src}
            cur={};continue
        if line[0] in ' \t': continue
        if ':' in line:
            k,v=line.split(':',1);cur[k]=v.strip()
    return pk
out=json.load(open(sys.argv[3])) if os.path.exists(sys.argv[3]) else {}
for ref in sys.argv[1].split(','):
    if ref in out: continue
    repo,d=ref.replace('mcr.microsoft.com/','').split('@')
    m=json.loads(get(f'https://mcr.microsoft.com/v2/{repo}/manifests/{d}'))
    if 'manifests' in m:
        d2=[x for x in m['manifests'] if x['platform']['architecture']=='amd64'][0]['digest']
        m=json.loads(get(f'https://mcr.microsoft.com/v2/{repo}/manifests/{d2}'))
    cfg=json.loads(blob(repo,m['config']['digest']))
    hist=[h for h in cfg.get('history',[]) if not h.get('empty_layer')]
    layers=m['layers']
    cmds=[h.get('created_by','') for h in hist]
    assert len(cmds)==len(layers),(len(cmds),len(layers))
    res={'created':cfg.get('created'),'cmds':cmds,'status_layer':None,'pkgs':None}
    for i in range(len(layers)-1,-1,-1):
        c=cmds[i]
        if not ('apt' in c or 'dpkg' in c or i==0 or 'ADD file' in c): continue
        data=blob(repo,layers[i]['digest'])
        t=tarfile.open(fileobj=io.BytesIO(data),mode='r:*')
        mem=None
        for ti in t:
            if ti.name.lstrip('./')=='var/lib/dpkg/status' and ti.isfile(): mem=ti;break
        if mem:
            res['status_layer']=i; res['pkgs']=parse_status(t.extractfile(mem).read().decode('utf-8','replace')); break
    out[ref]=res
    json.dump(out,open(sys.argv[3],'w'))
    print(ref[-30:],res['status_layer'],len(res['pkgs'] or {}),flush=True)
