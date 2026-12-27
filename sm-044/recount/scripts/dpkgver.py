import re
def _order(c):
    if c=='~': return -1
    if c.isdigit(): return 0
    if c.isalpha(): return ord(c)
    return ord(c)+256
def _cmpstr(a,b):
    while a or b:
        fa=re.match(r'^(\D*)',a).group(1); fb=re.match(r'^(\D*)',b).group(1)
        a=a[len(fa):]; b=b[len(fb):]
        i=0
        while i<max(len(fa),len(fb)):
            oa=_order(fa[i]) if i<len(fa) else 0; ob=_order(fb[i]) if i<len(fb) else 0
            if oa!=ob: return -1 if oa<ob else 1
            i+=1
        da=re.match(r'^(\d*)',a).group(1); db=re.match(r'^(\d*)',b).group(1)
        a=a[len(da):]; b=b[len(db):]
        na=int(da or 0); nb=int(db or 0)
        if na!=nb: return -1 if na<nb else 1
    return 0
def split(v):
    e=0
    if ':' in v: e,v=v.split(':',1); e=int(e)
    if '-' in v: u,r=v.rsplit('-',1)
    else: u,r=v,''
    return e,u,r
def cmp(a,b):
    ea,ua,ra=split(a); eb,ub,rb=split(b)
    if ea!=eb: return -1 if ea<eb else 1
    c=_cmpstr(ua,ub)
    if c: return c
    return _cmpstr(ra,rb)
