# SM-037 fact-check gate, 17 Dec 2026

Draft checked: site/measurements/sm-037.html (body = sched13d/body.html). Independent scripts (stdlib, `python3 -I`):
(reviewer scratch files, not kept) and fixed.py. They read data/form_idx_schedule13d_lines.txt + data/primary_docs.zip directly, not rows.csv/summary.json. The zip is byte-identical to sched13d/raw (2,214 files, 0 differences).

Verdict: NOT READY. Four parsing/calendar defects move the headline and most sub-figures. Corrected figures are at the end.

## MUST FIX

1. **The percentOfClass regex drops namespaced tags. 6 filings over 5% are excluded wrongly.**
   count.py: `re.findall(r'<percentOfClass>([\d.]+)<',x)` has no `(?:\w+:)?` prefix. The `typeOfReportingPerson` regex has the same bug. Seven filings use `<sch:percentOfClass>` and get pct=0 and empty types in rows.csv: 0000869178-26-000036 (100.0), 0000949130-26-000014 (7.3), 0001356849-26-000011 (9.1), 0001396440-26-000153 (5.0), 0001548312-26-000017 (19.0), 0001605484-26-000052 (9.5), 0001628280-26-079064 (19.9). In rows.csv `types` is empty only for these 7.
   Effect: the "<=5% or no pct" exclusion is 156, not 162. With this fix alone, N=2,053 and late=654.

2. **The "three with no date of event" do have dates. They just aren't zero-padded.**
   count.py uses `re.match(r'(\d\d)/(\d\d)/(\d{4})')`. The three filings:
   - 0001096906-26-000231: `11/3/2025`, filed 2026-02-12, 28.9%. This one is LATE (about 68 bd).
   - 0001062993-26-000069: `01/5/2026`, 5% (stays excluded).
   - 0001096906-26-001319: `8/21/2026`, filed 2026-08-27, 9.6%, 4 bd (on time).
   The page sentence "three with no date of event" is false. Use `\d\d?`.

3. **EDGAR was also closed Tue 24 Dec 2024, and HOL lacks it.**
   Evidence: the EDGAR daily-index listing for 2024/QTR4 has form.20241220, 20241223, 20241226 and no 20241224. That is the same pattern as the 2025-12-24/26 closures count.py does skip. The likely cause is the presidential closure order for 24 Dec 2024. Save the SEC notice into src/ as for the other two.
   I scanned every weekday from 2023-01-01 to 2026-12-16 for days with no daily index that are not in HOL. 24 Dec 2024 is the only 2024–2026 gap. Every 2024–2026 HOL date is otherwise right (2026: 3 Jul observed, 19 Jun, 12 Oct, 11 Nov all correct).
   Effect: 26 filings change count. Two cross day 5 (0001104659-25-000396 and -000397 go from late to on time). The changes also move day5, the 6–10 band, >250, 2025Q1 and IN-only.

4. **"571 filers … 498 companies" is computed on the wrong field.**
   rows.csv `cik` = filings.json `ciks[0]`, which is just the first form.idx line for that filing. The lines are in alphabetical order, so this is the issuer or the filer at random. In 361 of the 650 late rows `cik` equals the cover's issuerCIK. "498 companies" uses lower-cased issuer names; by issuerCIK the figure is 481.
   On the page's current population: 622 distinct submitting filers (XML `filerCredentials/cik`) and 481 issuers. With all fixes: 625 filers and 482 issuers.

5. **The headline and every dependent figure need recomputing after fixes 1–3.** See the table at the end. Changes:
   - headline: 650/2,047 → 653/2,055
   - >30 bd: 286 → 288 (title, lede and SEC question 4 all say 286)
   - "Nine late filings say so themselves" → **ten**. 0001356849-26-000011 reads "This Schedule 13D is being filed late due to an inadvertent administrative error." It is one of the namespaced filings.
   - 19 → **20** pre-5-Feb-2024 events, all late.

## SHOULD FIX

