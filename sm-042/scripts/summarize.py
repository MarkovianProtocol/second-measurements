# usage: python3 -I summarize.py rows.csv obposts_dir out_summary.json meta_reports_dir
import csv,sys,json,glob,re,os,datetime as dt,collections
rows=list(csv.DictReader(open(sys.argv[1])))
news=set()
for f in sorted(glob.glob(sys.argv[2]+'/c*.json')):
    d=json.load(open(f))
    if not isinstance(d,list): continue  # c3.json is a WordPress 'page number too large' error, not posts
    for p in d: news.add(p['date'][:10])
due=[r for r in rows if r['status']!='not_yet_due']
def late(rs,thr): return [r for r in rs if r['days_calendar']!='' and int(r['days_calendar'])>thr]
L=late(due,60)
def recs(rs): return sum(int(r['tracker_recs'] or r['board_recs_counted']) for r in rs)
yr=collections.defaultdict(lambda:[0,0])
for r in due:
    y=r['board_published'][:4]; yr[y][0]+=1; yr[y][1]+= r in L
win=[r for r in due if '2025-09-01'<=r['board_published']<='2026-03-31']
def flat(path): return re.sub(r'\s+',' ',open(path,encoding='utf-8').read())
def quote(txt,pat):
    m=re.search(pat,txt); assert m,pat; return m.group(0)
R=sys.argv[4]
h2=flat(os.path.join(R,'h2.txt')); h1=flat(os.path.join(R,'h1.txt'))
q_h2_issued=quote(h2,r'From its first decision in January 2021 through December 2025, the Board has issued \d+ non-binding recommendations to Meta\.')
q_h2_resp=quote(h2,r'as of December 31, 2025, we have committed to implementing, or exploring the feasibility of implementing 80% of the \d+ recommendations to which Meta had publicly responded by that date')
q_h1_issued=quote(h1,r'From its first decision in January 2021 through June 2026, the Board has issued \d+ non-binding recommendations to Meta\.')
q_h1_resp=quote(h1,r'as of June 30, 2026, we have committed to implementing, or exploring the feasibility of implementing 80% of the \d+ recommendations, and we have implemented \d+ of them\.')
q_h2_pao=quote(h2,r'Meta will publicly respond to the Board.s recommendations associated with this PAO within 60 days of their issuance\.')
# H2 2025: issued 335, responded 326. The 9-rec gap should be recs issued by 31 Dec 2025 without a response dated by then.
gap=[r for r in rows if r['board_published']<='2025-12-31' and (r['meta_60day_response_date'] or '9999')>'2025-12-31']
on=[r for r in due if r not in L]
before=[r for r in on if r['board_published']<L[0]['board_published']]
after=[r for r in on if r['board_published']>L[-1]['board_published']]
between=[r for r in on if L[0]['board_published']<=r['board_published']<=L[-1]['board_published']]
MF=[r for r in due if r['late_meta_favourable']=='yes']
ind=[r for r in L if r['late_evidence_independent']=='yes']
def rng(rs): 
    d=[int(r['days_calendar']) for r in rs]; return [min(d),max(d)] if d else None
