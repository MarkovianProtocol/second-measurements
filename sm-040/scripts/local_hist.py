# History of a repo-info local/<tag>.md file: per commit, Image ID, Created, package=version set.
# usage: local_hist.py <repo-info dir> <out.json> <local path>...
import subprocess,sys,re,json
repo,out=sys.argv[1],sys.argv[2]; paths=sys.argv[3:]
res={}
for p in paths:
    log=subprocess.run(['git','-C',repo,'log','--since=2024-11-01','--reverse','--format=%H %cI','--',p],capture_output=True,text=True).stdout.split('\n')
    seq=[]
    for line in log:
        if not line.strip(): continue
        h,t=line.split()
        txt=subprocess.run(['git','-C',repo,'show',f'{h}:{p}'],capture_output=True,text=True).stdout
        if not txt: continue
        iid=re.search(r'Image ID: `(sha256:[0-9a-f]+)`',txt)
        cr=re.search(r'- Created: `([^`]+)`',txt)
        pk=set(re.findall(r'### `dpkg` source package: `([^`]+)`',txt))
        pk|=set('bin:'+x for x in re.findall(r'^- `([^`:]+(?::[a-z0-9]+)?=[^`]+)`$',txt,re.M))
        # apk: name-version from "<name>-<ver> description:" lines
        pk|=set(re.findall(r'^(\S+) description:$',txt,re.M))
        rpm=set(re.findall(r'^- `([^`]+)`$',txt,re.M)) if 'rpm' in txt[:3000] else set()
        pk|=rpm
        seq.append(dict(commit=h,time=t,image_id=iid.group(1) if iid else None,created=cr.group(1) if cr else None,pkgs=sorted(pk)))
    res[p]=seq
    print(p,len(seq),file=sys.stderr)
json.dump(res,open(out,'w'))
