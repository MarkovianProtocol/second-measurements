# usage: python3 -I parse_tracker.py tracker.html out.csv
import sys,re,csv,json
t=open(sys.argv[1],encoding='utf-8',errors='replace').read()
i=t.find('Date of 60-Day Response,Latest Action')
seg=t[i:]
end=seg.find('MCDSCMSCommonTable\\"',100)  # crude; rows appear contiguous
chunks=seg.split('{\\"type\\":\\"MCDSCMSCommonTableRow\\"')[1:]
def dec(s):
    try: return json.loads('"'+s.replace('\\\\','\\').replace('\\"','"').replace('"','\\"')+'"')
    except Exception: return s
rows=[]
for c in chunks:
    href=re.search(r'href\\":\\"([^\\"]*(?:\\\\\\/[^\\"]*)*)\\"',c)
    texts=re.findall(r'children\\":\[\\"((?:[^\\]|\\(?!"\]))*?)\\"\]',c)
    texts=[re.sub(r'\s+',' ',x.replace('\\\\n',' ').replace('\\n',' ')).strip() for x in texts]
    h=href.group(1).replace('\\\\/','/').replace('\\/','/') if href else ''
    slug=h.rstrip('/').split('/')[-1]
    rows.append([slug]+texts[:5]+[len(texts)])
w=csv.writer(open(sys.argv[2],'w',newline=''))
w.writerow(['slug','name','rec','date60','action','status','ntexts'])
for r in rows: w.writerow(r)
print(len(rows))
import collections
print(collections.Counter(r[-1] for r in rows))
