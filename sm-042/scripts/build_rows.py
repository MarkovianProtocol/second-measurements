# usage: python3 -I build_rows.py data_dir out_dir
import csv,sys,re,json,datetime as dt,collections,os
D,O=sys.argv[1],sys.argv[2]
TODAY=dt.date(2026,12,24)
ob=list(csv.DictReader(open(os.path.join(D,'ob_decisions.csv'))))
seen={}
for x in ob:
    k=x['url'] or x['ob_id']
    if x['header_date'] and k not in seen: seen[k]=x
ob=[x for x in seen.values() if x['header_date']>='2023-12-01']
tr={r['slug']:r for r in csv.DictReader(open(os.path.join(D,'tracker_cases.csv')))}
fs={r['slug']:r for r in csv.DictReader(open(os.path.join(D,'wb_firstseen.csv')))}
# decisions confirmed (by reading the page) to issue no new recommendations
NO_NEW={'fb-57spp63y','bun-fu50knak','fb-q8wg6571','bun-zhslvjo2','bun-fqfvj43o'}
def toks(s): return set(re.findall(r'[a-z0-9]+',s.lower().replace('’','').replace("'",'')))-{'the','a','of','in','on','to','for','with','and','that','using','based','posts','post','bundle','case','cases','pao'}
MANUAL={'fb-lxnfad5f':'vigilante-violence-in-haiti','pao-lopp03uk':'shaheed-pao','pao-007g5zuv':'community-notes-pao',
        'bun-ij9kg9e9':'australian-electoral-commission-bundle','fb-14uy7pvn':"sudan's-rapid-support-forces",
        'fb-uk2rus24':'polish-post-targeting-trans-people','ig-6bz783wq':'iranian-woman-confronted-on-street-case',
        'bun-63gbjx9k':'puppies-seemingly-for-sale','fb-ouuwkhko':'Homophobic-Violence-West-Africa'}
# Meta H2 2025 report: '326 recommendations Meta has responded to as of December 31, 2025'
# = 317 tracker rows dated <= 2025-12-31 + 9 undated 2021-23 rows (summary.json reconciliation).
# A case due on/before 31 Dec 2025 but dated after it is therefore outside Meta's own count.
H2_CUTOFF=dt.date(2025,12,31)
def bdays(a,b):
    n=0; d=a
    while d<b:
        d+=dt.timedelta(1)
        if d.weekday()<5: n+=1
    return n
# --- US federal holidays (5 U.S.C. 6103), with Sat->Fri / Sun->Mon observed days
def _nth(y,m,wd,n):
    d=dt.date(y,m,1); d+=dt.timedelta((wd-d.weekday())%7); return d+dt.timedelta(7*(n-1))
def _last(y,m,wd):
    d=dt.date(y,m+1,1)-dt.timedelta(1); return d-dt.timedelta((d.weekday()-wd)%7)
def _obs(d): return d-dt.timedelta(1) if d.weekday()==5 else (d+dt.timedelta(1) if d.weekday()==6 else d)
def us_holidays(y):
    return {_obs(dt.date(y,1,1)),_nth(y,1,0,3),_nth(y,2,0,3),_last(y,5,0),_obs(dt.date(y,6,19)),_obs(dt.date(y,7,4)),
            _nth(y,9,0,1),_nth(y,10,0,2),_obs(dt.date(y,11,11)),_nth(y,11,3,4),_obs(dt.date(y,12,25))}
HOL=set().union(*(us_holidays(y) for y in range(2023,2029)))
def next_working(d, yearend=False):
    # yearend=True also skips 24 Dec - 1 Jan (a company year-end break; Meta-favourable, not a federal rule)
    while d.weekday()>=5 or d in HOL or (yearend and ((d.month==12 and d.day>=24) or (d.month==1 and d.day==1))):
        d+=dt.timedelta(1)
    return d
