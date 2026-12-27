import json,sys
sys.path.insert(0,sys.argv[1]+'/scripts')
from dpkgver import cmp
U=json.load(open(sys.argv[1]+'/dl/ubuntu/usn_2026.json'))
# binary -> source per release from USN data
b2s={}
for x in U:
    for rel,pk in (x.get('release_packages') or {}).items():
        src=None
        for p in pk:
            if p.get('is_source'): src=p['name']
        for p in pk:
            if not p.get('is_source'):
                sl=p.get('source_link') or ''
                b2s[(rel,p['name'])]=sl.rsplit('/',1)[-1] if sl else src
diffs=json.load(open(sys.argv[2]))
REL={'22.04':'jammy','24.04':'noble','26.04':'resolute'}
out={}
for k,v in diffs.items():
    if 'ubuntu' not in k: continue
    rel=REL[k.split(':')[1].split('@')[0]]
    old=dict(a.split('=',1) for a in v['removed']); new=dict(a.split('=',1) for a in v['added'])
    hits=[]
    for b,nv in new.items():
        ov=old.get(b); src=b2s.get((rel,b))
        for x in U:
            for p in (x.get('release_packages') or {}).get(rel,[]):
                if p.get('is_source') and p['name']==src and cmp(p['version'],nv)<=0 and (ov is None or cmp(p['version'],ov)>0):
                    hits.append({'binary':b,'old':ov,'new':nv,'src':src,'usn':x['id'],'published':x['published'],'fixed':p['version'],'cves':x.get('cves_ids') or [c if isinstance(c,str) else c.get('id') for c in x.get('cves',[])]})
        if not src: hits.append({'binary':b,'old':ov,'new':nv,'src':None,'usn':None})
    out[k]=hits
json.dump(out,open(sys.argv[3],'w'),indent=1)
for k,h in out.items():
    print(k[:60])
    seen=set()
    for x in h:
        key=(x['binary'],x['usn'])
        if key in seen: continue
        seen.add(key); print('   ',x['binary'],x['old'],'->',x['new'],x['src'],x['usn'],x.get('published'),len(x.get('cves') or []))
