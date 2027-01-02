import json,os,sys,threading,time,urllib.request,urllib.error,urllib.parse,random
from concurrent.futures import ThreadPoolExecutor
from common import *
H=os.path.dirname(os.path.abspath(__file__)); OUT=H+'/raw.jsonl'
B='https://api.deps.dev/v3/systems/maven/packages/'
L=threading.Lock(); nxt=[0.0]; W=threading.Lock()
def slot(pause=0):
    with L:
        t=max(time.time(),nxt[0]); nxt[0]=t+0.23+pause
    time.sleep(max(0,t-time.time()))
def get(u):
    for i in range(9):
        slot()
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'second-measurements/1.0'}),timeout=90)
            return 200,json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in(404,400): return e.code,e.read()[:200].decode('utf8','replace')
            err=e.code
            if e.code==429: slot(5)
        except Exception as e: err=repr(e)
        print('retry',i,err,u,flush=True); time.sleep(min(90,2**i)+random.random())
    raise RuntimeError('gave up '+u)
def graph(n,v):
    s,d=get(B+urllib.parse.quote(n,safe='')+'/versions/'+urllib.parse.quote(v,safe='')+':dependencies')
    g={'v':v,'status':s}
    if s!=200: g['msg']=d; return g
    N=d.get('nodes',[])
    g.update(n=len(N),error=d.get('error',''),node_errors=[[k['versionKey']['name'],k['versionKey']['version'],k['errors']] for k in N if k.get('errors')],
      core=[[k['versionKey']['version'],k['relation']] for k in N if k['versionKey']['name']==CORE],
      logs=[[k['versionKey']['name'],k['versionKey']['version']] for k in N if 'log4j' in k['versionKey']['name'] and k['versionKey']['name']!=CORE])
    g['core_req']=[[N[e['fromNode']]['versionKey']['name'],e.get('requirement')] for e in d.get('edges',[]) if N[e['toNode']]['versionKey']['name']==CORE]
    return g
from common import ok
def one(n):
    s,d=get(B+urllib.parse.quote(n,safe=''))
    r={'name':n,'status':s}
    if s!=200: r['msg']=d
    else:
        r['returned_name']=d['packageKey']['name']
        r['versions']=[[v['versionKey']['version'],v.get('publishedAt')] for v in d['versions']]
        st=sorted([x for x in r['versions'] if x[1] and stable(x[0])],key=lambda x:(x[1],vkey(x[0])),reverse=True)
        pre=[x for x in st if x[1]<DISC]; post=[x for x in st if x[1]>=DISC]
        r['old']=[]
        for v,_ in pre[:8]:            # first is the strict one; older ones only for a sensitivity check
            r['old'].append(graph(n,v))
            if ok(r['old'][-1]): break
        r['new']=[]
        g=r['old'][0] if r['old'] else None
        if r['old'] and ok(r['old'][-1]) and any(affected(c[0]) is not False for c in r['old'][-1]['core']):
            for v,_ in post:
                r['new'].append(graph(n,v))
                if ok(r['new'][-1]): break
    with W: open(OUT,'a').write(json.dumps(r)+'\n')
def main():
    done=set()
    if os.path.exists(OUT): done={json.loads(l)['name'] for l in open(OUT)}
    todo=[n for n in open(H+'/sample_2000.txt').read().split() if n not in done]
    print('todo',len(todo),flush=True); bad=0
    with ThreadPoolExecutor(8) as ex:
        fs=[(n,ex.submit(one,n)) for n in todo]
        for i,(n,f) in enumerate(fs):
            try: f.result()
            except Exception as e: bad+=1; print('FAIL',n,repr(e),flush=True)
            if i%100==0: print(time.strftime('%T'),i,flush=True)
    print('DONE bad',bad,flush=True); sys.exit(bool(bad))
main()
