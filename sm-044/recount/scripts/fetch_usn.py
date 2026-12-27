import json,urllib.request,time,sys
out=[];o=0
while True:
    u=f'https://ubuntu.com/security/notices.json?limit=20&offset={o}'
    for t in range(4):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-client'}),timeout=60));break
        except Exception as e:
            time.sleep(3)
    n=d['notices']
    if not n: break
    for x in n:
        x.pop('description',None)
    out+=n; o+=20
    if min(x['published'] for x in n)<'2026-03-01': break
json.dump(out,open(sys.argv[1],'w'))
print(len(out),out[-1]['published'])
