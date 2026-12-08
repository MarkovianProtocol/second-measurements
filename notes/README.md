# Data notes

Not papers. When we recompute a public figure for a person or outlet we follow, we publish the result here as a plain data file, stamp its hash in the Markovian log, and send the person a short note. No DOI, no review gate.

| File | What | Log leaf |
|---|---|---|
| trust-stores-recheck-2026-10-27.md (+ folder: scan.py, fetchpkgs.sh; archives on HF/site, hashes in SHA256SUMS) | CA bundles in packages after eMudhra, rechecked six days on (Andrew Nesbitt recheck) | 12948 |
| real-earnings-2026-10-27.md (+ folder: real.py, BLS + FRED inputs) | Real earnings, April–September 2026, five measures (Saagar Enjeti recompute) | 12949 |
| affinity-partners-adv-2026-10-26.md (+ folder: parse_adv.py, the Form ADV) | Affinity Partners (Kushner) by its own SEC Form ADV: $6.16B, 99% foreign (James Li recompute) | 12878 |
| curl-cvss-2026-10-26.md (+ folder: compare.py, rows.csv, vuln.json) | curl's own CVE severities vs the CVSS CISA adds, 141 CVEs since 2021 (Daniel Stenberg recompute) | 12851 |
| pypi-malware-takedown-2026-10-26.md (+ folder: scripts, rows.csv, still_live.csv) | PyPI malware takedown times vs Seth Larson's "removed within hours", 27 Apr–19 Oct 2026 | 12834 |
| dod-unsupported-adjustments-2026-10-23.md (+ CSV, extract.py) | DoD unsupported accounting adjustments, FY2020–FY2025, from the auditor's reports | 12470 |
| scd-5-54-2026-10-23.md (+ chart) | Ethical Skeptic's "sudden cardiac death, ages 5–54" baseline vs CDC WONDER, 2010–2025 | 12450 |
| troyhunt-hibp-first-2026-11-18.md | Troy Hunt follow-up: Have I Been Pwned load date vs the company's first state breach notice (Washington, Delaware), 22 breaches | 14477 |
| socket-nvd-deferred-2026-11-18.md | Socket's NVD Deferred-status measurement recomputed live three weeks on; queue clearance; per-CNA deferral; Dependabot reach on 400 Deferred CVEs | 14478 |
| wa-ag-notice-deadline-2026-11-18.md | Washington's 30-day breach notice to the Attorney General vs the AG's own register: 1,062 of 1,221 notices since 2021 after 30 days | 14479 |
| alrich-vulnpocalypse-2026-11-18.md | Tom Alrich (Energy Central), August 2026 CVE record count and growth, vs NVD; plus product identifiers (CPE, PURL) in August's CVE records | 14473 |
| troyhunt-disclosure-lag-2026-11-16.md | Troy Hunt (Have I Been Pwned), breach disclosure lag "worse than ever", vs Washington and Delaware breach registers | 14407 |
| cve-100k-2026-11-16.md | Josh Bressers (VulnCheck) in The Register, 100,000 CVEs in 2026, with and without rejected IDs, vs NVD | 14354 |
| zerohedge-interest-2026-11-15.md | ZeroHedge, gross interest as a share of revenue (28.2%, "highest on record") vs Treasury and OMB data | 14290 |
| crfb-2026-11-12.md | Maya MacGuineas (CRFB), October 2026 deficit, $40T debt, interest vs defense, debt vs GDP, vs Treasury data | 14170 |
| kobeissi-cpi-2026-11-12.md | The Kobeissi Letter, October 2026 core and supercore CPI 3-month rates vs BLS indexes | 14153 |
| msrc-patch-counts-2026-11-10.md | Brian Krebs, Microsoft November 2026 Patch Tuesday counts vs MSRC CVRF and CISA KEV | 14037 |
| msrc-patch-counts-2026-10-27.md | Brian Krebs, Microsoft October 2026 Patch Tuesday counts vs MSRC CVRF and CISA KEV | 12952 |
| epstein-files-2026-10-28.md (+ DOJ pages, count_efta.py) | Whitney Webb, "First Friends": the Epstein Files "2%" (Channel 4, bytes) vs DOJ's own page counts and EFTA page numbers | 13033 |
| testosterone-nhanes-2026-10-28.md (+ analyze.py, fetch.sh) | Jay Bhattacharya, "under-diagnosed testosterone deficiencies" and the decline: NHANES 1999–2023 testosterone and prescriptions | 13073 |
| cve-volume-2026-10-30.md (+ gamblin_count.py, counts.json) | Jerry Gamblin, "Volume Vertical, Exploitation Rare": 2026 CVE counts recounted from his NVD mirror and the CVE List, KEV share | 13163 |
| emudhra-crls-2026-10-30.md (+ spki_census.py, revtimes.py, CRLs) | Ryan Hurst, "The Private Key Was Four": eMudhra weak keys, 16 certificates, CRL revocation times, the CRL 11 gap | 13201 |
| digid-availability-2026-10-30.md (+ Logius archive and calendar, TK answers) | Bert Hubert, "De IT-onmacht van de Nederlandse overheid": DigiD availability with and without maintenance windows; public outage list vs 99.57% | 13230 |
| npm-unresolved-deps-2026-10-31.md (+ recount.js, rows, package list) | Evert Pot, "A consistent(-ish) npm dependency graph": new npm versions published before a dependency existed, 26–30 Oct; 20.4% vs the post's 22% | 13291 |
| cve-volume-2026-11-04.md (+ counts, script) | Jerry Gamblin, monthlyCVEStats October 2026: 17,060 vs our 17,059 from NVD and the CVE List; YTD 89,859 vs 89,857/89,858; second recount | 13541 |
| ai-productivity-2026-11-07.md (+ calc.py, alt.py, results.csv, BEA/BLS data) | John Burn-Murdoch (FT), AI and US productivity thread, 2 Nov: all three hold; inside tech, jobs below trend give 14.5 of 18.8 points; across three sectors the tech shortfall is ≈ 1/7 | 13835 (v1 13834) |
| jobless-claims-2026-11-07.md (+ analyze.py, results.txt, FRED data) | Wolf Richter (Wolf Street), initial claims lowest since 1969, 5 Nov: holds; per payroll job a record since 1967 (12.2 per 10,000 vs 25.5 in 1969); continued-claims "only 2018–19 and post-Covid" misses 1970–73 in raw counts, holds as a rate | 13858 |
| real-economy-2026-11-08.md (+ analyze.py, results.txt, FRED data) | Matt Stoller (BIG), 19 Oct round-up: households hold 48.2% of financial assets in stocks vs 38.7% at the Q1 2000 dot-com top; 5 of 7 numbers hold; PPI 6.3% is 12-month, record low is 9.5% in 1982 | 13919 |
| october-jobs-2026-11-08.md (+ analyze.py, results.txt, FRED/ALFRED data) | E.J. Antoni (Heritage), Townhall 7 Nov, October jobs report: every figure holds (165k, 249k with revisions, household +1.44M since July vs payrolls +411k) | 13922 |
| debt-vs-deficit-2026-11-09.md (+ analyze.py, Treasury API data) | Peter Schiff, 3 Nov show: FY2026 debt +$2.53T vs deficit $1.99T, both hold; the $542B gap is $387B trust funds, $93B cash, $62B other | 13931 |
| richter-mbs-2026-12-07.md (+ analyze.py, Fed H.4.1 releases and Data Download Program series) | Wolf Richter on Fed MBS runoff: $871B / 31.8% since the 2022 peak holds; the 12 Aug balance-sheet high was $6.760T, not $6.789T | 15487 |
| reich-pentagon-2026-12-06.md (+ analyze.py, FY2027 Budget PDF, FRED and Treasury data) | Robert Reich on Pentagon spending: $1.5T, 45% and 48%-real-since-2000 all hold; base-to-base the increase is +28% | 15431 |
| musk-midterm-money-2026-12-04.md (+ fetch scripts, FEC API data) | Robert Reich / NYT / AP recount after the post-general reports: Musk federal giving $486.9M through 23 Nov; Reich's "more than $483M" holds | 15343 |
| musk-midterm-money-2026-11-09.md (+ fetch scripts, FEC API data) | Robert Reich / NYT / AP: Musk federal giving $445.7M through 14 Oct (AP matches); Reich's $168M Texas Senate holds via SLF→Texas PAC | 13932 (pointer added 4 Dec, 15344) |
| eight-bits-2026-11-09.md (+ analyze.py, 16 certificates) | Scott Helme, eMudhra eight-bit keys: all 8 keys and dates hold; trust ends Dec 2028 (Sectigo/AAA), not July 2039 | 13933 |
| optimizely-recheck-2026-11-22.md (+ crawl.py, analyze.py, 58 snippets, chain/) | Scott Helme / Report URI, Optimizely injection one week on: all captured snippets clean; 45 of 48 CSPs that block track.js allow 'unsafe-eval'; wallets hold, plus 1.7065 LTC after the sweep | 14729 |
| chainflip-drain-2026-11-23.md (+ recount.py, find_btc.py, deadline_watch.py, chain/) | Chainflip vault drain: every stated amount matches the chain; ETH side into Tornado Cash in 38 deposits; bounty deadline 23 Nov passed with nothing returned | 14776; 24 Nov update 14802 |
| lsmith-cpe-repo-2026-11-25.md (+ fetch_nvd.py, check_sources.py, table.py, ecosystems_lookup.py, data/) | NVD CVEs by product CPE vs OSV GIT ranges on the project's repository: PostgreSQL 2 of 209, nginx 20 of 41, MariaDB 254 of 431 (lowercase URL in OSV), OpenSSL 180 of 330; for ecosyste-ms/advisories#1149 | 14865 |

Live copies: https://markovianprotocol.com/measurements/notes/
