#!/bin/bash
# all tags of cimg/<lang> from the Docker Hub tag API
cd "$(dirname "$0")/../raw/hub"
for l in node python ruby php go rust elixir openjdk clojure android base deploy aws gcp azure; do
 p=1; : > $l.jsonl
 while :; do
  for a in 1 2 3 4; do c=$(curl -s -m 60 -A "second-measurements/1.0" -o p.tmp -w '%{http_code}' "https://hub.docker.com/v2/namespaces/cimg/repositories/$l/tags?page_size=100&page=$p"); [ "$c" = 200 ] && break; echo "$l $p $c"; sleep 30; done
  jq -c '.results[]|{id,name,last_updated,tag_last_pushed,img:[.images[]|{architecture,last_pushed,digest}]}' p.tmp >> $l.jsonl
  n=$(jq -r '.next' p.tmp); [ "$n" = null ] && break; p=$((p+1)); sleep 1
 done; echo $l $(jq .count p.tmp) $(wc -l < $l.jsonl)
done; rm -f p.tmp
