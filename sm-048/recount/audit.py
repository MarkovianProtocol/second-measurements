# spot check of deps.dev against Maven Central (GET only)
import json,csv,random,time,re,urllib.request,urllib.error,email.utils,collections,datetime as dt
from common import *
random.seed(20270101); R={json.loads(l)['name']:json.loads(l) for l in open('raw.jsonl')}; rows=list(csv.DictReader(open('rows.csv')))
def get(u):
    time.sleep(.3)
    for i in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'second-measurements/1.0'}),timeout=40); return r.headers.get('Last-Modified'),r.read().decode('utf8','replace')
        except urllib.error.HTTPError as e:
            if e.code in(403,404): return None,str(e.code)
            time.sleep(5*(i+1))
        except Exception as e: time.sleep(5*(i+1))
    return None,'err'
def base(n): g,a=n.split(':'); return 'https://repo1.maven.org/maven2/%s/%s/'%(g.replace('.','/'),a),a
def pom(n,v): b,a=base(n); return get('%s%s/%s-%s.pom'%(b,v,a,v))
def cmp(tag,L):
    c=collections.Counter()
    for n,v,d in L:
        lm,t=pom(n,v)
        if not lm: c['not on Central '+t]+=1; continue
        m=email.utils.parsedate_to_datetime(lm); x=dt.datetime.fromisoformat(d.replace('Z','+00:00')); k=(x-m).total_seconds()/86400
        side=(d<DISC)!=(m.strftime('%Y-%m-%dT%H:%M:%SZ')<DISC)
        c['within 2 days' if abs(k)<2 else 'differs']+=1
        if side: c['other side of disclosure']+=1
        if abs(k)>=2 or side: print('  ',tag,n,v,'deps.dev',d,'central',m.isoformat()[:19])
    print(tag,dict(c),flush=True)
dv=lambda n,v:dict(map(tuple,R[n]['versions']))[v]
E=[r for r in rows if r['class'] in('STILL','UPDATED','REMOVED')]
cmp('old release of exposed',[(r['name'],r['old_version'],dv(r['name'],r['old_version'])) for r in random.sample(E,40)])
N=[r['name'] for r in rows if r['reason']=='first release on/after disclosure']
cmp('first version, NO_STABLE_BEFORE',[(n,*min([v for v in R[n]['versions'] if v[1]],key=lambda v:v[1])) for n in random.sample(N,40)])
late=[(r['name'],v,d) for r in R.values() for v,d in r.get('versions',[]) if d and d>='2026-11-15']
cmp('Nov-Dec 2026 at 02h',random.sample([x for x in late if x[2][11:13]=='02'],25))
cmp('Nov-Dec 2026 other hours',random.sample([x for x in late if x[2][11:13]!='02'],15))
S=[r for r in E if r['class']=='STILL' and 'no stable' in r['reason']]; c=collections.Counter()
for r in random.sample(S,60):
    lm,t=get(base(r['name'])[0]+'maven-metadata.xml')
    if not lm: c['no metadata '+t]+=1; continue
    extra=set(re.findall(r'<version>([^<]+)',t))-{v[0] for v in R[r['name']]['versions']}
    c['Central has versions deps.dev lacks' if extra else 'same versions']+=1
    if extra: print('   extra',r['name'],sorted(extra)[:8],re.findall(r'<lastUpdated>(\d+)',t))
print('STILL, no release since',dict(c),flush=True)
for n,v in [('com.github.backtrace-labs.backtrace-log4j2:backtrace-log4j2','0.9.7'),('org.hotrodorm.hotrod:hotrod','5.1.26'),('io.vertx:vertx-core','3.9.10'),('io.vertx:vertx-core','4.5.36'),('io.ray:streaming-runtime','0.0.1'),('com.webank:weid-build-tools','1.0.28'),('io.opencensus:opencensus-contrib-log-correlation-log4j2','0.31.1'),('org.apache.atlas:atlas-notification','2.5.0')]+[(r['name'],r['old_version']) for r in random.sample([r for r in rows if r['class']=='NOT_EXPOSED' and R[r['name']]['old'][0]['n']==1],20)]:
    lm,t=pom(n,v); dm=re.sub(r'(?s)<dependencyManagement>.*?</dependencyManagement>','',re.sub(r'(?s)<!--.*?-->','',t))
    b=[x for x in re.findall(r'(?s)<dependency>.*?</dependency>',dm) if 'log4j' in x]
    print(n,v,lm or t,'| deps outside mgmt',dm.count('<dependency>'),'|',[re.sub(r'\s+','',x)[12:170] for x in b][:3], '| core in mgmt' if 'log4j-core' in t and 'log4j-core' not in dm else '',flush=True)
