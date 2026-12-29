import json,urllib.request,time,sys
for l in "node python ruby php go rust elixir openjdk clojure android base deploy aws gcp azure".split():
    u=f"https://hub.docker.com/v2/namespaces/cimg/repositories/{l}/tags?page_size=100"; out=[]
    while u:
        for a in range(5):
            try:
                d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"second-measurements/1.0"}),timeout=60));break
            except Exception as e: print(l,e);time.sleep(20*(a+1))
        out+=d["results"];u=d.get("next");time.sleep(1.2)
    json.dump(out,open(f"raw/hub/{l}.json","w"));print(l,d["count"],len(out),flush=True)
