#!/bin/sh
# SM-028: the full count from six columns of the state file
set -e; cd "$(dirname "$0")"; mkdir -p work; cd work; gzip -dc ../data/pa_2024_six_columns.csv.gz > pa.csv; python3 -I ../../sm028.py pa.csv > printed.txt
for f in summary consequence weekday; do cmp ${f}_2024.json ../../${f}_2024.json; done && echo "all three files match the published ones"
