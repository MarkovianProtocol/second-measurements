import re
CORE='org.apache.logging.log4j:log4j-core'
DISC='2021-12-10T00:00:00Z'
PRE=re.compile(r'alpha|beta|snapshot|milestone|preview|nightly|(?<![a-z])rc(?![a-z])|(?<![a-z])cr(?![a-z])|(?<![a-z])m\d+(?![a-z0-9])',re.I)
def stable(v): return not PRE.search(v)
def vkey(v): return [(1,int(t)) if t.isdigit() else (0,t) for t in re.findall(r'\d+|[a-z]+',v.lower())]
FIXED={(2,3,1),(2,3,2),(2,12,2),(2,12,3),(2,12,4)}
def affected(v):
    """True/False, or None when the version string cannot be read"""
    m=re.match(r'(\d+)(?:\.(\d+))?(?:\.(\d+))?(.*)$',v)
    if not m: return None
    t=tuple(int(x or 0) for x in m.groups()[:3]); s=m.group(4).lower()
    if t[0]!=2: return False
    if t==(2,0,0):
        if 'alpha' in s: return False
        b=re.search(r'beta-?(\d+)',s)
        if b: return int(b.group(1))>=9
        return True
    return t<=(2,15,0) and t not in FIXED
def ok(g):
    """a usable graph: 200, and not a failed resolution (top-level error that left only the package itself)"""
    return g['status']==200 and g['n']>0 and not (g.get('error') and g['n']==1)
