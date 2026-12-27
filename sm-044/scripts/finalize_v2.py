# SM-044 v2 (26 Dec 2026): applies the skeptic gate's must-fixes A/B/C and the recount reconciliation.
# Inputs (read as data only):
#   out/rows_first_count.csv             first-count rows (exactly what scripts/finalize.py writes as out/rows.csv; kept under this name)
#   out/summary_first_count.json         first-count summary (finalize.py's summary plus the strict USN/DSA/DLA block and three
#                                         headline keys added by hand in the first count; only copied into first_count_before_gate)
#   data/advisories_used.json            the OSV records this count uses, extracted from data/raw/osv_*.zip by
#                                         scripts/extract_advisories.py (27 Dec 2026; the dumps are not in the Zenodo archive)
#   ../sm040/out/rows.csv                 SM-040 late events, lags, first/all-core rebuild
#   ../sm044_recount/window_images.json   .NET images live at each base update (Debian/Ubuntu), from image-info history
#   ../sm044_recount/dotnet_dpkg.json     dpkg status of those 126 images, pulled by digest from MCR (amd64)
#   data/gate_stale_runtime_deps.json     gate's own pull of the stale runtime-deps image per window (all 21 updates)
#   data/raw/{azurelinux-3.0,cbl-mariner-2.0}-oval.xml, data/mcr_diffs.json   for the Azure/Mariner side feed
# Writes out/rows.csv (adds presence + headline columns), out/summary.json.
# 27 Dec 2026 reproducibility fix: inputs moved off the unpublished .bak files and the OSV dumps (see above); the recount files
# are read from ../sm044_recount/ when present, else from recount/ in this folder (the published copy, byte-identical).
# Outputs unchanged, byte for byte.
import json,csv,re,statistics,collections
from datetime import datetime,timedelta,timezone
import xml.etree.ElementTree as ET
import os
B='/Users/colinwinter/second-measurements/dotnet/'; S4=B+'sm044/'; RC=B+'sm044_recount/'
if not os.path.isdir(RC): RC=S4+'recount/'
src=open(S4+'scripts/match.py').read(); exec(src[src.index('# ---- version comparison'):src.index('# ---- events ----')])
def P(s):
    s=s.replace('Z','+00:00').replace(' ','T'); s=re.sub(r'\.(\d+)',lambda m:'.'+(m.group(1)+'000000')[:6],s)
    d=datetime.fromisoformat(s); return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)
FORMAL=('USN-','DSA-','DLA-')
REPOS=['runtime-deps','runtime','aspnet','sdk']
rows=list(csv.DictReader(open(S4+'out/rows_first_count.csv')))
r40={r['family']+'@'+r['base_update_time']:r for r in csv.DictReader(open(B+'sm040/out/rows.csv'))}
late=[k for k,r in r40.items() if r['late_12h']=='True' and r['class']!='Windows']
# ---------- presence in the live .NET images (Debian/Ubuntu: all four repos) ----------
WIN={}
for e in json.load(open(RC+'window_images.json')): WIN[(e['family'],P(e['T0']))]=e
DPKG=json.load(open(RC+'dotnet_dpkg.json'))
def win_for(k):
    fam,t=k.split('@'); t0=P(t)
    for (f,tt),e in WIN.items():
        if f==fam and abs((tt-t0).total_seconds())<2: return e
def presence_deb(k,srcpkg,fixed):
    e=win_for(k); res={r:collections.Counter() for r in REPOS}; seen=set(); vuln_rebuilds=[]
    if not e: return None,None
    for im in e['images']:
        dg=im['live_at_T0']; repo=im['repo'].split('/')[-1]
        if (repo,im['dockerfile']) in seen: continue
        seen.add((repo,im['dockerfile']))
        pk=DPKG[dg]['pkgs']
        vs=[v['version'] for b,v in pk.items() if re.sub(r'\s*\(.*\)','',v['source'])==srcpkg]
        if not vs: st='absent'
        elif any(dpkg_cmp(v,fixed)<0 for v in vs): st='vulnerable'; vuln_rebuilds.append(P(im['rebuild'][1]))
        else: st='already_fixed'
        res[repo][st]+=1
    return res,(max(vuln_rebuilds) if vuln_rebuilds else None)
