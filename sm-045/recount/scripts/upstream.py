import csv,re,subprocess,time,json,os,email.utils,datetime as D
U='raw/up/'
def tsv(f): return [l.rstrip('\n').split('\t') for l in open(U+f)]
cache=json.load(open(U+'lastmod.json')) if os.path.exists(U+'lastmod.json') else {}
def lm(u):
    if u not in cache:
        o=subprocess.run(['curl','-sIL','-m','40','-A','second-measurements/1.0',u],capture_output=True,text=True).stdout
        m=re.findall(r'(?i)^last-modified: (.*?)\r?$',o,re.M); ok=re.findall(r'^HTTP/\S+ (\d+)',o,re.M)
        cache[u]=[ok[-1] if ok else None, email.utils.parsedate_to_datetime(m[-1]).strftime('%Y-%m-%dT%H:%M:%SZ') if m else None]
        json.dump(cache,open(U+'lastmod.json','w'),indent=0);time.sleep(.6)
    return cache[u][1] if cache[u][0]=='200' else None
rows=[]
def add(l,v,**k): rows.append(dict(language=l,version=v,**k))
W=('2024-12-28','2026-12-27')
inw=lambda t:t and W[0]<=t[:10]<=W[1]
for t,c,p,pre in tsv('node_rel.tsv'):
    if pre=='false' and inw(p) and re.fullmatch(r'v\d+\.\d+\.\d+',t):
        v=t[1:];add('node',v,gh_release=p,source_time=lm(f'https://nodejs.org/dist/v{v}/SHASUMS256.txt'),tag_time=c)
for t,c,p,pre in tsv('php_rel.tsv'):
    if pre=='false' and inw(p) and re.fullmatch(r'php-\d+\.\d+\.\d+',t): add('php',t[4:],gh_release=p,tag_time=c)
for t,c,p,pre in tsv('rust_rel.tsv'):
    if inw(p) and re.fullmatch(r'1\.\d+\.\d+',t): add('rust',t,gh_release=p,source_time=lm(f'https://static.rust-lang.org/dist/channel-rust-{t}.toml'),tag_time=c)
for t,c,p,pre in tsv('elixir_rel.tsv'):
    if pre=='false' and inw(p) and re.fullmatch(r'v1\.\d+\.\d+',t): add('elixir',t[1:],gh_release=p,tag_time=c)
rr={re.sub('_','.',t[1:]):(c,p) for t,c,p,pre in tsv('ruby_rel.tsv')}
for r in tsv('tags_ruby.tsv'):
    v=r[0].split('/')[-1]
    if re.fullmatch(r'v[34][._]\d+[._]\d+',v):
        v=v[1:].replace('_','.')
        if tuple(map(int,v.split('.')[:2]))<(3,1):continue
        s=lm(f"https://cache.ruby-lang.org/pub/ruby/{v.rsplit('.',1)[0]}/ruby-{v}.tar.gz")
        if inw(s) or inw(rr.get(v,('',''))[1]): add('ruby',v,source_time=s,gh_release=rr.get(v,('',''))[1])
for r in tsv('tags_go.tsv'):
    v=r[0].split('/')[-1][2:]
    if re.fullmatch(r'1\.\d+\.\d+',v) and int(v.split('.')[1])>=22:
        a=[lm(f'https://dl.google.com/go/go{v}.linux-{x}.tar.gz') for x in('amd64','arm64')]
        if None in a: print('go missing',v,a);continue
        if inw(max(a)): add('go',v,source_time=max(a))
py=dict((a,b) for a,b in reversed(tsv('pyenv.tsv')))   # file is sorted; keep earliest below
d={}
for a,b in tsv('pyenv.tsv')+[['3.15.0','2026-10-09T20:28:43+03:00'],['3.14.5','2026-05-11T01:36:03+03:00']]:
    b=D.datetime.fromisoformat(b).astimezone(D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'); d[a]=min(d.get(a,'9'),b)
for r in tsv('tags_cpython.tsv'):
    v=r[0].split('/')[-1][1:]
    if re.fullmatch(r'3\.\d+\.\d+',v) and int(v.split('.')[1])>=9:
        s=lm(f'https://www.python.org/ftp/python/{v}/Python-{v}.tgz')
        if inw(s) or inw(d.get(v)): add('python',v,source_time=d.get(v),tag_time=s)
for m in (8,11,16,17,18,19,20,21,22,23,24,25,26,27):
    g={}
    for r in tsv(f'jdk{m}.tsv'):
        g.setdefault(r[0],{'pub':r[2],'a':{}})['a']['x64' if '_x64_' in r[3] else 'aarch64']=r[4]
    for t,x in g.items():
        a=x['a']; full=max(a.values())
        if inw(x['pub']) or inw(full): add('openjdk',t,gh_release=x['pub'],source_time=full if len(a)==2 else None,tag_time=a.get('x64'))
for t,c,p,pre in tsv('clj_rel.tsv'):
    if inw(p): add('clojure',t,gh_release=p,tag_time=c)
json.dump(rows,open('raw/up/upstream.json','w'),indent=0)
import collections;print(collections.Counter(r['language'] for r in rows))
for r in rows:
    if r['language'] not in('clojure',): print(r['language'],r['version'],'src',r.get('source_time'),'ghrel',r.get('gh_release'),'tag',r.get('tag_time'))
