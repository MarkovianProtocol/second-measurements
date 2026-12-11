# The Kobeissi Letter on November's CPI (10 Dec 2026): recompute, 11 Dec 2026

Both numbers hold at BLS's one decimal, and the core comparison is stronger than stated: core's 2.9% ties May at one decimal and, unrounded, is the highest since September 2025, not just since May. The post, 10 December: "November CPI inflation comes in at 3.7%, matching its highest level since May 2026. Core CPI inflation rises to 2.9%, its highest level since May 2026."

Our path: BLS public API, read 11 December 2026: CPI-U all items (CUUR0000SA0) and all items less food and energy (CUUR0000SA0L1E), not seasonally adjusted, the basis BLS uses for 12-month changes. 12-month change = index this month ÷ index a year earlier − 1.

| Claim in the post | Ours |
|---|---|
| CPI 3.7% in November | 3.68% |
| "matching its highest level since May 2026" | Holds: September was 3.7% (3.74% unrounded); May was 4.2%. Nothing between is higher at one decimal; unrounded, September is above November (3.68%) |
| Core CPI 2.9% in November | 2.89% |
| "rises to 2.9%, its highest level since May 2026" | Holds: September was 2.6%, so it rose; May was also 2.9% (2.85% unrounded). Unrounded, November is above May, and the last month higher is September 2025 (3.02%) |

12-month change by month in 2026, all items: January 2.39%, February 2.41%, March 3.26%, April 3.81%, May 4.25%, June 3.53%, July 3.36%, August 3.40%, September 3.74%, October none, November 3.68%. Core: 2.50%, 2.46%, 2.60%, 2.75%, 2.85%, 2.59%, 2.48%, 2.45%, 2.56%, none, 2.89%. October 2025 has no index (no prices were collected during the shutdown), so October 2026 has no 12-month change.

The same release gave the White House its 1.9%: that is the six-month rate, annualized, from the seasonally adjusted index. Both are right; they measure different windows. Our note of the same day: whitehouse-inflation-2026-12-11.md.

Not covered: the post's PPI and PCE comparison and its sentence on the Fed's projections.

Previous cycle: kobeissi-cpi-2026-11-12.md (October's CPI; core held, supercore did not reproduce).

Files: yoy.py (every number above), output.txt, data/ (the BLS pull of 11 Dec 2026), SHA256SUMS.