def fmt(res):
    out=[]
    for r in REPOS:
        c=res[r]; n=sum(c.values())
        if n: out.append(f"{r} {c['vulnerable']}/{n} vulnerable"+(f", {c['already_fixed']} already fixed" if c['already_fixed'] else '')+(f", {c['absent']} absent" if c['absent'] else ''))
    return '; '.join(out)
# gate's own runtime-deps pull (independent of the recount) — cross-check + Alpine/Azure/Mariner presence
STALE=json.load(open(S4+'data/gate_stale_runtime_deps.json'))
def stale_versions(k,binaries_or_pkg):
    out=[]
    for im in STALE.get(k,[]):
        for c in im.get('chk',[]):
            if c[1]==binaries_or_pkg or c[2] in binaries_or_pkg.split(): out.append((im['df'],c[2],c[3]))
    return out
for r in rows:
    k=r['late_update_id']; eco=r['family']
    r['net_presence']=''; r['net_repos_vulnerable']=''; r['net_presence_source']=''; r['last_vulnerable_amd64_rebuild']=''; r['gate_runtime_deps_crosscheck']=''
    if eco.startswith(('debian','ubuntu')):
        res,lv=presence_deb(k,r['package'],r['fixed_version'])
        if res is None: r['net_presence']='not checked'; continue
        r['net_presence']=fmt(res); r['net_repos_vulnerable']=' '.join(x for x in REPOS if res[x]['vulnerable'])
        r['net_presence_source']='recount MCR pull, all 4 repos amd64'
        r['last_vulnerable_amd64_rebuild']=lv.isoformat() if lv else ''
        sv=[(df,b,v) for df,b,v in stale_versions(k,r['package']) if v]
        if sv:
            gv=['vulnerable' if dpkg_cmp(v,r['fixed_version'])<0 else 'already_fixed' for _,_,v in sv]
            rd=res['runtime-deps']; ours='vulnerable' if rd['vulnerable'] else 'already_fixed' if rd['already_fixed'] else 'absent'
            r['gate_runtime_deps_crosscheck']=('agree' if set(gv)=={ours} else 'DISAGREE')+f' ({",".join(sorted(set(gv)))})'
    elif k in STALE:
        cmp=apk_cmp if eco.startswith('alpine') else rpm_cmp
        sv=[(df,b,v) for df,b,v in stale_versions(k,r['package'])]
        if sv:
            n=len({df for df,_,_ in sv}); nv=len({df for df,b,v in sv if v and cmp(v,r['fixed_version'])<0})
            r['net_presence']=f'runtime-deps {nv}/{n} vulnerable; runtime, aspnet, sdk not checked'
            r['net_repos_vulnerable']='runtime-deps' if nv else ''
            r['net_presence_source']='gate pull, runtime-deps amd64 only'
        else: r['net_presence']='not checked'
    else: r['net_presence']='not checked'
