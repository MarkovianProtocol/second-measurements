#!/bin/bash
# node has >1000 tags; anonymous paging stops there, so query by name fragment as well
cd "$(dirname "$0")/../raw/hub"; cp node.jsonl node_pages.jsonl; : > node_names.jsonl
for q in 14. 16. 17. 18. 19. 20. 21. 22. 23. 24. 25. 26. current lts; do p=1
 while :; do c=$(curl -s -m 60 -A "second-measurements/1.0" -o p.tmp -w '%{http_code}' "https://hub.docker.com/v2/namespaces/cimg/repositories/node/tags?page_size=100&page=$p&name=$q"); [ "$c" = 200 ] || { echo "$q $p $c"; break; }
  jq -c '.results[]|{id,name,last_updated,tag_last_pushed,img:[.images[]|{architecture,last_pushed,digest}]}' p.tmp >> node_names.jsonl
  [ "$(jq -r .next p.tmp)" = null ] && break; p=$((p+1)); sleep 1.2; done; sleep 1.2; done
cat node_pages.jsonl node_names.jsonl | jq -sc 'unique_by(.id)|.[]' > node.jsonl; wc -l node.jsonl; rm p.tmp
