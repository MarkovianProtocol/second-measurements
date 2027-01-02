# SM-048: Java packages and the vulnerable Log4j, five years on

How many Maven Central packages that used a vulnerable Log4j in December 2021 have shipped a release without it.

Page: https://markovianprotocol.com/measurements/sm-048.html

## Run it
Python 3.9 or later, standard library, no network:

    python3 -I count.py     # writes exposed.csv and summary.json

To download everything again (over an hour, about 6 requests a second), delete `data/` except for an empty folder and run `fetch.py`, `regraph.py`, `fixups.py`, `poms.py`, then `count.py`.

## Files
- `exposed.csv`: one row per exposed package: what it used before 10 December 2021 and what its newest readable release uses now.
- `summary.json`: the counts on the page.
- `data/list.json`: packages ecosyste.ms lists as using log4j-core in any release (`latest=false`), with its usage counts.
- `data/rows.jsonl`: what Google's deps.dev resolved for each. `data/rows_before_fix.jsonl` is the same before the empty and failed answers were corrected; `data/regraph.jsonl` and `data/fixups.json` show which ones and how.
- `data/poms.jsonl`: what each package's own build file and release record on Maven Central say.
- `siblings_full.py`, `data/siblings_full.json`: the test for packages the list misses, in 120 publisher groups.
- `recount/`: a second count of 2,000 packages, written without seeing the first. Its raw downloads (8 MB) are left out.
- `GATE_review_2027-01-01.md`: a review of the draft made before publication. The page was corrected from it, so some lines it quotes are no longer on the page.