# ---------- component test (fact-check gate M1/S1, 26 Dec 2026) ----------
# A CVE counts only if (a) the distro's own CVE record lists a fix for that release and package, and
# (b) the binary/file holding the flaw is in a .NET image that still had the old version.
COMPONENT={
 'CVE-2026-82560':'flaw in Pod::Text, shipped in perl-modules-5.38; runtime-deps/runtime/aspnet carry only perl-base (no Pod files); the sdk images carry Pod::Text but already had the fix',
 'CVE-2026-40226':'flaw in systemd-nspawn (package systemd-container); the .NET images carry only libsystemd0 and libudev1 from systemd',
 'CVE-2023-7008':'flaw in systemd-resolved; the .NET images carry only libsystemd0 and libudev1 from systemd',
 'CVE-2026-89158':'flaw in pcre2_compile_32 (libpcre2-32-0), which no .NET image carries; 32-bit platforms only',
 'CVE-2026-89157':'affects 32-bit platforms only; the images measured are amd64',
}
# OSV records come from data/advisories_used.json (scripts/extract_advisories.py), not the 1.13 GB dumps.
ADV=json.load(open(S4+'data/advisories_used.json'))
def release_fixed(r,c):
    fam=r['family']
    if fam.startswith('ubuntu'): z,n,e='osv_Ubuntu.zip','UBUNTU-'+c+'.json','Ubuntu:'+fam.split(':')[-1]+':LTS'
    else: z,n,e='osv_Debian.zip','DEBIAN-'+c+'.json','Debian:12'
    if n in ADV['absent'][z]: return None
    if n not in ADV['records'][z]: raise SystemExit(f'{n} is not in data/advisories_used.json; rerun scripts/extract_advisories.py')
    d=json.loads(ADV['records'][z][n]['text'])
    return any(a['package']['ecosystem']==e and a['package']['name']==r['package'] and any('fixed' in ev for rg in a.get('ranges',[]) for ev in rg['events']) for a in d['affected'])
for r in rows:
    r['cve_ids_counted']=r['cve_ids']; r['cve_drop_notes']=''
    if not (r['family'].startswith(('debian','ubuntu')) and r['kind']=='notice' and r['advisory_id'].startswith(FORMAL)): continue
    keep=[]; notes=[]
    for c in r['cve_ids'].split():
        if c in COMPONENT: notes.append(f'{c}: {COMPONENT[c]}'); continue
        rf=release_fixed(r,c)
        if rf is False:
            notes.append(f'{c}: the distro CVE record lists no fix for this release (not affected, or fixed only in Ubuntu Pro FIPS build)' if c=='CVE-2026-41990' and '24.04' in r['family'] else f'{c}: the distro CVE record lists no fix for this release (not affected / not applicable)'); continue
        keep.append(c)
    r['cve_ids_counted']=' '.join(keep); r['cve_drop_notes']=' | '.join(notes)
def is_headline(r):
    return (r['kind']=='notice' and r['advisory_id'].startswith(FORMAL) and r['advisory_before_rebuild']=='True'
            and r['cve_ids_counted'] and r['net_repos_vulnerable']!='')
for r in rows:
    r['excluded_reason']=''
    if r['family'].startswith(('debian','ubuntu')) and r['net_presence'] and r['net_repos_vulnerable']=='' and r['net_presence']!='not checked':
        r['excluded_reason']='fix already in every live .NET image (Dockerfile apt-get install pulled it)'
    elif r['cve_drop_notes'] and not r['cve_ids_counted']:
        r['excluded_reason']='component test: no listed CVE is in a .NET image that lacked the fix, or applies to this release'
    r['in_headline']=is_headline(r)
H=[r for r in rows if r['in_headline']]
# ---------- headline: late updates carrying a formal bulletin fix ----------
ANN=[('#6527','2025-07-08T00:00:00+00:00','2025-07-10T16:00:00+00:00'),('#7233','2026-06-09T00:00:00+00:00','2026-06-10T06:00:00+00:00'),('#7258','2026-06-22T00:00:00+00:00','2026-06-28T23:59:00+00:00')]
def ann(k):
    t=P(k.split('@')[1]); return next((a for a,s,e in ANN if P(s)<=t<=P(e)),None)
def label(k):
    fam,t=k.split('@'); d=P(t)
    name={'debian:bookworm-slim':'Debian bookworm-slim'}.get(fam) or ('Ubuntu '+fam.split(':')[-1] if 'ubuntu' in fam else fam)
    return name, d.strftime('%-d %b %Y')
per={}
for r in H:
    k=r['late_update_id']; p=per.setdefault(k,dict(late_update=k,bulletins=set(),packages=set(),cves=set(),repos=set(),h=0.0,h_recount_clock=0.0))
    p['bulletins'].add(r['advisory_id']); p['packages'].add(r['package']); p['cves'].update(r['cve_ids_counted'].split()); p['repos'].update(r['net_repos_vulnerable'].split())
    p['h']=max(p['h'],float(r['hours_exposed_beyond_promise']))
    if r['last_vulnerable_amd64_rebuild']:
        p['h_recount_clock']=max(p['h_recount_clock'],(P(r['last_vulnerable_amd64_rebuild'])-max(P(r['base_published'])+timedelta(hours=12),P(r['advisory_published']))).total_seconds()/3600)
