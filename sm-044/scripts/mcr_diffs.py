# Full package diffs (old -> new, with source package) for SM-040's late MCR/ACR events.
# Pulls amd64 manifests from the registry and reads package databases out of the layer tarballs
# (reuses SM-040's layer cache read-only; new layers go to sm044/data/raw/layers). Reads data only.
import json,sys,csv,urllib.request,tarfile,os,re,time,sqlite3,struct,shutil
S=sys.argv[1]; out=sys.argv[2]; cache=sys.argv[3]; oldcache=S+'/data/layers'
os.makedirs(cache,exist_ok=True)
ev=json.load(open(S+'/out/events_debug.json'))['events']
rows=[r for r in csv.DictReader(open(S+'/out/rows.csv')) if r['late_12h']=='True' and r['class'] in ('Ubuntu','Azure Linux','CBL-Mariner')]
class NR(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,hdrs,newurl): return urllib.request.Request(newurl)
op=urllib.request.build_opener(NR); TOK={}
def reg(fam): return ('https://ubuntu.azurecr.io','ubuntu') if fam.startswith('ubuntu.azurecr.io') else ('https://mcr.microsoft.com',fam.split(':')[0])
def hdr(base):
    if 'azurecr' in base:
        if base not in TOK or time.time()-TOK[base][1]>120:
            TOK[base]=(json.load(urllib.request.urlopen("https://ubuntu.azurecr.io/oauth2/token?service=ubuntu.azurecr.io&scope=repository:ubuntu:pull"))['access_token'],time.time())
        return {'Authorization':'Bearer '+TOK[base][0]}
    return {}
ACC='application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json, application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json'
def man(base,repo,dg): return json.load(op.open(urllib.request.Request(f'{base}/v2/{repo}/manifests/{dg}',headers=dict(hdr(base),Accept=ACC))))
TAGS={1000:'n',1001:'v',1002:'r',1044:'src'}
def read_rpmdb(path):
    con=sqlite3.connect(path); res={}
    for (blob,) in con.execute('select blob from Packages'):
        il,dl=struct.unpack('>II',blob[:8]); idx=blob[8:8+16*il]; data=blob[8+16*il:]; t={}
        for k in range(il):
            tag,typ,off,cnt=struct.unpack('>IIII',idx[16*k:16*k+16])
            if tag in TAGS and typ==6: t[TAGS[tag]]=data[off:data.index(b'\0',off)].decode()
        if 'n' in t: res[t['n']]=dict(ver=f"{t.get('v')}-{t.get('r')}",src=t.get('src'))
    con.close(); return res
def pkgs(fam,dg):
    base,repo=reg(fam); m=man(base,repo,dg)
    if 'manifests' in m: m=man(base,repo,[x['digest'] for x in m['manifests'] if x.get('platform',{}).get('architecture')=='amd64'][0])
    res={}; tmp=cache+'/_rpm'; shutil.rmtree(tmp,ignore_errors=True); rpmdb=False
    for l in m['layers']:
        ld=l['digest']; fn=ld.replace(':','_'); p=os.path.join(oldcache,fn)
        if not os.path.exists(p):
            p=os.path.join(cache,fn)
            if not os.path.exists(p): open(p,'wb').write(op.open(urllib.request.Request(f'{base}/v2/{repo}/blobs/{ld}',headers=hdr(base))).read())
        with tarfile.open(p,'r:*') as tf:
            for mem in tf:
                n=mem.name.lstrip('./')
                if n=='var/lib/dpkg/status':
                    txt=tf.extractfile(mem).read().decode('utf-8','replace'); res={}
                    for st in txt.split('\n\n'):
                        f=dict(re.findall(r'^(\S+): (.*)$',st,re.M))
                        if 'Package' in f:
                            src=f.get('Source',f['Package']); sv=f['Version']
                            mm=re.match(r'^(\S+) \((.+)\)$',src)
                            if mm: src,sv=mm.groups()
                            res[f['Package']]=dict(ver=f['Version'],src=src,src_ver=sv)
                elif n.startswith('var/lib/rpm/rpmdb.sqlite'):
                    os.makedirs(tmp,exist_ok=True); open(tmp+'/'+os.path.basename(n),'wb').write(tf.extractfile(mem).read()); rpmdb=True
                elif n.startswith('var/lib/rpmmanifest/container-manifest-2'):
                    txt=tf.extractfile(mem).read().decode('utf-8','replace'); res={}
                    for line in txt.splitlines():
                        c=line.split('\t')
                        if len(c)>=2: res[c[0]]=dict(ver=c[1],src=(c[5] if len(c)>5 else None),raw=c)
    if rpmdb and not res: res=read_rpmdb(tmp+'/rpmdb.sqlite')
    return res
byfam={}
for e in ev: byfam.setdefault(e['family'],[]).append(e)
try: res=json.load(open(out))
except Exception: res={}
for r in rows:
    fam=r['family']; dg=r['base_digest'].split('=')[1]; key=fam+'@'+r['base_update_time']
    if key in res and 'error' not in res[key]: continue
    fl=sorted(byfam[fam],key=lambda e:e['t']); ix=[i for i,e in enumerate(fl) if e['digest'].endswith(dg)]
    if not ix or dg.startswith('overwritten'): res[key]=dict(error='digest not found'); continue
    prev=fl[ix[0]-1]['digest'].split('=')[1] if ix[0]>0 else None
    try:
        a=pkgs(fam,dg); b=pkgs(fam,prev)
        ch=[dict(pkg=k,old=(b.get(k) or {}).get('ver'),new=(a.get(k) or {}).get('ver'),src=(a.get(k) or b.get(k)).get('src'),src_ver_new=(a.get(k) or {}).get('src_ver'),src_ver_old=(b.get(k) or {}).get('src_ver')) for k in sorted(set(a)|set(b)) if (a.get(k) or {}).get('ver')!=(b.get(k) or {}).get('ver')]
        res[key]=dict(family=fam,digest=dg,prev=prev,n_new=len(a),n_old=len(b),changes=ch)
    except Exception as ex: res[key]=dict(error=repr(ex),prev=prev)
    print(key,res[key].get('error') or [f"{c['pkg']}({c['src']}):{c['old']}->{c['new']}" for c in res[key]['changes']],file=sys.stderr)
    json.dump(res,open(out,'w'),indent=1)
