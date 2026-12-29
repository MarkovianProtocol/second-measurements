#!/usr/bin/env python3
"""Second look at 20 random rows (seed 45) and every row over 7 days or never published: each side from a different page than count.py used."""
import csv,json,os,random,re,sys,urllib.request,urllib.error
sys.dont_write_bytecode=True
import fetch
R=list(csv.DictReader(open(os.path.join(fetch.D,'../rows.csv'))))
big=[r for r in R if r['outcome']=='never' or (r['lag_h'] and float(r['lag_h'])>168)]
rest=[r for r in R if r not in big and r['outcome']!='too_recent'];random.seed(45);pick=big+random.sample(rest,20)
def head(u,p):
    try: return json.loads(fetch.get(u,p,1,head=True)).get('Last-Modified','?')
    except urllib.error.HTTPError as e: return f'HTTP {e.code}'
def up(l,v):
    k=f'handcheck/{l}_{v}'
    if l=='node': return 'nodejs.org file '+head(f'https://nodejs.org/dist/v{v}/SHASUMS256.txt',k)
    if l=='python': return 'python.org directory '+' '.join(re.findall(rf'Python-{re.escape(v)}\.tar\.xz</a>\s+(\S+ \S+)',fetch.get(f'https://www.python.org/ftp/python/{v}/',k+'_dir',1).decode()))
    if l=='php':
        t=fetch.get('https://www.php.net/ChangeLog-8.php','up/php_changelog.html').decode();m=re.search(rf'Version {re.escape(v)}</h3>.*?datetime=.([\d-]+)',t,re.S);return 'php.net changelog '+(m[1] if m else '?')
    if l=='go': return 'dl.google.com file '+head(f'https://dl.google.com/go/go{v[:-2] if v.endswith(".0") and v.count(".")==2 and int(v.split(".")[1])<21 else v}.linux-amd64.tar.gz',k)
    if l=='rust': return 'static.rust-lang.org '+head(f'https://static.rust-lang.org/dist/rust-{v}-x86_64-unknown-linux-gnu.tar.xz',k)
    if l=='ruby': return 'cache.ruby-lang.org '+head(f'https://cache.ruby-lang.org/pub/ruby/{v.rsplit(".",1)[0]}/ruby-{v}.tar.gz',k)
    if l=='elixir': return 'hex builds.txt '+' '.join(re.findall(rf'^v{re.escape(v)} \S+ (\S+)',fetch.get('https://builds.hex.pm/builds/elixir/builds.txt','handcheck/elixir_builds.txt',1).decode(),re.M))
    if l=='clojure': return 'Maven Central '+head(f'https://repo1.maven.org/maven2/org/clojure/clojure/{v}/clojure-{v}.pom',k)
    M=v.split('.')[0]
    j=json.loads(fetch.get(f'https://api.adoptium.net/v3/assets/feature_releases/{M}/ga?image_type=jdk&os=linux&jvm_impl=hotspot&page_size=20&heap_size=normal&vendor=eclipse',f'handcheck/adoptium_{M}',1))
    o=[]
    for a in j:
        n=a['release_name'];n='8.0.'+re.match(r'jdk8u(\d+)',n)[1] if n.startswith('jdk8u') else re.match(r'jdk-([\d.]+)',n)[1]
        if (n if '.' in n else n+'.0')==v:
            for b in a['binaries']:
                if b['architecture'] in('x64','aarch64'): o.append(b['architecture']+' '+b['updated_at'])
    return 'Adoptium API '+', '.join(sorted(o))
import urllib.parse
P={l:{r['number']:r for r in fetch.load(f'gh/pulls_{l}.json')} for l in fetch.REPOS}
with open(os.path.join(fetch.D,'../handcheck.csv'),'w',newline='') as f:
    w=csv.writer(f);w.writerow(['set','lang','version','count_upstream','second_upstream','count_published','pr_merged_at','hub_tag_status','hub_last_push','lag_h','outcome'])
    for i,r in enumerate(pick):
        l,v=r['lang'],r['version'];m=re.search(r'\(#(\d+)\)',r['commit_subject']);pr=P[l].get(int(m[1])) if m else None
        h=json.loads(fetch.get(f'https://hub.docker.com/v2/namespaces/cimg/repositories/{l}/tags/'+(v if l not in('elixir','clojure') else '?page_size=100&name='+v),f'handcheck/hub_{l}_{v}',1,ok404=True))
        st='404' if h.get('error')==404 or h.get('count')==0 else 'exists';hp=h.get('tag_last_pushed') or min((x['tag_last_pushed'] for x in h.get('results',[])),default='')
        row=['big' if i<len(big) else 'random',l,v,r['upstream'],up(l,v),r['published'],pr['merged_at'] if pr else '',st,hp[:19],r['lag_h'],r['outcome']];w.writerow(row);print(' | '.join(row),flush=True)
