"""SM-037 quarterly recount: refresh EDGAR's index for the last two quarters, fetch new cover pages, refresh registration histories
for issuers with recent filings, rerun count.py, and add a row to the recount table on the page (between <!--recount--> markers).
python3 recheck.py WORKDIR PAGE [--apply]. WORKDIR holds fetch.py, registration.py, count.py and their caches."""
import sys,os,json,subprocess,datetime as dt,csv,re
W,P=sys.argv[1],sys.argv[2]; APPLY='--apply' in sys.argv; os.chdir(W)
today=dt.date.today(); q=(today.month-1)//3+1
for k in (0,1):   # current and previous quarter: the index files still grow
    y,qq=(today.year,q-k) if q-k>=1 else (today.year-1,q-k+4)
    for p in (f'idx/{y}q{qq}.idx',):
        if os.path.exists(p): os.remove(p)
# fetch.py covers 2025-2026; widen its year list to the current year
s=open('fetch.py').read(); s=re.sub(r'for y in \([^)]*\):',f"for y in tuple(range(2025,{today.year+1})):",s,1); open('fetch.py','w').write(s)
subprocess.run([sys.executable,'-I','fetch.py'],check=True,stdout=subprocess.DEVNULL)
subprocess.run([sys.executable,'-I','count.py'],check=True,stdout=subprocess.DEVNULL)   # rows.csv with issuer CIKs for registration.py
cut=(today-dt.timedelta(days=150)).isoformat()
for r in csv.DictReader(open('rows.csv')):
    if r['filed']>=cut and r['issuer_cik']:
        f=f"subs/CIK{int(r['issuer_cik']):010d}.json"
        if os.path.exists(f): os.remove(f)
subprocess.run([sys.executable,'-I','registration.py'],check=True,stdout=subprocess.DEVNULL)
subprocess.run([sys.executable,'-I','count.py'],check=True,stdout=subprocess.DEVNULL)
S=json.load(open('summary.json')); a=S['any_rule_late']; h=S['headline_late']; o=S['any_rule_days_late']['over30']
last=max(r['filed'] for r in csv.DictReader(open('rows.csv')))
row=(f"<tr><td>{today:%-d %b %Y}</td><td>1 Jan 2025 to {dt.date.fromisoformat(last):%-d %b %Y}</td><td class=\"n\">{a[1]:,}</td>"
     f"<td class=\"n\">{a[0]:,} ({a[2]}%)</td><td class=\"n\">{h[0]:,} ({h[2]}%)</td><td class=\"n\">{o:,}</td></tr>")
page=open(P,encoding='utf-8').read(); i=page.index('<!--recount-->'); j=page.index('<!--/recount-->')
if f"<td>{today:%-d %b %Y}</td>" in page[i:j]: print('row for today already there'); sys.exit(0)
new=page[:j]+row+page[j:]
print(row)
if APPLY: open(P,'w',encoding='utf-8').write(new)
