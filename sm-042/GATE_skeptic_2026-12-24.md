# SM-042 skeptic gate (24 Dec 2026)

Kill condition: an extension clause, a separate PAO deadline, or a published Board–Meta agreement that moves the 60-day clock. Not found, so the thread is alive.

Verdict: **no FATAL.** The counts reproduce. Four MUST-FIX items, all about wording and framing.

## What I re-checked against primary sources (scratch: /private/tmp/claude-501/s/321544399136/scratchpad/wb)

**Day counts.** I recomputed all 8 late cases: 61, 61, 75, 73, 73, 73, 73, 71. The count is exclusive (publication date + 60 = due date). Counting inclusively makes Meta *later*, so the exclusive count is the Meta-favourable one.

**Board dates.**
- Decision-page header dates match the dates of the Board news posts for all 8 late cases (data/ob/posts).
- Meta's own case pages repeat the Board date in "We welcome the Oversight Board's decision today, …" for Duterte (Nov 25), Kenya (Dec 9), Puppies (Dec 2) and the Community Notes PAO (Mar 26).
- The Somaliland, Eating disorder and Syria pages have no date in that sentence.

**Meta dates.**
- Case-page "UPDATED" headers from Wayback match the tracker dates: Somaliland JAN 13, Eating JAN 16, Duterte FEB 6, Puppies FEB 13, Kenya FEB 20, CN PAO JUN 5, Syria DEC 2.
- Earlier captures show no response yet: Somaliland 13 Dec (day 44), Puppies 12 Jan (day 41), CN PAO 22 Apr (day 27).
- Each late case's date string is the same in its first-seen tracker snapshot as in the 2 Dec copy, so it was not re-dated later.

**Wayback absences.** A raw grep confirms that "somaliland" and "eating-disorder" are absent from the 20260112175253 snapshot and "kenyan-politics" from 20260220110852, while both snapshots contain the full table.

**On-time sample.** I drew 6 cases with random.seed(20261224): Shaheed PAO, Nude Indigenous women, Emojis, Passport biodata, Iranian make-up, Polish trans.
- Board-page and tracker dates match the rows.
- Shaheed PAO is confirmed on its due day: the 24 May 2024 capture has the response.
- Wayback had no usable post-response capture for Emojis or Iranian make-up, and the Passport fetch failed. For those, only the Board-page and tracker checks were done.

**Reconciliation.** The tracker has 366 rows. 9 rows from 2021–23 are column-misaligned and have no parseable date. Counting rows dated on or before each cutoff, plus those 9:
- 31 Dec 2025: 317 + 9 = **326**, which matches Meta's H2 2025 count.
- 30 Jun 2026: 338 + 9 = **347**, which matches Meta's H1 2026 figure.
- 2 Dec 2026: 357 + 9 = 366.

The H2 2025 report says "326 … recommendations Meta has responded to as of December 31, 2025". That figure excludes Somaliland's 4 recommendations (due 29 Dec), so Meta's own report independently places Somaliland past day 62.

**Scope.**
- §2.3.2 names policy advisory opinions explicitly. Neither Bylaws §2.1.4 nor Charter Art. 3 §7.3 sets a different PAO deadline.
- Meta's own Community Notes PAO page says: "we will update this post with initial responses to those recommendations within 60 days."
- Summary decisions with zero counted recommendations only quote earlier recommendations.
- The expedited Venezuela anti-colectivos decision has "Meta should" in its analysis but no formal recommendations and no tracker rows.
- The 404 slug pages are announcements, withdrawn cases (Hungary, West Bengal), a pending case (Ukraine) or a white paper.
- Every tracker case dated 2024 or later is in rows.csv, and recommendation counts match.

**Bylaws versions.** The March 2024 and June 2025 texts are identical. The Board's governance page (24 Dec) still links the June 2025 version. There is no extension clause.

**Web and reports.** I found no extension, delay or holiday statement in a web search or in the H2 2025 report.

## MUST-FIX
1. **Window.** "8 of 11 in that window" uses a window whose endpoints are the first and last late cases. Either say "decisions published Sep 2025–Mar 2026" with that caveat, or lead with "8 of 46" (15 of 123 recommendations).
2. **"Late" vs Meta's dates.** For 5 of the 8 (Argentina, Syria, Duterte, Puppies, CN PAO), the only evidence is Meta's own date. The page must say "after day 60 by Meta's own dates" and name the 3 cases (6 recommendations) that Wayback confirms, plus the 326 corroboration for Somaliland. The day-61 pair cannot be separated from a time-zone or posting-hour effect: the 24 Nov 12:08 UTC snapshot does not exclude a late-24-Nov Pacific post.
3. **Deadline days.** State that Eating, Duterte, Puppies and Kenya fell due on Saturdays, CN PAO on 25 May 2026 (US Memorial Day) and Somaliland on 29 Dec. Rolled forward to the next working day, each is still 10–11 days late.
4. **The 347 figure.** Quote Meta's H1 2026 wording exactly. A search snippet reads "issued 347 recommendations", but by the Board's own pages more than 347 had been issued by 30 Jun (Passport biodata 9 Jun, AI sexualized video 23 Jun). Don't call it a response count unless Meta's text says so.

## NOTE
- **Translation defence.** The Bylaws' "Final Decision and Release" section (b25.txt l.817–819) gives the Board 21 days to translate decisions. If "publication" meant full translated release, none of the 8 would be late, since the maximum is 75 days and 60 + 21 = 81. Meta's own practice rejects that reading: 38 responses landed on days 57–60 counted from the Board date, and its pages welcome the decision "today, <Board date>". Pre-empt it in one line.
- **Business days.** Five of the 73–75-day cases are exactly 53 business days, and CN PAO is 51. This is a pattern only. Don't speculate on the page.
- **Meta date error.** Meta's Nude Indigenous women page says the decision came "today, June 5, 2025"; the Board page says June 3. It affects no late case, but don't claim Meta's pages always restate the Board date.
- **Extensions.** A private extension cannot be excluded. Keep the limits line as written.

## Meta-favourable defensible headline
Even with one day of time-zone grace (dropping Argentina and Syria) and weekend and holiday deadlines rolled to the next working day:

**6 of 46 decisions (10 of 123 recommendations), all published Oct 2025–Mar 2026, got Meta's public response 10–11 days after day 60 by Meta's own dates. Wayback independently shows 3 of them still unanswered on days 69–74.**
