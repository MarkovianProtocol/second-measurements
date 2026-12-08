# Wolf Richter on the Fed's mortgage-backed securities (3 Dec 2026): recompute, 7 Dec 2026

The Fed's mortgage-backed securities fell from $2.740 trillion on 13 April 2022 to $1.870 trillion on 2 December 2026, down $870.6 billion or 31.8 percent, as Richter says. His other figures from the 3 December balance sheet hold too, with one exception: the 12 August high in total assets was $6.760 trillion, not $6.789 trillion.

The sentences: Richter, "Warsh Promised Regime Change at the Fed. Here is the Obese Balance Sheet that Needs a Regime Change" (Wolf Street, 3 Dec 2026): "The balance of MBS declined by $15 billion in November to $1.87 trillion. The Fed has now shed $871 billion, or about 31.8%, of its MBS holdings at the peak in 2022." And: "today's weekly balance sheet, at $6.738 trillion in total assets, being down by about $10 billion from a month ago, and down by about $10 billion from the beginning of August. The recent high of the balance sheet was August 12 at $6.789 trillion." And: "Treasury securities, including T-bills, rose to $4.597 trillion on today's balance sheet." "T-bills increased by $16 billion in November to $589 billion." "By November 2025, the share of T-bills was down to 3.0% of total assets. The RMPs and the replacement of MBS with T-bills have now nearly tripled the share of T-bills to 8.7%."

Our path: the Fed's H.4.1 release of 3 December 2026 (Wednesday 2 December levels), the full H.4.1 history from the Fed's Data Download Program, and the New York Fed's repo operation results for the Standing Repo Facility.

| Claim | Ours |
|---|---|
| MBS "$1.87 trillion" | Holds. $1,869.6 billion, current face value |
| "shed $871 billion, or about 31.8%, of its MBS holdings at the peak in 2022" | Holds. Peak $2,740.2 billion on 13 April 2022; down $870.6 billion, 31.77% of the peak |
| MBS "declined by $15 billion in November" | Close. Down $13.9 billion, 4 Nov to 2 Dec (the November paydown posted on 25 Nov) |
| Total assets "$6.738 trillion" | Holds. $6,737.8 billion |
| "down by about $10 billion from a month ago, and ... from the beginning of August" | Holds. −$10.4 billion from 4 Nov, −$10.8 billion from 5 Aug |
| "The recent high of the balance sheet was August 12 at $6.789 trillion" | Off on the amount. 12 August is the 2026 high, at $6,760.0 billion in the H.4.1 of 13 August, $29 billion below his figure |
| Treasuries "$4.597 trillion" | Holds. $4,596.9 billion |
| T-bills "increased by $16 billion in November to $589 billion" | Holds. $589.4 billion, +$16.1 billion from 4 Nov |
| T-bill share "3.0%" (Nov 2025) to "8.7%" | Holds. 2.97–2.98% in November 2025; 8.75% now, 2.9 times |
| RMPs "added about $200 billion from late December 2025 through mid-August 2026" | Close. 10 Dec 2025 to 12 Aug 2026, T-bills rose $338.0 billion while MBS fell $122.8 billion: $215 billion beyond replacing MBS. Total assets rose $221 billion |
| Standing Repo Facility $23 billion (27 Nov), $42 billion (30 Nov), $1 billion (3 Dec); discount window $9 billion | Holds. New York Fed: $23.15 billion, $41.67 billion, $1.01 billion. H.4.1 primary credit $9.1 billion, $9.2 billion a month earlier |

- The 31.8% is the decline as a share of the April 2022 peak: $870.6 billion divided by $2,740.2 billion. It is not the MBS share of the balance sheet, which is 27.7% now.
- MBS are counted at current face value, the remaining principal. The Fed also carries $205.5 billion of unamortized premiums, but the H.4.1 does not split them between Treasuries and MBS, so a premium-inclusive MBS figure cannot be computed from it.
- MBS on the balance sheet move once a month, when the agencies pass through principal (25 November this time), so a month's change depends on which Wednesdays are compared. 28 Oct to 25 Nov gives the same −$13.9 billion.
- All balance-sheet figures are Wednesday levels. The H.4.1 shows $2.6 billion of repo on Wednesday 2 December; his $1 billion is the New York Fed's operation on Thursday 3 December.

Not covered: his history of the balance sheet before 2022, his account of FOMC positions and Warsh's task force, and SOFR rates.

Files: analyze.py (all figures above), extract_ddp.py (pulls the series from the Fed's package), results.txt, data/h41_2026-12-03.htm and data/h41_2026-08-13.htm (the H.4.1 releases as downloaded 7 Dec 2026), data/h41_ddp_wednesday_levels.csv (Data Download Program package prepared 3 Dec 2026; zip SHA-256 f52cf0f97d2bc9d2b1b15d24fb9bb78dc18ef3f13954786629b20cf1b1c359c6), data/nyfed_repo_lastTwoWeeks_as_of_2026-12-07.json, SHA256SUMS.
