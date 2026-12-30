# SM-047: Harness incident reports against the 48 hours its page gives

Harness says it "will publish a Root Cause Analysis (RCA) on the status page's postmortem section within 48 hours after resolving an incident". This folder times every unplanned incident on status.harness.io resolved from 9 August 2024, the date of the earliest archived copy of that sentence, to 30 December 2026.

Page: https://markovianprotocol.com/measurements/sm-047.html

## Run it
Python 3.9 or later, standard library, no network:

    python3 -I count.py     # writes rows.csv and summary.json

## Files
- `incidents.json`: what `fetch.py` saved from the public data for each incident: times, status changes, impact, title, and the word count of the report. The report's text is kept only when it is under 25 characters.
- `rows.csv`: one row per incident. `hours` runs from the kinder start (the later of the displayed resolved time and when that update was entered); `hours_from_shown` from the displayed time.
- `summary.json`: every figure on the page, including the count with allowances. The two hand-made lists behind it are in `count.py`.
- `recount/`: a second count, written without seeing the first, with its method, rows and scripts. Its scripts need its own downloads, which are not here. Its version of the allowance count is 48 of 210; the review moved two incidents, giving the page's 48 of 212.
- `GATE_review_2026-12-30.md`: a review of the draft made before publication. The page was corrected from it, so some lines it quotes are no longer on the page.

## Not here
The text of the incident reports. At least one names Harness staff. Each is public at status.harness.io/incidents/ followed by the id in `rows.csv`.
