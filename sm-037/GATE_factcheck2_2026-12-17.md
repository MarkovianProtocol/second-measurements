# SM-037 fact-check gate, pass 2 — 17 Dec 2026

Page checked: site/measurements/sm-037.html. body.html is contained in it verbatim (whitespace-normalised).

Independent script: (reviewer scratch files, not kept) (stdlib, `python3 -I`). It reads:
- data/form_idx_schedule13d_lines.txt for the population and filed dates;
- sched13d/raw/*.xml, parsed with its own namespace-tolerant regexes;
- registrations.json.

Federal holidays are computed from the statutory rules for 2015–2027, not copied from HOL, plus the four EDGAR closure days.

Verdict: **numbers all reproduce. One MUST FIX (wording), several SHOULD FIX.**

## MUST FIX

1. **"filed after any deadline that could apply" overstates what the 563 tests.**
   - Where it appears: the short-version bullet, and the table header "Late under any deadline".
   - What the count adjusts for: only the 13d-1(d) registration-window case.
   - The page's own reviewer paragraph names two sampled filings that are still in the 563 but that the reviewer judged not late under any rule:
     - 0002052595-26-000044 (TD, a 13d-1(b) bank). On time under (b).
     - 0002069861-26-000005 ("Series NMC Preferred", an unregistered class). No filing owed.
   - Both are `late_any_rule=True` in review/sample_46.csv and rows_flagged.csv.
   - So the page contradicts itself. Reword along the lines of: "filed after the five-day deadline, or, for a holder whose date of event is within 10 days of a registration, after the 13G deadline". The h1 ("came after the deadline") is fine.

## SHOULD FIX

2. **The 13d-1(b)/(c) sentence implies passive investors get 45 days.**
   - Page text: "files the short Schedule 13G instead, within 45 days after the end of the quarter (Rule 13d-1(d)); so do passive investors and banks, brokers and advisers… (13d-1(b) and (c))".
   - src/ecfr_240.13d-1.html says (c) passive investors file "within five business days after the date of an acquisition".
   - Split the sentence: (b) institutions file 45 days after quarter end; (c) passive investors file a 13G on the same five business days.

3. **The h1 still uses "to influence it"** (skeptic SHOULD, unresolved).
   - A 13D is owed by anyone over 5% who doesn't qualify for a 13G. That includes holders over 20% and officers.
   - The lede is already right ("isn't a passive investor"). Make the h1 match, e.g. "buys more than 5% of a public company and isn't a passive investor".

4. **"issuers with no industry code … mostly investment funds seeded by their own sponsors" is not supported.**
   - Of the 120 filings, the largest filers are:
     - Saba Capital, 19 (an activist, not a sponsor);
     - Standard Bank of South Africa, 10 (South African ADRs: Truworths, Nedbank, Investec, Barloworld, Reunert);
     - Sit, 6; Karpus, 2 (both activists).
   - The issuers are mostly funds, but the filers are mixed.
   - Suggest: "mostly closed-end and private funds (and some foreign ADRs)".

5. **"closed by executive order" for all three closures.**
   - The saved notices for 24 Dec 2024 and 24/26 Dec 2025 do not mention an executive order. Only the 9 Jan 2025 notice does.
   - The treatment as federal holidays is verbatim in all three notices.
   - Either soften the wording ("EDGAR was closed and the SEC said…") or cite the EOs.

6. **The subfolder index pages have broken back-links.**
   - sm-037/review/index.html, sm-037/data/index.html and sm-037/src/index.html link `../sm-037.html`, which resolves to sm-037/sm-037.html (missing). It should be `../../sm-037.html`.
   - sm-037/index.html is fine.

7. **The repro line will crash on a fresh copy.**
   - registration.py writes `subs/CIK….json` with no `os.makedirs('subs')`. fetch.py now has its makedirs, so the earlier gate's item 12 is fixed for fetch.py only.
   - The UA is `contact@example.org`, which the SEC may refuse.

8. **Pre-2023 holidays are still missing from HOL.**
   - 12 rows with events in 2017–2022 have overstated `business_days_after_event` in rows.csv and rows_flagged.csv. Examples: 0001104659-25-089649 2060 vs 2004; 0001213900-26-042214 1867 vs 1824; 0001356849-26-000011 1440 vs 1416.
   - No late/any-rule flag and no band (>35, >255) changes.
   - Published bd values are wrong, so extend HOL back to the earliest event (2017).

9. **One-per-company sensitivity is grouped by issuer *name*, giving 477/1,786.** By issuerCIK it is 474/1,778. Both round to 26.7%. Either is defensible; CIK is cleaner (earlier gate's item 4 spirit).

10. **Nit: "157 whose cover reports 5% or less, or no percentage".** All 13 zero rows carry an explicit percentOfClass of 0 or 0.0. None has no percentage. Drop "or no percentage", or say "0%".

## Re-derived numbers (all OK)

- **Population:**
  - 2,215 unique initial accessions.
  - 1 missing from raw (0001213900-25-043448).
  - 0 with an unparseable date.
  - 157 at ≤5%; 2 Link Co.
  - 2,215 − 160 = **2,055** ✓
- **Headline:** strict 653/2,055 (31.8%) ✓; any-rule **563 (27.4%)** ✓
- **Registration window:** 430 ✓; of those, 128 late at 5 bd ✓; of those, 90 filed by q-end+45 (rolled) ✓
- **Days late (bd − 5) among the 563:**
  - 1–5: 140 ✓
  - 6–30: 177 ✓
  - 31–250: 200 ✓
  - >250: 46 ✓
  - >30: 246 ✓
- **Quarters (any rule), all ✓:**
  - 2025: 76/254, 73/250, 63/255, 85/274
  - 2026: 71/263, 69/268, 77/254, 49/237
- **Who filed:**
  - IA 27/300 (9.0%) ✓
  - IN-only 190/486 (39.1%) ✓
  - else 346/1,269 (27.3%) ✓
  - The three groups partition 2,055/563.
- **MCB:** 7 May→3 Jun 2024 = day 18 ✓. Any-rule ≥18 bd: 334 ✓.
- **Filers and companies:**
  - 536 filers (first reportingPersonCIK) ✓. The submitting filerCredentials CIK gives 537.
  - 411 issuers by issuerCIK ✓.
- **Self-described late: 10 ✓.** I read the context of each; all ten say so explicitly ("being filed late", "constitutes a late filing", "filed after the applicable filing deadline"). My broader regex's three extra hits were false positives ("inadvertently omitted", etc.).
- **Sensitivities:**
  - 477/1,786 (26.7%) ✓ (see item 9)
  - 510/1,896 (26.9%) with 159 no-registration ✓
  - 528/1,935 (27.3%) with 120 no-SIC ✓
- **Reproduction:** rows_flagged.csv flags match my per-accession flags on all 2,055 rows. Re-running count.py in a scratch copy reproduces summary.json, rows.csv and rows_flagged.csv byte-identically.

## 13d-1(d) treatment

The page's method is accurate: an event within 10 calendar days of any Section 12 form date, *including /A amendments and other classes*, gives the holder the 13G deadline. That is generous to filers:
- It includes de-SPAC holders, who arguably owe a 13D.
- It includes registrations of other classes.

It does not inflate lateness. "90 holders who may have owned their shares before the company registered them" is hedged with "may", so that is fine.

The overstatement is in the opposite direction, and it is item 1: the label "any deadline that could apply", given that (b), unregistered-class and 13(d)(6)(B) routes are not modelled.

## Quotations (all verbatim against src/)

- 13d-1(a) ✓
- 13d-1(i)(2) ✓
- CDI 103.10 "first calendar day after the trade date counts as day number one" ✓
- 13d-101 "Date of Event Which Requires Filing of This Statement" ✓ (capital T, as on the page)
- Press release 2024-148:
  - quote ✓
  - title ✓
  - 25 Sept 2024 ✓
  - 23 entities and individuals ✓
  - Alphabet and Goldman ✓
- Release 33-11253:
  - October 2023 ✓
  - effective 5 Feb 2024 ✓
  - "within ten days" ✓
  - structured data from 18 Dec 2024 ✓
- MCB order 34-105364:
  - 4 May 2026 ✓
  - $75,000 ✓
  - ¶14: 7 May, due 14 May ✓
  - ¶15: filed 3 June, "17 business days after", cover gave June 3 as date of event ✓
- Ref [6]: the three notice titles are exact ✓. The holiday phrase is now paraphrased, not quoted ✓.
- Bebchuk et al. 2013:
  - "about 2,000 filings by activist hedge funds during the period of 1994-2007" ✓
  - "about 10% of all filings are made after the specified ten-day window" ✓
  - The working draft says "Forthcoming, Journal of Corporation Law, Volume 39, Fall 2013" ✓
- Filing quotes:
  - "The failure to timely file was the result of inadvertent administrative oversight" is in 0001193125-26-114552 ✓
  - "through LMZ & Berkshire Hathaway Co" is in 0001652795-26-000005 (and -000006) ✓

## Reviewer-sample paragraph (review/sample_46.csv)

- 46 rows: a = 25, b = 15, c = 6 ✓
- Bands 12/12/12/10 ✓
- All 46 are in the current population, with bd and event matching rows_flagged.csv.
- The 15 (b) break down as on the page:
  - 7 pre-registration holders, all now `late_any=False` ✓ (Talon, Vernal, OrbiMed, Crane Harbor, K2, Delixy, BTCS)
  - TD bank ✓
  - NMC unregistered class ✓
  - Hayne (shares outstanding fell) ✓
  - Donaghy and Spignesi (award vesting) ✓
  - JBDI ×2 and Nutriband, late under either rule ✓
- "in one case by a year in the filer's favour" = Graphjet 0001213900-25-043302 (cover 2025, agreements 2024) ✓

## Checksums and links

- `shasum -a 256 -c SHA256SUMS` in sm-037/: 24/24 OK.
- Every relative link on sm-037.html resolves: sm-037/, data/, review/, 10 src files, paper.css, latest.js, tables.js.
- Sub-index back-links are broken (item 6).

## Earlier gates' items

**Factcheck1:**
- Items 1–9 and 11: resolved.
- Item 10: resolved; the sample is published and the unsupported phrases are gone.
- Item 12: fixed for fetch.py; registration.py has the same bug (item 7).
- Item 13: partly fixed; 2023–24 added, but pre-2023 is missing (item 8).

**Skeptic:**
- Both MUSTs resolved:
  - the bands are relabelled; 246/46 are counted as days late;
  - 13d-1(d) is explained and built into the headline.
- MCB 17/18 and floor: resolved.
- Bebchuk is cited, and the population gap is explained.
- The CSV is marked as "a count of dates, not a legal finding", and has a `near_registration` column: resolved.
- Investment-company line: replaced by the no-SIC sensitivity, but mislabelled (item 4).
- **h1 "to influence it": NOT resolved** (item 3).
