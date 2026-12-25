import re, html, sys, os, csv, datetime as dt
d, out = sys.argv[1], sys.argv[2]
seen = {}
for f in sorted(os.listdir(d), key=lambda x: int(re.sub(r'\D', '', x))):
    t = open(os.path.join(d, f)).read()
    for m in re.finditer(r'<a class="detail-card[^"]*" href="([^"]+)">(.*?)</a>', t, re.S):
        u, b = m.group(1), m.group(2)
        labels = [html.unescape(x) for x in re.findall(r'<h2 class="card-label">(.*?)</h2>', b)]
        cid = re.search(r'<p class="case-id">(.*?)</p>', b, re.S)
        ti = re.search(r'<h3 class="title">(.*?)</h3>', b, re.S)
        pub = re.search(r'Published on ([A-Za-z]+ \d+, \d{4})', b)
        pd = dt.datetime.strptime(pub.group(1), '%B %d, %Y').date().isoformat() if pub else ''
        if u not in seen:
            seen[u] = [u, '|'.join(labels), html.unescape(cid.group(1)).strip() if cid else '', html.unescape(re.sub('<[^>]+>', '', ti.group(1))).strip() if ti else '', pd, f]
w = csv.writer(open(out, 'w')); w.writerow(['url','labels','case_id','title','pub_date','page']); w.writerows(seen.values())
print(len(seen))
