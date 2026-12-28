#!/usr/bin/env python3
"""Cut the CVE Program's midnight archive (cves.zip) to the fields cve72.py reads, for 2025 and 2026 records. Same paths and
file name inside, so cve72.py runs on it unchanged. usage: slim_cves.py cves.zip OUT/cves.zip"""
import sys, json, zipfile
n = 0
with zipfile.ZipFile(sys.argv[1]) as z, zipfile.ZipFile(sys.argv[2], 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as o:
    for name in z.namelist():
        if not (name.endswith('.json') and ('/2025/' in name or '/2026/' in name)): continue
        try: d = json.loads(z.read(name))
        except Exception: o.writestr(zipfile.ZipInfo(name, (2026, 10, 11, 0, 0, 0)), b'unreadable'); continue
        m = d.get('cveMetadata', {}); c = d.get('containers', {}).get('cna', {}); s = {'cveMetadata': {k: m[k] for k in ('cveId', 'assignerShortName', 'state', 'dateReserved', 'datePublished') if k in m}, 'containers': {'cna': {}}}
        if 'datePublic' in c: s['containers']['cna']['datePublic'] = c['datePublic']
        if c.get('references'): s['containers']['cna']['references'] = [{'url': r.get('url', '')} for r in c['references'] if isinstance(r, dict)]
        i = zipfile.ZipInfo(name, (2026, 10, 11, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; o.writestr(i, json.dumps(s, separators=(',', ':'), ensure_ascii=False)); n += 1
print('records', n)
