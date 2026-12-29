#!/bin/bash
# dense id->time calibration: daily, once-only dev tags of a public repo, months 2025-01..2026-12
cd "$(dirname "$0")/../raw/calib"; R=homeassistant/home-assistant; : > ha.jsonl
for m in 2025{01..12} 2026{01..12}; do p=1
 while :; do c=$(curl -s -m 60 -A "second-measurements/1.0" -o p.tmp -w '%{http_code}' "https://hub.docker.com/v2/repositories/$R/tags?page_size=100&page=$p&name=dev$m"); [ "$c" = 200 ] || { echo $m $c; break; }
 jq -c '.results[]|{id,name,p:.tag_last_pushed}' p.tmp >> ha.jsonl; [ "$(jq -r .next p.tmp)" = null ] && break; p=$((p+1)); sleep 1; done; sleep 1; done; rm -f p.tmp; wc -l ha.jsonl; head -2 ha.jsonl; tail -1 ha.jsonl
