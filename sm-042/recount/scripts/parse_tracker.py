import json, re, sys, csv
src, out = sys.argv[1], sys.argv[2]
t = open(src).read()
# find all <script type="application/json"> blobs, decode, search recursively for TransparencySearchableTable
blobs = re.findall(r'<script type="application/json"[^>]*>(.*?)</script>', t, re.S)
found = []
def walk(o):
    if isinstance(o, dict):
        if o.get('type') == 'TransparencySearchableTable':
            found.append(o); return
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
    elif isinstance(o, str) and 'TransparencySearchableTable' in o and len(o) > 1000:
        try: walk(json.loads(o))
        except Exception:
            i = o.find('{'); 
            for m in re.finditer(r'\{"type":"TransparencySearchableTable"', o):
                dec = json.JSONDecoder()
                try: walk(dec.raw_decode(o[m.start():])[0])
                except Exception as e: print('fail', e)
for b in blobs:
    try: walk(json.loads(b))
    except Exception: pass
def text(n):
    if isinstance(n, str): return n
    if isinstance(n, dict): return ''.join(text(c) for c in n.get('children', []) or [])
    if isinstance(n, list): return ''.join(text(c) for c in n)
    return ''
def href(n):
    if isinstance(n, dict):
        h = n.get('props', {}).get('href')
        if h: return h
        for c in n.get('children', []) or []:
            r = href(c)
            if r: return r
    return None
rows = []
for tb in found:
    for r in tb.get('children', []):
        cells = [c for c in r.get('children', []) if isinstance(c, dict)]
        rows.append([href(cells[0])] + [' '.join(text(c).split()) for c in cells])
print(len(found), 'tables', len(rows), 'rows')
w = csv.writer(open(out, 'w')); w.writerow(['href','case_rec','recommendation','date_60day','latest_action','status']); w.writerows(rows)