6. **MCB comparison: the order's own cover date would make MCB "on time" by this method.**
   Order ¶15 (src/sec_order_34-105364_MCB.pdf, pdftotext): "the Schedule 13D stated on its cover page that June 3 … was the date of event that required the filing of the statement".
   - The page's counting puts MCB at day 18 from the true event date, 7 May. I checked by hand: 8–10 May, 13–17, 20–24, 28–31 (Memorial Day 27 May skipped), 3 Jun = 18. 14 May = day 5, which matches the order.
   - The comparison "≥18 = at least that late" is internally fair.
   - But the order says "17 business days after the date". A reader who checks will compute ≥17, which gives 384 on the current rows, not 370. The page doesn't state 17 or 18, so there's no literal contradiction, but the reference invites the mismatch.
   - Suggest: "filed on the 18th business day by our count (the order says 17 business days after the event)".
   - Better still, use MCB in "What this can't see": its own cover gave the later date, so this method would have scored the SEC's own enforcement case as on time.

7. **The first filing quote elides text without an ellipsis.**
   Raw 0000919574-25-005403 commentText: `This Schedule 13D ("Schedule 13D") is being filed late due to delays in obtaining the EDGAR filing codes of Alvin McCoy III …`. The page drops `("Schedule 13D")`. Use "…" or start the quote at "is being filed late …".
   The second quote, "The failure to timely file was the result of inadvertent administrative oversight", is verbatim in 0001193125-26-114552.

8. **The quoted "date of event which requires filing of this statement" is not in any saved source.**
   0 hits in the eCFR 240.13d-1 copy, the CDI and the release text. It is the Schedule 13D cover legend (240.13d-101). One filing (0001193125-26-114552) quotes it as "Date of Event Which Requires Filing of this Statement". Save and cite 240.13d-101, or drop the quote marks.

9. **Reference [6] uses the wrong title for the January notice.**
   Saved page title: "EDGAR Will Be Closed Thursday, January 9, 2025", not "EDGAR Closed January 9, 2025".
   The quoted phrase "will be treated as federal holidays for filing purposes" is verbatim only in the Dec 2025 notice. The Jan notice says "will be treated as a federal holiday for filing purposes". The page attributes the phrase to both closures, so cite it to the Dec notice or quote both.

10. **Unsupported claims (nothing in the exhibits backs them):**
    - "We read 24 late filings chosen at random … in nearly all …": there is no list, seed or notes in sm-037/. Publish the 24 accession numbers with a one-line note each.
    - "most of those companies are small, and many had just listed or merged": no data.
    - "162 … mostly filers reporting an exit on the wrong form": not quantified. 13 have pct exactly 0; the rest are 0 < pct ≤ 5.

11. **The old-rule sensitivity ignores roll-forward.**
    `(filed-event).days>10` gives no weekend/holiday roll-forward, which Rule 0-3 gives to a 10-calendar-day deadline. With roll-forward (corrected population): 574, not 592.

12. **fetch.py does not create idx/ or raw/.** On a fresh copy of sm-037/ it fails at `open('idx/…','wb')`, so `python3 fetch.py && python3 count.py` as printed will crash. Add os.makedirs.

13. **The holiday list is missing 2023 federal holidays.** This affects only events before 2024. In 24 filings, rows.csv bd is overstated (e.g. 0001477932-25-001176: 1177 vs 1139). Under my recount no threshold crossing (5/10/30/250/18) changes; add them anyway, since rows.csv publishes bd.

## OK

- **Rule quote 13d-1(a)** is verbatim (src/ecfr_240.13d-1.html).
- **Rule quote 13d-1(i)(2)** is verbatim.
- **CDI 103.10** "the first calendar day after the trade date counts as day number one" is verbatim, dated [July 11, 2025].
- **Press release 2024-148:**
  - The quote and the title are verbatim.
  - Dated Sept. 25, 2024.
  - "23 entities and individuals" matches.
  - Alphabet and Goldman are named.
- **Release 33-11253:**
  - Effective 5 Feb 2024.
  - The statute had "within ten days".
  - Structured data was required from 18 Dec 2024, which supports "since December 2024".
- **MCB order:**
  - Release 105364, dated 4 May 2026.
  - $75,000 penalty.
  - Due 14 May, filed 3 Jun.
