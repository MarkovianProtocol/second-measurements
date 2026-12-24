# docker-library/repo-info remote/<tag>.md history: per commit, per arch: child manifest digest, Image ID,
# newest layer "Last Modified" (Docker Hub blob push time), and the dockerfile date comment.
# usage: remote_hist.py <repo-info dir> <out.json> <remote path>...
import subprocess,sys,re,json
from email.utils import parsedate_to_datetime
repo,out=sys.argv[1],sys.argv[2]; files=sys.argv[3:]
ARCH={'amd64':'linux; amd64','arm64':'linux; arm64 variant v8','arm32':'linux; arm variant v7'}
res={}
for f in files:
    log=subprocess.run(['git','-C',repo,'log','--since=2024-10-01','--reverse','--format=%H %cI','--',f],capture_output=True,text=True).stdout.split('\n')
    seq=[]
    for line in log:
        if not line.strip(): continue
        h,t=line.split()
        txt=subprocess.run(['git','-C',repo,'show',f'{h}:{f}'],capture_output=True,text=True).stdout
        if not txt: continue
        idx=re.search(r'\$ docker pull \S+@(sha256:[0-9a-f]{64})',txt)
        ent=dict(commit=h,time=t,index=idx.group(1) if idx else None,arch={})
        for a,lab in ARCH.items():
            m=re.search(r'### `[^`]+` - '+re.escape(lab)+r'\s*\n(.*?)(?=\n### |\Z)',txt,re.S)
            if not m: continue
            sec=m.group(1)
            dg=re.search(r'\$ docker pull \S+@(sha256:[0-9a-f]{64})',sec)
            iid=re.search(r'Image ID: `(sha256:[0-9a-f]+)`',sec)
            lm=[parsedate_to_datetime(x).isoformat() for x in re.findall(r'Last Modified: (.+?GMT)',sec)]
            ent['arch'][a]=dict(digest=dg.group(1) if dg else None,image_id=iid.group(1) if iid else None,layer_lm=max(lm) if lm else None)
        seq.append(ent)
    res[f]=seq
    print(f,len(seq),file=sys.stderr)
json.dump(res,open(out,'w'))
