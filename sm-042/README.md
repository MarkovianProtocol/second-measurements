# SM-042: Meta's 60-day public response to Oversight Board recommendations

Promise: Oversight Board Bylaws, Art. 2 §2.3.2 (March 2024 and June 2025 versions, same text): "Meta will provide a public response regarding any policy recommendations and policy advisory opinions and any follow-on actions within sixty (60) days of publication by the board." Neither version has an extension clause.

Meta restates it in three places:
- Recommendations tracker page: "Meta is committed to both considering these recommendations as important inputs to our internal policy processes and publicly responding to each recommendation within 60 days."
- Community Notes PAO case page (Wayback 22 Apr 2026): "we will update this post with initial responses to those recommendations within 60 days."
- H2 2025 bi-annual report, on the same PAO: "Meta will publicly respond to the Board's recommendations associated with this PAO within 60 days of their issuance."

The archived case pages of the other 7 late decisions say only "we will update this post with initial responses" (or have no such line), with no number of days. The first-pass README said the case pages restate the 60 days; among the late cases that holds only for the PAO page.

## Result (as of 24 Dec 2026)
- **8 of 46 decisions (15 of 123 recommendations) got Meta's public response after day 60, by Meta's own dates.** 38 got it on days 57–60. No decision is past day 60 without a response.
- Days: Argentina poem 61, Syrian speeches 61, Somaliland 75, Eating disorder 73, Pro-Duterte 73, Puppies 73, Kenyan slur 73, Community Notes PAO 71.
- All 8 were published between 25 Sep 2025 and 26 Mar 2026.
  - The 30 decisions published before that (Dec 2023 – Jul 2025) and the 5 published after it (Jun – Sep 2026) were all answered on days 57–60.
  - So were the 3 on-time decisions inside the window: Taiwan job scam 60, Emojis 59, AI video Israel–Iran 59.
  - The window's endpoints are the first and last late cases, so "8 of 11 in the window" is a description of the run, not a headline rate.
- Three are not yet due: Prescription drugs (due 28 Dec), Pro-Iranian posts, AI donation video.

