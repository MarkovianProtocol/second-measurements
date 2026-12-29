import json,re,glob,os,bisect,datetime as D
P=lambda s:D.datetime.fromisoformat(s.replace('Z','+00:00')[:19]+'+00:00') if s.endswith('Z') or '+' not in s[19:] and '-' not in s[19:] else D.datetime.fromisoformat(s).astimezone(D.timezone.utc)
L="node python ruby php go rust elixir openjdk".split()
tags=[];
for f in glob.glob('raw/hub/*.jsonl'):
    l=os.path.basename(f)[:-6]
    if l.startswith('node_'):continue
    for x in open(f):
        r=json.loads(x);tags.append((r['id'],P(r['tag_last_pushed'][:19]+'Z'),l,r['name']))
tags.sort()
ub={};m=None
for t in reversed(tags):
    m=t[1] if m is None else min(m,t[1]);ub[t[0]]=m
tight=[(t[0],t[1]) for t in tags if ub[t[0]]==t[1]]
ti=[t[0] for t in tight]
def interp(i):
    k=bisect.bisect_right(ti,i)-1
    if k<0 or k+1>=len(ti):return None,None,None
    a,b=tight[k],tight[k+1]
    if a[0]==i:return a[1],a[1],a[1]
    return a[1]+(b[1]-a[1])*((i-a[0])/(b[0]-a[0])),a[1],b[1]
hub={}
for i,p,l,n in tags:
    if l not in L:continue
    m=re.fullmatch(r'(\d+\.\d+(?:\.\d+)?)(-erlang-[\d.]+)?',n)
    if m:
        v=m[1]
        if (l,v) not in hub or i<hub[l,v]['id']:hub[l,v]={'id':i,'tag':n,'push':p,'ub':ub[i],'est':interp(i)[0],'prev':interp(i)[1]}
builds={}
for l in L:
    c=None
    for x in open(f'raw/git/{l}.builds.txt'):
        x=x.rstrip('\n')
        if x.startswith('C\t'):_,h,t,s=x.split('\t',3);c=(h,P(t),s)
        else:
            for v in re.findall(r'-t cimg/%s:(\d+\.\d+(?:\.\d+)?)(?:-erlang-[\d.]+)? '%l,x):builds.setdefault((l,v),[]).append(c) if c not in builds.get((l,v),[]) else None
checks={}
for x in open('raw/git/checks.tsv'):
    f=x.rstrip('\n').split('\t')
    if f[2]=='main-wf':checks.setdefault(f[1],[]).append(f[3:])
if __name__=='__main__':
    for (l,v),h in sorted(hub.items(),key=lambda x:(x[0][0],x[1]['id'])):
        if h['push']<P('2024-12-20T00:00:00Z'):continue
        b=builds.get((l,v),[]);f='%m-%d %H:%M'
        c=b[0] if b else None
        d=(h['est']-c[1]).total_seconds()/3600 if c and h['est'] else None
        flag='' if d is not None and -0.5<d<6 else '  <<<<'
        print(l,v,'push',h['push'].strftime('%y-'+f),'ub',h['ub'].strftime('%y-'+f),'est',h['est'] and h['est'].strftime('%y-'+f),'commit',c and c[1].strftime('%y-'+f),'d=%s'%(None if d is None else round(d,2)),[k[0] for k in checks.get(c[0],[])] if c else '',flag)
