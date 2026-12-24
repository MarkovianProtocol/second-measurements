# For late MCR/ACR events: pull the amd64 image layers of the new digest and of the previous digest in the family,
# extract the package list (dpkg status for Ubuntu; rpmmanifest for Azure Linux / CBL-Mariner), and diff.
# usage: fetch_pkgs.py <events_debug.json> <rows.csv> <out.json> <layer cache dir>
import json,sys,csv,urllib.request,tarfile,io,gzip,os,re,time
ev=json.load(open(sys.argv[1]))['events']; rows=list(csv.DictReader(open(sys.argv[2]))); out=sys.argv[3]; cache=sys.argv[4]
os.makedirs(cache,exist_ok=True)
class NoAuthRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,hdrs,newurl): return urllib.request.Request(newurl)
op=urllib.request.build_opener(NoAuthRedirect)
TOK={}
def reg(fam):
    if fam.startswith('ubuntu.azurecr.io'): return 'https://ubuntu.azurecr.io','ubuntu'
    return 'https://mcr.microsoft.com',fam.split(':')[0]
def hdr(base):
    if 'azurecr' in base:
        if base not in TOK or time.time()-TOK[base][1]>120:
            TOK[base]=(json.load(urllib.request.urlopen("https://ubuntu.azurecr.io/oauth2/token?service=ubuntu.azurecr.io&scope=repository:ubuntu:pull"))['access_token'],time.time())
        return {'Authorization':'Bearer '+TOK[base][0]}
    return {}
ACC='application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json, application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json'
def man(base,repo,dg):
    return json.load(op.open(urllib.request.Request(f'{base}/v2/{repo}/manifests/{dg}',headers=dict(hdr(base),Accept=ACC))))
import sqlite3,struct
def read_rpmdb(path):
    con=sqlite3.connect(path); out=set()
    for (blob,) in con.execute('select blob from Packages'):
        il,dl=struct.unpack('>II',blob[:8]); idx=blob[8:8+16*il]; data=blob[8+16*il:]
        tags={}
        for k in range(il):
            tag,typ,off,cnt=struct.unpack('>IIII',idx[16*k:16*k+16])
            if tag in (1000,1001,1002) and typ==6: tags[tag]=data[off:data.index(b'\0',off)].decode()
        if 1000 in tags: out.add(f"{tags[1000]}={tags.get(1001)}-{tags.get(1002)}")
    con.close(); return out
def pkgs(fam,dg):
    base,repo=reg(fam)
    m=man(base,repo,dg)
    if 'manifests' in m:
        amd=[x['digest'] for x in m['manifests'] if x.get('platform',{}).get('architecture')=='amd64']
        m=man(base,repo,amd[0])
    res=set(); layers=[l['digest'] for l in m['layers']]; rpmdb=False
    import shutil; shutil.rmtree(cache+'/_rpm',ignore_errors=True)
    for ld in layers:
        p=os.path.join(cache,ld.replace(':','_'))
        if not os.path.exists(p):
            data=op.open(urllib.request.Request(f'{base}/v2/{repo}/blobs/{ld}',headers=hdr(base))).read()
            open(p,'wb').write(data)
        with tarfile.open(p,'r:*') as tf:
            for mem in tf:
                n=mem.name.lstrip('./')
                if n=='var/lib/dpkg/status':
                    txt=tf.extractfile(mem).read().decode('utf-8','replace')
                    res={f"{a}={b}" for a,b in re.findall(r'^Package: (\S+)\n(?:.*\n)*?Version: (\S+)',txt,re.M)}
                elif n.startswith('var/lib/rpm/rpmdb.sqlite'):
                    os.makedirs(cache+'/_rpm',exist_ok=True)
                    open(cache+'/_rpm/'+os.path.basename(n),'wb').write(tf.extractfile(mem).read())
                    rpmdb=True
                elif n.startswith('var/lib/rpmmanifest/container-manifest-2'):
                    txt=tf.extractfile(mem).read().decode('utf-8','replace')
                    res={'\t'.join(l.split('\t')[:2]) for l in txt.splitlines() if l.strip()}
    if rpmdb and not res: res=read_rpmdb(cache+'/_rpm/rpmdb.sqlite')
    return dict(layers=layers,pkgs=sorted(res))
late=[r for r in rows if r['late_12h']=='True' and r['superseded_within_12h']=='False' and r['class'] in ('Ubuntu','Azure Linux','CBL-Mariner')]
# previous digest in the same family
byfam={}
for e in ev: byfam.setdefault(e['family'],[]).append(e)
try: res=json.load(open(out))
except Exception: res={}
for r in late:
    fam=r['family']; dg=r['base_digest'].split('=')[1]
    key=fam+'@'+dg
    if key in res and 'error' not in res[key]: continue
    # find previous event (any time) from the family list in events_debug (includes pre-2025 only if present)
    fl=sorted(byfam[fam],key=lambda e:e['t']); idx=[i for i,e in enumerate(fl) if e['digest'].endswith(dg)][0]
    prev=fl[idx-1]['digest'].split('=')[1] if idx>0 else None
    try:
        a=pkgs(fam,dg); b=pkgs(fam,prev) if prev else None
        d=dict(prev=prev,new_n=len(a['pkgs']),same_layers=(b is not None and a['layers']==b['layers']))
        if b:
            A,Bp=set(a['pkgs']),set(b['pkgs'])
            d.update(added=sorted(A-Bp)[:15],removed=sorted(Bp-A)[:15],pkg_change=(A!=Bp) if (A and Bp) else None)
        res[key]=d
    except Exception as ex:
        res[key]=dict(error=str(ex),prev=prev)
    print(key[:60],{k:v for k,v in res[key].items() if k in('pkg_change','same_layers','error','new_n')},file=sys.stderr)
    json.dump(res,open(out,'w'),indent=1)
