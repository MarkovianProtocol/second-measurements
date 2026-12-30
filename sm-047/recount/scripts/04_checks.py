import importlib.util,sys,collections as C
s=importlib.util.spec_from_file_location('a','scripts/03_analyse.py');a=importlib.util.module_from_spec(s);s.loader.exec_module(a)
R=a.rows;E=[q for q in R if q['era']]
print('first/last',min(q['started'] for q in R),max(q['started'] for q in R), 'policy era n',len(E))
print('unresolved',[(q['id'],q['title']) for q in R if not q['resolved']])
print('ignored flag',C.Counter((q['era'],q['ignored'],bool(q['pub'])) for q in R)); print('body no pub',[(q['id'],len(q['body'])) for q in R if q['body'] and not q['pub']])
print('n resolved updates',C.Counter(sum(u['status']=='resolved' for u in q['r']['incident_updates']) for q in R))
print('statuses',C.Counter(u['status'] for q in R for u in q['r']['incident_updates']))
print('backdated resolved (typed>shown by >1h)',len([q for q in E if q['typed'] and q['shown'] and (q['typed']-q['shown']).total_seconds()>3600]))
sh=sum(1 for q in E if q['h_shown'] is not None and q['h_shown']<=48);print('era <=48h on displayed resolved time',sh,len(E))
print('negative waits',[(q['id'],round(q['h'],1)) for q in R if q['h'] is not None and q['h']<0])
print('republish: last edit >1h after publish',sum((q['edited']-q['pub']).total_seconds()>3600 for q in E if q['pub'] and q['edited']),'edited before pub>1h',sum((q['pub']-q['edited']).total_seconds()>3600 for q in E if q['pub'] and q['edited']))
print('late in 48h by last edit',sum((q['edited']-q['resolved']).total_seconds()<=48*3600 for q in E if q['pub'] and q['edited']))
print('monitoring clock <=48', sum(1 for q in E if q['pub'] and a.p(q['r']['monitoring_at']) and (q['pub']-min(a.p(q['r']['monitoring_at']),q['resolved'])).total_seconds()<=48*3600))
print('\nNEVER'); 
for q in R:
  if not q['pub']: print(q['era'],q['id'],q['impact'],str(q['resolved'])[:16],q['title'],'|| last:',(q['r']['incident_updates'][0]['body'] or '')[:250].replace('\n',' '))
W=sorted([q for q in E if q['pub']],key=lambda q:-q['h'])
print('\nLONGEST')
for q in W[:20]: print(q['id'],q['impact'],str(q['started'])[:16],str(q['resolved'])[:16],str(q['pub'])[:16],round(q['h']/24,1),'d',len(q['body'].split()),q['title'])
print('\nLONGEST major/critical')
for q in [q for q in W if q['impact'] in('major','critical')][:15]: print(q['id'],q['impact'],str(q['resolved'])[:16],round(q['h']/24,1),'d',len(q['body'].split()),q['title'])
print('\nEARLIER POSTS mention root cause in non-postmortem update, late/never')
import re
for q in E:
  if q['outcome']!='within_48h':
    for u in q['r']['incident_updates']:
      if u['status']!='postmortem' and re.search(r'(?i)root[- ]cause|\bRCA\b|due to|caused by',u['body'] or ''): print(q['id'],q['outcome'],u['status'],u['created_at'][:16],(u['body'] or '')[:300].replace('\n',' '))
print('\nshort bodies'); 
for q in sorted([q for q in E if q['pub']],key=lambda q:len(q['body']))[:25]: print(q['id'],len(q['body'].split()),repr(q['body'][:260]))
print('\n3rd party');
for q in E:
  if re.search(r'(?i)third[- ]party|upstream|GCP|google cloud|AWS|cloudflare|github|gitlab|azure|docker ?hub|vendor',q['title']): print(q['id'],q['outcome'],q['impact'],q['title'])
