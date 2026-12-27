import re,json,sys,csv
sys.path.insert(0,sys.argv[1]+'/scripts')
from dpkgver import cmp
root=sys.argv[1]; sm040=sys.argv[2]
def oval(fn):
    t=open(fn,encoding='utf-8').read(); out=[]
    for m in re.finditer(r'<title>(CVE-[\d-]+) affecting package (\S+) for versions less than (\S+)</title>.*?<advisory_date>([^<]+)</advisory_date>',t,re.S):
        out.append((m.group(1),m.group(2),m.group(3),m.group(4)))
    return out
OV={'azurelinux':oval(root+'/dl/side/azurelinux-3.0-oval.xml'),'cbl-mariner':oval(root+'/dl/side/cbl-mariner-2.0-oval.xml')}
diffs=json.load(open(sm040+'/data/mcr_pkg_diff.json'))
ev={x['base_digest'].split('=')[-1]:x for x in csv.DictReader(open(sm040+'/out/rows.csv')) if x['late_12h']=='True'}
res=[]
def strip(v): return re.sub(r'\.(azl3|cm2)$','',v)
for k,v in diffs.items():
    fam='azurelinux' if k.startswith('azurelinux') else 'cbl-mariner' if k.startswith('cbl-mariner') else None
    if not fam: continue
    dig=k.split('@')[1]; e=ev.get(dig)
    sep='\t' if '\t' in ''.join(v['added']) else '='
    old=dict(a.split(sep,1) for a in v['removed']); new=dict(a.split(sep,1) for a in v['added'])
    for p,nv in new.items():
        ov=old.get(p)
        for cve,pk,lt,ad in OV[fam]:
            if pk==p and ov and cmp(strip(ov),lt)<0 and cmp(strip(nv),lt)>=0:
                res.append({'base':k.split('@')[0],'digest':dig,'base_time':e['base_update_time'] if e else None,'rebuilt':e['all_core_ga_rebuilt'] if e else None,'pkg':p,'old':ov,'new':nv,'cve':cve,'fixed_lt':lt,'advisory_date':ad,'advisory_before_rebuild':(ad<(e['all_core_ga_rebuilt'] if e else ''))})
json.dump(res,open(root+'/side_azure_mariner.json','w'),indent=1)
from collections import defaultdict
g=defaultdict(set)
for r in res: g[(r['base'],r['base_time'])].add((r['pkg'],r['cve'],r['advisory_date'][:10],r['advisory_before_rebuild']))
for k,s in sorted(g.items(),key=lambda x:x[0][1] or ''):
    print(k); [print('   ',x) for x in sorted(s)]
print('events',len(g),'cves',len({r['cve'] for r in res}))
