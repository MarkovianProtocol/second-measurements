# Page through ubuntu.azurecr.io _tags (anonymous metadata_read): tag -> digest, createdTime, lastUpdateTime
import json,sys,urllib.request,urllib.parse
out=sys.argv[1]
tok=json.load(urllib.request.urlopen("https://ubuntu.azurecr.io/oauth2/token?service=ubuntu.azurecr.io&scope=repository:ubuntu:pull,metadata_read"))['access_token']
allt=[]; last=None
while True:
    u="https://ubuntu.azurecr.io/acr/v1/ubuntu/_tags?n=1000"+("&last="+urllib.parse.quote(last) if last else "")
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'Authorization':'Bearer '+tok})))
    t=d.get('tags',[])
    if not t: break
    allt+=t; last=t[-1]['name']
json.dump(allt,open(out,'w')); print(len(allt))
