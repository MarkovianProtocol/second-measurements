import json,csv,statistics,collections,re,sys
B='/Users/colinwinter/second-measurements/dotnet/'
M=json.load(open(B+'sm044/data/match_raw.json'))
rows40=[r for r in csv.DictReader(open(B+'sm040/out/rows.csv')) if r['late_12h']=='True' and r['class']!='Windows']
diffs={**json.load(open(B+'sm044/data/hub_diffs.json')),**json.load(open(B+'sm044/data/mcr_diffs.json'))}
m=[x for x in M['matches'] if x['cve_ids']]          # drop advisories naming no CVE (DLA-4867-1 tzdata)
dropped=[x['advisory_id'] for x in M['matches'] if not x['cve_ids']]
# Alpine cross-check against secdb directly
sec={}
for v in ['3.20','3.21','3.22','3.23']:
    for p in json.load(open(B+f'sm044/data/raw/alpine_secdb_v{v}_main.json'))['packages']:
        for ver,cves in p['pkg']['secfixes'].items():
            for c in cves: sec.setdefault(('Alpine:v'+v,p['pkg']['name'],c.split()[0]),ver)
alp_bad=[(x['advisory_id'],x['family']) for x in m if x['ecosystem'].startswith('Alpine') and sec.get((x['ecosystem'],x['package'],x['cve_ids']))!=x['fixed_version']]
cols=['late_update_id','family','distro_class','base_published','net_rebuilt','lag_h','hours_late_beyond_12','package','binaries','old_version','new_version','fixed_version','advisory_id','kind','cve_ids','advisory_published','date_source','advisory_before_base','advisory_before_rebuild','hours_exposed_beyond_promise','severity','advisory_summary']
m.sort(key=lambda x:(x['base_published'],x['family'],x['package'],x['kind'],x['advisory_id']))
with open(B+'sm044/out/rows.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore'); w.writeheader(); w.writerows(m)
def agg(rows):
    ev={}; pairs={}
    for x in rows:
        if x['advisory_before_rebuild'] is not True: continue
        for c in x['cve_ids'].split():
            k=(x['late_update_id'],c)
            h=x['hours_exposed_beyond_promise']
            if k not in pairs or h>pairs[k]['h']: pairs[k]=dict(h=h,family=x['family'],base=x['base_published'],pkg=x['package'],adv=x['advisory_id'],sev=x['severity'])
        ev.setdefault(x['late_update_id'],set()).add(x['package'])
    hs=[p['h'] for p in pairs.values()]
    worst=sorted(pairs.items(),key=lambda kv:-kv[1]['h'])
    return dict(late_updates_with_fix=len(ev),late_updates_list=sorted(ev),distinct_cves=len({c for _,c in pairs}),update_cve_pairs=len(pairs),
                cve_hours_beyond_promise_total=round(sum(hs),1),cve_hours_median_per_pair=round(statistics.median(hs),2) if hs else None,
                pairs_with_zero_hours=sum(1 for h in hs if h==0),
                worst_pairs=[dict(late_update=k[0],cve=k[1],**v) for k,v in worst[:10]],
                by_class={c:dict(updates=len({k for k in ev if any(r['family']==k.split('@')[0] and r['class']==c for r in rows40)})) for c in ['Debian','Alpine','Ubuntu','Azure Linux','CBL-Mariner']})
notice=[x for x in m if x['kind']=='notice']
allr=m
# per-late-update view (notice-backed)
per=[]
for r in rows40:
    k=r['family']+'@'+r['base_update_time']; xs=[x for x in notice if x['late_update_id']==k and x['advisory_before_rebuild'] is True]
    rec=[x for x in allr if x['late_update_id']==k and x['advisory_before_rebuild'] is True]
    d=diffs.get(k,{})
    per.append(dict(late_update=k,class_=r['class'],lag_h=float(r['lag_all_core_ga_h']),pkg_diff_available=('changes' in d and (len(d['changes'])>0 or r['package_change']=='False')),
        n_changed=len(d.get('changes',[])),notice_cves=sorted({c for x in xs for c in x['cve_ids'].split()}),record_cves=sorted({c for x in rec for c in x['cve_ids'].split()}),
        notices=sorted({x['advisory_id'] for x in xs if not x['advisory_id'].startswith(('ALPINE','AZL'))}),
        max_hours_beyond=round(max([x['hours_exposed_beyond_promise'] for x in xs] or [0]),2)))
S=dict(meta=dict(question='During each late .NET rebuild window (SM-040), which fixes named in a published distro security notice were in the new base but not yet in the .NET images, and for how many hours beyond the 12-hour promise?',
   unit='update-CVE pair: one CVE fixed by one late base update. Exposure beyond promise = .NET rebuilt (all core GA images) minus max(base published + 12 h, advisory published); 0 if the advisory came after the rebuild window closed (those pairs are excluded from counts).',
   late_updates_linux=len(rows40),dropped_no_cve_advisories=dropped,alpine_secdb_crosscheck_mismatches=alp_bad),
   headline_notice_backed=agg(notice),
   broad_including_cve_tracker_records=agg(allr),
   per_late_update=per)
S['coverage']=dict(late_updates_no_pkg_db=[p['late_update'] for p in per if p['late_update'].startswith('azurelinux/core:4')],
   late_updates_no_package_change=[p['late_update'] for p in per if p['n_changed']==0 and not p['late_update'].startswith('azurelinux/core:4')],
   late_updates_with_only_release_or_data_pkgs=[p['late_update'] for p in per if p['n_changed']>0 and not p['record_cves']])
json.dump(S,open(B+'sm044/out/summary.json','w'),indent=1,default=str)
h=S['headline_notice_backed']; b=S['broad_including_cve_tracker_records']
print({k:v for k,v in h.items() if k not in('worst_pairs','late_updates_list')}); print({k:v for k,v in b.items() if k not in('worst_pairs','late_updates_list')})
for w in h['worst_pairs'][:8]: print(w)
print('alpine mismatches',alp_bad,'dropped',dropped)
for p in per: print(p['late_update'][:48],p['class_'],p['lag_h'],p['n_changed'],len(p['notice_cves']),len(p['record_cves']),p['notices'],p['max_hours_beyond'])
