import importlib.util,random,re,sys
s=importlib.util.spec_from_file_location('a','scripts/03_analyse.py');a=importlib.util.module_from_spec(s);s.loader.exec_module(a)
E=[q for q in a.rows if q['era']];P=[q for q in E if q['pub']]
random.seed(20261230); S=random.sample(P,15); W=sorted(P,key=lambda q:q['h'])
if sys.argv[1]=='read':
  for tag,L in (('RANDOM',S),('SHORTEST',W[:5]),('LONGEST',W[-5:])):
    for q in L: print(f"\n=== {tag} {q['id']} {q['impact']} {q['h']:.1f}h {len(q['body'].split())}w {q['title']}\n",re.sub(r'\s+',' ',q['body'])[:650])
if sys.argv[1]=='up':
  for q in E:
    m=re.search(r"(?i)third[- ]party|upstream|\bGCP\b|google|\bAWS\b|cloudflare|github|azure|docker ?hub|vendor|provider'?s|sub-?provider|hosting provider|customer.?specific|maven central|palo alto|login provider|auth0",q['title']+' '+q['body']+' '.join(u['body'] or '' for u in q['r']['incident_updates']))
    if m:
      t=q['body']; 
      rc=re.search(r'(?is)(root cause|RCA|cause)[^a-z]*(.{0,330})',t)
      print(q['id'],q['outcome'],q['impact'],q['title'][:90],'|',m.group(0),'|',re.sub(r'\s+',' ',(rc.group(2) if rc else t[:330])))
