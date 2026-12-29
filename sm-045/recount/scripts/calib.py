import json,glob,os,datetime as D
T=[]
for f in glob.glob('raw/hub/*.jsonl'):
    l=os.path.basename(f)[:-6]
    if l in('node_pages','node_names'):continue
    for x in open(f):
        r=json.loads(x);T.append((r['id'],r['tag_last_pushed'][:19],l,r['name']))
T.sort();print(len(T))
# suffix min of push time gives an upper bound for creation time of each id
m='9';ub={}
for t in reversed(T):
    m=min(m,t[1]);ub[t[0]]=m
tight=[t for t in T if ub[t[0]]==t[1]]
print('records', len(tight))
r=[t for t in tight if t[1]>'2024-12'];print(len(r))
g=[(D.datetime.fromisoformat(b[1])-D.datetime.fromisoformat(a[1])).total_seconds()/3600 for a,b in zip(r,r[1:])]
g.sort();print('gap h med/max',g[len(g)//2],g[-5:])
for t in r[::max(1,len(r)//25)]:print(t)
