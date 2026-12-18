"""Business days from the filer's own 'date of event' to the filing date, initial Schedule 13D. Rule 13d-1(a),(e),(f),(g): 5 business days;
13d-1(i)(2): business day = not Sat, Sun or a federal holiday; we also skip the three days EDGAR was closed by executive order. Filing date = EDGAR's (form index), which already rolls filings after 10 pm ET.
From the published folder: unzip data/primary_docs.zip -d raw, then python3 count.py (fetch.py re-downloads everything instead)."""
import json,os,re,datetime as dt,statistics as st,collections,csv,html
def _nth(y,m,wd,n):   # n-th weekday (0=Mon) of a month; n=-1 for the last
    import calendar
    days=[d for d in range(1,calendar.monthrange(y,m)[1]+1) if dt.date(y,m,d).weekday()==wd]
    return dt.date(y,m,days[n] if n<0 else days[n-1])
def _obs(d): return d-dt.timedelta(1) if d.weekday()==5 else d+dt.timedelta(1) if d.weekday()==6 else d
def federal_holidays(y):   # 5 U.S.C. 6103, with the Saturday/Sunday observance rule
    h={_obs(dt.date(y,1,1)),_nth(y,1,0,3),_nth(y,2,0,3),_nth(y,5,0,-1),_obs(dt.date(y,7,4)),_nth(y,9,0,1),_nth(y,10,0,2),
       _obs(dt.date(y,11,11)),_nth(y,11,3,4),_obs(dt.date(y,12,25))}
    if y>=2021: h.add(_obs(dt.date(y,6,19)))   # Juneteenth from 2021
    return h
# Days EDGAR was closed by executive order and the SEC said would be treated as federal holidays for filing purposes (notices in src/).
# Earlier closures of that kind (before 2024) are not included; they touch only the 20 dates of event before 2024, all late by years.
EDGAR_CLOSED={dt.date(2024,12,24),dt.date(2025,1,9),dt.date(2025,12,24),dt.date(2025,12,26)}
HOL=set().union(*(federal_holidays(y) for y in range(2014,dt.date.today().year+2)))|EDGAR_CLOSED
def bd(a,b):
    if b<a: return -1
    c=0
    while a<b:
        a+=dt.timedelta(1); c+= a.weekday()<5 and a not in HOL
    return c
g=lambda t,x:(lambda m: html.unescape(m.group(1).strip()) if m else '')(re.search(rf'<(?:\w+:)?{t}[^>]*>([^<]*)<',x))
rows=[];miss=0;noev=0
for r in json.load(open('filings.json')):
    p='raw/'+r['acc']+'.xml'
    if not os.path.exists(p): miss+=1; continue
    x=open(p,encoding='utf-8',errors='ignore').read(); e=g('dateOfEvent',x)
    m=re.match(r'(\d\d?)/(\d\d?)/(\d{4})',e)   # some covers don't zero-pad (11/3/2025)
    if not m: noev+=1; continue
    ev=dt.date(int(m[3]),int(m[1]),int(m[2])); f=r['filed'].replace('-',''); fd=dt.date(int(f[:4]),int(f[4:6]),int(f[6:]))
    pc=[float(q) for q in re.findall(r'<(?:\w+:)?percentOfClass>([\d.]+)<',x)]
    rows.append(dict(acc=r['acc'],filed=fd,event=ev,bd=bd(ev,fd),prev=g('previouslyFiledFlag',x),issuer=g('issuerName',x),filer=g('reportingPersonName',x),pct=max(pc or [0]),types=','.join(sorted(set(re.findall(r'<(?:\w+:)?typeOfReportingPerson>(\w+)<',x)))),cik=r['ciks'][0],filer_cik=(g('reportingPersonCIK',x) or g('cik',x)).lstrip('0'),issuer_cik=g('issuerCIK',x).lstrip('0')))
rows.sort(key=lambda r:r['acc'])
with open('rows.csv','w',newline='') as o: w=csv.DictWriter(o,rows[0]); w.writeheader(); w.writerows(rows)
def line(k,v):
    n=len(v)
    if n: print(f"{k:28} n {n:5} late {sum(r['bd']>5 for r in v):4} {100*sum(r['bd']>5 for r in v)/n:5.1f}% | >10bd {sum(r['bd']>10 for r in v)} >30bd {sum(r['bd']>30 for r in v)} >250bd {sum(r['bd']>250 for r in v)} | neg {sum(r['bd']<0 for r in v)} med {st.median(r['bd'] for r in v)}")
