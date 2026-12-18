"""Each issuer's Section 12 registrations from EDGAR (data.sec.gov submissions JSON, saved in subs/). Form types that register a class
under Section 12: 8-A12B, 8-A12G, 10-12B, 10-12G, 20FR12B, 20FR12G, 40FR12B, 40FR12G (and their /A). Writes registrations.json."""
import json,os,time,urllib.request,csv
UA={'User-Agent':'research-script contact@example.org'}   # the SEC asks automated clients to name themselves: put your own contact here
REG={'8-A12B','8-A12G','10-12B','10-12G','20FR12B','20FR12G','40FR12B','40FR12G'}
def get(u):
    for k in range(5):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read())
        except Exception as e:
            if getattr(e,'code',0)==404: return None
            time.sleep(3*(k+1))
os.makedirs('subs',exist_ok=True)
issuers=sorted({r['issuer_cik'] for r in csv.DictReader(open('rows.csv')) if r['issuer_cik']})
out={}
for i,c in enumerate(issuers):
    p=f'subs/CIK{int(c):010d}.json'
    if not os.path.exists(p):
        d=get(f'https://data.sec.gov/submissions/CIK{int(c):010d}.json'); json.dump(d,open(p,'w')); time.sleep(0.12)
        for f in (d or {}).get('filings',{}).get('files',[]):
            q='subs/'+f['name']
            if not os.path.exists(q): json.dump(get('https://data.sec.gov/submissions/'+f['name']),open(q,'w')); time.sleep(0.12)
    d=json.load(open(p)); regs=[]; deregs=[]
    blocks=[(d or {}).get('filings',{}).get('recent',{})]+[json.load(open('subs/'+f['name'])) or {} for f in (d or {}).get('filings',{}).get('files',[])]
    for b in blocks:
        for f,dt_ in zip(b.get('form',[]),b.get('filingDate',[])):
            base=f.replace('/A','')
            if base in REG: regs.append(dt_)
            if base.startswith('15-12') or base.startswith('15-15'): deregs.append(dt_)
    out[c]={'name':(d or {}).get('name'),'sic':(d or {}).get('sic'),'section12':sorted(regs),'form15':sorted(deregs)}
    if i%200==0: print(i,flush=True)
json.dump(out,open('registrations.json','w'),indent=0); print('issuers',len(out),'with a section 12 registration form',sum(bool(v['section12']) for v in out.values()))
