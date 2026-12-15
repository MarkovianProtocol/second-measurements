# SM-036 fact-check gate, 15 Dec 2026

Draft: site/measurements/sm-036.html (body openssl-high/body.html). Sources: site/measurements/sm-036/src/.
Method: I parsed all advisory files independently (my own section and severity parser, plus a full-text read of every High and Critical section from Sept 2014 on). I extracted text from all three policy copies and recomputed every day count and median by hand. I re-ran count.py in a scratch copy, checked SHA256SUMS, and fetched the live policy, the live 20260929.txt and the live vulnerabilities index.

Kill condition: the draft or its sources are missing or empty. Not tripped.

**Verdict: FAIL. Four fixes change numbers or claims, including the headline count (17 of 19 becomes 17 of 20, or 18 of 21).**

## Claims checked

| # | Claim on page | Result | Evidence |
|---|---|---|---|
| 1 | Policy High quote "This includes issues that are of a lower risk than critical … something under our control." | OK | Verbatim in src/ossl_policy.html (text-extracted) |
| 2 | "will be kept private" / "our aim would be no longer than a month where this is something under our control" | OK | ossl_policy.html, High Severity section |
| 3 | Live page still has the sentence | OK | Live fetch 15 Dec is byte-identical to ossl_policy.html (40,853 bytes); sentence present |
| 4 | "The same words are in the oldest copy we found, archived on 8 February 2015" | **WRONG** | openssl-high/src/policy_wayback_20140908.html ("Last modified 7th September 2014", generator stamp 2014-09-07) already has the identical one-month sentence. The 8 Feb 2015 copy is not the oldest one we hold |
| 5 | "every High since the one-month aim first appears in the policy, in February 2015" | **WRONG** | Same: the aim is in the policy by 7 Sept 2014. That puts CVE-2014-3513 (advisory 15 Oct 2014, High, "reported to OpenSSL on 26th September 2014") in scope: 19 days, 4 issues in the advisory (3 with a CVE in the heading) |
| 6 | 2015 copy: "and significantly quicker if there is a significant risk or we are aware the issue is being exploited." | OK | Verbatim in policy_wayback_20150208.html (also in the 2014 copy) |
| 7 | "significantly quicker" clause absent from current page | OK | Not in ossl_policy.html |
| 8 | "primarily guidance and there might be exceptions to it if they are warranted by the circumstances" | OK | Verbatim, ossl_policy.html |
| 9 | Prenotification of OS vendors "usually" two weeks before | OK | "We usually do that two weeks before the actual release." (Critical, High, Moderate; orgs incl. general-purpose OS producers) |
| 10 | Public announcement "usually" a week ahead, "without details" | OK | "No further information about embargoed issues will be given. This is usually done one week before the actual release." (The notice does give the date and severity; "without details" is fair) |
| 11 | Critical: "as soon as possible", no number | OK | ossl_policy.html Critical section |
| 12 | CVE-2016-6309 Critical, 3 days, excluded | OK | 20160926.txt: Severity Critical, reported 23 Sept 2016; 26 Sept − 23 Sept = 3 |
| 13 | "We read all 111, from 2002 to 1 December 2026" | **WRONG** | 111 files (20020730 … 20261201), but src/adv/20230419.txt is OpenSSL's HTML "404 Page not found", not an advisory. The live index links 20230419.txt, which returns 404 live. The real advisory is 20230420.txt (20 Apr 2023, CVE-2023-1255, Low, live 200), and it is missing from the set. So 110 advisories were read. The finding is unaffected (Low) |
| 14 | "Each has one section per vulnerability, with a severity" | **WRONG** (minor) | The 31 advisories before 15 Oct 2014 have no "Severity:" lines. True from 15 Oct 2014 on. 20141015.txt also has a section without a CVE ("SSL 3.0 Fallback protection") |
| 15 | Example quote "This issue was reported on 18th December 2024 by Apple Inc." | OK | 20250211.txt line 41 |
| 16 | CVE-2015-0204: published 8 Jan 2015 rated Low, raised to High in March, never kept private as a High | OK | 20150108.txt "Severity: Low"; 20150319.txt "Reclassified … Severity: High … previously … classified as 'low'" |
| 17 | CVE-2015-0204 "before the oldest policy copy" and listed among Highs with "no report date we can use" | **WRONG** | The 7 Sept 2014 policy copy predates 8 Jan 2015. The 20150319 advisory does give a report date ("reported to OpenSSL on 22nd October 2014 by Karthikeyan Bhargavan"). It is excludable because it was Low while private, not because the date is missing |
| 18 | CVE-2016-2108: "the advisory gives no date for when they were found to be a vulnerability together" | **WRONG** | 20160503.txt lines 49–51: "The fact that these two issues combined present a security vulnerability was reported by David Benjamin (Google) on March 31st 2016." 3 May − 31 Mar 2016 = **33 days**, over a month. The "April 2015" and "public tracker … March 1st 2016" parts are correct |
| 19 | CVE-2022-3786 "discovered" 18 Oct 2022, used that date, 14 days | OK | 20221101.txt: "discovered on 18th October 2022 by Viktor Dukhovni while researching CVE-2022-3602" |
| 20 | Table rows: every report date, advisory date, day count (21,15,16,63,20,20,24,46,16,14,29,7,8,12,19,13,15,14,27; 55,44,43,43) | OK | Each matches the advisory sentence; day arithmetic rechecked |
| 21 | Table "vulnerabilities in the advisory" (14,14,1,2,8,8,6,6,14,3,1,1,1,2,2,2,1,2,2,2,8,1,12,18,14) | OK | CVE section headings per file match |
| 22 | "17 of 19 Highs with a report date … within a month", "two over a month … 63 and 46" | **WRONG** | Needs CVE-2016-2108 (33 days): **17 of 20**, three over (63, 46, 33). Adding CVE-2014-3513 (fix 5) gives **18 of 21** for Oct 2014–2023 |
| 23 | Median 16 days, 2015–2023 | **WRONG** | 16 is right only for the 19. With 2108: 17.5. With 2108 and 2014-3513: 19 |
| 24 | Median 43.5 since 2025 | OK | median(55,44,43,43) = 43.5 |
| 25 | "0 of 4" since 2025, "43 to 55 days" | OK | Four Highs (20250211, 20260127, 20260609, 20260929); no other High or Critical after 2023 |
| 26 | "No High between February 2023 and February 2025" | OK | Last High 20230207, next 20250211; no High or Critical in any file between them |
| 27 | CVE-2024-12797 quote / Apple Inc. / 55 days / only issue | OK | 20250211.txt, 1 section |
| 28 | CVE-2025-15467 quote / Stanislav Fort (Aisle Research) / 44 / 12 | OK | 20260127.txt line 96. Note: the same section adds "Jan Lübbe (Pengutronix) reported … on 10th February 2026", a date after the 27 Jan advisory date, so the saved file is a later revision. No page change needed |
| 29 | CVE-2026-45447 quote "reported by Thai Duong (Calif.io in collaboration with Claude and Anthropic Research). on 27th April 2026." / 43 / 18 | OK | 20260609.txt lines 46–48, stray period included verbatim |
| 30 | CVE-2026-84782 quote "reported on 17 August 2026 by Laurent Gaffie (secorizon.com)." / 43 / 14 | OK | 20260929.txt line 67 |
| 31 | Live 20260929.txt matches saved copy | OK | Live fetch 15 Dec: cmp identical |
| 32 | "Highs published alongside 13 other issues were out in 21 and 24 days" | OK | CVE-2015-0291 (14 sections, 21 d), CVE-2016-6304 (14 sections, 24 d) |
| 33 | "Two of the four ran across late December and early January" | OK | 18 Dec 2024 to 11 Feb 2025; 14 Dec 2025 to 27 Jan 2026 |
| 34 | Disclosure: Alex Gaynor (Anthropic) credited with several other issues in the same advisory | OK | 20260609.txt lines 99, 271, 459, 656, 710, 758, 850 |
| 35 | "Neither had any part in this measurement"; no other relationship | UNVERIFIABLE | Author's statement |
| 36 | Question 3 quote "will trigger a new release of all supported versions." | OK | ossl_policy.html |
| 37 | "We found no published count …" | UNVERIFIABLE | No prior-art search log in the folder |
| 38 | Plain: High is "the most serious kind it usually sees" | OK (interpretive) | Only one Critical since Sept 2014 (CVE-2016-6309) |
| 39 | Run it yourself: count.py → highs.csv, summary.json; checksums | OK | Re-run reproduces both byte-for-byte; SHA256SUMS all 116 OK. The reproduction carries forward the 2108 and window errors above |
| 40 | Reference [3] text | **WRONG** (render) | body.html and the rendered page read "…/news/secadv/OpenSSL, security advisories, 2002 to 1 December 2026. <a…>openssl-library.org</a>lt;dateOpenSSL, security advisories…gt;.txt". This is a broken `&lt;date&gt;` substitution that duplicated the reference text |
| 41 | Ref [2] description "copy of 8 February 2015" | OK as a citation | The text it supports ("oldest") is wrong, see 4 |

