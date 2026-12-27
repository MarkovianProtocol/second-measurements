import re,sys,json
out=[]
for fn in sys.argv[1:-1]:
    cur=None
    for line in open(fn,encoding='utf-8',errors='replace'):
        m=re.match(r'^\[(\d+ \w+ \d{4})\] (D[SL]A-[\d-]+) (\S+)',line)
        if m:
            cur={'date':m.group(1),'id':m.group(2),'src':m.group(3),'title':line.strip(),'cves':[],'fix':{}};out.append(cur);continue
        if cur is None: continue
        m=re.match(r'^\s+\{(.*)\}',line)
        if m: cur['cves']=m.group(1).split();continue
        m=re.match(r'^\s+\[(\w+)\] - (\S+) (\S+)',line)
        if m: cur['fix'].setdefault(m.group(1),{})[m.group(2)]=m.group(3)
        m2=re.match(r'^\s+NOTE',line)
json.dump(out,open(sys.argv[-1],'w'),indent=0)
print(len(out))