- **Index window:** 2,215 unique initial SCHEDULE 13D accessions; filed dates run 2025-01-02 to 2026-12-16. One is not in the zip: 0001213900-25-043448 (filed 2025-05-14), so "one EDGAR wouldn't serve" is OK.
- **Exclusion arithmetic as drafted:** 162+2+3+1 = 168; 2,215−168 = 2,047. Bands 1,395+173+191+238+48+2 = 2,047. Who-filed IA/IN-only/else partition: 299+482+1,266 = 2,047, disjoint by construction. 13G row is a separate cut, not part of the partition. Quarters sum to 2,047/650.
- **Business-day method** (day after event = day 1; Sat/Sun/federal holidays skipped; day 5 on time; negatives counted as on time) matches 13d-1(a), (i)(2) and CDI 103.10.
  - Hand checks against rows.csv: 0000905148-26-003216 (1 Jul→9 Jul 2026, skips Fri 3 Jul) = 5; 0000912282-25-001333 (21 Nov→28 Nov 2025, skips 27 Nov) = 4; 0000929638-26-002599 = 8; 0000950103-26-009395 (skips 19 Jun 2026) = 5; 0000038777-26-000052 (9 Oct 2025→10 Feb 2026, skips Columbus, Veterans, Thanksgiving, 24–26 Dec, 1 Jan, MLK) = 80. All match.
  - The two negatives (events 31 Oct 2026, a Saturday, and 19 Feb 2026, each one day after filing) are as described.
- **Link Co:** both filings claim 10.0% of Phillips 66 / Kraft Heinz "through … Berkshire Hathaway Co". Excluding them is reasonable.
- **Reproduction:** with count.py's own logic my script reproduces the page exactly: 650/2,047, 477, 286, 48, 651, 370, 563, 589, 602/1,999, median 23, all quarters, IA/IN/else/13G, 541/1,780. So the page faithfully reflects count.py; the problems are in count.py.
- **`shasum -a 256 -c SHA256SUMS`:** 18/18 OK. Not covered: the three index.html files and SHA256SUMS itself.
- **Links:** all 10 relative links on the page resolve (sm-037/, sm-037/data/, 7 src files, paper.css). fetch.py, count.py, summary.json and rows.csv appear as `<code>`, not links, so there is nothing to break.

## Corrected figures (fixes 1–3 applied, with 24 Dec 2024 closure)

| Item | Draft | Corrected |
|---|---|---|
| Excluded ≤5%/no pct | 162 | 157 (156 + the unpadded 5% one) |
| No date of event | 3 | 0 |
| Population | 2,047 | 2,055 |
| Late (>5 bd) | 650 (31.8%) | 653 (31.8%) |
| >10 bd | 477 | 479 |
| >30 bd | 286 | 288 |
| >250 bd | 48 | 48 |
| Exactly day 5 | 651 | 654 |
| Band 0–5 / 6–10 / 11–30 / 31–250 / >250 / neg | 1,395/173/191/238/48/2 | 1,400/174/191/240/48/2 |
| ≥18 bd (MCB) | 370 | 372 |
| +2-day grace (>7) | 563 (27.5%) | 566 (27.5%) |
| Old 10-calendar-day | 589 (28.8%) | 592 (28.8%); 574 with roll-forward |
| Excluding >250 | 602/1,999 (30.1%) | 605/2,007 (30.1%) |
| One per issuer+event | 541/1,780 (30.4%) | 539/1,778 (30.3%) by issuerCIK |
| Includes IA | 28/299 (9.4%) | 29/300 (9.7%) |
| Individuals only | 211/482 (43.8%) | 212/486 (43.6%) |
| Everyone else | 411/1,266 (32.5%) | 412/1,269 (32.5%) |
| From 13G | 40/234 (17.1%) | 40/234 (17.1%) |
| 2025 Q1–Q4 | 80/254, 90/250, 74/255, 99/274 | 78/254 (30.7%), 90/250, 74/255, 99/274 |
| 2026 Q1–Q4 | 86/262, 85/264, 82/252, 54/236 | 87/263 (33.1%), 88/268 (32.8%), 83/254 (32.7%), 54/237 (22.8%) |
| Late filers / issuers | 571 / 498 | 625 / 482 (filerCredentials CIK / issuerCIK) |
| Pre-5 Feb 2024 events, late | 19/19 | 20/20 |
| Self-described late | 9 | 10 |
| Median bd of late ones | 23 | 23 |

Re-run count.py after the fixes and diff summary.json against this table before publishing.