if __name__=='__main__':
    print('missing xml',miss,'no event date',noev); line('all',rows)
    for y in (2025,2026):
        for q in range(1,5): line(f'{y} Q{q}',[r for r in rows if r['filed'].year==y and (r['filed'].month+2)//3==q])
    for f in ('true','false','Y','N',''): line('prev13G='+f,[r for r in rows if r['prev']==f])
    line('only individuals (IN)',[r for r in rows if r['types']=='IN']); line('has adviser (IA)',[r for r in rows if 'IA' in r['types'].split(',')]); line('others',[r for r in rows if r['types']!='IN' and 'IA' not in r['types'].split(',')])
    print('day histogram',sorted(collections.Counter(min(r['bd'],16) for r in rows).items()))

# ---- headline population (hand rules, 17 Dec 2026) ----
BOGUS={'0001652795-26-000005':'Link Co claims 10% of Phillips 66 "through LMZ & Berkshire Hathaway Co"',
       '0001652795-26-000006':'Link Co claims 10% of Kraft Heinz the same way'}
def headline(rows):
    return [r for r in rows if r['pct']>5 and r['acc'] not in BOGUS]
if __name__=='__main__':
    H=headline(rows); L=[r for r in H if r['bd']>5]; pct=lambda a,b: round(100*a/b,1)
    def share(v,f=lambda r:r['bd']>5): return [sum(map(f,v)),len(v),pct(sum(map(f,v)),len(v))]
    D={};[D.setdefault((r['issuer_cik'] or r['issuer'].lower().strip(' .,'),r['event']),r) for r in sorted(H,key=lambda r:r['bd'])]; D=list(D.values())
    def due10(e):   # old rule: ten calendar days, rolled forward past a weekend or holiday (SEC filing-date convention)
        d=e+dt.timedelta(10)
        while d.weekday()>=5 or d in HOL: d+=dt.timedelta(1)
        return d
    cal=lambda r:r['filed']>due10(r['event'])
    S={'read':'2026-12-17','filings_in_index':len(json.load(open('filings.json'))),'with_event_date':len(rows),'excluded_5pct_or_less':sum(r['pct']<=5 for r in rows),'excluded_bogus':BOGUS,
       'headline_late':share(H),'over_10bd':share(H,lambda r:r['bd']>10),'over_30bd':share(H,lambda r:r['bd']>30),'over_250bd':share(H,lambda r:r['bd']>250),
       'on_time_exactly_day5':sum(r['bd']==5 for r in H),'median_bd_late_ones':st.median(r['bd'] for r in L),
       'one_per_issuer_event':share(D),'two_day_grace':share(H,lambda r:r['bd']>7),'old_10_calendar_day_rule':share(H,cal),'without_over_250bd':share([r for r in H if r['bd']<=250]),
       'by_quarter':{f'{y}Q{q}':share([r for r in H if r['filed'].year==y and (r['filed'].month+2)//3==q]) for y in (2025,2026) for q in (1,2,3,4)},
       'switch_from_13G':share([r for r in H if r['prev']=='true']),'not_switch':share([r for r in H if r['prev']!='true']),
       'individuals_only':share([r for r in H if r['types']=='IN']),'with_registered_adviser':share([r for r in H if 'IA' in r['types'].split(',')]),
       'everyone_else':share([r for r in H if r['types']!='IN' and 'IA' not in r['types'].split(',')]),
       'negative_gap':[r['acc'] for r in H if r['bd']<0]}
    S['bands']={'0-5':sum(0<=r['bd']<=5 for r in H),'day5':sum(r['bd']==5 for r in H),'6-10':sum(6<=r['bd']<=10 for r in H),'11-30':sum(11<=r['bd']<=30 for r in H),'31-250':sum(31<=r['bd']<=250 for r in H),'over250':sum(r['bd']>250 for r in H),'negative':sum(r['bd']<0 for r in H)}
    S['at_least_18bd_like_MCB']=sum(r['bd']>=18 for r in H); S['at_least_17bd']=sum(r['bd']>=17 for r in H)   # SEC order 34-105364: event 7 May 2024, filed 3 Jun 2024 = day 18 by this count
    S['MCB_check']=bd(dt.date(2024,5,7),dt.date(2024,6,3))
    S['late_filers']=len({r['filer_cik'] or r['filer'].lower() for r in L}); S['late_issuers']=len({r['issuer_cik'] or r['issuer'].lower() for r in L})
    S['event_before_2024-02-05']=[sum(r['event']<dt.date(2024,2,5) for r in H),sum(r['event']<dt.date(2024,2,5) and r['bd']>5 for r in H)]
    SELF=re.compile(r'(being |was |is )?filed late|late filing|filed after the applicable (filing )?deadline|failed to timely|failure to timely file|not timely filed|inadvertent(ly)? (failed|failure|administrative|error|oversight)|administrative (error|oversight)',re.I)
    sl=[r['acc'] for r in L if SELF.search(html.unescape(open('raw/'+r['acc']+'.xml',encoding='utf-8',errors='ignore').read()))]
    S['self_described_late']=sl   # 9, each read by hand 17 Dec 2026
    # ---- any deadline that could apply (skeptic gate 17 Dec): an event within 10 days of the issuer's Section 12 registration may
    # fall under 13d-1(d) (holder before registration: Schedule 13G within 45 days after the quarter ends). Such a filing counts late
    # only if it also missed that date. registrations.json comes from registration.py (EDGAR submissions history).
    REG=json.load(open('registrations.json'))
    def q45(e):
        qe=dt.date(e.year+(e.month>9),((e.month-1)//3*3+3)%12+1,1)-dt.timedelta(1); d=qe+dt.timedelta(45)
        while d.weekday()>=5 or d in HOL: d+=dt.timedelta(1)
        return d
    for r in H:
        s12=[dt.date.fromisoformat(x) for x in REG.get(r['issuer_cik'],{}).get('section12',[])]
        r['regwin']=any(abs((x-r['event']).days)<=10 for x in s12); r['noreg']=not s12
        r['late_any']=r['bd']>5 and not (r['regwin'] and r['filed']<=q45(r['event']))
    A=[r for r in H if r['late_any']]
    S['any_rule_late']=share(H,lambda r:r['late_any'])
    S['regwin']={'filings':sum(r['regwin'] for r in H),'late_5day':sum(r['regwin'] and r['bd']>5 for r in H),'inside_13G_window':sum(r['regwin'] and r['bd']>5 and not r['late_any'] for r in H)}
    S['any_rule_days_late']={'1-5':sum(r['late_any'] and r['bd']<=10 for r in H),'6-30':sum(r['late_any'] and 11<=r['bd']<=35 for r in H),'over30':sum(r['late_any'] and r['bd']>35 for r in H),'over250':sum(r['late_any'] and r['bd']>255 for r in H)}
    S['strict_days_late']={'1-5':sum(6<=r['bd']<=10 for r in H),'6-30':sum(11<=r['bd']<=35 for r in H),'over30':sum(r['bd']>35 for r in H),'over250':sum(r['bd']>255 for r in H)}
    S['any_rule_drop_no_registration_on_file']=share([r for r in H if not r['noreg']],lambda r:r['late_any'])
    S['no_registration_on_file']=[sum(r['noreg'] for r in H),sum(r['noreg'] and r['late_any'] for r in H)]
    fund=[r for r in H if (REG.get(r['issuer_cik'],{}).get('sic') or '')=='']
    S['issuer_without_sic_mostly_funds']=share(fund,lambda r:r['late_any']); S['any_rule_without_those']=share([r for r in H if r not in fund],lambda r:r['late_any'])
    for k,f in (('individuals_only',lambda r:r['types']=='IN'),('with_registered_adviser',lambda r:'IA' in r['types'].split(',')),('everyone_else',lambda r:r['types']!='IN' and 'IA' not in r['types'].split(','))): S['any_rule_'+k]=share([r for r in H if f(r)],lambda r:r['late_any'])
    S['any_rule_by_quarter']={f'{y}Q{q}':share([r for r in H if r['filed'].year==y and (r['filed'].month+2)//3==q],lambda r:r['late_any']) for y in (2025,2026) for q in (1,2,3,4)}
    S['any_rule_at_least_18bd']=sum(r['late_any'] and r['bd']>=18 for r in H)
    S['any_rule_late_filers']=len({r['filer_cik'] or r['filer'].lower() for r in A}); S['any_rule_late_issuers']=len({r['issuer_cik'] or r['issuer'].lower() for r in A})
    S['any_rule_self_described']=len([a for a in sl if a in {r['acc'] for r in A}])
    S['any_rule_one_per_issuer_event']=share(D,lambda r:r.get('late_any',False))
    with open('rows_flagged.csv','w',newline='') as o:
        w=csv.writer(o); w.writerow(['acc','filed','event','business_days_after_event','late_5day','near_registration','late_any_rule','pct','types','filer','issuer'])
        for r in H: w.writerow([r['acc'],r['filed'],r['event'],r['bd'],r['bd']>5,r['regwin'],r['late_any'],r['pct'],r['types'],r['filer'],r['issuer']])
    json.dump(S,open('summary.json','w'),indent=1,default=str); print(json.dumps(S,indent=1,default=str))