## Evidence for each late case (rows.csv `late_evidence`)
- Independent of Meta's dates: 3 decisions, 6 recommendations.
  - Somaliland: the Wayback tracker copy of 12 Jan 2026 (day 74) has no response. Meta's H2 2025 report also leaves it out: "326 recommendations to which Meta had publicly responded" as of 31 Dec 2025. Somaliland's 4 recommendations were due 29 Dec.
  - Eating disorder: no response in the 12 Jan 2026 tracker copy (day 69).
  - Kenyan slur: no response in the 20 Feb 2026 11:08 UTC copy (day 73, the same day as Meta's date).
- Meta's dates only: 5 decisions, 9 recommendations. Argentina, Syria, Duterte, Puppies, CN PAO. Wayback captures are too sparse to pin these.
- Cross-check of the H2 2025 report: it says the Board issued 335 recommendations through Dec 2025 and Meta had responded to 326. The 9-recommendation gap equals, in code, the recommendations issued by 31 Dec 2025 with no response dated by then: Somaliland 4 (past due), plus 5 not yet due (Eating disorder 1, Duterte 2, Puppies 1, Kenyan slur 1).

## Meta's report wording (exact, data/meta_reports/)
- H2 2025 (Wayback 20260327082215):
  - "From its first decision in January 2021 through December 2025, the Board has issued 335 non-binding recommendations to Meta."
  - "as of December 31, 2025, we have committed to implementing, or exploring the feasibility of implementing 80% of the 326 recommendations to which Meta had publicly responded by that date"
- H1 2026 (live PDF fetched 24 Dec 2026; the Wayback copy was offline):
  - "From its first decision in January 2021 through June 2026, the Board has issued 347 non-binding recommendations to Meta."
  - "as of June 30, 2026, we have committed to implementing, or exploring the feasibility of implementing 80% of the 347 recommendations, and we have implemented 214 of them."
  - Meta calls 347 an *issued* count. It equals tracker rows dated by 30 Jun 2026 (338 + 9 undated 2021–23 rows). The Board's pages show 6 more recommendations issued on 9 and 23 Jun 2026. We do not call 347 a response count.

## Method
- Board side. Decision pages on oversightboard.com, fetched 24 Dec 2026 into data/ob/pages. The IDs came from the decision sitemaps, the listing pages and links inside Board news posts.
  - Publication date is the page header date. It equals the Board news-post date for all 46 decisions.
  - New recommendations are counted by "will consider this recommendation implemented" clauses, then checked by hand.
  - 5 decisions only reiterate earlier recommendations and are excluded: Pakistani parliament speech, Mexico mayor, Corruption/children, Accounts pilot, Graphic videos from Iran.
  - Kenyan slur has 1 new recommendation plus 1 reiterated one.
- Meta side. The "Date of 60-Day Response" column of transparency.meta.com/oversight/oversight-board-recommendations/, from the Wayback copy of 2 Dec 2026 (366 rows).
- Day count: response date minus Board date, calendar days. Due = Board date + 60. Counting inclusively would make Meta later, so this count is the Meta-favourable one.
- Wayback cross-check: 33 tracker snapshots, Oct 2025 – Dec 2026 (scripts/wb_firstseen.py).

## Sensitivity (all in code: build_rows.py, summarize.py)
- **Weekends and holidays.** The deadline moves to the next working day if it falls on a Saturday, a Sunday, or a US federal holiday (5 U.S.C. 6103, observed dates). A variant also skips 24 Dec – 1 Jan.
  - Eating disorder (3 Jan), Duterte (24 Jan), Puppies (31 Jan) and Kenyan slur (7 Feb) fell due on Saturdays. They stay 11 days late.
  - CN PAO fell due on 25 May 2026, Memorial Day. It stays 10 days late.
  - Somaliland fell due on Monday 29 Dec 2025. That is a working day under the federal rule, so it stays 15 days late. With the year-end break skipped as well, it is 11 days late.
  - Argentina and Syria fell due on Mondays and stay 1 day late.
- **Time zones.** One day of grace drops the two day-61 cases. The 24 Nov 12:08 UTC snapshot cannot exclude a late-24-Nov Pacific post for Argentina.
- **Meta-favourable headline** (next working day, year-end break skipped, plus 1 day of grace): **6 of 46 decisions (10 of 123 recommendations)**, published 30 Oct 2025 – 26 Mar 2026, answered 10–11 days after the deadline.
- **Business days:** 0 late, since the maximum is 53. The bylaw says "days", and 38 responses land at 57–60 calendar days, so Meta counts calendar days. Five of the 71–75-day cases are exactly 53 business days. That is a pattern only.
- **Translation reading.** Bylaws Art. 1 §3.2: "The board will publish its decision as soon as it is complete. The administration will then translate each decision into the board's official languages within twenty-one (21) days".
  - If "publication by the board" meant the translated release, nothing would be late (75 < 60 + 21).
  - The Bylaws put publication before translation, though. And Meta's own practice counts from the Board date: 38 responses land on days 57–60 counted from it, and its case pages say "We welcome the Oversight Board's decision today, <Board date>".

## Other findings on the way
- Meta case pages misstate the Board decision date in five cases. None is near day 60.
  - Gender identity, UK riots and Apartheid flag: Meta says 29 Apr 2025, the Board says 23 Apr.
  - Indigenous women: Meta says 5 Jun 2025, the Board says 3 Jun.
  - Iraqi Kurdistan: Meta says 19 Jun 2025, the Board says 24 Jun.
- The tracker link for Sudan's Rapid Support Forces (`sudan's-rapid-support-forces`) opens an error page. That case's date comes from the tracker only (day 60).
- board_type was the literal label "Type of Decision" in 26 rows. Fixed in parse_ob.py, which now reads the value on the next line. One page (Pro-Duterte) shows no type and is labelled "Decision (type not shown on page)". No count used this column.

## Recount
A blind recount (`../meta_ob_recount/RECOUNT.md`; `recount/` in the published folder, without its 132 MB of cached pages) matched every row on 46 decisions: dates, day counts, recommendation counts, and the 8 late cases with their 15 recommendations. Wayback was offline during the recount, so the Wayback columns were checked only by the skeptic gate (GATE_skeptic_2026-12-24.md), which re-grepped the raw snapshots.

## Limits
- Response dates are Meta's own. Only 3 of the 8 late cases have independent proof.
- A private Board–Meta extension cannot be ruled out. None is published: we checked the Bylaws, Board news from Sep 2025 to Dec 2026, Meta's bi-annual reports, Meta's case pages and press. The only precedent is the 2022 cross-check PAO. A Board spokesperson told the press it was extended to 90 days, and the Board's AR2022 counted it as outside the timeframe.
- The day-61 cases may be time-zone or posting-hour effects.
- No reason for any of the delays is given anywhere we found.
- 7-day content rule (§2.3.1): not measurable. Meta publishes no dates for content actions.

## Files
- out/rows.csv: one row per decision, with the evidence and working-day columns
- out/summary.json: every figure above
- out/SHA256SUMS
- data/: inputs; data/meta_reports/: the H2 2025 and H1 2026 PDFs and their text
- Rerun offline from data/:
  ```
  python3 -I scripts/tracker_cases.py data/tracker_20261202.csv data/tracker_cases.csv
  python3 -I scripts/parse_ob.py data/ob/pages data/ob_decisions.csv
  python3 -I scripts/wb_firstseen.py data/wbtracker data/wb_firstseen.csv
  python3 -I scripts/build_rows.py data out
  python3 -I scripts/summarize.py out/rows.csv data/ob/posts out/summary.json data/meta_reports
  ```
- Backups of the pre-gate state: *.bak_20261224_gate
