#!/usr/bin/env python3
"""Every incident on status.harness.io from its history pages, with the public per-incident JSON. Keeps only the fields the count needs plus the report text length."""
import json,re,time,urllib.request,concurrent.futures as F
UA={'User-Agent':'second-measurements/1.0'};B='https://status.harness.io'
def get(u):
    for t in range(4):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40).read().decode()
        except Exception as e:x=e;time.sleep(2*t+1)
    raise x
ids=[]
for p in range(1,12):
    h=get(f'{B}/history?page={p}');n=set(re.findall(r'&quot;code&quot;:&quot;([a-z0-9]{12})&quot;|/incidents/([a-z0-9]{12})',h));n={a or b for a,b in n};ids+=[i for i in sorted(n) if i not in ids];print(p,len(n),flush=True);time.sleep(.5)
def one(i):
    for t in range(5):
        x=get(f'{B}/incidents/{i}.json')
        try:j=json.loads(x);break
        except ValueError:time.sleep(4+4*t)
    else:print('NOT JSON',i,x[:80].replace('\n',' '));return None
    j=j.get('incident',j);U=j.get('incident_updates') or []
    b=j.get('postmortem_body') or ''
    return dict(id=i,name=j.get('name'),impact=j.get('impact'),status=j.get('status'),created_at=j.get('created_at'),started_at=j.get('started_at'),resolved_at=j.get('resolved_at'),scheduled_for=j.get('scheduled_for'),
        postmortem_published_at=j.get('postmortem_published_at'),postmortem_words=len(re.findall(r'\w+',b)),postmortem_text_if_short=b if len(b)<25 else '',updates=[{k:u.get(k) for k in('status','created_at','display_at')} for u in U])
with F.ThreadPoolExecutor(3) as x:R=[r for r in x.map(one,ids) if r]
json.dump(dict(read_at=time.strftime('%FT%TZ',time.gmtime()),incidents=R),open('incidents.json','w'),indent=0);print(len(R))
