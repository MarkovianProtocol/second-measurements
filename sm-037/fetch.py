"""Every initial SCHEDULE 13D since 2025-01-01: quarterly form index, then each filing's primary_doc.xml. ~5 requests/s."""
import os,re,time,urllib.request,json
UA={'User-Agent':'research-script contact@example.org'}   # the SEC asks automated clients to name themselves: put your own contact here
def get(u):
    for k in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except Exception as e:
            err=e
            if getattr(e,'code',0)==404: return None
            time.sleep(3*(k+1))
    print('FAIL',u,err); return None
os.makedirs('idx',exist_ok=True); os.makedirs('raw',exist_ok=True)
rows={}
for y in (2025,2026):
    for q in (1,2,3,4):
        p=f'idx/{y}q{q}.idx'
        if not os.path.exists(p): open(p,'wb').write(get(f'https://www.sec.gov/Archives/edgar/full-index/{y}/QTR{q}/form.idx'))
        for l in open(p,errors='ignore'):
            if l.startswith('SCHEDULE 13D '):
                m=re.search(r'(\d{4}-?\d\d-?\d\d)\s+(edgar/data/(\d+)/([\d-]+)\.txt)',l); a=m.group(4)
                r=rows.setdefault(a,{'acc':a,'filed':m.group(1),'ciks':[],'names':[]}); r['ciks'].append(m.group(3)); r['names'].append(l[17:80].strip())
json.dump(list(rows.values()),open('filings.json','w')); print('unique filings',len(rows),flush=True)
for i,r in enumerate(rows.values()):
    p='raw/'+r['acc']+'.xml'
    if os.path.exists(p): continue
    b=get(f"https://www.sec.gov/Archives/edgar/data/{r['ciks'][0]}/{r['acc'].replace('-','')}/primary_doc.xml")
    if b: open(p,'wb').write(b)
    time.sleep(0.12)
    if i%250==0: print(i,flush=True)
print('done',len(os.listdir('raw')))
