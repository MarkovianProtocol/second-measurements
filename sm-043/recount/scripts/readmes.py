import subprocess, json, re, sys
G='/Users/colinwinter/second-measurements/runner/sm041/data/runner-images.git'
OUT='/Users/colinwinter/second-measurements/runner/sm043_recount/readmes/history.json'
FILES={'ubuntu22':'images/ubuntu/Ubuntu2204-Readme.md','ubuntu24':'images/ubuntu/Ubuntu2404-Readme.md',
'ubuntu26':'images/ubuntu/Ubuntu2604-Readme.md','ubuntu22-arm64':'images/ubuntu/Ubuntu2204-Arm64-Readme.md',
'ubuntu24-arm64':'images/ubuntu/Ubuntu2404-Arm64-Readme.md','ubuntu26-arm64':'images/ubuntu/Ubuntu2604-Arm64-Readme.md',
'ubuntu-slim':'images/ubuntu-slim/ubuntu-slim-Readme.md'}
def git(*a): return subprocess.run(['git','-C',G,*a],capture_output=True,text=True,check=True).stdout
res={}
for img,f in FILES.items():
    log=git('log','main','--format=%H %cI %s','--',f).strip().splitlines()
    vers=[]
    for line in reversed(log):
        h,t,s=line.split(' ',2)
        try: txt=git('show',f'{h}:{f}')
        except subprocess.CalledProcessError: continue
        m=re.search(r'Image Version:\s*(\S+)',txt); osv=re.search(r'OS Version:\s*(.+)',txt)
        pk={}; sec=re.search(r'### Installed apt packages\s*\n(.*?)(?:\n#|\Z)',txt,re.S)
        if sec:
            for row in sec.group(1).splitlines():
                c=[x.strip() for x in row.strip().strip('|').split('|')]
                if len(c)>=2 and c[0] and c[0]!='Name' and not c[0].startswith('-'): pk[c[0]]=c[1]
        v=m.group(1) if m else None
        if vers and vers[-1]['version']==v and vers[-1]['packages']==pk: continue
        vers.append(dict(commit=h,time=t,subject=s,version=v,os=osv.group(1).strip() if osv else None,packages=pk))
    res[img]=vers
    print(img,len(vers),vers[0]['time'],vers[-1]['time'],vers[-1]['version'],len(vers[-1]['packages']),file=sys.stderr)
json.dump(res,open(OUT,'w'),indent=0)
