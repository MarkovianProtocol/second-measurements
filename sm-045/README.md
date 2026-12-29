# SM-045: CircleCI convenience images against the 48-hour aim

CircleCI's convenience images support policy says it aims to provide new images that support new language releases within 48 hours, and that this is not an official SLA. This folder holds the count of how often that happened for nine `cimg` images, for releases from 1 January 2025 to 26 December 2026.

Page: https://markovianprotocol.com/measurements/sm-045.html

## Run it
Python 3, standard library, no network:

    python3 -I count.py     # writes rows.csv and summary.json
    python3 -I tables.py    # writes and prints tables.json: every table and robustness count on the page

The page's headline (430 releases) is the rows with `new_line` 0 and an `outcome` other than `too_recent`. `summary.json` gives its language and half-year tables for the wider set of 452; `tables.json` gives them for the 430.

## Files
- `rows.csv`: one row per version. `upstream` is when CircleCI could have used the release, `published` is the release commit in CircleCI's repository, `lag_h` the hours between them.
- `second_count.csv`, `recount/`: a second count, written without seeing the first, with its method and scripts.
- `handcheck.csv`: all waits over a week, all versions that never got an image and 20 random rows, against a second source.
- `data/`: the saved inputs, read on 29 December 2026, cut down by `make_public.py` to the fields `count.py` reads. Commit subjects are kept only for release commits; changelogs are reduced to the CVE numbers in each section.
- `data/openjdk_pull_requests.json`: the `cimg-openjdk` pull requests named on the page, with open, close and merge times.
- `GATE_skeptic_2026-12-29.md`, `GATE_factcheck_2026-12-29.md`: two reviews of the draft, made before publication. The page was corrected from them, so some lines they quote are no longer on it.

## Not here
The full downloads from GitHub, Docker Hub and CircleCI's forum hold usernames and email addresses, so they are left out. `fetch.py` downloads them again from the public sources (it uses the `gh` command). `handcheck.py`, `make_public.py` and the scripts in `recount/` need those downloads; `count.py` and `tables.py` do not.
