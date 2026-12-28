#!/bin/sh
# SM-016: the case join and the prior-case column
set -e; cd "$(dirname "$0")"; mkdir -p work/raw; cp data/late_facility_registry.csv work/raw/fac_all.csv; cp ../exhibits/epcra313_cases.json work/; for f in data/*.gz; do gzip -dc "$f" > "work/$(basename "$f" .gz)"; done
cd work; python3 ../../eventual.py 2019 2020 2021 2022 2023 2024; python3 ../../prior_cases.py
cmp eventual_enforcement.json ../../exhibits/eventual_enforcement.json && cmp prior_cases_threshold.json ../../exhibits/prior_cases_threshold.json && echo "both files match the published ones"
