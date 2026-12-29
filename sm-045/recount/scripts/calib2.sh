#!/bin/bash
cd "$(dirname "$0")/../raw/calib"; : > other.jsonl
while read R Q; do p=1; while [ $p -le 10 ]; do
 c=$(curl -s -m 60 -A "second-measurements/1.0" -o p.tmp -w '%{http_code}' "https://hub.docker.com/v2/repositories/$R/tags?page_size=100&page=$p&name=$Q"); [ "$c" = 200 ] || { echo "$R $Q $p $c"; break; }
 jq -c --arg r "$R" '.results[]|{r:$r,id,name,p:.tag_last_pushed}' p.tmp >> other.jsonl; [ "$(jq -r .next p.tmp)" = null ] && break; p=$((p+1)); sleep 1; done; sleep 1; done <<X
clickhouse/clickhouse-server 24.
clickhouse/clickhouse-server 25.
clickhouse/clickhouse-server 26.
library/debian -2025
library/debian -2026
library/node 20.
library/golang 1.2
library/python 3.1
grafana/grafana-dev 12.
grafana/grafana-dev 13.
grafana/grafana -2
ccitest/go 1.2
ccitest/ruby 3.
ccitest/ruby 4.
ccitest/python 3.1
ccitest/openjdk 2
X
rm -f p.tmp; wc -l other.jsonl; jq -r .p other.jsonl | cut -c1-7 | sort | uniq -c
