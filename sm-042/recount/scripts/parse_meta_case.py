import re, html, sys, csv, os
base = './'
rows = list(csv.DictReader(open(base+'recount_rows.csv')))
for r in rows:
    f = base+'data/meta/case_'+r['meta_slug'].replace("'", '_')+'.html'
    t = open(f, errors='replace').read() if os.path.exists(f) else ''
    b = t[t.find('<body'):]
    b = re.sub(r'<(script|style).*?</\1>', '', b, flags=re.S)
    s = html.unescape(re.sub(r'<[^>]+>', '\n', b)); lines = [re.sub(r'\s+', ' ', l).strip() for l in s.split('\n')]; lines = [l for l in lines if l]
    upd = ''
    for k, l in enumerate(lines):
        if l.upper().startswith('UPDATED'):
            upd = (l[7:].strip() or lines[k+1]); break
    txt = ' '.join(lines)
    welcome = re.findall(r"[Ww]e welcome the (?:Oversight )?[Bb]oard['’]?s? decision[^.]{0,80}", txt)[:1]
    ncommit = txt.count('Our commitment')
    r['meta_updated'] = upd; r['meta_commitments'] = ncommit; r['meta_welcome'] = welcome[0] if welcome else ''
    print(r['pub_date'], r['resp_date'], '| upd', upd, '| commit', ncommit, '|', (welcome[0][:110] if welcome else '-'), '|', r['title'][:35])
