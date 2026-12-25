# usage: python3 -I tracker_cases.py tracker.csv out.csv
import csv,sys,re,datetime as dt,collections
M={m:i+1 for i,m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split())}
def pd(s):
    m=re.fullmatch(r'(\d{1,2}) ([A-Za-z]+) (20\d\d)',s.strip())
    if not m: return None
    return dt.date(int(m[3]),M[m[2][:3].lower()],int(m[1]))
rows=list(csv.reader(open(sys.argv[1])))[1:]
cases=collections.OrderedDict()
for r in rows:
    ds=[pd(x) for x in r[1:-1] if pd(x)]
    c=cases.setdefault(r[0],{'n':0,'dates':collections.Counter(),'names':[]})
    c['n']+=1; c['names'].append(r[1])
    c['dates'][ds[-1].isoformat() if ds else 'NONE']+=1
w=csv.writer(open(sys.argv[2],'w',newline=''))
w.writerow(['slug','tracker_recs','tracker_date60','date_variants'])
for k,c in cases.items():
    d=c['dates'].most_common(1)[0][0]
    w.writerow([k,c['n'],d,';'.join(f'{a}:{b}' for a,b in c['dates'].items())])
print(len(rows),len(cases))
