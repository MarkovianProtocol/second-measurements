import json,sys,os,csv
d=sys.argv[1]; out=sys.argv[2]
seen={}
for line in open(os.path.join(d,'commits.txt')):
    h,cd=line.split()
    try: j=json.load(open(os.path.join(d,h+'.json')))
    except Exception as e: print('bad',h,e); continue
    for r in j['repos']:
        if not r['repo'].startswith('dotnet/') : continue
        repo=r['repo']
        for im in r.get('images',[]):
            pv=im.get('productVersion','')
            for p in im['platforms']:
                if p.get('osType')!='Linux': continue
                k=(repo,p['digest'])
                rec=(repo,pv,p['osVersion'],p['architecture'],p['dockerfile'],p.get('baseImageDigest',''),p['created'],p['digest'],h,cd)
                if k not in seen or cd<seen[k][9]: seen[k]=rec
w=csv.writer(open(out,'w'))
w.writerow(['repo','pv','os','arch','dockerfile','base','created','digest','vcommit','vcommit_date'])
for r in sorted(seen.values(),key=lambda r:r[6]): w.writerow(r)
print(len(seen))
