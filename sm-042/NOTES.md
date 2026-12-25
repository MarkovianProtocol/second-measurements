# SM-039 kill check: Meta's 60-day response to Oversight Board recommendations (22 Dec 2026)

## Kill conditions (checked in order)
1. No dated promise in Meta's or the Board's own words → dead.
2. No public decision date + response date per recommendation → dead.
3. The Board or Meta already publishes the response-timeliness rate for the period we'd measure → dead unless ours differs materially.
4. Fewer than 30 recent (2024–2026) recommendations with both dates → dead.

## 1. The promise: PASSES
- Bylaws (June 2025), Art. 2 §2.3.2 "Response to Board Decisions and Recommendations", p. 25
  (dl/Oversight-Board-Bylaws-June-2025.pdf, from https://www.oversightboard.com/wp-content/uploads/2025/07/Oversight-Board-Bylaws-June-2025.pdf):
  "Meta will provide a public response regarding any policy recommendations and policy advisory opinions and any follow-on actions within sixty (60) days of publication by the board."
- Bylaws §2.3.1 "Implementation of Board Decisions":
  "Meta will implement board decisions to allow - as is, or with a warning screen (when available) - or remove the content properly brought to it for review within seven (7) days of the release of the board's decision on how to action the content."
- Bylaws: no extension clause for either deadline. The only "extended" clause (line 709) covers the Board's own case timeline.
- Meta, transparency.meta.com/oversight/oversight-board-recommendations/ (Wayback 20261202052354, dl/wb/recs_20261202.dec.html):
  "Meta is committed to both considering these recommendations as important inputs to our internal policy processes and publicly responding to each recommendation within 60 days."
- History: AR2021 says the deadline was 30 days in 2021 and was "extend[ed] ... from 30 to 60 days."
- Meta case pages state: "Meta will comply with the Board's decision within 7 days." (e.g. AI-generated-video-female-campaigner)

## 2. Data: PASSES (on Meta's own dates)
- Meta's tracker table, with columns "Case Name and Rec Number, Recommendation, Date of 60-Day Response, Latest Action, Status", is embedded as JSON in the page (it renders in JS). Live curl returns 400, so the copy comes from Wayback (gzip).
- scripts/parse_recs.py extracts 304 rows (316 case links counted, so about 12 rows were missed) into recs_20261202.csv.
- The dates are actual dates, not computed due dates: several fall at 71–75 days.
- Each Meta case page's header date (e.g. "JAN 16, 2026") matches the tracker date. The page text also gives the decision date ("today, December 2, 2025, on this case").
- Board decision dates come from the oversightboard.com wp-json posts API (dl/obposts/, 275 posts). Decision pages (/decision/) return 403, and /wp-json/osb/v1/decisions/* returns 401.
- Wayback cannot pin first appearance on its own: case pages are captured every 1–3 months, and recent captures are client-rendered with no text. Two checks fit the record but are not decisive:
  - eating-disorder page, 5 Dec 2025 capture (day 31): header NOV 4, no response. 12 Feb 2026 capture: header JAN 16, 2026, response present.
  - community-notes-pao, 22 Apr 2026 (day 27): no response. 8 Aug: header JUN 5, 2026.
  - puppies, 12 Jan 2026 (day 41): no response. 27 Mar: header FEB 13, 2026.
- 7-day content rule: NOT MEASURABLE. Meta publishes no implementation dates, only "will comply within 7 days".

## 3. Prior art: the Board covered 2021–2023; nothing found for 2024–2026
- AR2021 p.57: "In 2021, Meta responded to our recommendations within this timeframe." (30 days then)
- AR2022 p.24: "For the 12 decisions and two policy advisory opinions published in 2022, Meta responded to our recommendations within this timeframe in all cases apart from our cross-check policy advisory opinion ... within 90 days." AR2022 also says: "For the 12 decisions we published in 2022, Meta restored or removed the content within this seven-day timeframe".
- AR2023 p.6: "Observed Meta fulfilling its obligations to implement our decisions within seven days of publication and respond to our recommendations within 60 days".
- AR2024 (published Aug 2025): only "recommendations that Meta must respond to publicly within 60 days". No timeliness statement.
- Dec 2025 five-year report ("From Bold Experiment"): no timeliness statement.
- Meta H2 2025 and H1 2026 bi-annual reports: no timing statements (WebFetch).
- Board recommendation tracker (oversightboard.com/recommendation-tracker): no response dates and no lateness flag.
- Lawfare ("Meta's Oversight Board often turns its homework late") measured the Board's own lateness, not Meta's.
- Web searches for a late Meta response found nothing.
- The 2021 (30-day) and 2022–2023 rates are prior art. 2024–2026 is open.

## 4. Sample: PASSES
sample_2024_2026.csv covers 43 cases with 60-day dates from Feb 2024 to Nov 2026, about 117 recs (rec counts from the parse are rough). scripts/compute.py writes sample_result.txt.
- 36 cases at 57–60 days.
- 7 cases over 60, all decided Oct 2025 – Mar 2026:
  - Syrian speeches: 2 Oct → 2 Dec 2025 = 61 d
  - Somaliland: 30 Oct 2025 → 13 Jan 2026 = 75 d
  - Eating disorder: 4 Nov → 16 Jan = 73 d
  - Pro-Duterte: 25 Nov → 6 Feb = 73 d
  - Puppies: 2 Dec → 13 Feb = 73 d
  - Kenyan slur: 9 Dec → 20 Feb = 73 d
  - Community Notes PAO: 26 Mar → 5 Jun 2026 = 71 d
- That is 13+ recs. The ~73-day clustering suggests a common cause, such as an agreed extension or a holiday pause.

## Verdict: ALIVE (narrow)
The finding is a single cluster of 71–75-day responses, by Meta's own dates, with no public extension anywhere. The Board's statements that Meta was on time stop at 2023.

## Risks
- Decision dates are Board news-post dates. They need to be confirmed against decision pages (Meta's case-page "today, <date>" matched for 4 cases). UK riots: Meta's page says Apr 29, the Board's post says Apr 23.
- An unpublished Board–Meta extension agreement would make this a disclosure finding, not a miss.
- Wayback cannot independently prove late first appearance.
- The parser missed about 12 rows. The tracker has 316 rows against Meta's count of 347 recs (H1 2026). Some 2025–26 cases appear to be absent from the tracker (Reclaimed slurs 25 Sep 2025, Corruption/children 20 Nov 2025, Accounts 4 Jun 2026, Atrocities 10 Sep 2026); they may have had no recs. This needs checking: it is a possible second finding.
- 2021–2023 has not been recomputed. Checking it could test the Board's own "on time" claims.