PER=[]
for k,p in sorted(per.items(),key=lambda kv:-kv[1]['h']):
    s=r40[k]; nm,d=label(k)
    PER.append(dict(late_update=k,base=nm,base_published=s['base_update_time'],net_rebuilt_all_core_ga=s['all_core_ga_rebuilt'],
        hours_past_promise=round(p['h'],1),hours_past_promise_last_vulnerable_amd64=round(p['h_recount_clock'],1),
        bulletins=sorted(p['bulletins']),packages=sorted(p['packages']),n_cves=len(p['cves']),net_repos_vulnerable=[x for x in REPOS if x in p['repos']],
        announced_window=ann(k)))
hs=[x['hours_past_promise'] for x in PER]
pairs={}
for r in H:
    for c in r['cve_ids_counted'].split(): pairs[(r['late_update_id'],c)]=max(pairs.get((r['late_update_id'],c),0),float(r['hours_exposed_beyond_promise']))
first_rebuild={k:P(r40[k]['base_update_time'])+timedelta(hours=float(r40[k]['lag_first_h'])) for k in per}
headline=dict(
    unit='late base update (SM-040, >12 h) carrying at least one fix from a formal USN/DSA/DLA bulletin that was published before the .NET rebuild, while at least one live .NET image still had the vulnerable version. Hours past promise per update = .NET rebuilt (all core GA images, SM-040) - max(base published + 12 h, earliest qualifying bulletin).',
    late_updates_linux=len(late), late_updates_debian_ubuntu=sum(1 for k in late if k.startswith(('debian','ubuntu'))),
    late_updates_with_bulletin_fix=len(PER), distinct_bulletins=len({b for x in PER for b in x['bulletins']}),
    bulletins=sorted({b for x in PER for b in x['bulletins']}),
    by_distro={'Debian':sum(1 for x in PER if x['late_update'].startswith('debian')),'Ubuntu':sum(1 for x in PER if x['late_update'].startswith('ubuntu'))},
    hours_past_promise_median=round(statistics.median(hs),1), hours_past_promise_max=max(hs), hours_past_promise_total=round(sum(p['h'] for p in per.values()),1),
    over_24h=sum(1 for h in hs if h>24), over_48h=sum(1 for h in hs if h>48), over_7d=sum(1 for h in hs if h>168),
    in_announced_7258_week=[x['late_update'] for x in PER if x['announced_window']=='#7258'],
    rebuilt_in_8_jul_2026_batch=[x['late_update'] for x in PER if r40[x['late_update']]['all_core_ga_rebuilt'].startswith('2026-07-08')],
    every_bulletin_before_base=all(P(r['advisory_published'])<=P(r['base_published']) for r in H),
    per_update=PER,
    component_test_drops=[dict(late_update=r['late_update_id'],bulletin=r['advisory_id'],package=r['package'],counted=r['cve_ids_counted'],notes=r['cve_drop_notes']) for r in rows if r['cve_drop_notes']])
secondary=dict(note='CVE counts mostly measure bulletin size (USN-8284-1 alone has 13 CVEs, DSA-6281-1 12). Secondary only. Counted CVEs only (component + release test).',
    distinct_cves=len({c for _,c in pairs}), update_cve_pairs=len(pairs), cve_hours=round(sum(pairs.values())), cve_hours_median_per_pair=round(statistics.median(pairs.values()),1))
