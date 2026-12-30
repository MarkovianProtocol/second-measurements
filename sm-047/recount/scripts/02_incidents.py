import urllib.request,json,time,os,glob
UA={'User-Agent':'second-measurements/1.0'}
ids=[]
for p in range(1,40):
    for m in json.load(open(f'raw/hist/{p}.json'))['months']:
        ids+= [i['code'] for i in m['incidents']]
ids=list(dict.fromkeys(ids)); json.dump(ids,open('raw/ids.json','w'))
print(len(ids),flush=True)
for n,i in enumerate(ids):
    f=f'raw/inc/{i}.json'
    if os.path.exists(f): continue
    for a in range(4):
        try:
            b=urllib.request.urlopen(urllib.request.Request(f'https://status.harness.io/incidents/{i}.json',headers=UA),timeout=60).read()
            json.loads(b); open(f,'wb').write(b); break
        except Exception as e:
            print(i,e,flush=True); time.sleep(30*(a+1))
    time.sleep(0.8)
print('done')