## Required fixes

1. **CVE-2016-2108 has a date.** The advisory says the combined vulnerability was reported by David Benjamin (Google) on 31 March 2016, which gives 33 days. Put it in the table as 33 days, bold. Rewrite the "Two Highs have no report date" paragraph, the highs.csv note and the HAND entry in count.py.
2. **The window starts in September 2014, not February 2015.** policy_wayback_20140908.html ("Last modified 7th September 2014") has the identical one-month sentence. Make it the [2] copy, or cite both. Fix "oldest copy we found, archived on 8 February 2015", "first appears in the policy, in February 2015", START in count.py and its docstring, and "on or after 8 February 2015". Add CVE-2014-3513 (15 Oct 2014, reported 26 Sept 2014, 19 days, 4 issues in the advisory). Put the 2014 copy in sm-036/src and SHA256SUMS.
3. **Headline and summary numbers.** With fixes 1 and 2: **18 of 21** Highs from October 2014 to 2023 within a month, three over (63 and 46 in 2016, and 33 for CVE-2016-2108 in 2016), median **19** days. With fix 1 alone: 17 of 20, median 17.5. Update the h1, plain paragraph, short version, "Medians" line, summary.json and the title and og meta (regenerate with make_page.py).
4. **CVE-2015-0204 wording.** Drop "before the oldest policy copy" and drop it from "no report date we can use". The 19 Mar 2015 advisory dates the report to 22 October 2014. It is excluded because it was rated Low while private and published as Low on 8 Jan 2015.
5. **The 111 advisories.** src/adv/20230419.txt is a 404 page, and the live index's 20230419.txt link is dead. Replace it with 20230420.txt (CVE-2023-1255, Low) from https://openssl-library.org/news/secadv/20230420.txt and regenerate SHA256SUMS. After that "111 … 2002 to 1 December 2026" is true. Until then it is 110.
6. **"Each has one section per vulnerability, with a severity"** applies only from 15 Oct 2014. The 31 earlier advisories carry no severity. Qualify the sentence, e.g. "Since October 2014, each has …".
7. **Reference [3] is garbled** in body.html and in the rendered page. Restore "openssl-library.org/news/secadv/&lt;date&gt;.txt" and remove the duplicated reference text.

Unaffected: the since-2025 finding (0 of 4; 55, 44, 43, 43; median 43.5), the Feb 2023 to Feb 2025 gap, every quote, the prenotification wording, the live policy and the live 20260929.txt.