# ---------- Critical-CVE check (fact-check gate M2): NVD scores, fetched 26 Dec 2026 into data/raw/nvd/ (h_*.json = CVE History API) ----------
def nvd(c):
    f=S4+f'data/raw/nvd/{c}.json'
    if not os.path.exists(f): return None
    out=[]
    for v in json.load(open(f)).get('vulnerabilities',[]):
        for k,arr in v['cve'].get('metrics',{}).items():
            for x in arr:
                cd=x.get('cvssData') or {}
                if cd.get('baseScore') is not None: out.append(dict(metric=k,source=x.get('source'),type=x.get('type'),score=cd['baseScore'],severity=cd.get('baseSeverity'),vector=cd.get('vectorString')))
    return out
counted=sorted({c for r in H for c in r['cve_ids_counted'].split()})
crit=[]
for c in counted:
    m=nvd(c) or []
    if any((x['severity'] or '').upper()=='CRITICAL' for x in m):
        crit.append(dict(cve=c,scores=m,updates=sorted({r['late_update_id'] for r in H if c in r['cve_ids_counted'].split()}),bulletins=sorted({r['advisory_id'] for r in H if c in r['cve_ids_counted'].split()})))
critical_check=dict(note='Any CVSS score rated CRITICAL in NVD (primary or secondary) among the counted CVEs. Distro priorities: Ubuntu low/medium/high, none critical; Debian urgency not yet assigned.',
    counted_cves_checked=len(counted), nvd_files_missing=[c for c in counted if nvd(c) is None], critical=crit,
    nvd_critical_assigned=dict([('CVE-2026-33845','2026-05-05T03:03:19Z Initial Analysis, 9.1'),('CVE-2026-42010','2026-05-13T13:54:56Z Initial Analysis, 9.8')]),
    gnutls_context='libgnutls30/libgnutls30t64 comes with the base image in all four repos; in sdk it is also a dependency of libcurl3-gnutls, installed with git. The live images in all three windows were built 9 Jun 2026 (monthly second-Tuesday rebuild) and still had the pre-fix GnuTLS; the fix had been in the archive since DSA-6281-1 (19 May) / USN-8284-1 (20 May).')
# ---------- Microsoft-favourable floor ----------
def floor():
    up={}; bl=set(); cv=set(); pr={}
    for r in H:
        k=r['late_update_id']
        if ann(k): continue
        ap=P(r['advisory_published'])
        if r['advisory_id'].startswith(('DSA','DLA')): ap=ap+timedelta(hours=23,minutes=59,seconds=59)
        h=(first_rebuild[k]-max(P(r['base_published'])+timedelta(hours=12),ap)).total_seconds()/3600
        if h<=0: continue
        up[k]=max(up.get(k,0),h); bl.add(r['advisory_id'])
        for c in r['cve_ids_counted'].split(): cv.add(c); pr[(k,c)]=max(pr.get((k,c),0),h)
    v=sorted(up.values())
    return dict(rules='formal bulletins only; DSA/DLA dated 23:59:59 of their day; clock ends at the FIRST .NET image rebuilt on the new base (SM-040 lag_first_h); updates in announced problem windows (#6527, #7233, #7258) dropped; fixes already in the .NET images dropped; clock starts at max(base + 12 h, bulletin)',
        late_updates=len(up), bulletins=len(bl), distinct_cves=len(cv), cve_hours=round(sum(pr.values())),
        hours_past_promise_median=round(statistics.median(v),1), hours_past_promise_max=round(max(v),1), hours_past_promise_total=round(sum(v),1),
        per_update=[dict(late_update=k,hours=round(h,1)) for k,h in sorted(up.items(),key=lambda kv:-kv[1])])
FLOOR=floor()
# ---------- reconciliation with the blind recount ----------
RS=json.load(open(RC+'summary.json'))
rec_by={}
for u in RS['per_update']:
    if u['hours_past'] is not None: rec_by[u['family']+'@'+u['base_time']]=u
