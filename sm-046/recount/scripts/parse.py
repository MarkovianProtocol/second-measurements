import csv,gzip,json,glob,re,collections,datetime as D
R='pdb_recount/raw/'
def pd(s):
  s=s.strip()
  if not s or s in('n/a','?'):return None
  m=re.match(r'(\d{4})-(\d\d)-(\d\d)',s)
  if m:return D.date(*map(int,m.groups()))
  m=re.match(r'([A-Z][a-z]{2})\s+(\d+)\s+(\d{4})',s)
  return D.datetime.strptime(' '.join(m.groups()),'%b %d %Y').date() if m else None
def csvsnap(s):
  o={};bad=0
  for l in open(R+s+'_status_query.csv',encoding='latin1'):
    p=re.findall(r"'((?:[^']|'')*)'(?=,|\s*$)",l) # leading fields have no quotes
    m=re.match(r"'([^']*)','([^']*)','([^']*)','([^']*)','([^']*)','([^']*)','([^']*)'",l)
    if not m or m[1]=='Structure_ID':
      bad+=0 if m else 1;continue
    dep=pd(m[4])
    if dep: o[m[2].upper()]=(m[3],dep,pd(m[5]) or pd(m[7]),pd(m[6]))
    else: bad+=1
  return o,bad
def jsnap(f):
  o={}
  for k,v in json.load(gzip.open(f)).items():
    g=lambda n:pd(v.get(n) or '')
    o[k.upper()]=(v['status_code'],g('deposit_date'),g('hold_date_coordinates') or g('hold_date_structure_factors'),max([x for x in(g('deposit_date_structure_factors'),g('deposit_date_coordinates')) if x] or [None]) if (g('deposit_date_structure_factors') or g('deposit_date_coordinates')) else None)
  return o
def snaps():
  S={}
  for f in sorted(glob.glob(R+'*_status_query.csv')):
    s=f.split('/')[-1][:8];o,b=csvsnap(s);S[D.datetime.strptime(s,'%Y%m%d').date()]=o
  S[D.date(2026,12,26)]=jsnap(R+'unrel_now.json.gz')
  return S
if __name__=='__main__':
  for s,o in snaps().items():
    c=collections.Counter(v[0] for v in o.values())
    h=[(k,v) for k,v in o.items() if v[0] in('HPUB','HOLD')]
    over=[v for k,v in h if (s-v[1]).days>379]
    ext=[(v[2]-v[1]).days for k,v in h if v[2]]
    print(s,dict(c.most_common(7)),'held',len(h),'>379d',len(over),'hasHoldDate',len(ext),'hold>380d',sum(e>380 for e in ext),collections.Counter(round(e/30.4) for e in ext if e>380).most_common(4),'REL-in-list',c.get('REL',0))
  for y in range(2022,2027):
    f=glob.glob(R+f'{y}01*_unrel.json.gz')[0];o=jsnap(f);s=D.datetime.strptime(f.split('/')[-1][:8],'%Y%m%d').date();c=snaps_c=csvsnap(f.split('/')[-1][:8])[0]
    print(y,len(o),len(c),'status mismatch',sum(o[k][0]!=c[k][0] for k in o if k in c),'date mismatch',sum(o[k][1]!=c[k][1] for k in o if k in c),'hold mismatch',sum(o[k][2]!=c[k][2] for k in o if k in c))
