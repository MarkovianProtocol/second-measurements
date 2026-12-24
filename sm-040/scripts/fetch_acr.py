# Page through ubuntu.azurecr.io ACR metadata API (anonymous token): every manifest digest with createdTime.
import json,sys,urllib.request,urllib.parse
out=sys.argv[1]
tok=json.load(urllib.request.urlopen("https://ubuntu.azurecr.io/oauth2/token?service=ubuntu.azurecr.io&scope=repository:ubuntu:pull,metadata_read"))['access_token']
allm=[]; last=None
while True:
    u="https://ubuntu.azurecr.io/acr/v1/ubuntu/_manifests?n=1000"+("&last="+urllib.parse.quote(last) if last else "")
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'Authorization':'Bearer '+tok})))
    m=d.get('manifests',[])
    if not m: break
    allm+=m; last=m[-1]['digest']
    print(len(allm),file=sys.stderr)
json.dump(allm,open(out,'w'))
print(len(allm))