recon=dict(recount=dict(updates=RS['late_updates_with_qualifying_formal_bulletin_fix'],bulletins=RS['distinct_bulletins'],cves=RS['distinct_cves'],median=RS['hours_past_promise_median'],max=RS['hours_past_promise_max']),
    ours=dict(updates=headline['late_updates_with_bulletin_fix'],bulletins=headline['distinct_bulletins'],cves=secondary['distinct_cves'],median=headline['hours_past_promise_median'],max=headline['hours_past_promise_max']),
    same_updates=sorted(rec_by)==sorted(per), bulletins_only_ours=sorted(set(headline['bulletins'])-set(RS['bulletins'])), bulletins_only_recount=sorted(set(RS['bulletins'])-set(headline['bulletins'])),
    per_update_hours=[dict(late_update=k,ours=next(x['hours_past_promise'] for x in PER if x['late_update']==k),recount=round(rec_by[k]['hours_past'],2)) for k in sorted(per)])
recon['cves_only_ours']=sorted({c for r in H for c in r['cve_ids_counted'].split()}-{c for r in csv.DictReader(open(RC+'rows.csv')) if r['qualifies']=='True' for c in r['cves'].split()})
# ---------- side feeds (not in headline): Alpine secdb/OSV, Azure Linux 3.0 + CBL-Mariner 2.0 OVAL ----------
alp={}
for r in rows:
    if r['advisory_id'].startswith('ALPINE') and r['advisory_before_rebuild']=='True':
        a=alp.setdefault(r['late_update_id'],dict(packages=set(),cves=set(),presence=set()))
        a['packages'].add(r['package']); a['cves'].update(r['cve_ids'].split()); a['presence'].add(r['net_presence'])
# Azure/Mariner straight from OVAL (the OSV Azure dump lacks some OVAL entries, e.g. Mariner openssl CVE-2025-69421, CVE-2026-22795/22796, CVE-2025-69419)
ns='{http://oval.mitre.org/XMLSchema/oval-definitions-5}'
OV=collections.defaultdict(list)
for f,eco in [('azurelinux-3.0-oval.xml','azurelinux/base/core:3.0'),('cbl-mariner-2.0-oval.xml','cbl-mariner/base/core:2.0')]:
    for df in ET.parse(S4+'data/raw/'+f).getroot().iter(ns+'definition'):
        md=df.find(ns+'metadata'); t=md.findtext(ns+'title') or ''
        m=re.match(r'^(CVE-\S+) affecting package (\S+) for versions less than (\S+)',t)
        if m: OV[(eco,m.group(2))].append((m.group(1),m.group(3),md.findtext(ns+'advisory_date'),md.findtext(ns+'severity')))
MD=json.load(open(S4+'data/mcr_diffs.json'))
azr={}
for k in late:
    fam=k.split('@')[0]
    if fam not in ('azurelinux/base/core:3.0','cbl-mariner/base/core:2.0') or k not in MD: continue
    s=r40[k]; t0=P(s['base_update_time']); t1=P(s['all_core_ga_rebuilt'])
    for c in MD[k].get('changes',[]):
        sp=c.get('src') or ''; m=re.match(r'^(.+)-[^-]+-[^-]+\.src\.rpm$',sp); srcn=m.group(1) if m else c['pkg']
        if not c['old'] or not c['new']: continue
        for cve,fx,ad,sev in OV.get((fam,srcn),[]):
            if rpm_cmp(c['old'],fx)<0 and rpm_cmp(fx,c['new'])<=0 and ad and P(ad)<t1:
                a=azr.setdefault(k,dict(packages=set(),cves=set(),h=0.0,adv_after_base=set(),presence=''))
                a['packages'].add(srcn); a['cves'].add(cve)
                a['h']=max(a['h'],(t1-max(t0+timedelta(hours=12),P(ad))).total_seconds()/3600)
                if P(ad)>t0: a['adv_after_base'].add(cve)
for k,a in azr.items():
    pres=[r['net_presence'] for r in rows if r['late_update_id']==k and r['net_presence'] not in ('','not checked')]
    a['presence']=sorted(set(pres)) or ['not checked']
