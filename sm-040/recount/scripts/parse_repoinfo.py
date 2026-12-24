# usage: parse_repoinfo.py <dir of dumped md versions> <commits.txt> <out.csv>
import sys,re,os,csv
from email.utils import parsedate_to_datetime
d,cf,out=sys.argv[1:4]
rows=[]
for line in open(cf):
    h,cd=line.split()
    t=open(os.path.join(d,h+'.md')).read()
    m=re.search(r"### `[^`]+` - linux; amd64\n\n```console\n\$ docker pull \S+@(sha256:[0-9a-f]+)\n```(.*?)(?=\n### |\Z)",t,re.S)
    if not m: continue
    lms=[parsedate_to_datetime(x).strftime('%Y-%m-%dT%H:%M:%SZ') for x in re.findall(r'Last Modified: (.+?)\s*\n',m.group(2))]
    rows.append((cd,m.group(1),max(lms) if lms else '',h))
rows.sort()
w=csv.writer(open(out,'w')); w.writerow(['commit_date','amd64_digest','layer_last_modified','commit'])
prev=None
for r in rows:
    if r[1]!=prev: w.writerow(r); prev=r[1]
