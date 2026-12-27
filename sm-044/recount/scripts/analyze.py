import re,json,sys,csv,statistics,datetime as D
root=sys.argv[1]
sys.path.insert(0,root+'/scripts')
from dpkgver import cmp
def p(s):
    s=s.replace('Z','+00:00')
    if s[-6] not in '+-': s=s+'+00:00'   # USN 'published' has no zone; treated as UTC
    main,tz=s[:-6],s[-6:]
    if '.' in main:
        a,b=main.split('.'); main=a+'.'+b[:6].ljust(6,'0')
    return D.datetime.fromisoformat(main+tz)
W=json.load(open(root+'/window_images.json'))
PK=json.load(open(root+'/dotnet_dpkg.json'))
UH=json.load(open(root+'/usn_hits.json'))
DEB=[ # from DSA/DLA lists + list archive Date headers (see dl/debian)
 ('2025-04-08T03:50:50+00:00',[('xz-utils',['liblzma5','xz-utils'],'5.4.1-0.2','5.4.1-1','DSA-5895-1','2025-04-05T11:23:03+00:00',['CVE-2025-31115'])]),
 ('2026-06-11T03:53:40+00:00',[('gnutls28',['libgnutls30'],'3.7.9-2+deb12u6','3.7.9-2+deb12u7','DSA-6281-1','2026-05-19T20:43:27+00:00',None),
                               ('libgcrypt20',['libgcrypt20'],'1.10.1-3','1.10.1-3+deb12u1','DSA-6294-1','2026-05-22T21:50:33+00:00',None)]),
 ('2026-11-05T08:49:11+00:00',[('apt',['apt','libapt-pkg6.0'],'2.6.1','2.6.2','DLA-4880-1','2026-11-04T12:46:36+00:00',None),
                               ('tzdata',['tzdata'],'2026e-0+deb12u1','2026f-0+deb12u1','DLA-4867-1','2026-10-29T15:40:18+00:00',[])]),
]
bl=json.load(open(root+'/dl/debian/bulletins.json')); blid={b['id']:b for b in bl}
fixes={}  # T0 -> list of fix dicts
for T0,fl in DEB:
    for src,bins,old,new,bid,pub,cves in fl:
        fixes.setdefault(T0,[]).append({'src':src,'bins':bins,'old':old,'fixed':new,'bulletin':bid,'published':pub,'cves':cves if cves is not None else blid[bid]['cves']})
# Ubuntu: map diff key -> event T0 via base digest in window_images
for e in W:
    if 'ubuntu' not in e['family']: continue
    for k,h in UH.items():
        if k.split('@')[1] in e['base_digest']:
            g={}
            for x in h:
                if not x['usn']: continue
                f=g.setdefault((x['src'],x['usn']),{'src':x['src'],'bins':[],'old':x['old'],'fixed':x['fixed'],'bulletin':x['usn'],'published':x['published'],'cves':x['cves']})
                f['bins'].append(x['binary'])
            fixes[e['T0']]=list(g.values())
