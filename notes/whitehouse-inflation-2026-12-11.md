# The White House on six-month inflation (10 Dec 2026): recompute, 11 Dec 2026

The number holds; of the windows three months or longer, it is the only one under 2%. The White House release of 10 December says: "Inflation has run at just 1.9% over the past six months, right in line with the Federal Reserve's 2% target." BLS's own series gives 1.94% annualized from May to November 2026. Measured over 3, 4 or 5 months, or over 7 to 12, the same series runs 2.5% to 4.0%, and the 12-month rate is 3.7%. It is also the lowest six-month rate of any month in 2026.

Our path: BLS public API, read 11 December 2026: CPI-U all items (CUSR0000SA0) and all items less food and energy (CUSR0000SA0L1E), both seasonally adjusted, and CPI-U not seasonally adjusted (CUUR0000SA0) for the 12-month change. Annualized rate over k months = (index now / index k months earlier)^(12/k) − 1. BLS has no October 2025 value (the shutdown); only the six-month rate ending April 2026 needs it.

| Window ending November 2026 | All items, annualized | Core (less food and energy), annualized |
|---|---|---|
| 1 month | −1.0% | 3.0% |
| 2 months | 1.6% | 3.3% |
| 3 months | 3.7% | 3.6% |
| 4 months | 4.0% | 3.5% |
| 5 months | 3.4% | 3.4% |
| **6 months (the claim)** | **1.9%** | 2.8% |
| 7 months | 2.5% | 2.7% |
| 8 months | 3.2% | 3.0% |
| 9 months | 4.0% | 2.9% |
| 10 months | 3.9% | 2.9% |
| 11 months | 3.7% | 2.9% |
| 12 months | 3.7% | 2.9% |

Not seasonally adjusted, the 12-month change is 3.7%.

The six-month rate, all items, by the month it ends: January 2.8%, February 2.6%, March 3.8%, April not computable (it needs October 2025), May 5.6%, June 4.1%, July 3.9%, August 4.1%, September 3.7%, October 3.1%, November 1.9%.

What supports the claim: the 1.9% is right, and the last two months are lower still (November's index fell). What cuts against it: the three-month rate is 3.7%, the same as the year; core inflation over the same six months is 2.8%; and the Federal Reserve states its 2% goal for the PCE price index, not the CPI. Kevin Hassett gave the same figure on Bloomberg TV the same day: "If you look at, for example, the last 6 months of top line CPI, then the annual rate for that is all the way down to 1.9%."

We don't assess policy or forecast; this note is the BLS series and the release's words.

Files: windows.py (every number above, from the saved API response), windows_output.txt, data/ (BLS API response as read 11 Dec 2026; the White House release of 10 Dec 2026), SHA256SUMS. Hassett's remarks are from Bloomberg TV, 10 December 2026.
