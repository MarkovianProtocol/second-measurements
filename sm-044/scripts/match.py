# Match SM-040 late base-update package changes to published distro security notices (OSV dumps).
import json,csv,sys,re,zipfile,statistics,collections
from datetime import datetime,timedelta,timezone
B='/Users/colinwinter/second-measurements/dotnet/'; R=B+'sm044/data/raw/'
def P(s):
    s=s.replace('Z','+00:00'); s=re.sub(r'\.(\d+)',lambda m:'.'+(m.group(1)+'000000')[:6],s)
    return datetime.fromisoformat(s).astimezone(timezone.utc)
# ---- version comparison ----
def _order(c):
    if c=='~': return -1
    if c.isalpha(): return ord(c)
    return 0 if c=='' else ord(c)+256
def _vcmp(a,b):
    while a or b:
        ta=re.match(r'^\D*',a).group(); tb=re.match(r'^\D*',b).group(); a=a[len(ta):]; b=b[len(tb):]
        for i in range(max(len(ta),len(tb))):
            x=_order(ta[i] if i<len(ta) else ''); y=_order(tb[i] if i<len(tb) else '')
            if x!=y: return (x>y)-(x<y)
        na=re.match(r'^\d*',a).group(); nb=re.match(r'^\d*',b).group(); a=a[len(na):]; b=b[len(nb):]
        x=int(na or 0); y=int(nb or 0)
        if x!=y: return (x>y)-(x<y)
    return 0
def dpkg_cmp(a,b):
    def sp(v):
        e,_,r=v.partition(':') if ':' in v else ('0',None,v)
        if ':' not in v: e,r='0',v
        u,_,d=r.rpartition('-') if '-' in r else (r,None,'0')
        return int(e),u,d
    ea,ua,da=sp(a); eb,ub,db=sp(b)
    if ea!=eb: return (ea>eb)-(ea<eb)
    return _vcmp(ua,ub) or _vcmp(da,db)
def rpmvercmp(a,b):
    if a==b: return 0
    sa=re.findall(r'\d+|[a-zA-Z]+',a); sb=re.findall(r'\d+|[a-zA-Z]+',b)
    for x,y in zip(sa,sb):
        if x.isdigit() and y.isdigit():
            x,y=int(x),int(y)
            if x!=y: return (x>y)-(x<y)
        elif x.isdigit()!=y.isdigit(): return 1 if x.isdigit() else -1
        elif x!=y: return (x>y)-(x<y)
    return (len(sa)>len(sb))-(len(sa)<len(sb))
def rpm_cmp(a,b):
    a=re.sub(r'\.(azl3|cm2)$','',a); b=re.sub(r'\.(azl3|cm2)$','',b)
    va,_,ra=a.rpartition('-'); vb,_,rb=b.rpartition('-')
    return rpmvercmp(va,vb) or rpmvercmp(ra,rb)
def apk_cmp(a,b):
    def sp(v):
        m=re.match(r'^(.*?)(?:-r(\d+))?$',v); return m.group(1),int(m.group(2) or 0)
    (va,ra),(vb,rb)=sp(a),sp(b)
    return _vcmp(va,vb) or (ra>rb)-(ra<rb)
# ---- events ----
rows={}
for r in csv.DictReader(open(B+'sm040/out/rows.csv')):
    if r['late_12h']=='True' and r['class']!='Windows': rows[r['family']+'@'+r['base_update_time']]=r
diffs={**json.load(open(B+'sm044/data/hub_diffs.json')),**json.load(open(B+'sm044/data/mcr_diffs.json'))}
ALP={'libcrypto3':'openssl','libssl3':'openssl','busybox-binsh':'busybox','ssl_client':'busybox','ca-certificates-bundle':'ca-certificates','alpine-release':'alpine-base','musl-utils':'musl','libapk':'apk-tools'}
def eco_of(fam):
    if fam.startswith('debian:'): return 'Debian:12' if 'bookworm' in fam else None
    if fam.startswith('alpine:'): return 'Alpine:v'+fam.split(':')[1]
    if fam.startswith('ubuntu'): return 'Ubuntu:'+fam.split(':')[1]+':LTS'
    if fam.startswith('azurelinux'): return 'Azure Linux:3' if ':3.0' in fam else 'Azure Linux:4'
    if fam.startswith('cbl-mariner'): return 'Azure Linux:2'
changes=[]   # (key, eco, src, old, new, binaries)
for k,r in rows.items():
    d=diffs.get(k)
    if d is None: print('NO DIFF',k); continue
    eco=eco_of(r['family']); grp={}
    for c in d.get('changes',[]):
        p=c['pkg']
        if k.startswith('debian'):
            if p.startswith('bin:'): continue
            src,o,n=p,c['old'],c['new']
        elif k.startswith('alpine'):
            src,o,n=ALP.get(p,p),c['old'],c['new']
        elif k.startswith('ubuntu'):
            src,o,n=c['src'],c.get('src_ver_old') or c['old'],c.get('src_ver_new') or c['new']
        else:
            s=c.get('src')
            src=re.match(r'^(.+)-[^-]+-[^-]+\.src\.rpm$',s).group(1) if s and s.endswith('.src.rpm') else p
            o,n=c['old'],c['new']
        if o is None or n is None: continue
        g=grp.setdefault(src,dict(old=o,new=n,bins=[]))
        g['bins'].append(p)
    for src,g in grp.items(): changes.append((k,eco,src,g['old'],g['new'],g['bins']))
