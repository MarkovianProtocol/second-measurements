# usage: python3 -I parse_ob.py pages_dir out.csv
import sys,re,html,os,csv,datetime as dt
D=r'(January|February|March|April|May|June|July|August|September|October|November|December) (\d{1,2}), (20\d\d)'
MN={m:i+1 for i,m in enumerate('January February March April May June July August September October November December'.split())}
def todate(m): return dt.date(int(m[3]),MN[m[1]],int(m[2])).isoformat()
out=[]
for fn in sorted(os.listdir(sys.argv[1])):
    t=open(os.path.join(sys.argv[1],fn),encoding='utf-8',errors='replace').read()
    if len(t)<5000: continue
    canon=re.search(r'<link rel="canonical" href="([^"]+)"',t)
    txt=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
    L=[l.strip() for l in html.unescape(re.sub(r'<[^>]+>','\n',txt)).split('\n') if l.strip()]
    try: k=L.index('Search',30)
    except ValueError: k=30
    # header block: type, case numbers, title, date
    hdr=L[k+1:k+12]
    typ=next((x for x in hdr if re.search(r'(?i)decision$|advisory opinion$',x)),'')
    # 'Type of Decision' is a label; the value (Standard, Expedited, Summary...) is the next line
    if typ=='Type of Decision' or not typ:
        j=next((i for i in range(k,min(len(L),k+40)) if L[i]=='Type of Decision'),None)
        typ=(L[j+1]+' Decision') if j is not None and j+1<len(L) else typ
    if fn.startswith('pao-') or re.match(r'PAO-\d',' '.join(hdr)): typ='Policy Advisory Opinion'
    date=None; title=''
    for j,x in enumerate(hdr):
        m=re.fullmatch(D,x)
        if m: date=todate(m); title=hdr[j-1]; break
    pub=[todate(m) for m in re.finditer('Published on '+D,'\n'.join(L))]
    body='\n'.join(L)
    nimpl=len(re.findall(r'(?i)will consider this (?:recommendation )?implemented',body))
    hasrec=bool(re.search(r'(?m)^(\d+\.\s*)?(Policy Advisory Statement: )?Recommendations?$',body.split('Recommendation Tracker',1)[-1]))
    meta_links=sorted(set(re.findall(r'transparency\.meta\.com/[^"\s<]*oversight-board-cases/([^"/\s<?#]+)',t)))
    out.append([fn[:-5],canon.group(1) if canon else '',typ,title,date,min(pub) if pub else '',max(pub) if pub else '',nimpl,int(hasrec),';'.join(meta_links)])
w=csv.writer(open(sys.argv[2],'w',newline=''))
w.writerow(['ob_id','url','type','title','header_date','pub_min','pub_max','n_impl_clauses','has_rec_section','meta_slugs_linked'])
w.writerows(out); print(len(out))
