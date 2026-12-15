# SM-036 skeptic gate — 15 Dec 2026

Draft: ~/second-measurements/site/measurements/sm-036.html
Data: ~/second-measurements/site/measurements/sm-036/

**Kill condition checked first:** the paper is dead if OpenSSL's policy has no one-month aim, or if the advisories don't support "the four Highs since 2025 all took more than a month." Neither happened. The aim is in the live policy (src/ossl_policy.html) and in every archived copy from 2014 to now. The four post-2025 day counts (55, 44, 43, 43) check out against the advisory texts. Fixing the issues below makes the finding **stronger**, not weaker.

**Verdict:** fair to publish once the six must-fixes are done. As drafted, one factual error helps the paper's own case (CVE-2016-2108), and it leaves out OpenSSL's own public explanation and the prenotification change. A maintainer would rightly call it a gotcha.

---

## MUST FIX

### M1. CVE-2016-2108 is left out on a false premise
The page says: "the advisory gives no date for when they were found to be a vulnerability together." count.py's HAND note says "no single report date." Both are wrong. In src/adv/20160503.txt, lines 49–51:

> "The fact that these two issues combined present a security vulnerability was reported by David Benjamin (Google) on March 31st 2016."

From 31 Mar 2016 to the 3 May 2016 advisory is **33 days**, which is over a month. Leaving the row out flatters the paper's own contrast. Leaving it in gives a 2015–2023 baseline of **17 of 20** within a month, with three misses (63, 46 and 33 days, all in 2016). The median stays at 16.

Fix: in HAND, set CVE-2016-2108 to 2016-03-31 with the quote. Rerun count.py. Then update the title, short version, table, "What we counted" and meta/og tags.
Suggested sentence: "For CVE-2016-2108 the advisory gives the date that two earlier bugs were reported to combine into a vulnerability, 31 March 2016; we used that date."

### M2. "The one-month aim first appears in the policy in February 2015" is wrong
The 8 Feb 2015 Wayback copy (src/policy_wayback_20150208.html) carries the header **"Last modified 7th September 2014."** 8 Feb 2015 is only the date of the oldest copy found. It is not when the aim appeared. Starting at 8 Feb 2015 drops one High that falls under the same policy text: CVE-2014-3513 (src/adv/20141015.txt), reported 26 Sep 2014 and published 15 Oct 2014, **19 days**. Including it leaves the story unchanged (18 of 21, or 18 of 20 if CVE-2016-2108 is still excluded), and it closes the cherry-pick question.

Fix (preferred): start at 7 Sep 2014 and add CVE-2014-3513. Alternative: keep the start date but reword it.
Suggested wording: "The policy page has carried these words since at least 7 September 2014, its 'last modified' date in the oldest copy we found (archived 8 February 2015)."

### M3. OpenSSL's own public statements are missing from "What was already known"
The draft says: "We found no published count of how long OpenSSL's High issues stay private against its one-month aim." That is close to true for an outside count. But two pieces of OpenSSL's own record must be cited, or the paper reads as if it hid the other side:

