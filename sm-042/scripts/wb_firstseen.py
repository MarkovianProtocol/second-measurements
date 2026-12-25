# usage: python3 -I wb_firstseen.py snapshot_dir out.csv
import sys,os,re,csv,collections
snaps={}
for fn in sorted(os.listdir(sys.argv[1])):
    if not fn.endswith('.html'): continue
    t=open(os.path.join(sys.argv[1],fn),encoding='utf-8',errors='replace').read()
    i=t.find('Date of 60-Day Response,Latest Action')
    if i<0: snaps[fn[:-5]]=None; continue
    seg=t[i:]
    c=collections.Counter()
    for ch in seg.split('{\\"type\\":\\"MCDSCMSCommonTableRow\\"')[1:]:
        m=re.search(r'oversight-board-cases\\\\\\/([^\\"]+)\\"',ch)
        if m: c[m.group(1)]+=1
    snaps[fn[:-5]]=c
valid=[k for k in sorted(snaps) if snaps[k]]
print('snapshots',len(snaps),'with rows',len(valid))
for k in sorted(snaps): print(k, sum(snaps[k].values()) if snaps[k] else 'NO TABLE')
allslugs=set().union(*[snaps[k] for k in valid])
w=csv.writer(open(sys.argv[2],'w',newline=''))
w.writerow(['slug','last_absent_snapshot','first_seen_snapshot','rows_at_first_seen'])
for s in sorted(allslugs):
    first=next((k for k in valid if snaps[k][s]),'')
    absent=[k for k in valid if not snaps[k][s] and k<first]
    w.writerow([s,absent[-1] if absent else '',first,snaps[first][s] if first else ''])
