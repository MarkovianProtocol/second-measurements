import json,csv,datetime as D,statistics as S,collections as C,random,os
from zoneinfo import ZoneInfo
PT=ZoneInfo('America/Los_Angeles')
p=lambda s:D.datetime.fromisoformat(s) if s else None
NOW=p('2026-12-30T12:00:00-08:00')
POL=p('2024-08-09T23:01:51+00:00')  # earliest readable Wayback capture
HOL=set(map(D.date.fromisoformat,'''2017-12-25 2018-01-01 2018-01-15 2018-02-19 2018-05-28 2018-07-04 2018-09-03 2018-10-08 2018-11-12 2018-11-22 2018-12-25
2019-01-01 2019-01-21 2019-02-18 2019-05-27 2019-07-04 2019-09-02 2019-10-14 2019-11-11 2019-11-28 2019-12-25
2020-01-01 2020-01-20 2020-02-17 2020-05-25 2020-07-03 2020-09-07 2020-10-12 2020-11-11 2020-11-26 2020-12-25
2021-01-01 2021-01-18 2021-02-15 2021-05-31 2021-06-18 2021-07-05 2021-09-06 2021-10-11 2021-11-11 2021-11-25 2021-12-24 2021-12-31
2022-01-17 2022-02-21 2022-05-30 2022-06-20 2022-07-04 2022-09-05 2022-10-10 2022-11-11 2022-11-24 2022-12-26
2023-01-02 2023-01-16 2023-02-20 2023-05-29 2023-06-19 2023-07-04 2023-09-04 2023-10-09 2023-11-10 2023-11-23 2023-12-25
2024-01-01 2024-01-15 2024-02-19 2024-05-27 2024-06-19 2024-07-04 2024-09-02 2024-10-14 2024-11-11 2024-11-28 2024-12-25
2025-01-01 2025-01-20 2025-02-17 2025-05-26 2025-06-19 2025-07-04 2025-09-01 2025-10-13 2025-11-11 2025-11-27 2025-12-25
2026-01-01 2026-01-19 2026-02-16 2026-05-25 2026-06-19 2026-07-03 2026-09-07 2026-10-12 2026-11-11 2026-11-26 2026-12-25'''.split()))
def bizdeadline(t,n=2):   # kind: end of the n-th business day (Pacific) after the resolution day
    d=t.astimezone(PT).date()
    while n:
        d+=D.timedelta(1)
        if d.weekday()<5 and d not in HOL: n-=1
    return D.datetime.combine(d,D.time(23,59,59),PT)
rows=[]
for i in json.load(open('raw/ids.json')):
    r=json.load(open(f'raw/inc/{i}.json'))
    if r['scheduled_for'] or r['impact']=='maintenance': continue
    us=r['incident_updates']; res=[u for u in us if u['status']=='resolved']
    shown=p(r['resolved_at']); typed=max([p(u['created_at']) for u in res],default=None)
    clock=max([x for x in (shown,typed) if x],default=None)
    pub=p(r['postmortem_published_at']); first=pub
    pm=r['postmortem_body'] or ''
    q=dict(id=i,impact=r['impact'],started=p(r['started_at']),created=p(r['created_at']),shown=shown,typed=typed,resolved=clock,pub=pub,
      edited=p(r['postmortem_body_last_updated_at']),title=r['name'],body=pm,ignored=r['postmortem_ignored'],r=r)
    q['h']=(pub-clock).total_seconds()/3600 if pub and clock else None
    q['h_shown']=(pub-shown).total_seconds()/3600 if pub and shown else None
    q['bd']=pub<=bizdeadline(clock) if pub else False
    q['open']=(not pub) and clock and (NOW-clock).total_seconds()<48*3600
    q['era']=clock>=POL if clock else False
    q['outcome']='never' if not pub else 'within_48h' if q['h']<=48 else 'late'
    rows.append(q)
if __name__=='__main__':
    def line(name,R):
        n=len(R)
        if not n: return
        w=[q['h'] for q in R if q['h'] is not None]
        f=lambda k:sum(1 for x in w if x<=k)
        k=f(48)
        print(f"{name:22} n={n:4} <=48h={k:4} ({k/n:.1%}) 72h={f(72)} ({f(72)/n:.1%}) 2bd={sum(q['bd'] for q in R)} ({sum(q['bd'] for q in R)/n:.1%}) 7d={f(168)} ({f(168)/n:.1%}) 14d={f(336)} 30d={f(720)} never={sum(q['pub'] is None for q in R)} median={S.median(w) if w else 0:.1f}h p90={sorted(w)[int(.9*len(w))] if w else 0:.0f}h max={max(w,default=0):.0f}h")
    E=[q for q in rows if q['era']]
    line('ALL',rows); line('PRE-POLICY',[q for q in rows if not q['era']]); line('POLICY ERA',E)
    for l in ('critical','major','minor','none'): line(l,[q for q in E if q['impact']==l])
    for l in ('critical','major','minor','none'): line('all '+l,[q for q in rows if q['impact']==l])
    k=lambda q:(q['resolved'].astimezone(PT).year,(q['resolved'].astimezone(PT).month+2)//3)
    for y in sorted({k(q) for q in rows if q['resolved']}): line(f'{y[0]}Q{y[1]}',[q for q in rows if q['resolved'] and k(q)==y])
    with open('rows.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow('id impact started resolved rca_published hours outcome title resolved_shown hours_from_shown rca_last_edited rca_words policy_era within_2_business_days'.split())
        z=lambda t:t.astimezone(D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if t else ''
        for q in rows: w.writerow([q['id'],q['impact'],z(q['started']),z(q['resolved']),z(q['pub']),f"{q['h']:.2f}" if q['h'] is not None else '',q['outcome'],q['title'],z(q['shown']),f"{q['h_shown']:.2f}" if q['h_shown'] is not None else '',z(q['edited']),len(q['body'].split()),q['era'],q['bd']])
