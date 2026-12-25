import re, html, sys
for f in sys.argv[1:]:
    t = open(f).read()
    i = t.find('Full Case Decision'); b = t[i:]; j = b.find('Get In Touch'); b = b[:j]
    b = re.sub(r'<script.*?</script>', '', b, flags=re.S)
    lines = [l.strip() for l in html.unescape(re.sub(r'<(/p|br|/h\d|/li|/div)[^>]*>', '\n', b)).split('\n')]
    lines = [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', l)).strip() for l in lines]; lines = [l for l in lines if l]
    hs = [k for k, l in enumerate(lines) if re.match(r'^(\d+\.\s*|[IVX]+\.\s*)?(Policy\s+)?(Recommendations?|Content Policy|Enforcement|Transparency)\s*$', l, re.I)]
    print('#####', f.split('/')[-1], 'headings at', [(k, lines[k]) for k in hs])
    k0 = next((k for k in hs if 'ecommend' in lines[k]), None)
    if k0 is not None:
        for l in lines[k0:k0+6]: print('   >', l[:220])