1. **Axios, 20 Oct 2026**, "A major open-source encryption tool is getting buried in AI requests" (https://www.axios.com/2026/10/20/ai-bug-reports-overwhelm-openssl-maintainers). It quotes Matt Caswell, OpenSSL Foundation executive director, as saying "it can take six to eight weeks to investigate a vulnerability, develop a patch and publish a security advisory." It also says OpenSSL averaged 71 security reports and inquiries a month from May to July, against 9 a year earlier, with 108 in August. Only 63 of roughly 500 reports over the past year became disclosed vulnerabilities.
   **Caveat:** I could not open the Axios page itself (403). The quote above comes from search-result summaries and from secondary write-ups (CXOToday, The Outpost) that trace back to Axios. **Verify the exact words in the original before quoting it.**
   Why this matters: the executive director's "six to eight weeks" (42–56 days) matches the measured 43–55 days almost exactly. It is close to an answer to the paper's question 4 ("Is the one-month aim still current?"). Sending the questions without acknowledging it looks like we didn't do the reading.
2. **OpenSSL blog, 1 Sep 2015, "OpenSSL Security: A Year in Review"** (https://openssl-library.org/post/2015-09-01-openssl-security-a-year-in-review/): "We aim to get the fix out in under a month." and "we met the goal we set ourselves and released fixes for all HIGH severity issues in well under a month." This is OpenSSL's own count against the aim, for the first year. It is prior art, and it supports the baseline.

Suggested rewrite of "What was already known":
"OpenSSL counted its own first year under the policy in 2015 and reported that it 'released fixes for all HIGH severity issues in well under a month' [blog]. In October 2026 its executive director, Matt Caswell, told Axios that it 'can take six to eight weeks to investigate a vulnerability, develop a patch and publish a security advisory', as security reports rose from about 9 a month to 71 [Axios]. We found no published count of the Highs since then against the one-month aim."

### M4. Prenotification: the paper cites "two weeks" but doesn't say it's new or how it changed
Probe (1): does prenotification make a month unrealistic by design? **No, but it takes up half the month, and the paper has to show that.**

- **Policy text history** (Wayback, checked by hand):
  - 2014/2015 copy: OS vendors get "a few days notice."
  - Every copy from Oct 2015 to 16 Jun 2026: no number.
  - The "usually … two weeks before the actual release" and "one week" announce wording **first appears between the 16 Jun 2026 and 17 Aug 2026 snapshots** of openssl-library.org/policies/general/security-policy/.
  - The draft quotes the two-week line as if it were long-standing.
- **Practice, from the oss-security distros list stats**:
  - https://oss-security.openwall.org/wiki/mailing-lists/distros/stats/2021: Aug 2021 OpenSSL embargo (CVE-2021-3711) **7.00 days** scheduled.
  - https://oss-security.openwall.org/wiki/mailing-lists/distros/stats/2023: Jan 2023 (the CVE-2023-0286 release) 13.31 days; May and Oct 2023 about 14.
  - https://oss-security.openwall.org/wiki/mailing-lists/distros/stats/2025 and https://oss-security.openwall.org/wiki/mailing-lists/distros/stats/2026: every OpenSSL notice is 13.9–14.2 days.
  - So distro notice roughly doubled, from about 7 to about 14 days, between 2021 and 2023. That accounts for about a week of the gap.
- **Breakdown of the four** (the date distros were told comes from the stats pages above):

| CVE | Reported | Distros told (day) | Published (day) |
|---|---|---|---|
| CVE-2024-12797 | 18 Dec 2024 | 28 Jan 2025 (41) | 11 Feb 2025 (55) |
| CVE-2025-15467 | 14 Dec 2025 | 13 Jan 2026 (30) | 27 Jan 2026 (44) |
| CVE-2026-45447 | 27 Apr 2026 | 26 May 2026 (29) | 9 Jun 2026 (43) |
| CVE-2026-84782 | 17 Aug 2026 | 15 Sep 2026 (29) | 29 Sep 2026 (43) |
| baseline CVE-2023-0286 | 11 Jan 2023 | 25 Jan 2023 (14) | 7 Feb 2023 (27) |
| baseline CVE-2021-3711 | 12 Aug 2021 | 17 Aug 2021 (5) | 24 Aug 2021 (12) |

Read: even the part before any outside party was told took 29–41 days, which is longer than the whole private period of most 2015–2023 Highs. Feb 2023 shows a month is reachable with 14-day notice. Putting this in makes the paper fairer *and* sharper.
Suggested sentence for "What we can't be sure of": "Prenotification. OpenSSL tells OS distributors about 14 days before release; the distros list records about 7 days in 2021 and about 14 since 2023, and the policy page first gave 'two weeks' in mid-2026. For the four since 2025, distributors were told 29 to 41 days after the report."

### M5. The conflict-of-interest paragraph is inaccurate and incomplete
Probe (6). Current text: "…'in collaboration with Claude and Anthropic Research', and an Anthropic employee, Alex Gaynor, is credited… Neither had any part in this measurement. We have no other relationship with OpenSSL, Anthropic or anyone named here."

Problems:
- **"Neither had any part in this measurement" is false or ambiguous.** The credit line names Claude, and the measurement was done with Claude. A maintainer will notice this at once.
- **"No other relationship with Anthropic"**: we use Claude, Anthropic's product, so there is a customer relationship. Say so plainly.
- **Missing stake.** On 16 Nov 2026 Anthropic published "Coordinated vulnerability disclosure timelines" (https://www.anthropic.com/news/coordinated-vulnerability-disclosure-timelines). It moves Anthropic's disclosure deadline for high- and critical-severity reports to **30 days** for reports made on or after 1 Jan 2027, and gives overdue projects an extra 30 days. A paper made with Claude that measures OpenSSL against a one-month aim lines up with the toolmaker's newly announced 30-day deadline. That stake has to be disclosed, even though the paper measures OpenSSL against OpenSSL's own words.
- **Conflicting public record for this exact row.** Anthropic's disclosure ledger entry ANT-2026-AYWQW7P2 (https://red.anthropic.com/2026/cvd/findings/ANT-2026-AYWQW7P2, mapped to CVE-2026-45447) lists "Discovered or logged 2026-03-28; Sent to maintainer 2026-05-28; Maintainer acknowledged 2026-05-28; Patch released 2026-06-09." The 28 May "sent" date contradicts OpenSSL's "27th April 2026." The fix commit f4129fbe has a git author date of 2026-05-16, so OpenSSL plainly had the report before 28 May, and OpenSSL's date stands. But a reader who finds the ledger will ask about it. Say which date we used and why.
- Gaynor wording: he is credited with reporting several issues in the 9 Jun advisory *and* is named as co-developer of fixes for two (src/adv/20260609.txt lines 712, 759).

Suggested replacement:
"Disclosure. This measurement was made with Claude, an AI model made by Anthropic, which we pay to use. Claude and Anthropic Research are credited alongside Thai Duong of Calif.io on one of the four Highs since 2025 (CVE-2026-45447), and an Anthropic employee, Alex Gaynor, reported several other issues in the same advisory and helped write two fixes. In November 2026 Anthropic announced a 30-day disclosure deadline for high- and critical-severity reports it makes from 2027. Anthropic's own disclosure record for CVE-2026-45447 gives 28 May 2026 as the date it was sent to OpenSSL; OpenSSL's advisory says 27 April, and OpenSSL's fix is dated 16 May, so we used OpenSSL's date. No one at Calif.io or Anthropic saw or shaped this measurement. We have no relationship with OpenSSL or the other reporters."

### M6. "We read all 111" — one of the 111 is a 404 page
src/adv/20230419.txt is OpenSSL's HTML "404 Page not found." OpenSSL's vulnerabilities index links secadv/20230419.txt, which returns 404 today. The live file is **secadv/20230420.txt** (HTTP 200). It is CVE-2023-1255, a Low, so the results don't change. But "the 111 advisories as read" and the checksum set currently include a non-advisory.
Fix: fetch 20230420.txt, replace the file, regenerate SHA256SUMS, and add one line: "OpenSSL's index links the 19 April 2023 advisory at a dead address; we read it at 20230420.txt."

---

## SHOULD FIX

### S1. The title drops the qualifier OpenSSL will lean on
Title and short version: "aims to keep a High-severity bug private no longer than a month." The policy says "no longer than a month *where this is something under our control*." Cutting the qualifier from the headline is exactly what a maintainer would call a gotcha. Also, "17 of 19 Highs" in the title quietly means "with a report date."
Suggested title, after M1 and M2:
"OpenSSL aims to keep a High-severity bug private no longer than a month where the timing is its own. From 2014 to 2023, 18 of 21 Highs with a report date were public within a month; the four since 2025 took 43 to 55 days"
(Adjust the counts to whatever M1 and M2 produce.)

### S2. "High" has changed meaning; "the same words" hides that
In the 2014/2015 copy, "high severity" meant "issues affecting common configurations which are also likely to be exploitable … server DoS, a significant leak of server memory, and remote code execution." That is today's **Critical**. Critical was split off by the Oct 2015 snapshot (openssl.org/policies/secpolicy.html, 29 Oct 2015). In mid-2026, High was widened to add "affecting only protocol clients." The 2015 sentence is the same, but the category it applies to is not. The early-2015 rows (CVE-2015-0291, CVE-2015-1793) were the top tier then.
Sensitivity check: dropping the pre-split rows leaves the story unchanged.
Suggested sentence: "The aim's wording hasn't changed, but the category has: until 2015 'High' was OpenSSL's top tier, and in 2026 the policy added client-only issues to it."

### S3. The fix commits show where the time went (use with a caveat)
Git author dates of the upstream fix commits (gh search, openssl/openssl):

| CVE | Report | Fix authored | Release |
|---|---|---|---|
| CVE-2024-12797 | 18 Dec | 20 Dec (day 2) | 11 Feb (day 55) |
| CVE-2025-15467 | 14 Dec | 12 Jan (day 29) | 27 Jan (day 44) |
| CVE-2026-45447 | 27 Apr | 16 May (day 19) | 9 Jun (day 43) |
| CVE-2026-84782 | 17 Aug | 2 Sep (day 16) | 29 Sep (day 43) |

Commits: 6ae8e947d8, 0ddd6b6bcb, f4129fbe3c, 2c57351ccd.
Baseline for comparison: CVE-2023-0286 fix 17 Jan (day 6), release day 27. CVE-2022-0778 fix day 4, release day 19. CVE-2022-3602 fix day 10, release day 15.

In three of the four, most of the time ran after a fix existed. That points the questions at release scheduling and away from engineering speed, which is a fairer framing for maintainers. Caveat: author dates are git metadata and can be rewritten. Present them as "the fix commits are dated…", not as fact about readiness.

### S4. Question 3 is partly answerable from public data
The current release policy (https://openssl-library.org/policies/general/release-policy/) says: "Patch releases of all supported versions are scheduled every two months" and "Security issues of Critical or High severity trigger a release outside of this schedule." The 2026 advisory dates are 27 Jan, 7 Apr, 9 Jun, 25 Aug and 29 Sep. 29 Sep came five weeks after 25 Aug, which looks like an off-schedule release. 9 Jun sits on roughly the two-month cadence. Asking without showing this reads as not having looked.
Suggested Q3: "Your release policy says a High triggers a release outside the two-month schedule. The 29 September release came five weeks after 25 August; the 27 January and 9 June releases sit close to the two-month cadence. Did each of the four Highs trigger its own release, or wait for a scheduled one?"

### S5. Show that the baseline was not cleaned of "outside our control" cases either
The two baseline misses include CVE-2016-0800 (DROWN, 63 days). Its public release on 1 Mar 2016 was coordinated with the researchers' paper and site, a textbook outside-control case, and it is counted as a miss. That symmetry helps the paper. Say it in one line, so nobody suspects the baseline was cleaned and the recent rows were not.
Suggested line: "We didn't remove any row for being outside OpenSSL's control, before or after 2025; DROWN (CVE-2016-0800), released with its researchers' paper, is in the table at 63 days."

### S6. Reporter-set dates: say what we searched
Probe (2). I found **no public statement** by Apple, Aisle/Stanislav Fort, Thai Duong/Calif.io or Laurent Gaffie/secorizon setting or asking for a disclosure date, and no statement of multi-vendor coordination for any of the four. Searched: press coverage, oss-security posts, the Aisle press release, red.anthropic.com, and the Calif blog index.
- Aisle's CNA disclosure policy (https://aisle.com/cna-disclosure) sets a 90-day standard window and allows earlier disclosure if both parties agree. It was last updated 25 Jun 2026 (Aisle became a CNA in July 2026), so it postdates the Dec 2025 report and may not have governed it.
- The Jan 2026 release bundled 12 Aisle findings reported Sep–Dec 2025. That is consistent with OpenSSL or Aisle choosing to batch them, but nothing public says who chose.
- Anthropic's ledger for CVE-2026-45447 states no requested date.

Add one line: "We found no public statement from any of the four reporters asking for a later date. Aisle's published policy is a 90-day window (updated June 2026)."

### S7. Reference 3 markup is broken
In sm-036.html line 192, the `<date>` placeholder was mangled by a find-and-replace. The reference text repeats itself and shows "lt;date…gt;". Fix it to: "one text file each at openssl-library.org/news/secadv/&lt;date&gt;.txt".

---

## NOTES (no change required)

- **N1. n=4 isn't oversold.** The title states "none of 4" and the page says four tells us nothing about the next one. At the baseline miss rate (2 of 19, or 3 of 20 after M1), four misses in a row would be roughly 1 in 2,000 to 1 in 10,000 if the cases were independent. They aren't fully independent: two cross the holidays, and three sit in big batched advisories. Don't print a p-value. The current framing is fine.
- **N2. The measure itself is sound.** The advisory date is when the issue stops being private. Distro prenotification doesn't make an issue public. OpenSSL could count from confirmation instead of report; the page already says so. Keep it.
- **N3. The other exclusions are defensible.** CVE-2015-0204 was public as a Low before the policy copy. The one Critical (CVE-2016-6309, 3 days) falls under "as soon as possible," and including it would only help OpenSSL's baseline. Using the CVE-2022-3786 "discovered" date is fine.
- **N4. Day 29–30 pattern.** Three of the four were sent to distros on day 29 or 30. One possible reading is that OpenSSL treats "the month" as running to prenotification. Don't speculate on the page. It could be folded into Q1 as "Do you count the month to prenotification or to release?"
- **N5. The policy's own principle line.** The live policy still says "OpenSSL embargoes should be measured in days and weeks, not months or years." 43–55 days is six to eight weeks. A maintainer may cite this line in OpenSSL's favour. Quoting it once in "The claim, in their words" pre-empts that and costs nothing.
- **N6. Batched lower-severity issues.** In the same advisories, many Moderate and Low issues waited three to five months. That is consistent with policy, since Moderates wait for a scheduled release. The "Vulnerabilities in the advisory" column is fine, but don't let a reader take those months as part of the finding.
- **N7. Report-volume surge.** The Axios figures (about 9 to about 71 reports a month) are the obvious candidate cause. Cite them as context (M3) without claiming causation.
- **N8. Facts checked and correct:** the four report and advisory dates and day counts; the medians (16 and 43.5); no High between 7 Feb 2023 and 11 Feb 2025; the Gaynor credits; the policy quotes as read 15 Dec 2026; the CVE counts per advisory.
