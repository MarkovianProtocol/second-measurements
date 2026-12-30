#!/usr/bin/env python3
"""SM-046: entries on hold (HPUB or HOLD) in wwPDB's yearly status lists, followed to today. Reads lists/ and releases.csv; writes rows.csv, summary.json.
Late = still unreleased, or released, more than 365+GRACE days after deposit. GRACE is 30 days: releases are weekly and bunch in the first month after the anniversary. GRACE=14 python3 count.py shows the stricter reading."""
import csv,glob,json,os,datetime as D,collections as C,statistics as st
H=os.path.dirname(os.path.abspath(__file__));G=int(os.environ.get('GRACE','30'));P=D.date.fromisoformat
L={os.path.basename(f)[:-4]:{r['id']:r for r in csv.DictReader(open(f))} for f in sorted(glob.glob(os.path.join(H,'lists/*.csv')))}
R={r['id']:r['released'] for r in csv.DictReader(open(os.path.join(H,'releases.csv')))}
for r in csv.DictReader(open(os.path.join(H,'removed.csv'))):   # released once, later removed from the archive
    if r['released']: R.setdefault(r['id'],r['released'])
SEEN=C.defaultdict(list)   # days past deposit at which a list shows the entry on hold
for s,l in L.items():
    e=D.date(2026,12,26) if s=='20261230' else D.date(int(s[:4]),int(s[4:6]),int(s[6:]))
    for i,r in l.items():
        if r['status'] in('HPUB','HOLD') and r['deposited']: SEEN[i].append((e-P(r['deposited'])).days)
NOW='20261230';END=D.date(2026,12,26);cur=L[NOW]   # last weekly update before the read: releases seen to END
S={'cohorts':{},'stock':{}};rows=[]
def pct(a,b): return round(100*a/b,1) if b else None
for s,l in L.items():
    sd=D.date(int(s[:4]),int(s[4:6]),int(s[6:]))
    if s==NOW: sd=END
    held={i:r for i,r in l.items() if r['status'] in('HPUB','HOLD') and r['deposited'] and P(r['deposited'])<=sd}
    old=[(sd-P(r['deposited'])).days for r in held.values()]
    S['stock'][s]=dict(on_hold=len(held),past_limit=sum(x>365+G for x in old),pct=pct(sum(x>365+G for x in old),len(old)),past_18_months=sum(x>548+G for x in old))
    if s==NOW: continue
    o=C.Counter();late=[];rel=[];grp=C.defaultdict(list)
    for i,r in held.items():
        dep=P(r['deposited'])
        if (sd-dep).days>365 or dep+D.timedelta(365+G)>END: continue
        if i in R: n=(P(R[i])-dep).days;x='late' if n>365+G else 'in_time';end=R[i]
        elif i in cur and cur[i]['status']!='WDRN' and cur[i]['status'] : n=(END-dep).days;x='late_unreleased';end=cur[i]['status']
        elif i in cur: m=max(SEEN[i]);x='late_then_withdrawn' if m>365+G else 'withdrawn';n=m if x!='withdrawn' else '';end='WDRN'
        else: n='';x='not_found';end=''
        o[x]+=1;grp[(r['deposited'],end)].append(x.startswith('late'))
        if x.startswith('late'): late.append(n)
        if x=='late': rel.append(n)
        rows.append((s,i,r['status'],r['deposited'],end,n,x))
    n=sum(o.values());k=o['late']+o['late_unreleased']+o['late_then_withdrawn'];kept=n-o['withdrawn']-o['not_found']
    S['cohorts'][s]=dict(followed=n,**{a:o[a] for a in('in_time','late','late_unreleased','late_then_withdrawn','withdrawn','not_found')},past_limit=k,pct_of_followed=pct(k,n),pct_of_not_withdrawn=pct(k,kept),
        groups=len(grp),groups_past_limit=sum(any(v) for v in grp.values()),pct_groups=pct(sum(any(v) for v in grp.values()),len(grp)),median_days=st.median(late) if late else None,
        days_380_395=sum(380<=x<=395 for x in late),released_day_530_575=sum(530<=x<=575 for x in rel),over_18_months=sum(x>548+G for x in late))
T=C.Counter();u={}
for r in rows: u[r[1]]=r if r[1] not in u or r[6].startswith('late') else u[r[1]]
S['all_lists_each_entry_once']=dict(entries=len(u),past_limit=sum(r[6].startswith('late') for r in u.values()));S['all_lists_each_entry_once']['pct']=pct(S['all_lists_each_entry_once']['past_limit'],len(u))
nowlate=[r for r in cur.values() if r['status'] in('HPUB','HOLD') and (END-P(r['deposited'])).days>365+G]
S['past_limit_today']=dict(entries=len(nowlate),HPUB=sum(r['status']=='HPUB' for r in nowlate),HOLD=sum(r['status']=='HOLD' for r in nowlate),hold_date_listed_and_not_yet_reached=sum(bool(r['hold_date']) and P(r['hold_date'])>=END for r in nowlate),no_hold_date=sum(not r['hold_date'] for r in nowlate),hold_date_passed=sum(bool(r['hold_date']) and P(r['hold_date'])<END for r in nowlate),batches=len({(r['deposited'],r['hold_date'],r['status']) for r in nowlate}),oldest=min((r['deposited'],r['id']) for r in nowlate))
hd=C.Counter();h18=0
for r in cur.values():
    if r['status'] in('HPUB','HOLD') and r['hold_date']:
        m=(P(r['hold_date'])-P(r['deposited'])).days;hd['>366' if m>366 else '<=366']+=1;h18+=530<=m<=575
S['published_hold_dates_now']=dict(**hd,about_18_months=h18)
csv.writer(open(os.path.join(H,'rows.csv'),'w',newline='')).writerows([('list','id','status','deposited','end','days','outcome')]+rows)
json.dump(S,open(os.path.join(H,'summary.json'),'w'),indent=1)
for s,c in S['cohorts'].items(): print(s,c['followed'],c['past_limit'],c['pct_of_followed'],'kept%',c['pct_of_not_withdrawn'],'grp',c['pct_groups'],'wd',c['withdrawn'],'nf',c['not_found'],'med',c['median_days'],'18mo',c['released_day_530_575'],'>18',c['over_18_months'],'| stock',S['stock'][s])
print(S['all_lists_each_entry_once'],S['past_limit_today']);print(S['stock'][NOW],S['published_hold_dates_now'])
