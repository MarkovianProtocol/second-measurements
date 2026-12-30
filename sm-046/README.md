# SM-046: structures held back past the Protein Data Bank's one-year limit

The Worldwide Protein Data Bank's policy says HPUB and HOLD entries "cannot be held for more than one year beyond the date of deposition". This folder counts how often entries on hold passed that, from the archive's own yearly status lists, 2005 to 2026.

Page: https://markovianprotocol.com/measurements/sm-046.html

## Run it
Python 3, standard library, no network:

    python3 -I count.py            # 30 days allowed after the first anniversary, as on the page
    GRACE=14 python3 count.py      # the stricter reading

Both write `rows.csv` and `summary.json`, so run the second in a copy.

## Files
- `lists/YYYYMMDD.csv`: each archive list cut down to entry, status, deposit date and hold date. `20261230.csv` is the list read on 30 December 2026, dated 26 December.
- `releases.csv`, `removed.csv`: release dates from the RCSB data API and the archive's list of removed entries.
- `rows.csv`: one row per entry per list, with what happened to it.
- `recount/`: a second count, written without seeing the first, with its method, rows and scripts.
- `GATE_review_2026-12-30.md`: a review of the draft made before publication. The page was corrected from it, so some lines it quotes are no longer on the page.

## Not here
The original lists carry depositors' names and titles, so they are left out. `extract.py` shows how they were cut down. The originals are public: pdbsnapshots.s3.us-west-2.amazonaws.com (yearly copies) and files.wwpdb.org/pub/pdb/holdings/.
