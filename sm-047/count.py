#!/usr/bin/env python3
"""SM-047: hours from "resolved" to published RCA for unplanned incidents on status.harness.io. Reads incidents.json; writes rows.csv, summary.json.
Start: the later of the displayed resolved time and the moment the resolved update was entered (kinder to Harness). Stop: postmortem_published_at."""
import csv,json,os,re,statistics as st,datetime as D
from zoneinfo import ZoneInfo
PT=ZoneInfo('America/Los_Angeles')
H=os.path.dirname(os.path.abspath(__file__));T=lambda s:D.datetime.fromisoformat(s)
d=json.load(open(os.path.join(H,'incidents.json')));SINCE=T('2024-08-09T00:00:00+00:00')   # first archived copy of the policy page with the sentence
rows=[]
for i in d['incidents']:
    if i['scheduled_for'] or i['impact']=='maintenance' or i['status'].startswith(('scheduled','completed','in_progress','verifying')): continue
    if not i['resolved_at']: print('unresolved',i['id'],i['status']);continue
    shown=T(i['resolved_at']);res=max([shown]+[T(u['created_at']) for u in i['updates'] if u['status']=='resolved'])
    if res<SINCE: continue
    p=T(i['postmortem_published_at']) if i['postmortem_published_at'] else None
    h=round((p-res).total_seconds()/3600,1) if p else None;hs=round((p-shown).total_seconds()/3600,1) if p else None
    rows.append(dict(id=i['id'],impact=i['impact'],resolved=res.isoformat(),resolved_shown=i['resolved_at'],rca_published=i['postmortem_published_at'] or '',hours=h,hours_from_shown=hs,words=i['postmortem_words'],placeholder=int(bool(p) and re.sub(r'\W','',i['postmortem_text_if_short']).lower() in('','na') and i['postmortem_words']<=2),outcome='never' if not p else 'in_time' if h<=48 else 'late',title=' '.join(i['name'].split())))
rows.sort(key=lambda r:r['resolved'])
w=csv.DictWriter(open(os.path.join(H,'rows.csv'),'w',newline=''),rows[0]);w.writeheader();w.writerows(rows)
def bd2(r):   # end of the second business day after the resolved day, Pacific, US federal holidays skipped
    HOL={'2024-09-02','2024-10-14','2024-11-11','2024-11-28','2024-12-25','2025-01-01','2025-01-20','2025-02-17','2025-05-26','2025-06-19','2025-07-04','2025-09-01','2025-10-13','2025-11-11','2025-11-27','2025-12-25','2026-01-01','2026-01-19','2026-02-16','2026-05-25','2026-06-19','2026-07-03','2026-09-07','2026-10-12','2026-11-11','2026-11-26','2026-12-25'}
    x=T(r['resolved']).astimezone(PT).date();n=0
    while n<2:
        x+=D.timedelta(1)
        if x.weekday()<5 and x.isoformat() not in HOL:n+=1
    return T(r['rca_published']).astimezone(PT).date()<=x
def t(R):
    h=sorted(r['hours'] for r in R if r['hours'] is not None);n=len(R);k=sum(x<=48 for x in h)
    return dict(incidents=n,published=len(h),never=n-len(h),within_48h=k,pct=round(100*k/n,1),within_72h=sum(x<=72 for x in h),within_2_business_days=sum(bd2(r) for r in R if r['rca_published']),within_7d=sum(x<=168 for x in h),over_30d=sum(x>720 for x in h),median_days=round(st.median(h)/24,1),longest_days=round(h[-1]/24,1))
Q=lambda r:r['resolved'][:4]+'Q'+str((int(r['resolved'][5:7])+2)//3)
S=dict(read_at=d['read_at'],all=t(rows),major_and_critical=t([r for r in rows if r['impact'] in('major','critical')]),by_impact={k:t([r for r in rows if r['impact']==k]) for k in('critical','major','minor','none')},
 displayed_resolved_time=sum(r['hours_from_shown'] is not None and r['hours_from_shown']<=48 for r in rows),placeholders=sum(r['placeholder'] for r in rows),by_quarter={q:t([r for r in rows if Q(r)==q]) for q in sorted(set(map(Q,rows)))},never=[(r['id'],r['impact'],r['resolved'][:10]) for r in rows if r['outcome']=='never'])
# Several allowances for Harness together. Both lists are hand judgements, from the second count and rechecked: cause outside Harness; cause already given in an ordinary status update.
OUTSIDE=set("""5lyw19gsxg7q 96kl099bnr4f th34d9m8qyc5 1jrlfkr6kdmq fy36fxq22bw6 51nvd88ny5b1 801lpfrvlvdk mq6ptvcp9wbm mgdj0vq2pjrz qn1ly7kxdsyq 9htysqbtmdtz 4hs1p48rk67m c75gh52pty5y 25cf7yrvvkws smc3xf407ssk 1s3ysy1t054n nzyvt1lz4rjk xq49gl7xjy7k 5x85fmtbr2cs kcn1mf7dylty wh5d0rjj4dkw nymqm377s82l hymy0pkyyply 743r4kg80xj7 5dmkszpp3xq6 2kz3bhyqq8kj""".split())
EXPLAINED=set("""tdv8q1ndlvvv qmcsckk4lc75 q8vt26b0rxmn jnwk2rylmz8m 03m40s71z26n qn1ly7kxdsyq 1jrlfkr6kdmq 96kl099bnr4f 9htysqbtmdtz plwqjzc7gdny 3gx4x5qgz28c h6pp9q8sv2m0 jmfpjjljc0n3 4lm5gvn5xs06 kcn1mf7dylty 801lpfrvlvdk kcklfvhypxhq""".split())
met=lambda r:bool(r['rca_published']) and (r['hours']<=48 or bd2(r)) or r['id'] in EXPLAINED
assert OUTSIDE|EXPLAINED<={r['id'] for r in rows}
def al(R): return dict(incidents=len(R),met=sum(map(met,R)),pct=round(100*sum(map(met,R))/len(R),1))
K=[r for r in rows if r['id'] not in OUTSIDE and r['impact']!='none'];S['with_allowances']=dict(all=al(K),major_and_critical=al([r for r in K if r['impact'] in('major','critical')]))
# incidents resolved within six hours of the previous one, merged
g=[];
for r in rows:
    if g and T(r['resolved'])-T(g[-1][-1]['resolved'])<=D.timedelta(hours=6): g[-1].append(r)
    else: g.append([r])
S['merged_within_6h']=dict(events=len(g),any_within_48h=sum(any(r['outcome']=='in_time' for r in e) for e in g),all_within_48h=sum(all(r['outcome']=='in_time' for r in e) for e in g))
S['by_year']={y:t([r for r in rows if r['resolved'][:4]==y]) for y in('2024','2025','2026')}
json.dump(S,open(os.path.join(H,'summary.json'),'w'),indent=1)
print(S['all']);print(S['major_and_critical']);print({k:(v['within_48h'],v['incidents']) for k,v in S['by_quarter'].items()},S['displayed_resolved_time'],S['placeholders'],S['never'])
print(S['with_allowances'],S['merged_within_6h'],{y:(v['within_48h'],v['incidents'],v['median_days']) for y,v in S['by_year'].items()})
