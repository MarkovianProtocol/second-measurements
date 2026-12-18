"""For every initial 13D more than 250 business days after its stated event date: dates written in the filing's text, and whether any falls
in the 30 days before filing (a sign the real trigger was later than the cover date). Output longgaps.csv for hand review."""
import csv,re,html,datetime as dt
M={m:i+1 for i,m in enumerate('january february march april may june july august september october november december'.split())}
def dates(t):
    out=[]
    for m in re.finditer(r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})',t,re.I):
        try: out.append(dt.date(int(m[3]),M[m[1].lower()],int(m[2])))
        except ValueError: pass
    for m in re.finditer(r'\b(\d{1,2})/(\d{1,2})/(\d{4})\b',t):
        try: out.append(dt.date(int(m[3]),int(m[1]),int(m[2])))
        except ValueError: pass
    return out
R=[r for r in csv.DictReader(open('rows.csv')) if int(r['bd'])>250]
w=csv.writer(open('longgaps.csv','w',newline='')); w.writerow(['acc','filer','issuer','event','filed','bd','pct','event_in_text','text_dates_within_30d_before_filing','late_words','excerpt'])
for r in R:
    x=open('raw/'+r['acc']+'.xml',encoding='utf-8',errors='ignore').read(); x=x[x.find('</reportingPersons>'):] or x
    t=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x)))
    ev=dt.date.fromisoformat(r['event']); fd=dt.date.fromisoformat(r['filed']); D=dates(t)
    near=sorted({d.isoformat() for d in D if 0<=(fd-d).days<=30})
    lw=bool(re.search(r'late|inadvertent|untimely|not timely|delinquen|should have',t,re.I))
    i=min([t.find(s) for s in (ev.strftime('%B %-d, %Y'),ev.strftime('%B %d, %Y')) if s in t] or [-1])
    w.writerow([r['acc'],r['filer'][:40],r['issuer'][:40],r['event'],r['filed'],r['bd'],r['pct'],ev in D,' '.join(near),lw,t[max(0,i-150):i+250] if i>=0 else t[:300]])
print(len(R))
