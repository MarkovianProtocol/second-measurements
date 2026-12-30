import urllib.request,json,time,os
UA={'User-Agent':'second-measurements/1.0'}
os.makedirs('raw/hist',exist_ok=True)
empty=0
for p in range(1,40):
    f=f'raw/hist/{p}.json'
    if not os.path.exists(f):
        b=urllib.request.urlopen(urllib.request.Request(f'https://status.harness.io/history.json?page={p}',headers=UA),timeout=60).read()
        open(f,'wb').write(b); time.sleep(1.5)
    d=json.load(open(f))
    m=d['months']; n=sum(len(x['incidents']) for x in m)
    print(p,[(x['name'],x['year'],len(x['incidents'])) for x in m])
    empty=empty+1 if n==0 else 0
    if empty>=4: break
