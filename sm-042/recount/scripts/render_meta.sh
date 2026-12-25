#!/bin/zsh
cd .
H=~/.cache/puppeteer/chrome-headless-shell/mac_arm-148.0.7778.167/chrome-headless-shell-mac-arm64/chrome-headless-shell
python3 -I -c "import csv;[print(r[\"meta_slug\"]) for r in csv.DictReader(open(\"recount_rows.csv\"))]" > data/meta/slugs.txt
# meta_slug column may be quoted if it contains commas; none do
while IFS= read -r s; do
  safe=${s//\'/_}
  f="data/meta/case_$safe.html"
  [ -s "$f" ] || "$H" --headless --no-sandbox --user-data-dir=/private/tmp/claude-501/s/321544399136/scratchpad/chr --virtual-time-budget=12000 --dump-dom "https://transparency.meta.com/oversight/oversight-board-cases/$s/" > "$f" 2>/dev/null
done < data/meta/slugs.txt
ls data/meta/case_* | wc -l
