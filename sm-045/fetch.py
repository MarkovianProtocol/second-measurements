#!/usr/bin/env python3
"""Network half of SM-045. Read-only GETs, one at a time, saved under data/. Re-running skips what is saved.
Usage: python3 fetch.py [stage ...]   stages: git pyenv pipelines jobs hub gh upstream security discuss"""
import json,os,re,subprocess,sys,time,urllib.request,urllib.error,urllib.parse
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data')
UA='second-measurements/1.0'
REPOS=['node','python','php','go','rust','ruby','elixir','openjdk','clojure']
def save(p,b):
    p=os.path.join(D,p);os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p+'.tmp','wb').write(b);os.replace(p+'.tmp',p)
def have(p): return os.path.exists(os.path.join(D,p))
def load(p): return json.load(open(os.path.join(D,p)))
def get(url,path=None,pause=0.6,ok404=False,head=False):
    if path and have(path): return open(os.path.join(D,path),'rb').read()
    for k in range(5):
        try:
            r=urllib.request.Request(url,headers={'User-Agent':UA},method='HEAD' if head else 'GET')
            with urllib.request.urlopen(r,timeout=60) as f:
                b=json.dumps(dict(f.headers)).encode() if head else f.read()
            time.sleep(pause);break
        except urllib.error.HTTPError as e:
            if e.code==404 and ok404: b=b'{"error":404}';time.sleep(pause);break
            if e.code in(429,500,502,503): time.sleep(15*(k+1));continue
            raise
        except (urllib.error.URLError,TimeoutError): time.sleep(5*(k+1))
    else: raise SystemExit('gave up '+url)
    if path: save(path,b)
    return b
def gh(ep,path,paginate=True):
    if have(path): return load(path)
    cmd=['gh','api','-H','User-Agent: '+UA]+(['--paginate','--slurp'] if paginate else [])+[ep]
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode: raise SystemExit(ep+r.stderr)
    j=json.loads(r.stdout)
    if paginate and j and isinstance(j[0],list): j=[x for p in j for x in p]
    save(path,json.dumps(j).encode());time.sleep(0.3);return j
def clone(url,dst,*a):
    if not have(dst): subprocess.run(['git','-c','http.userAgent='+UA,'clone','-q','--mirror',*a,url,os.path.join(D,dst)],check=True)
def git():
    for r in REPOS+['android','shared']: clone(f'https://github.com/CircleCI-Public/cimg-{r}.git',f'git/cimg-{r}.git')
def pyenv(): clone('https://github.com/pyenv/pyenv.git','git/pyenv.git','--filter=blob:none')
def pipelines():
    """every pipeline on main back to 1 Dec 2024, from CircleCI's public API, no account"""
    for r in REPOS:
        if have(f'ci/pipelines_{r}.json'): continue
        out=[];tok=None
        while True:
            u=f'https://circleci.com/api/v2/project/gh/CircleCI-Public/cimg-{r}/pipeline?branch=main'+(f'&page-token={urllib.parse.quote(tok)}' if tok else '')
            j=json.loads(get(u,pause=0.5));out+=j['items'];tok=j.get('next_page_token')
            if not tok or not j['items'] or j['items'][-1]['created_at']<'2024-12-01': break
        save(f'ci/pipelines_{r}.json',json.dumps(out).encode());print(r,len(out),out[-1]['created_at'],flush=True)
def jobs():
    """workflows and jobs of every main pipeline that was not a timed run of the update script"""
    for r in REPOS:
        for p in load(f'ci/pipelines_{r}.json'):
            if p['trigger']['type']=='scheduled_pipeline': continue
            j=json.loads(get(f"https://circleci.com/api/v2/pipeline/{p['id']}/workflow",f"ci/wf/{p['id']}.json",0.4))
            for w in j['items']:
                if w['name']=='automated-wf': continue
                b=json.loads(get(f"https://circleci.com/api/v2/workflow/{w['id']}/job",f"ci/job/{w['id']}.json",0.4))
                for x in b['items']:
                    if x.get('job_number') and 'eploy' in x['name']:
                        get(f"https://circleci.com/api/v1.1/project/github/CircleCI-Public/cimg-{r}/{x['job_number']}",f"ci/detail/{r}-{x['job_number']}.json",0.4,ok404=True)
        print(r,'jobs done',flush=True)
