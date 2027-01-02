import json,csv,collections
C=collections.Counter; R={}
for l in open('raw.jsonl'): r=json.loads(l); R[r['name']]=r
rows={r['name']:r for r in csv.DictReader(open('rows.csv'))}; P=[json.loads(l) for l in open('pom.jsonl')]
o=C(); cl=collections.defaultdict(C)
for p in P:
    t,n,v=p['k']
    if t=='old':
        k='pom %s'%p['status'] if p['status']!=200 else 'core not in own dependencies (parent POM)' if not p['core'] else '/'.join(sorted({(c[1] or 'no scope')+(' optional' if c[2]=='true' else '') for c in p['core']}))
        o[k]+=1; cl[k][rows[n]['class']]+=1
print('DIRECT old releases, declaration in the POM'); [print('  ',k,v,dict(cl[k])) for k,v in o.most_common()]
print('REMOVED')
for p in P:
    t,n,v=p['k']
    if t=='removed':
        g=next(g for g in R[n]['new'] if g['v']==v); print('  ',n,v,'graph nodes',g['n'],'pom',p['status'],'live deps',p['live'],'core',p['core'],'other log4j',g['logs'])
S=[p for p in P if p['k'][0]=='single']; print('single-node NOT_EXPOSED',len(S),C(p['status'] for p in S),'with live deps',sum(p['live']>0 for p in S),'with core',[(p['k'][1:],p['core'],p['live']) for p in S if p['core']])
print([ (p['k'][1],p['live'],p['packaging']) for p in S if p['live']][:40])
