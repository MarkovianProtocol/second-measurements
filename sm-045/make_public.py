#!/usr/bin/env python3
"""Cut the raw downloads in data/ down to the fields count.py reads. No accounts, authors, comments or message bodies are copied.
Usage: make_public.py OUT_DIR"""
import html,json,os,re,shutil,sys
H=os.path.dirname(os.path.abspath(__file__));D=os.path.join(H,'data');O=os.path.join(sys.argv[1],'data')
def J(p): return json.load(open(os.path.join(D,p)))
def W(p,x):
    q=os.path.join(O,p);os.makedirs(os.path.dirname(q),exist_ok=True)
    with open(q,'w') as f: f.write(x if isinstance(x,str) else json.dumps(x,indent=0,ensure_ascii=False))
def R(p): return open(os.path.join(D,p),encoding='utf8',errors='ignore').read()
cves=lambda t:' '.join(sorted(set(re.findall(r'CVE-\d{4}-\d+',t or ''))) or (['CVE-'] if 'CVE-' in (t or '') else []))
LANGS=['node','python','php','go','rust','ruby','elixir','openjdk','clojure']
for l in ('node','rust','ruby','elixir','clojure'):
    W(f'up/gh_{l}.json',[dict(tag_name=r['tag_name'],published_at=r['published_at'],prerelease=r['prerelease'],body=cves(r.get('body'))) for r in J(f'up/gh_{l}.json')])
for m in (8,11,17,21,23,24,25,26,27):
    W(f'up/temurin{m}.json',[dict(tag_name=r['tag_name'],published_at=r['published_at'],prerelease=r['prerelease'],assets=[dict(name=a.get('name'),created_at=a['created_at']) for a in r['assets']]) for r in J(f'up/temurin{m}.json')])
W('up/node_index.json',[dict(version=x['version'],date=x['date'],security=x['security']) for x in J('up/node_index.json')])
W('up/python_releases.json',[dict(name=x['name'],release_date=x['release_date']) for x in J('up/python_releases.json')])
for v in ('8.1','8.2','8.3','8.4','8.5','8.6'):
    W(f'up/php_{v}.json',{k:{a:x[a] for a in('date','tags') if a in x} if isinstance(x,dict) else x for k,x in J(f'up/php_{v}.json').items()})
W('up/rust_manifest.json',{k:dict(head=re.search(r'date = "(.*?)"',x['head'])[0]) for k,x in J('up/rust_manifest.json').items()})
W('up/ruby_releases.yml',''.join(f'- version: {v}\n  date: {d}\n' for v,d in re.findall(r'- version: (\S+)\n  date: (\S+)',R('up/ruby_releases.yml'))))
W('up/pyenv_added.txt',''.join(l+'\n' for l in R('up/pyenv_added.txt').splitlines() if l.startswith('@') or re.search(r'python-build/3\.\d+\.\d+$',l)))
W('up/go_release.html',R('up/go_release.html'))
for f in ('3.9','3.10','3.11','3.12','3.13','3.14','3.15'):   # changelog: section markers and the CVE numbers in each
    t=R(f'sec/python_{f}.html');ms=list(re.finditer(r'<section id="python-\d+-\d+-\d+-[^"]*"?',t));o=''
    for i,m in enumerate(ms): o+=m[0]+'> '+cves(t[m.start():ms[i+1].start() if i+1<len(ms) else len(t)])+' </section>\n'
    W(f'sec/python_{f}.html',o)
text=lambda t:html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'(?s)<(script|style|nav|header|footer).*?</\1>',' ',t)))
for f in sorted(os.listdir(os.path.join(D,'sec'))):
    if f.startswith('ruby_'):
        x=text(R('sec/'+f));i=x.find('Released');W('sec/'+f,'Released '+cves(x[i:]) if i>=0 else '')
W('cimg_commits.json',{l:[dict(sha=c['sha'],time=c['time'],tags=c['tags'],subject=c['subject'] if '[release]' in c['subject'].lower() else '') for c in v] for l,v in J('cimg_commits.json').items()})
for l in LANGS:
    if os.path.exists(os.path.join(D,f'gh/checks_{l}.json')):
        W(f'gh/checks_{l}.json',{s:dict(checks=[{k:c[k] for k in('name','conclusion','completed_at')} for c in x['checks'] if c['name']=='main-wf']) if isinstance(x.get('checks'),list) else {} for s,x in J(f'gh/checks_{l}.json').items()})
    h=J(f'hub/{l}.json');W(f'hub/{l}.json',dict(read_at=h['read_at'],tags=[dict(name=t['name'],tag_last_pushed=t['tag_last_pushed'],digest=t.get('digest')) for t in h['tags']]))
P={r['number']:r for r in J('gh/pulls_openjdk.json')}
W('openjdk_pull_requests.json',[{k:P[n].get(k) for k in('number','title','created_at','closed_at','merged_at','html_url')} for n in (226,227,250,251,252,253,254,255,257,258,259,262,264,265,266,280) if n in P])