rows=[];per_update=[]
for e in W:
    T0=p(e['T0']);T1=p(e['T1']);clock=T0+D.timedelta(hours=12)
    fl=fixes.get(e['T0'],[])
    upd={'family':e['family'],'base_time':e['T0'],'net_rebuilt_all':e['T1'],'sm040_lag_h':round((T1-T0).total_seconds()/3600,2),'qualifying':[],'n_candidate_fixes':len(fl)}
    for f in fl:
        pub=p(f['published'])
        vul=[];fixedimg=[];absent=[];unk=[]
        for im in [i for i in e['images'] if not re.search(r'preview|rc',i['ver'])]:
            ref=im['live_at_T0']; d=PK.get(ref)
            if not d or d['pkgs'] is None: unk.append(im['dockerfile']);continue
            have=[(b,d['pkgs'][b]['version']) for b in f['bins'] if b in d['pkgs']]
            if not have: absent.append(im['dockerfile']);continue
            if any(cmp(v,f['fixed'])<0 for b,v in have): vul.append((im,have))
            else: fixedimg.append((im['dockerfile'],have))
        security=len(f['cves'])>0
        start=max(clock,pub)
        if vul:
            end=max(p(im['rebuild'][1]) for im,_ in vul)
        else: end=None
        q= bool(vul) and security and pub< (end or T1)
        hp=round((end-start).total_seconds()/3600,2) if end else None
        r={'family':e['family'],'base_time':e['T0'],'package_src':f['src'],'binaries':' '.join(f['bins']),'base_old':f['old'],'fixed_version':f['fixed'],
           'bulletin':f['bulletin'],'bulletin_published':f['published'],'n_cves':len(f['cves']),'cves':' '.join(f['cves']),
           'n_net_images_checked':len([i for i in e['images'] if not re.search(r'preview|rc',i['ver'])]),'n_vulnerable':len(vul),'n_already_fixed':len(fixedimg),'n_pkg_absent':len(absent),'n_unknown':len(unk),
           'vulnerable_versions':' '.join(sorted({f'{b}={v}' for _,h in vul for b,v in h})),
           'already_fixed_examples':' '.join(sorted({f'{b}={v}' for _,h in fixedimg for b,v in h}))[:200],
           'clock_start':start.isoformat(),'last_vulnerable_rebuild':end.isoformat() if end else '','hours_past_promise':hp,
           'qualifies':q,'note':'' if security else 'no CVE in bulletin (tzdata data update); not counted'}
        rows.append(r)
        if q: upd['qualifying'].append(r)
    upd['hours_past']=max((r['hours_past_promise'] for r in upd['qualifying']),default=None)
    per_update.append(upd)
cols=list(rows[0].keys())
with open(root+'/rows.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,cols);w.writeheader();[w.writerow(r) for r in rows]
q=[u for u in per_update if u['qualifying']]
hp=[u['hours_past'] for u in q]
bul={r['bulletin'] for u in q for r in u['qualifying']}
cves={c for u in q for r in u['qualifying'] for c in r['cves'].split()}
worst=sorted(q,key=lambda u:-u['hours_past'])[:5]
S={'late_updates_total':45,'late_updates_debian_ubuntu':len(W),'late_updates_with_qualifying_formal_bulletin_fix':len(q),
   'distinct_bulletins':len(bul),'bulletins':sorted(bul),'distinct_cves':len(cves),
   'hours_past_promise_median':statistics.median(hp) if hp else None,'hours_past_promise_max':max(hp) if hp else None,
   'clock':'start = max(base publish + 12 h, bulletin publish); end = own rebuild time of the last in-scope amd64 .NET image (runtime-deps/runtime/aspnet/sdk) that carried a version below the bulletin fix',
   'per_update':[{'family':u['family'],'base_time':u['base_time'],'hours_past':u['hours_past'],'bulletins':sorted({r['bulletin'] for r in u['qualifying']}),'packages':sorted({r['package_src'] for r in u['qualifying']})} for u in per_update],
   'worst5':[{'family':u['family'],'base_time':u['base_time'],'hours_past':u['hours_past'],'fixes':[(r['package_src'],r['bulletin'],r['bulletin_published'],r['vulnerable_versions'],r['fixed_version'],r['last_vulnerable_rebuild']) for r in u['qualifying']]} for u in worst]}
json.dump(S,open(root+'/summary.json','w'),indent=1)
print(json.dumps({k:v for k,v in S.items() if k not in('per_update','worst5')},indent=1))
for r in rows: print(r['family'][-12:],r['base_time'][:16],r['package_src'],r['bulletin'],'vul',r['n_vulnerable'],'fixed',r['n_already_fixed'],'abs',r['n_pkg_absent'],'unk',r['n_unknown'],r['hours_past_promise'],r['qualifies'],r['vulnerable_versions'][:80],'|',r['already_fixed_examples'][:80])
