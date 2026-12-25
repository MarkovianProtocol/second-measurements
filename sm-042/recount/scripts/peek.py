import re, html, sys
for f in sys.argv[2:]:
    t = open(f).read()
    pat = sys.argv[1]
    b = re.sub(r'<script.*?</script>', '', t, flags=re.S)
    s = html.unescape(re.sub(r'<[^>]+>', ' ', b)); s = re.sub(r'\s+', ' ', s)
    print('#####', f.split('/')[-1], '| type:', re.findall(r'Type of Decision</h3>\s*<p>(.*?)</p>', t))
    for m in list(re.finditer(pat, s))[:4]:
        print('  ..', s[max(0, m.start()-150):m.start()+250])
