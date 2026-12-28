#!/bin/sh
# SM-003: every table on the page, from the saved scan results
set -e; cd "$(dirname "$0")"; mkdir -p work; cp data/*.json work/; for f in data/*.gz; do gzip -dc "$f" > "work/$(basename "$f" .gz)"; done
cd work; python3 ../../analyze.py
