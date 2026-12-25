# SM-042 fact-check gate (24 Dec 2026)

Verdict: **PASS WITH FIXES.** I found no errors in the numbers, dates or quotes that carry the finding. There are 4 MUST-FIX items: one is a package bug, three are page text.

## Verified
- **Counts.** I recomputed these from out/rows.csv: 49 qualify, 46 due, 123 recs; 8 late / 15 recs; 38 on days 57–60. Distribution 57:2 58:9 59:15 60:12 61:2 71:1 73:4 75:1. Window 30 before / 5 after / 3 on time inside (Taiwan 60, Emojis 59, Israel-Iran 59); 8 of 11. Evidence split 3 decisions / 6 recs vs 5 / 9. Meta-favourable 6 / 10 recs. Days late per case 1, 1, 15, 13, 13, 13, 13, 11. Next working day: 1, 1, 15 (11 with year-end skip), 11, 11, 11, 11, 10. Max business days 53. Every day count equals response date minus Board date. Board recs equal tracker recs in all 46 rows.
- **Reproduction.** Rerunning build_rows.py and summarize.py into scratch gives byte-identical rows.csv and summary.json. SHA256SUMS matches.
- **Recount.** recount_rows.csv matches rows.csv on all 46 rows: slug, Board date, Meta date, day count and recs.
- **Weekdays and holidays.** 3 Jan, 24 Jan, 31 Jan and 7 Feb 2026 are Saturdays. 25 May 2026 is Memorial Day. 29 Dec 2025, 24 Nov 2025 and 1 Dec 2025 are Mondays. Prescription Drugs (29 Oct) is due 28 Dec.
- **Tracker reconciliation.** 366 rows, 9 of them undated. Dated rows: 317 by 31 Dec 2025, 338 by 30 Jun 2026, 357 by 2 Dec 2026. 317 + 9 = 326 and 338 + 9 = 347. Every tracker case dated 2024 or later is in rows.csv. Passport biodata (3) and AI sexualized video (3) give the 6 issued in June.
- **Wayback absences** (data/wbtracker, raw grep):
  - 20260112175253 has no somaliland or eating-disorder rows. Both appear in 20260117015157.
  - 20260220110852 has no kenyan-politics row. It appears in 20260303133557.
  - Each snapshot holds the full table (the Haiti, Polish trans and 2021-002 rows are present).
  - Days 74, 69 and 73 are correct.
- **Case-page "Updated" headers vs the tracker.** Somaliland JAN 13, Eating disorder JAN 16, Duterte FEB 6, Puppies FEB 13, Kenya FEB 20, CN PAO JUN 5, Syria DEC 2, **and Argentina NOV 25** (dl/wbcase2/poem-…_20260327.html).
- **Pre-response captures.** Somaliland 13 Dec (day 44, Updated OCT 30, no recs). Puppies 12 Jan (day 41). CN PAO 22 Apr (day 27). All three show no response.
- **Live spot checks (24 Dec).**
  - Late: Board Somaliland page dated 30 Oct 2025 with 4 recs. Meta pages: Kenya UPDATED FEB 20 2026 / "today, December 9, 2025"; Duterte FEB 6 / Nov 25; Eating disorder JAN 16; CN PAO JUN 5 / "response today, March 26, 2026", with the "within 60 days" wording present.
  - On time: Taiwan (Board page 29 Jan 2026; Meta MAR 30 / Jan 29), Emojis (APR 10 / Feb 10), Indigenous women (AUG 1, "today, June 5, 2025", which confirms the date error).
  - Saved Board pages for all 8 late cases carry the dates in the table. Each has 1–4 "implemented" clauses; Kenya's 2 clauses are 1 new and 1 reiterated.
- **Quotes.**
  - Bylaws §2.3.2 and Art. 1 §3.2 match word for word in b24.txt and b25.txt. Neither has an extension clause.
  - Tracker "committed to … within 60 days" matches.
  - H2 2025 (PDF): 335, "the 326 recommendations to which Meta had publicly responded by that date", and the PAO "within 60 days of their issuance".
  - H1 2026 (PDF): "the Board has issued 347 non-binding recommendations to Meta."
  - Annual reports: the 2021, 2022 and 2023 quotes are exact. The saved AR2024 (12 pp.) restates the rule and gives no timeliness figure.
- **Lawfare.** Douek and Sewell, 15 Jul 2022. The piece measures the Board's own 90-day decision deadline.

## MUST-FIX
1. **Package bug, summary.json.** summarize.py globs `data/ob/posts/p*.json`, but the files are `c1.json`, `c2.json` and `c3.json`. As a result, summary.json reports `board_news_post_same_day_as_decision_page: 0` and lists all 46 as missing. The page says "For all 46 decisions that date is also the date of the Board's news post", and it says summary.json has "every count on this page". With the right files the count is 46/46. Fix the glob to `c*.json`, skip c3.json (a REST error dict), rerun, and regenerate SHA256SUMS. Note that this check only matches a post *date*, not the post's subject.
2. Page: "With deadlines moved off weekends and holidays and a day's grace for time zones, 6 of 46 (10 of 123 recommendations) were still 10 or 11 days late." Somaliland is 15 days late unless the year-end week is skipped. Corrected: "With deadlines moved off weekends, holidays and the 24 December–1 January week, and a day's grace for time zones, 6 of 46 (10 of 123 recommendations) were still answered 10 or 11 days after the deadline."
3. Page: "For 7 of the 8, archived copies of Meta's case pages carry the same date in their "Updated" header." The Argentina copy of 27 Mar 2026 reads UPDATED NOV 25, 2025. Corrected: "For all 8, archived copies of Meta's case pages carry the same date in their "Updated" header."
4. Ref 8: "2021 (p. 57), 2022 (p. 24)". The quotes are on printed p. 58 (PDF p. 60) and printed p. 25 (PDF p. 25). Corrected: "2021 (p. 58), 2022 (p. 25), 2023 (p. 6)".

## NOTES
- "The rows dated by 30 June 2026 add up to 347": 9 of those rows have no readable date. Better: "The rows dated by 30 June 2026, plus 9 early rows with no readable date, add up to 347".
- Ref 2, "33 earlier copies": one of the 33 is 23 Dec 2026, so it is later than the 2 Dec copy. Better: "33 other copies". data/wbtracker also holds a 2024-09-01 copy (34 files).
- Lawfare: "found 6 of its first 25 decisions late". The article says "late without comment provided prior to the deadline". Consider "late without notice".
- "its case pages open 'We welcome the Oversight Board's decision today', followed by the Board date": the Somaliland, Eating disorder, Argentina and Syria pages have no "today, <date>". Use "many of its case pages".
- "say 'we will update this post with initial responses'": the Eating disorder page says "with an initial response".
- The case-page captures behind the Updated-header and day-44/41/27 claims are in meta_ob/dl/wbcase2 and the scratchpad, not in sm042/data/. Copy them in if the page's "Run it yourself" is meant to cover them.
- The March 2024 Bylaws PDF footer says only "2024"; the "March" comes from the filename. The June 2025 PDF is not in data/ (text only, b25.txt).

## VOICE.md
- "The Board is a counterparty as well as a source, since it holds the other half of any extension." This is a coined framing; cut it or make it plain ("We are also asking the Board, since any extension would need its agreement.").
- "We found no count of Meta's response times for 2024 to 2026." This is acceptable as a search result, but keep it scoped and don't let it become a novelty claim.
- I found no other breaks. There are no hype words, and the limits sit beside their claims.
