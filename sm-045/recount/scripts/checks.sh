#!/bin/bash
# main-branch pipeline result (GitHub check-run main-wf / legacy statuses) for each commit
cd "$(dirname "$0")/.."; : > raw/git/checks.tsv
for l in node python ruby php go rust elixir openjdk; do cut -f1 raw/git/$l.commits.tsv | while read s; do
 gh api "repos/CircleCI-Public/cimg-$l/commits/$s/check-runs?per_page=50&filter=all" --jq ".check_runs[]|[\"$l\",\"$s\",.name,.conclusion,.started_at,.completed_at]|@tsv" >> raw/git/checks.tsv; sleep .15; done; done; wc -l raw/git/checks.tsv