side=dict(note='Not in the headline. These feeds are per-CVE records, not formal bulletins. Presence in .NET was checked only in runtime-deps (amd64), by the gate pull; runtime, aspnet and sdk were not checked.',
    alpine=[dict(late_update=k,lag_past_promise_h=round(float(r40[k]['lag_all_core_ga_h'])-12,1),packages=sorted(v['packages']),n_cves=len(v['cves']),presence=sorted(v['presence'])) for k,v in sorted(alp.items())],
    alpine_distinct_cves=len({c for v in alp.values() for c in v['cves']}),
    azure_mariner=[dict(late_update=k,lag_past_promise_h=round(float(r40[k]['lag_all_core_ga_h'])-12,1),hours_past_promise_from_oval_date=round(a['h'],1),packages=sorted(a['packages']),n_cves=len(a['cves']),
        cves_marked_after_base_published=sorted(a['adv_after_base']),presence=a['presence']) for k,a in sorted(azr.items())],
    azure_mariner_distinct_cves=len({c for a in azr.values() for c in a['cves']}),
    azure_linux_4_unmeasurable=[k for k in late if k.startswith('azurelinux/core:4')])
# ---------- write ----------
old=json.load(open(S4+'out/summary_first_count.json'))
cols=list(rows[0].keys())
with open(S4+'out/rows.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=cols); w.writeheader(); w.writerows(rows)
SUM=dict(meta=dict(version='v2 2026-12-26 (gate must-fixes A/B/C + recount reconciliation)',status='draft, not published',
        question='During each late .NET rebuild window (SM-040), which fixes named in a formal distro security bulletin were in the new base image but not yet in the live .NET images, and for how many hours past the 12-hour promise?',
        clock='start = max(base published + 12 h, bulletin published); end = all core GA .NET images rebuilt (SM-040 all_core_ga_rebuilt)',
        dropped_no_cve_advisories=old['meta']['dropped_no_cve_advisories'],
        excluded_from_headline=sorted({(r['late_update_id'],r['advisory_id']) for r in rows if r['excluded_reason'] and r['kind']=='notice'})),
    headline=headline, secondary_cve_counts=secondary, critical_cve_check=critical_check, microsoft_favourable_floor=FLOOR, reconciliation_with_recount=recon, side_feeds_not_in_headline=side,
    coverage=dict(old['coverage'],late_updates_with_only_release_or_data_pkgs=[k for k in old['coverage']['late_updates_with_only_release_or_data_pkgs'] if k not in azr],
        coverage_note='v2: cbl-mariner 12 Mar 2026 moved out of the release-only list; it changed openssl 1.1.1k-38 -> -39, which OVAL ties to CVE-2025-69421 (the OSV Azure dump lacks that record)'),
    first_count_before_gate=dict(note='superseded; kept for audit',all_notices=old['headline_notice_backed'],strict=old['strict_usn_dsa_dla_only'],broad=old['broad_including_cve_tracker_records']))
json.dump(SUM,open(S4+'out/summary.json','w'),indent=1,default=lambda o:sorted(o) if isinstance(o,set) else str(o))
print(json.dumps({k:v for k,v in headline.items() if k!='per_update'},indent=0,default=str))
for x in PER: print(x['hours_past_promise'],x['hours_past_promise_last_vulnerable_amd64'],x['late_update'][:50],x['bulletins'],x['n_cves'],x['net_repos_vulnerable'],x['announced_window'])
print('secondary',secondary); print('floor',{k:v for k,v in FLOOR.items() if k!='per_update'}); [print('  ',x) for x in FLOOR['per_update']]
print('recon',json.dumps(recon,indent=0,default=str))
print('excluded',SUM['meta']['excluded_from_headline'])
print('crosscheck',collections.Counter(r['gate_runtime_deps_crosscheck'] for r in rows))
print('side alpine',json.dumps(side['alpine'],default=str)); print('azure',json.dumps(side['azure_mariner'],default=str),side['azure_mariner_distinct_cves'])
for r in rows:
    if r['family'].startswith(('debian','ubuntu')) and r['kind']=='notice': print(r['advisory_id'],r['late_update_id'][:40],r['package'],r['net_presence'],r['excluded_reason'][:20])
