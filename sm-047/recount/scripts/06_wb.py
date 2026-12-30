import importlib.util,json,re,datetime as D
s=importlib.util.spec_from_file_location('a','scripts/03_analyse.py');a=importlib.util.module_from_spec(s);s.loader.exec_module(a)
Q={q['id']:q for q in a.rows if q['era'] and q['pub']}
for t,u,c in json.load(open('raw/cdx_inc.json'))[1:]:
  m=re.search(r'incidents/(\w{12})',u)
  if m and m[1] in Q:
    q=Q[m[1]];T=D.datetime.strptime(t,'%Y%m%d%H%M%S').replace(tzinfo=D.timezone.utc)
    if q['resolved']+D.timedelta(hours=48)<T<q['pub']: print(t,u,q['resolved'],q['pub'],round(q['h']/24,1))
