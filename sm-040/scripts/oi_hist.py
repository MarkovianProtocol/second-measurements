# docker-library/official-images history for library/<name>: per merge commit, the Tags lines and their GitCommit.
# usage: oi_hist.py <official-images dir> <out.json> debian alpine
import subprocess,sys,json,re
repo,out=sys.argv[1],sys.argv[2]; names=sys.argv[3:]
res={}
for n in names:
    log=subprocess.run(['git','-C',repo,'log','--first-parent','--since=2024-09-01','--reverse','--format=%H %cI %s','--','library/'+n],capture_output=True,text=True).stdout.split('\n')
    seq=[]
    for line in log:
        if not line.strip(): continue
        h,t,s=line.split(' ',2)
        txt=subprocess.run(['git','-C',repo,'show',f'{h}:library/{n}'],capture_output=True,text=True).stdout
        blocks=[]
        for b in re.split(r'\n\s*\n',txt):
            tg=re.search(r'^Tags:\s*(.+)$',b,re.M); gc=re.search(r'^GitCommit:\s*(\S+)',b,re.M); dr=re.search(r'^Directory:\s*(\S+)',b,re.M)
            if tg: blocks.append(dict(tags=[x.strip() for x in tg.group(1).split(',')],gitcommit=gc.group(1) if gc else None,dir=dr.group(1) if dr else None))
        seq.append(dict(commit=h,time=t,subject=s,blocks=blocks))
    res[n]=seq
    print(n,len(seq),file=sys.stderr)
json.dump(res,open(out,'w'))
