# Robert Reich on Pentagon spending (1 Dec 2026): recompute, 6 Dec 2026

All three numbers hold. The 45 percent is the White House's own figure, 44 percent, rounded up a point. What the figure leaves out: $350 billion of the $1.5 trillion is new mandatory money the budget asks Congress to pass on top of the usual appropriations. Compare the regular base budgets alone and the increase is 28 percent.

The sentences: Reich, "Ignore the Budget Scolds!" (1 Dec 2026): "The Pentagon's $1.5 trillion budget request for Fiscal Year 2027 is a 45 percent increase in one year. (To put this into perspective, U.S. military spending grew by more than 48 percent over the first 25 years of this century, when adjusted for inflation.)" And, on the national debt: "today's $40.7 trillion."

Our path: the President's FY2027 Budget (April 2026), its Department of War chapter and Tables S-2 and S-3; BEA's national defense spending and price indexes via FRED; Treasury's Debt to the Penny.

| Claim | Ours |
|---|---|
| "$1.5 trillion budget request for Fiscal Year 2027" | Holds. The budget "requests $1.5 trillion in total budgetary resources for 2027": $1,503.5 billion for national defense (function 050), of which $1.1 trillion is base discretionary for the Department of War and $350 billion is proposed new mandatory funding |
| "a 45 percent increase in one year" | Holds. The budget's own words: "a $441 billion or 44-percent increase from the 2026 enacted level." Its Table S-3 gives $1,058.2B to $1,503.5B, +42.1%. Both count the 2026 base plus the reconciliation money spent that year |
| "grew by more than 48 percent over the first 25 years of this century, when adjusted for inflation" | Holds. BEA national defense consumption and investment rose from $392.6B in 2000 to $1,124.9B in 2025: +52.7% adjusted with BEA's defense price index, +61.7% with the GDP deflator |
| "today's $40.7 trillion" | Close. Treasury's gross debt was $40.85 trillion on 1 December, about $150 billion above his figure |

- Base budgets only: defense base discretionary goes from $903 billion (2026 enacted) to $1,154 billion (2027 request), +27.8%. The rest of the jump is the $350 billion mandatory request.
- It's a request. Congress hasn't enacted 2027 defense appropriations, and the $350 billion would need its own bill.
- The $1.5 trillion is all of national defense, which includes the Energy Department's nuclear weapons work as well as the Pentagon. The Pentagon's own chapter uses the same $1.5 trillion and 44 percent.
- The 25-year figure uses BEA's national accounts (what is spent on defense consumption and investment), not budget outlays; the two differ mainly by military retirement and other transfers.

Not covered: Reich's comparison with China, Russia, Ukraine, India, the UK and Germany combined (that needs SIPRI's estimates, not a US public dataset), and his ICE figures.

Files: analyze.py (all figures above), results.txt, src/omb_budget_fy2027.pdf (the FY2027 Budget as downloaded 6 Dec 2026), data/ (the FRED rows used, as read 6 Dec 2026; Debt to the Penny API response), SHA256SUMS.