S={
 'as_of':'2026-12-24',
 'scope':'Board decisions/PAOs published 2023-12-01..2026-12-24 that issue new recommendations (Board decision pages); Meta response date = Meta tracker "Date of 60-Day Response" (Wayback 2026-12-02 copy)',
 'decisions_with_new_recs':len(rows),'decisions_due_by_today':len(due),'recs_due':recs(due),
 'not_yet_due':[r['title'] for r in rows if r['status']=='not_yet_due'],
 'no_response_past_day60':[r['title'] for r in rows if r['status']=='no_response_past_day60'],
 'late_decisions':len(L),'late_recs':recs(L),
 'late_list':[{'title':r['title'],'due_day60':r['due_day60'],'due_weekday':r['due_weekday'],'due_us_federal_holiday':r['due_is_us_federal_holiday']=='yes','due_next_working_day':r['due_next_working_day'],'due_next_working_day_yearend':r['due_next_working_day_yearend'],'days_late_next_working_day':int(r['days_late_next_working_day']),'days_late_next_working_day_yearend':int(r['days_late_next_working_day_yearend']),'late_meta_favourable':r['late_meta_favourable']=='yes','evidence':r['late_evidence'],'board_published':r['board_published'],'meta_response':r['meta_60day_response_date'],'days':int(r['days_calendar']),'days_late':int(r['days_late']),'recs':int(r['tracker_recs']),'board_url':r['board_url'],'meta_url':r['meta_case_url'],'wayback_tracker_absent_after_day60':r['wb_confirms_absent_after_day60']=='yes','wb_last_absent':r['wb_tracker_last_absent'],'wb_first_seen':r['wb_tracker_first_seen']} for r in L],
 'by_board_year_due_late':{k:{'due':v[0],'late':v[1]} for k,v in sorted(yr.items())},
 'headline':f"{len(L)} of {len(due)} decisions ({recs(L)} of {recs(due)} recommendations) were answered after day 60 by Meta's own dates",
 'late_window':{'first_late_published':L[0]['board_published'],'last_late_published':L[-1]['board_published'],
   'on_time_before_window':{'n':len(before),'days_range':rng(before),'published':[before[0]['board_published'],before[-1]['board_published']]},
   'on_time_after_window':{'n':len(after),'days_range':rng(after),'published':[after[0]['board_published'],after[-1]['board_published']] if after else None},
   'on_time_inside_window':[{'title':r['title'],'board_published':r['board_published'],'days':int(r['days_calendar'])} for r in between],
   'note':'window endpoints are the first and last late cases, so a within-window late share is not a headline figure'},
 'window_2025-09_to_2026-03_descriptive_only':{'due':len(win),'late':len(late(win,60))},
 'late_with_independent_evidence':{'decisions':len(ind),'recs':recs(ind),'titles':[r['title'] for r in ind]},
 'late_meta_dates_only':{'decisions':len(L)-len(ind),'recs':recs(L)-recs(ind),'titles':[r['title'] for r in L if r not in ind]},
 'meta_favourable':{'rule':'deadline rolled to next working day (Sat/Sun, US federal holidays, and 24 Dec-1 Jan) plus 1 day time-zone grace',
   'late_decisions':len(MF),'late_recs':recs(MF),'days_late_range_next_working_day':[min(int(r['days_late_next_working_day_yearend']) for r in MF),max(int(r['days_late_next_working_day_yearend']) for r in MF)] if MF else None,
   'board_published_range':[MF[0]['board_published'],MF[-1]['board_published']] if MF else None},
 'days_distribution':dict(sorted(collections.Counter(int(r['days_calendar']) for r in due if r['days_calendar']).items())),
 'sensitivity':{
   'calendar_days_strict_gt60':len(L),
   'grace_1_day_gt61':len(late(due,61)),
   'grace_2_days_gt62':len(late(due,62)),
   'business_days_gt60':sum(1 for r in due if r['days_business'] and int(r['days_business'])>60),
   'max_business_days':max(int(r['days_business']) for r in due if r['days_business']),
   'board_news_post_same_day_as_decision_page':sum(1 for r in due if r['board_published'] in news),
   'board_news_post_missing_same_day':[r['title'] for r in due if r['board_published'] not in news],
 },
 'meta_reports':{
   'h2_2025':{'source':'https://transparency.meta.com/sr/meta-biannual-report-h2-2025 (Wayback 20260327082215, data/meta_reports/)',
     'quote_issued':q_h2_issued,'quote_responded':q_h2_resp,'quote_pao_60_days':q_h2_pao,
     'issued_minus_responded':int(re.search(r'issued (\d+)',q_h2_issued).group(1))-int(re.search(r'of the (\d+)',q_h2_resp).group(1)),
     'recs_issued_by_2025-12-31_without_response_dated_by_then':recs(gap),'gap_cases':[r['title'] for r in gap]},
   'h1_2026':{'source':'https://transparency.meta.com/sr/meta-biannual-report-h1-2026 (live PDF fetched 2026-12-24, data/meta_reports/)',
     'quote_issued':q_h1_issued,'quote_committed':q_h1_resp,
     'note':'Meta calls 347 the number the Board issued through June 2026; it equals tracker rows dated by 30 Jun 2026, while the Board pages show more issued by then (9 and 23 Jun 2026 decisions). Not presented as a response count.'}},
}
# hand-checked notes carried from the first pass (not recomputed here)
STATIC={
 "reconciliation": {
  "tracker_rows_total_2026-12-02": 366,
  "tracker_rows_response_dated_le_2025-12-31": 326,
  "meta_H2_2025_report": "Meta: '326 recommendations to which Meta had publicly responded by that date' (31 Dec 2025). Matches tracker; excludes Somaliland's 4 recs due 29 Dec 2025.",
  "tracker_rows_response_dated_le_2026-06-30": 347,
  "meta_H1_2026_report": "Meta: 'the Board has issued 347 non-binding recommendations to Meta' through June 2026 (see meta_reports.h1_2026). 347 equals tracker rows dated by 30 Jun 2026; Board pages show 6 more recs issued 9 and 23 Jun 2026, not in it.",
  "board_vs_tracker_rec_count_mismatches_2024on": [],
  "scout_316_vs_347_gap": "parser artifact: full parse of the same tracker copy gives 366 rows",
  "note_hand_reconciled": "tracker row counts by cutoff: 317+9 undated 2021-23 rows=326 (31 Dec 2025); 338+9=347 (30 Jun 2026); 357+9=366 (2 Dec 2026)"
 },
 "seven_day_rule": "not measurable: Meta publishes no content-action dates, only the statement that it will comply within 7 days",
 "extension_search": "none found: Bylaws March 2024 and June 2025 (the version linked from oversightboard.com/governance from Oct 2025 through Nov 2026) have no extension clause for 2.3.2; Meta case pages for the late cases promise a response within 60 days and mention no extension; Board news Sep 2025-Dec 2026, Meta H2 2025/H1 2026 bi-annual reports, web/press searches: nothing. Only precedent: the 2022 cross-check PAO response at 90 days, which the Board AR2022 counted as outside the timeframe."
}
S.update(STATIC)
json.dump(S,open(sys.argv[3],'w'),indent=1,ensure_ascii=False)
print(json.dumps(S,indent=1,ensure_ascii=False)[:5000])
