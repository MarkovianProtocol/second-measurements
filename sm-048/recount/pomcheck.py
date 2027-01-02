# POMs from Maven Central for: every exposed DIRECT old release, every REMOVED outcome, every single-node NOT_EXPOSED release
import json,csv,re,time,urllib.request,urllib.error,os
R={(r:=json.loads(l))['name']:r for l in open('raw.jsonl')} if False else {}
for l in open('raw.jsonl'): r=json.loads(l); R[r['name']]=r
rows=list(csv.DictReader(open('rows.csv'))); J=[]
for r in rows:
    n=r['name']; e=r['class'] in('STILL','UPDATED','REMOVED')
    if e and 'DIRECT'==r['relation']: J.append(('old',n,r['old_version']))
    if r['class']=='REMOVED': J.append(('removed',n,r['new_version']))
    if r['class']=='NOT_EXPOSED' and R[n]['old'][0]['n']==1: J.append(('single',n,r['old_version']))
    if e and r['reason'].startswith('new release') and r['class']!='REMOVED': pass
done={tuple(json.loads(l)['k']) for l in open('pom.jsonl')} if os.path.exists('pom.jsonl') else set()
def get(u):
    for i in range(8):
        time.sleep(.21)
        try: return 200,urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'second-measurements/1.0'}),timeout=40).read().decode('utf8','replace')
        except urllib.error.HTTPError as e:
            if e.code in(403,404): return e.code,''
        except Exception: pass
        time.sleep(2**i)
    raise SystemExit('gave up '+u)
f=open('pom.jsonl','a',buffering=1)
for k in J:
    if k in done: continue
    g,a=k[1].split(':'); s,t=get('https://repo1.maven.org/maven2/%s/%s/%s/%s-%s.pom'%(g.replace('.','/'),a,k[2],a,k[2]))
    t=re.sub(r'(?s)<!--.*?-->','',t); m=re.sub(r'(?s)<(dependencyManagement|build|profiles|exclusions)>.*?</\1>','',t)
    D=re.findall(r'(?s)<dependency>.*?</dependency>',m); tag=lambda x,n:(re.search(r'<%s>\s*(.*?)\s*</%s>'%(n,n),x) or [None,None])[1]
    c=[x for x in D if tag(x,'artifactId')=='log4j-core']
    f.write(json.dumps({'k':k,'status':s,'ndeps':len(D),'live':sum((tag(x,'scope') or 'compile') in('compile','runtime') for x in D),'core':[[tag(x,'version'),tag(x,'scope'),tag(x,'optional')] for x in c],'parent':'<parent>' in t,'packaging':tag(re.sub(r'(?s)<dependencies>.*?</dependencies>','',t),'packaging')})+'\n')
print('DONE',len(J))