want=collections.defaultdict(set)
for k,eco,src,o,n,b in changes: want[eco].add(src)
# ---- advisories ----
NOTICE=re.compile(r'^(USN|DSA|DLA|ALPINE|AZL)-')
adv=collections.defaultdict(list)   # (eco,src) -> list
sev={}
for z in ['osv_Ubuntu.zip','osv_Debian.zip','osv_Alpine.zip','osv_Azure_Linux.zip']:
    Z=zipfile.ZipFile(R+z)
    for nm in Z.namelist():
        d=json.loads(Z.read(nm)); i=d['id']
        rec=i.startswith('UBUNTU-CVE') or i.startswith('DEBIAN-CVE')
        if rec:
            for s_ in d.get('severity',[]) or []:
                if s_.get('type')=='Ubuntu': sev[('Ubuntu',i[7:])]=s_.get('score')
        elif not NOTICE.match(i): continue
        for a in d.get('affected',[]):
            e=a['package']['ecosystem']; nme=a['package']['name']
            if nme not in want.get(e,()): continue
            for rg in a.get('ranges',[]):
                for ev in rg['events']:
                    if 'fixed' in ev:
                        adv[(e,nme)].append(dict(id=i,kind='cve_record_only' if rec else 'notice',published=d.get('published'),fixed=ev['fixed'],
                          cves=sorted(u for u in d.get('upstream',[]) if u.startswith('CVE-')) or ([d['aliases']] if 0 else [x for x in d.get('aliases',[]) if x.startswith('CVE-')]) or ([i[7:]] if i.startswith('ALPINE-CVE') else []),
                          summary=(d.get('summary') or '')[:120]))
# Debian urgency from the security tracker
dt=json.load(open(R+'debian_tracker.json'))
# Azure Linux severity from OVAL
import xml.etree.ElementTree as ET
ovdate={}
for f,eco in [('azurelinux-3.0-oval.xml','Azure Linux:3'),('cbl-mariner-2.0-oval.xml','Azure Linux:2')]:
    ns={'d':'http://oval.mitre.org/XMLSchema/oval-definitions-5'}
    for df in ET.parse(R+f).getroot().iter('{http://oval.mitre.org/XMLSchema/oval-definitions-5}definition'):
        md=df.find('d:metadata',ns); t=md.findtext('d:title',namespaces=ns) or ''
        m=re.match(r'^(CVE-\S+) affecting package (\S+)',t)
        if m:
            sev[(eco,m.group(1),m.group(2))]=md.findtext('d:severity',namespaces=ns)
            ovdate[(eco,m.group(1),m.group(2))]=md.findtext('d:advisory_date',namespaces=ns)
CMP=lambda eco:(dpkg_cmp if eco.startswith(('Debian','Ubuntu')) else apk_cmp if eco.startswith('Alpine') else rpm_cmp)
out=[]
for k,eco,src,o,n,bins in changes:
    r=rows[k]; cmp=CMP(eco); t0=P(r['base_update_time']); t1=P(r['all_core_ga_rebuilt']) if r['all_core_ga_rebuilt'] else None
    for a in adv.get((eco,src),[]):
        f=a['fixed']
        try:
            if not (cmp(o,f)<0 and cmp(f,n)<=0): continue
        except Exception as ex: print('cmp fail',eco,src,o,f,n,ex); continue
        pub=a['published']
        if eco.startswith('Azure') and a['cves'] and ovdate.get((eco,a['cves'][0],src)): pub=ovdate[(eco,a['cves'][0],src)]; a=dict(a,pub_src='OVAL advisory_date')
        a=dict(a,published=pub); ap=P(pub) if pub else None
        promise=t0+timedelta(hours=12)
        start=max(promise,ap) if ap else promise
        beyond=max(0,(t1-start).total_seconds()/3600) if t1 else None
        cves=a['cves']
        sv=[]
        for c in cves:
            if eco.startswith('Ubuntu'): sv.append(sev.get(('Ubuntu',c)) or '')
            elif eco.startswith('Debian'): sv.append(((dt.get(src,{}).get(c,{}).get('releases',{}).get('bookworm',{}) or {}).get('urgency')) or '')
            elif eco.startswith('Azure'): sv.append(sev.get((eco,c,src)) or '')
            else: sv.append('')
        out.append(dict(late_update_id=k,family=r['family'],distro_class=r['class'],ecosystem=eco,base_published=t0.isoformat(),
            net_rebuilt=t1.isoformat() if t1 else '',lag_h=round(float(r['lag_all_core_ga_h']),2),hours_late_beyond_12=round(float(r['lag_all_core_ga_h'])-12,2),
            package=src,binaries=' '.join(bins),old_version=o,new_version=n,fixed_version=f,advisory_id=a['id'],kind=a['kind'],date_source=a.get('pub_src') or ('OSV published (= CVE publication date; secdb has no dates)' if eco.startswith('Alpine') else 'OSV published'),cve_ids=' '.join(cves),
            advisory_published=a['published'] or '',advisory_before_rebuild=(ap<t1) if (ap and t1) else '',
            advisory_before_base=(ap<=t0) if ap else '',hours_exposed_beyond_promise=round(beyond,2) if beyond is not None else '',
            severity=' '.join(sorted(set(x for x in sv if x))),advisory_summary=a['summary']))
json.dump(dict(changes=[dict(key=c[0],eco=c[1],src=c[2],old=c[3],new=c[4],bins=c[5]) for c in changes],matches=out),open(B+'sm044/data/match_raw.json','w'),indent=1)
for x in out: print(x['late_update_id'][:45],x['package'],x['old_version'],'->',x['new_version'],x['advisory_id'],x['cve_ids'][:60],x['advisory_published'][:16],x['hours_exposed_beyond_promise'],x['severity'])
