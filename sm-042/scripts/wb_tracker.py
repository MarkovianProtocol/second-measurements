# usage: python3 -I wb_tracker.py outdir ts1 ts2 ...
import sys,urllib.request,gzip,os,time
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
U='https://transparency.meta.com/oversight/oversight-board-recommendations/'
for ts in sys.argv[2:]:
    fn=os.path.join(out,ts+'.html')
    if os.path.exists(fn) and os.path.getsize(fn)>1000: continue
    for a in range(3):
        try:
            b=urllib.request.urlopen(urllib.request.Request(f'https://web.archive.org/web/{ts}id_/{U}',headers={'User-Agent':'research-script/1.0'}),timeout=120).read()
            if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
            open(fn,'wb').write(b); print('ok',ts,len(b),flush=True); break
        except Exception as e:
            print('err',ts,e,flush=True); time.sleep(10)
    time.sleep(1.5)
