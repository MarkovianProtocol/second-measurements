import json,csv,collections,re
from common import *
R={}
for l in open('raw.jsonl'):
    r=json.loads(l); R[r['name']]=r
names=open('sample_2000.txt').read().split(); C=collections.Counter; rows=[]; x=C(); ex=collections.defaultdict(list)
def note(k,*a): x[k]+=1; ex[k].append(' '.join(map(str,a)))
from common import ok
def aff(g):
    a=[affected(c[0]) for c in g['core']]
    return None if None in a else any(a)
def cv(g): return '|'.join(c[0] for c in g['core'])
def out(g): return 'REMOVED' if not g['core'] else 'STILL' if aff(g) else 'UPDATED'
for n in names:
    r=R.get(n)
    if not r: rows.append([n,'MISSING']+['']*6+['not collected']); continue
    if r['status']!=200: rows.append([n,'UNRESOLVABLE']+['']*6+['package lookup %s %s'%(r['status'],r['msg'])]); continue
    if r['returned_name']!=n: note('name returned differs',n,r['returned_name'])
    V=r['versions']; dated=[v for v in V if v[1]]
    if len(dated)<len(V): note('package has undated versions',n,len(V)-len(dated),'of',len(V))
    for v in dated:
        if v[1]<'2003' or v[1]>'2027-01-02': note('odd date',n,*v)
        if stable(v[0]) and re.search(r'(?<![a-z])(pre|ea|dev|test|incubating|a\d+|b\d+|m|pr\d*|canary|experimental)(?![a-z0-9])',v[0],re.I): note('kept as stable, near miss',n,v[0])
    rel='yes' if any(v[1]>='2021-12-19' for v in dated) else 'no'
    st=sorted([v for v in dated if stable(v[0])],key=lambda v:(v[1],vkey(v[0])),reverse=True)
    pre=[v for v in st if v[1]<DISC]; post=[v for v in st if v[1]>=DISC]
    date=dict(map(tuple,V))
    if not pre:
        why='no dated version' if not dated else 'first release on/after disclosure' if min(v[1] for v in dated)>=DISC else 'only pre-releases before disclosure'
        rows.append([n,'NO_STABLE_BEFORE','','','','',rel,'',why]); continue
    g=r['old'][0]; assert g['v']==pre[0][0]
    if len(pre)>1 and pre[0][1]==pre[1][1]: note('tie on newest pre-disclosure date',n,pre[0],pre[1])
    if vkey(pre[0][0])<max(vkey(v[0]) for v in pre): note('newest by date is not highest version (old)',n,pre[0][0])
    if not ok(g):
        h=r['old'][-1]; fb='older '+h['v']+' has core '+(cv(h) or 'none') if ok(h) else 'no graph in newest %d'%len(r['old'])
        note('old graph missing',n,g['v'],fb,'-> would be exposed' if ok(h) and h['core'] and aff(h) else '')
        rows.append([n,'UNRESOLVABLE',g['v'],'','','',rel,'','no dependency graph for old release (%s); %s'%(g.get('msg',g.get('n')),fb)]); continue
    if len(g['core'])>1: note('several log4j-core nodes',n,g['v'],g['core'])
    if aff(g) is None: note('unreadable log4j version',n,g['core'])
    for c in g['core']:
        if not re.fullmatch(r'\d+(\.\d+)+(-(beta|rc|alpha)\d+)?',c[0]): note('non-standard log4j-core version',n,g['v'],c)
    rl='|'.join(sorted({c[1] for c in g['core']}))
    if not aff(g):
        if g['error'] or g['node_errors']: note('non-exposed but old graph has errors',n,g['v'],g['error'],g['node_errors'][:1])
        if g['n']==1: note('non-exposed, old graph is a single node',n,g['v'])
        rows.append([n,'NOT_EXPOSED',g['v'],cv(g),'','',rel,rl,'log4j-core present, not affected' if g['core'] else 'no log4j-core in old release']); continue
    if g['error'] or g['node_errors']: note('exposed, old graph has errors',n,g['v'])
    skipped=[h for h in r['new'] if not ok(h)]; got=[h for h in r['new'] if ok(h)]
    if got:
        h=got[0]; why='new release'
        if skipped: note('newer releases without graph skipped',n,len(skipped),'used',h['v'],date[h['v']],'newest',post[0]); why+='; skipped %d newer without graph'%len(skipped)
        if h['error'] or h['node_errors']: note('outcome graph has errors: '+out(h),n,h['v'],h['error'],h['node_errors'][:1])
        if h['n']==1: note('outcome graph is a single node',n,h['v'],out(h))
        if len(h['core'])>1: note('several log4j-core nodes',n,h['v'],h['core'])
        for c in h['core']:
            if not re.fullmatch(r'\d+(\.\d+)+(-(beta|rc|alpha)\d+)?',c[0]): note('non-standard log4j-core version',n,h['v'],c)
        if vkey(h['v'])<max(vkey(v[0]) for v in post): note('outcome release is not highest version: '+out(h),n,h['v'],cv(h))
    elif post: h=g; why='post-disclosure stable releases but none with a graph; old release used'; note('post releases, none with graph',n,len(post))
    else: h=g; why='no stable release since disclosure; old release used'; x['no stable release since disclosure']+=1
    rows.append([n,out(h),g['v'],cv(g),h['v'],cv(h),rel,rl,why])
    note('basis '+why.split(';')[0]+' '+out(h))
with open('rows.csv','w') as f:
    w=csv.writer(f); w.writerow('name class old_version old_log4j new_version new_log4j released_after_20211218 relation reason'.split()); w.writerows(rows)
c=C(r[1] for r in rows); print(len(rows),c)
for k,v in C((r[1],r[8].split('; older')[0].split('; skipped')[0].split('; no graph')[0]) for r in rows).most_common(): print(v,k)
E=[r for r in rows if r[1] in('STILL','UPDATED','REMOVED')]; t=len(E)
if t:
    print('exposed',t,'STILL %.2f%%'%(100*c['STILL']/t))
    for nm,F in [('released after',[r for r in E if r[6]=='yes']),('not after',[r for r in E if r[6]=='no']),('DIRECT',[r for r in E if r[7]=='DIRECT']),('INDIRECT',[r for r in E if r[7]=='INDIRECT'])]:
        d=C(r[1] for r in F); print(nm,len(F),dict(d),'fixed %.2f%%'%(100*(d['UPDATED']+d['REMOVED'])/max(1,len(F))))
    print('relations',C(r[7] for r in E))
    print('STILL new versions',C(r[5] for r in E if r[1]=='STILL').most_common(40))
    print('boundary 2021-12-18 itself is only date after', [r[0] for r in E if r[6]=='no' and any((v[1] or '')>='2021-12-18' for v in R[r[0]]['versions'])])
print()
for k,v in sorted(x.items()): print('##',k,v); [print('    ',e) for e in ex[k][:12] if e]
