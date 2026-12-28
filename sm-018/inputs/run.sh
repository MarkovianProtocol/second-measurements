#!/bin/sh
# SM-018: the full count from the cut-down CVE archive
set -e; cd "$(dirname "$0")"; mkdir -p work; python3 -I ../cve72.py data/cves.zip work > work/printed.txt
cmp work/cve72_summary.json ../exhibits/cve72_summary.json && cmp work/cve72_rows.json ../exhibits/cve72_rows.json && echo "both files match the published ones"
