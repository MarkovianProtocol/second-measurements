# Blind recount: PDB one-year hold limit (list of 26 Dec 2026)

## Rule and scope
Policy v5.6 (Oct 2026), section 3: HPUB is held until publication or one year from deposition, whichever is first; HOLD up to one year; "cannot be held for more than one year beyond the date of deposition"; then released or withdrawn. Authors are contacted at ten months. No extension is described there, on the Instructions to Journals page, in the FAQ, or on the procedures page. The preface says exceptions to policy are considered case by case by the wwPDB Directors/Heads. The one-year limit is also in the archived 2008 and 2013 policy pages and the 2015, 2018 and 2024 PDFs.

## Method
- Status: `derived_data/index/status_query.csv` in the yearly snapshots (Jan 2005 to Jan 2026, no January 2009 list so 16 Mar 2009 is used; five mid-year lists also read) plus the current `unreleased_entries.json.gz`. These give status code, deposit date and "hold until" date. For 2022-2026 the CSV and the JSON list agree on every shared entry.
- "Held" = seen as HPUB or HOLD on such a list. AUTH, WAIT, PROC, REPL, REFI, POLC never qualify an entry.
- Release dates: RCSB data API (264,990 entries) plus removed-entries list.
- Yearly cohort = entries held on the January list and not yet past one year. Outcome followed to 26 Dec 2026.
- Primary allowance: 30 days after the anniversary. Releases are weekly and bunch in the first 30 days. 14 days is shown as the stricter reading.
- Withdrawal dates are not published. A withdrawn entry counts late only if a list shows it unreleased past the limit; otherwise it is taken as on time.
- Groups: same RCSB deposit group, same PubMed ID, or identical author list deposited within 30 days (author lists hashed). Unreleased and withdrawn entries, whose authors are often hidden, are grouped by same date and status, which over-merges.

## Files
rows.csv (122,446 entries ever seen held), analysis_output.txt (14-day tables), analysis2_output.txt (30-day tables), extra_output.txt (pooled, floor, groups), scripts/. In rows.csv `outcome` uses 30 days, `outcome_14d` 14 days.

## Results
Pooled: 13,296 of 99,481 held entries passed one year plus 30 days (13.4%); deposits 2019-2025: 8,452 of 53,129 (15.9%). Yearly tables are in analysis2_output.txt sections 2 and 3.
Past 18 months plus 30 days: 818 of 92,608 (0.9%).
Today: 955 of 13,819 held entries are past one year plus 30 days (1,042 at 14 days; 1,164 at 0 days); 771 carry a listed hold date beyond the limit.
Floor (direct list evidence, latest data date as clock, 30 days, withdrawn all on time, any entry seen in another status past the limit dropped): 4,200 of 99,481 (4.2%); 1,731 of 42,854 groups (4.0%); 4,200 of all 255,222 depositions 2004-2025 (1.6%). Deposits 2019-2025: 3,187 of 53,129 (6.0%); 1,149 of 20,238 groups (5.7%); 2.8% of all depositions.

## Doubts
- One list a year: short holds that began and ended between lists are missed, so shares of held entries lean high. Entries caught within 60 days of deposit (January lists 2019-2026) give 774 of 6,299 (12.3%).
- For entries late by weeks, being held past the limit is inferred from the earlier HPUB/HOLD code; a file could have been reopened for corrections.
- The 18-month pattern is read as an extension practice; no public document found says so.
- The floor undercounts by design: an entry must still be on a list when the list is taken.
- The 2026 cohort stops at deposits that have had one year plus 30 days, and 845 of its entries are unresolved.
- Entry pages confirm dates and current status, not past status.
