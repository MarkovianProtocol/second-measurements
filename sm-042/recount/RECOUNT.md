# SM-042 independent recount: Meta's 60-day responses to Oversight Board recommendations

Recount run 24 Dec 2026. I built these numbers without reading `meta_ob/` and only compared afterwards (section 4).

## 1. Choices

- **Scope:** every Board case decision or PAO that issues *new* policy recommendations and was published 2023-12-01 to 2026-10-25.
  - Excluded: summary decisions; expedited decisions with no recommendations (Hostages Kidnapped From Israel, Al-Shifa Hospital, Anti-Colectivos Venezuela); the Account Ban pilot (the Board says it "does not include formal recommendations"); and three decisions whose recommendations section only reiterates earlier ones (Reporting on Pakistani Parliament Speech 2024-04-04, Candidate for Mayor Assassinated in Mexico 2024-12-12, Corruption Claims Involving Politician's Children 2025-11-20).
- **Clock start:** the date printed on the Board decision page (`wp-block-post-date`). For every late case and the April/June 2025 cases, I checked it against the date of the Board's own news post (WP REST `/wp/v2/posts`). They agree in every case I checked.
- **Response date:** the "Date of 60-Day Response" column in Meta's recommendations tracker (headless-Chrome render, 24 Dec 2026). Where a decision has several recommendation rows, I use the earliest date. All rows for a decision share one date anyway.
- **Count:** calendar days, response date minus publication date. Late means more than 60.

## 2. Sources and code

All under `./` (the published copy leaves out `data/`, 132 MB of cached pages; the scripts need it to rerun):

- **Board decision list:**
  - decision sitemaps (`data/ob/urls.txt`)
  - the paginated listing `?pg=1..63` (`data/board_list.csv`), unioned together
  - the decision pages themselves (`data/ob/pages/`, parsed to `data/board.csv`)
- **Meta tracker:** 366 rows across 92 cases (`data/tracker_rows.csv`, parsed by `scripts/parse_tracker.py`).
- **Meta case pages:** rendered to `data/meta/case_*.html` and parsed by `scripts/parse_meta_case.py`. I compared each page's "UPDATED" date with the tracker date. The UPDATED date is the same or later in every case, which fits a page that was updated again after the response.
- **Join and day counts:** `scripts/build.py`, output `recount_rows.csv`.
- **Wayback CDX:** not used. The Internet Archive answered "Temporarily Offline" on every try (about 16:40–17:10 local time). So **there is no Wayback cross-check in this recount.**

## 3. Result

- **46 decisions in scope**, carrying 123 tracker recommendations.
- **8 decisions answered after day 60**, covering 15 recommendations.
- **No decision has a missing response past day 60.**
- 12 decisions were answered on exactly day 60.
- Day-count distribution: 57:2, 58:9, 59:15, 60:12, 61:2, 71:1, 73:4, 75:1.

| Decision | Board published | Meta response | Days |
|---|---|---|---|
| Poem About Political Protest in Argentina | 2025-09-25 | 2025-11-25 | 61 |
| Posts Sharing Speeches in Syrian Conflict | 2025-10-02 | 2025-12-02 | 61 |
| Reporting on Somaliland Current Affairs | 2025-10-30 | 2026-01-13 | 75 |
| Eating Disorder Awareness Posts | 2025-11-04 | 2026-01-16 | 73 |
| Protest Footage Paired With Pro-Duterte Chants | 2025-11-25 | 2026-02-06 | 73 |
| Posts with Videos of Puppies Seemingly for Sale | 2025-12-02 | 2026-02-13 | 73 |
| Comment on Kenyan Politics Using a Designated Slur | 2025-12-09 | 2026-02-20 | 73 |
| Assessing Meta's Plans to Expand Community Notes (PAO) | 2026-03-26 | 2026-06-05 | 71 |

URLs for all 46 decisions are in `recount_rows.csv` (`board_url`, `meta_url`).

Things I noticed on the way:

- **Meta's case pages give the wrong Board decision date in five cases.** The "We welcome the Board's decision today, …" line says:
  - April 29, 2025 for Gender Identity, UK Riots and Apartheid Flag. The Board date is April 23.
  - June 5, 2025 for Indigenous Women. The Board date is June 3.
  - June 19, 2025 for Iraqi Kurdistan. The Board date is June 24.

  The Board's own news posts confirm the Board-page dates, so I used those. None of these five cases is near the day-60 line.
- **One tracker link is broken.** The link for Sudan's Rapid Support Forces (`sudan's-rapid-support-forces`) opens an Error page. That case's date comes from the tracker only (60 days).

## 4. Comparison with `meta_ob/sm042/out/`

- **Scope:** the same 46 decisions. The original also lists 3 decisions published after 25 Oct 2026 (Prescription Drugs, Pro-Iranian Government Posts, AI Donation Campaign Video) and marks them `not_yet_due`. They are correctly excluded from its counts.
- **Dates and day counts:** no differences in any row — publication date, response date, day count and recommendation count all match.
- **Totals:** 46 due, 8 late, 15 late recommendations, no missing responses, and the same day-count distribution.
- **Defect in the original, cosmetic only:** in `rows.csv`, the `board_type` column holds the literal text "Type of Decision" for 26 rows and "Decision" for 1. That is a parser bug. Standard, Multiple Case and PAO come through correctly, and no count depends on this column.
- **Not re-verified:** the original's Wayback columns (`wb_tracker_last_absent` / `wb_tracker_first_seen`) could not be checked here because the Archive was offline.