rows=[]; used=set()
for x in sorted(ob,key=lambda x:x['header_date']):
    oid=x['url'].rstrip('/').split('/')[-1] or x['ob_id']
    nrec=int(x['n_impl_clauses'])
    if oid in NO_NEW: nrec=0
    if oid=='fb-o65b8pn7': nrec=1  # page has 1 new rec + 1 reiterated (both carry an 'implemented when' clause)
    if nrec==0 and oid not in MANUAL: continue
    slug=MANUAL.get(oid)
    if not slug:
        best=max(tr, key=lambda s: len(toks(s.replace('-',' '))&toks(x['title']))/max(1,len(toks(s.replace('-',' '))|toks(x['title']))))
        sc=len(toks(best.replace('-',' '))&toks(x['title']))/max(1,len(toks(best.replace('-',' '))|toks(x['title'])))
        slug=best if sc>=0.4 else ''
    used.add(slug)
    t=tr.get(slug)
    d0=dt.date.fromisoformat(x['header_date']); due=d0+dt.timedelta(60)
    r={'board_id':oid,'board_url':x['url'],'title':x['title'],'board_type':x['type'] if 'Decision' in x['type'] or 'Opinion' in x['type'] else ('Policy Advisory Opinion' if oid.startswith('pao') else 'Decision (type not shown on page)'),
       'board_published':d0.isoformat(),'board_recs_counted':nrec,'meta_slug':slug,
       'meta_case_url':f'https://transparency.meta.com/oversight/oversight-board-cases/{slug}/' if slug else '',
       'tracker_recs':t['tracker_recs'] if t else '','meta_60day_response_date':t['tracker_date60'] if t else '','due_day60':due.isoformat(),
       'due_weekday':due.strftime('%a'),'due_is_us_federal_holiday':'yes' if due in HOL else '',
       'due_next_working_day':next_working(due).isoformat(),'due_next_working_day_yearend':next_working(due,True).isoformat()}
    if t and t['tracker_date60']!='NONE':
        d1=dt.date.fromisoformat(t['tracker_date60'])
        r['days_calendar']=(d1-d0).days; r['days_business']=bdays(d0,d1); r['days_late']=max(0,(d1-d0).days-60)
        r['status']='late' if (d1-d0).days>60 else 'on_time'
        r['days_late_next_working_day']=max(0,(d1-next_working(due)).days)
        r['days_late_next_working_day_yearend']=max(0,(d1-next_working(due,True)).days)
        # Meta-favourable: next-working-day deadline (incl. year-end break) plus 1 day time-zone grace
        r['late_meta_favourable']='yes' if (d1-next_working(due,True)).days>1 else ''
    else:
        r['days_calendar']=r['days_business']=r['days_late']=r['days_late_next_working_day']=r['days_late_next_working_day_yearend']=r['late_meta_favourable']=''
        r['status']='no_response_past_day60' if due<TODAY else 'not_yet_due'
    f=fs.get(slug,{})
    r['wb_tracker_last_absent']=f.get('last_absent_snapshot',''); r['wb_tracker_first_seen']=f.get('first_seen_snapshot','')
    la=f.get('last_absent_snapshot','')
    r['wb_confirms_absent_after_day60']= 'yes' if la and dt.date(int(la[:4]),int(la[4:6]),int(la[6:8]))>due else ''
    # independent evidence that the response was not public by day 60 (late rows only)
    if r['status']=='late':
        ev=[]
        if r['wb_confirms_absent_after_day60']=='yes':
            ev.append(f"Wayback tracker copy {la[:4]}-{la[4:6]}-{la[6:8]} (day {(dt.date(int(la[:4]),int(la[4:6]),int(la[6:8]))-d0).days}) has no response")
        if due<=H2_CUTOFF<dt.date.fromisoformat(r['meta_60day_response_date']):
            ev.append("Meta H2 2025 report's 326 responded-to count (as of 31 Dec 2025) excludes its recommendations")
        r['late_evidence']='; '.join(ev) if ev else "Meta's dates only"
        r['late_evidence_independent']='yes' if ev else ''
    else:
        r['late_evidence']=r['late_evidence_independent']=''
    rows.append(r)
unmatched=[s for s,t in tr.items() if t['tracker_date60']>='2024-01-01' and s not in used]
cols=list(rows[0].keys())
w=csv.DictWriter(open(os.path.join(O,'rows.csv'),'w',newline=''),fieldnames=cols); w.writeheader(); w.writerows(rows)
print('rows',len(rows),'unmatched tracker slugs',unmatched)
for r in rows: print(r['board_published'],r['board_recs_counted'],r['tracker_recs'],r['meta_60day_response_date'],r['days_calendar'],r['status'],r['meta_slug'][:40],'|',r['title'][:40])
