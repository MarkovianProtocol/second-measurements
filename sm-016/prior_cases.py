#!/usr/bin/env python3
"""Late facilities with two or more prior EPCRA 313 cases, by reporting year. ECHO's CASE_FACILITIES table can list the
same case and facility on several rows, so cases are counted by distinct ACTIVITY_ID, not by row.
Prior = opened in or before the fiscal year containing the deadline (1 July of the year after the reporting year).
Reads raw/fac_*.csv, late_forms_YEAR.json, epcra313_cases.json, epcra313_case_facilities.json (fetch_facilities.sh,
analyze_tri.py, cases.py). Writes prior_cases_threshold.json."""
import csv, glob, json, collections, sys
csv.field_size_limit(1 << 30)
fac = {}
for f in sorted(glob.glob('raw/fac_*.csv')):
    for r in csv.DictReader(open(f, newline='')): fac[r['tri_facility_id']] = r
cases = json.load(open('epcra313_cases.json')); reg2 = collections.defaultdict(set)
for c in json.load(open('epcra313_case_facilities.json')): reg2[c['REGISTRY_ID']].add(c['ACTIVITY_ID'])
out = {}
for y in [int(a) for a in sys.argv[1:]] or range(2019, 2025):
    worst = {}
    for x in json.load(open(f'late_forms_{y}.json')): worst[x[1]] = max(worst.get(x[1], 0), x[4])
    n = 0; names = []
    for fid, days in worst.items():
        r = fac.get(fid, {}); reg = r.get('epa_registry_id')
        prior = [a for a in reg2.get(reg, ()) if int(cases[a]['FISCAL_YEAR']) <= y + 1] if reg else []
        if len(prior) < 2: continue
        n += 1
        if days > 365: names.append([r['facility_name'], r['standardized_parent_company'], len(prior), days])
    names.sort(key=lambda t: (-t[2], -t[3], t[0]))
    out[y] = {'late_facilities': len(worst), 'with_2_or_more_prior_313_cases': n, 'of_which_more_than_a_year_late': len(names), 'names_year_late': names}
    print(y, n, len(names))
json.dump(out, open('prior_cases_threshold.json', 'w'), indent=1)