def hub():
    for r in REPOS:
        if have(f'hub/{r}.json'): continue
        out=[];u=f'https://hub.docker.com/v2/namespaces/cimg/repositories/{r}/tags?page_size=100'
        while u:  # newest push first; anonymous reads stop at page 10, and nothing pushed before Dec 2024 matters here
            j=json.loads(get(u,pause=1));out+=j['results'];u=j.get('next')
            if j['results'][-1]['tag_last_pushed'][:7]<'2024-12': break
        save(f'hub/{r}.json',json.dumps({'read_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'count':j['count'],'tags':out}).encode());print(r,j['count'],len(out),flush=True)
def github():
    for r in REPOS:
        gh(f'repos/CircleCI-Public/cimg-{r}/pulls?state=all&per_page=100',f'gh/pulls_{r}.json')
        gh(f'repos/CircleCI-Public/cimg-{r}/issues?state=all&per_page=100',f'gh/issues_{r}.json')
        gh(f'repos/CircleCI-Public/cimg-{r}/issues/comments?since=2025-01-01T00:00:00Z&per_page=100',f'gh/comments_{r}.json')
def checks():
    """CI verdicts GitHub still holds for every main commit since 1 Dec 2024 (older CircleCI pipelines have expired)"""
    for r in REPOS:
        if have(f'gh/checks_{r}.json'): continue
        out={}
        shas=subprocess.run(['git','-C',os.path.join(D,f'git/cimg-{r}.git'),'log','main','--since=2024-12-01','--format=%H'],capture_output=True,text=True).stdout.split()
        for s in shas:
            q=[]
            for ep in (f'commits/{s}/statuses?per_page=100',f'commits/{s}/check-runs?per_page=100&filter=all'):
                x=subprocess.run(['gh','api',f'repos/CircleCI-Public/cimg-{r}/{ep}'],capture_output=True,text=True)
                q.append(json.loads(x.stdout) if x.returncode==0 else {'error':x.stderr});time.sleep(0.15)
            out[s]={'statuses':[{k:y[k] for k in('context','state','created_at','target_url','description')} for y in q[0]] if isinstance(q[0],list) else q[0],
                    'checks':[{k:y[k] for k in('name','conclusion','started_at','completed_at','details_url','external_id')} for y in q[1].get('check_runs',[])] if 'error' not in q[1] else q[1]}
        save(f'gh/checks_{r}.json',json.dumps(out).encode());print(r,len(out),flush=True)
def slim(j):
    K=('id','tag_name','name','created_at','published_at','prerelease','draft','html_url','body')
    return [{**{k:r.get(k) for k in K},'assets':[{k:a[k] for k in('name','created_at','updated_at','size')} for a in r['assets'] if re.search(r'-jdk_(x64|aarch64)_linux_hotspot.*\.tar\.gz',a['name'])]} for r in j]
def upstream():
    for n,r in dict(node='nodejs/node',php='php/php-src',ruby='ruby/ruby',rust='rust-lang/rust',elixir='elixir-lang/elixir',clojure='clojure/brew-install').items():
        gh(f'repos/{r}/releases?per_page=100',f'up/gh_{n}.json');print(n,flush=True)
    # Adoptium's release lists run to 900 MB, nearly all of it assets for other platforms: only the Linux x64/arm64 JDK tarballs are kept
    for m in (8,11,17,21,23,24,25,26,27):
        p=f'up/temurin{m}.json'
        if have(p): continue
        j=gh(f'repos/adoptium/temurin{m}-binaries/releases?per_page=30','up/_big.json');os.remove(os.path.join(D,'up/_big.json'));save(p,json.dumps(slim(j)).encode());print(m,flush=True)
    get('https://nodejs.org/dist/index.json','up/node_index.json')
    get('https://go.dev/doc/devel/release','up/go_release.html')
    get('https://www.python.org/api/v2/downloads/release/?is_published=true&pre_release=false','up/python_releases.json')
    get('https://cache.ruby-lang.org/pub/ruby/index.txt','up/ruby_index.txt')
    get('https://raw.githubusercontent.com/ruby/www.ruby-lang.org/master/_data/releases.yml','up/ruby_releases.yml')
    get('https://www.php.net/ChangeLog-8.php','up/php_changelog.html')
    for v in ('8.1','8.2','8.3','8.4','8.5','8.6'): get(f'https://www.php.net/releases/index.php?json&version={v}&max=100',f'up/php_{v}.json')
def commits():
    """every main commit of each image repo with the full version tags its build script names (first -t of each build line), read from the local mirrors"""
    out={}
    for r in REPOS:
        G=['git','-C',os.path.join(D,f'git/cimg-{r}.git')];out[r]=[]
        for l in subprocess.run(G+['log','main','--reverse','--format=%H|%ct|%s'],capture_output=True,text=True,check=True).stdout.splitlines():
            h,ct,s=l.split('|',2);vs=[]
            for f in ('build-images.sh','push-images.sh'):
                t=subprocess.run(G+['show',f'{h}:{f}'],capture_output=True,text=True).stdout
                for b in t.splitlines():
                    m=re.search(rf'(?:-t |push )cimg/{r}:(\S+)',b)
                    if m and m[1] not in vs: vs.append(m[1])
            out[r].append({'sha':h,'time':int(ct),'subject':s,'tags':vs})
        print(r,len(out[r]),flush=True)
    save('cimg_commits.json',json.dumps(out).encode())
def rustdates():
    """first 200 bytes of each channel manifest rustup reads: it carries the release date"""
    out=load('up/rust_manifest.json') if have('up/rust_manifest.json') else {}
    for r in load('up/gh_rust.json'):
        v=r['tag_name']
        if v in out or (r['published_at']or'')<'2025' or not re.match(r'^[\d.]+$',v): continue
        q=urllib.request.Request(f'https://static.rust-lang.org/dist/channel-rust-{v}.toml',headers={'User-Agent':UA,'Range':'bytes=0-199'})
        with urllib.request.urlopen(q,timeout=60) as f: out[v]={'head':f.read(200).decode(),'last_modified':f.headers.get('Last-Modified')}
        time.sleep(.6)
    save('up/rust_manifest.json',json.dumps(out,indent=1).encode())
def pyenvlog():
    o=subprocess.run(['git','-C',os.path.join(D,'git/pyenv.git'),'log','master','--first-parent','--no-renames','--since=2024-12-15','--format=@%H %cI','--name-only','--diff-filter=A','--','plugins/python-build/share/python-build/'],capture_output=True,text=True,check=True).stdout
    save('up/pyenv_added.txt',o.encode())
def security():
    for v in ('3.9','3.10','3.11','3.12','3.13','3.14','3.15'): get(f'https://docs.python.org/{v}/whatsnew/changelog.html',f'sec/python_{v}.html',1)
    y=open(os.path.join(D,'up/ruby_releases.yml')).read()
    for v,d,p in re.findall(r'- version: (\S+)\n  date: (\S+)\n  post: (\S+)',y):
        if d>='2025' and re.match(r'^[\d.]+$',v): get('https://www.ruby-lang.org'+p.strip('"'),f'sec/ruby_{v}.html',1,ok404=True)
    get('https://openjdk.org/groups/vulnerability/advisories/','sec/openjdk_index.html')
    for d in ('2025-01-21','2025-04-15','2025-07-15','2025-10-21','2026-01-20','2026-04-21','2026-07-21','2026-08-18','2026-10-20','2026-11-17'):
        get(f'https://openjdk.org/groups/vulnerability/advisories/{d}',f'sec/openjdk_{d}.html',1,ok404=True)
def adoptium():
    get('https://adoptium.net/news/2026/11/temurin-november-2026-cspu-java4shell','sec/adoptium_2026-11.html',1)
    get('https://adoptium.net/news/2026/01/eclipse-temurin-8u482-11030-17018-21010-2502-available/','sec/adoptium_2026-01.html',1,ok404=True)
    for v in ('8.0.482','11.0.30','17.0.18','21.0.10','25.0.2'): get('https://adoptium.net/temurin/release-notes?version='+('jdk8u482-b08' if v[0]=='8' else 'jdk-'+v),f'sec/adoptium_notes_{v}.html',1,ok404=True)
def discuss():
    for t in (55015,54828,54126,53420,54933,54936,54420,54328,53438,54174): get(f'https://discuss.circleci.com/t/{t}.json',f'discuss/t{t}.json',1.5)
    for i,q in enumerate(['convenience images delay','cimg openjdk','cimg 48 hours','convenience image release','cimg','cimg/openjdk 21.0.10','cimg python 3.13.13','cimg php','cimg node','cimg java 24','convenience images policy exception','convenience images paused','qemu arm64 convenience','cimg ruby','image bot pull request']):
        get('https://discuss.circleci.com/search.json?'+urllib.parse.urlencode({'q':q+' after:2024-12-01 order:latest'}),f'discuss/search_{i:02d}.json',3)
    for c in (63,64,120):  # announcement, image and security categories, listed in full back to 2024
        for p in range(8):
            j=json.loads(get(f'https://discuss.circleci.com/c/{c}.json?page={p}&order=created',f'discuss/cat{c}_{p}.json',2,ok404=True))
            T=j.get('topic_list',{}).get('topics',[])
            if not T or max(t['created_at'] for t in T)<'2024-12': break
    get('https://web.archive.org/web/20250617200020id_/https://circleci.com/docs/convenience-images-support-policy/','policy_wayback_2025-06-17.html',1,ok404=True)
    get('https://circleci.com/changelog/','discuss/changelog.html',1,ok404=True)
    get('https://circleci.com/changelog/feed.xml','discuss/changelog_feed.xml',1,ok404=True)
if __name__=='__main__':
    st={'git':git,'pyenv':pyenv,'pipelines':pipelines,'jobs':jobs,'hub':hub,'gh':github,'checks':checks,'upstream':upstream,'commits':commits,'rustdates':rustdates,'pyenvlog':pyenvlog,'security':security,'adoptium':adoptium,'discuss':discuss}
    for s in sys.argv[1:] or st: st[s]();print('stage',s,'done',flush=True)
