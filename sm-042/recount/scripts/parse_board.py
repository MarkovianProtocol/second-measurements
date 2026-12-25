import re, html, sys, os, csv, datetime as dt
d, out = sys.argv[1], sys.argv[2]
rows = []
for f in sorted(os.listdir(d)):
    t = open(os.path.join(d, f), errors='replace').read()
    def g(p):
        m = re.search(p, t, re.S); return html.unescape(m.group(1)).strip() if m else ''
    title = re.sub(r'<[^>]+>', '', g(r'<h1 class="wp-block-post-title">(.*?)</h1>'))
    date = g(r'<p class="wp-block-post-date">(.*?)</p>')
    typ = g(r'Type of Decision</h3>\s*<p>(.*?)</p>')
    casenos = g(r'<!-- <p class="wp-block-custom">(.*?)</p> -->')
    i = t.find('Full Case Decision')
    body = t[i:] if i >= 0 else ''
    j = body.find('Get In Touch'); body = body[:j] if j > 0 else body
    txt = html.unescape(re.sub(r'<[^>]+>', '\n', body))
    lines = [l.strip() for l in txt.split('\n') if l.strip()]
    rec_head = [l for l in lines if re.match(r'^(\d+\.\s*|[IVX]+\.\s*)?(Policy\s+)?Recommendations?\s*$', l, re.I)]
    should = len(re.findall(r'Meta should', ' '.join(lines)))
    try: pd = dt.datetime.strptime(date, '%B %d, %Y').date().isoformat()
    except Exception: pd = ''
    canon = g(r'<link rel="canonical" href="([^"]+)"')
    rows.append([f[:-5], canon, title, pd, typ, casenos, len(rec_head), should, len(t)])
w = csv.writer(open(out, 'w'))
w.writerow(['slug','url','title','pub_date','type','case_no','rec_headings','meta_should','bytes'])
w.writerows(rows)
print(len(rows))
