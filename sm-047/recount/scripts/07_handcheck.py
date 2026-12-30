import importlib.util,random,re,os,time,html,urllib.request
s=importlib.util.spec_from_file_location('a','scripts/03_analyse.py');a=importlib.util.module_from_spec(s);s.loader.exec_module(a)
E=[q for q in a.rows if q['era']];random.seed(777)
for q in random.sample(E,15):
  f=f"raw/pages/{q['id']}.html"
  if not os.path.exists(f):
    open(f,'wb').write(urllib.request.urlopen(urllib.request.Request(f"https://status.harness.io/incidents/{q['id']}",headers={'User-Agent':'second-measurements/1.0'}),timeout=60).read());time.sleep(1.5)
  t=re.sub(r'(?s)<(script|style).*?</\1>','',open(f).read());t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',t)))
  g=lambda k:(re.search(k+r' .*?Posted (\w{3} \d+ ?, \d{4} - [\d:]+ \w+)',t) or [0,None])[1]
  print(q['id'],q['impact'],'| page postmortem',g('Postmortem'),'| page resolved',g('Resolved'),'| mine pub',str(q['pub'] and q['pub'].astimezone(a.PT))[:16],'shown',str(q['shown'].astimezone(a.PT))[:16],'clock',str(q['resolved'].astimezone(a.PT))[:16],'h',q['h'] and round(q['h'],1),q['outcome'])
