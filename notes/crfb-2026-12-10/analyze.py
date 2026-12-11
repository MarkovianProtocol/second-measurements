"""CRFB (Maya MacGuineas) statements of 8 and 10 Dec 2026: recompute each number from Treasury and BEA data. Stdlib only.
Inputs in data/: Treasury Fiscal Data API pulls of 11 Dec 2026 (MTS table 1 for Nov 2026; MTS table 9 for Nov 2026 and
Nov 2025), FRED GDP (nominal, seasonally adjusted annual rate). python3 -I analyze.py"""
import json, csv
J = lambda f: json.load(open("data/" + f))["data"]
B = 1e9
t1 = J("mts1_2026-11.json")
i27 = next(i for i, r in enumerate(t1) if r["classification_desc"] == "FY 2027")
fy26 = {r["classification_desc"]: float(r["current_month_dfct_sur_amt"]) for r in t1[:i27] if r["current_month_dfct_sur_amt"] not in (None, "null")}
fy27 = {r["classification_desc"]: float(r["current_month_dfct_sur_amt"]) for r in t1[i27:] if r["current_month_dfct_sur_amt"] not in (None, "null")}
ytd, nov = fy27["Year-to-Date"], fy27["November"]
print(f"FY2027 deficit, October-November 2026: ${ytd/B:,.1f}B (October ${fy27['October']/B:,.1f}B, November ${nov/B:,.1f}B)")
print(f"Per day over 61 days: ${ytd/61/B:,.2f}B")
months12 = [fy26[m] for m in ("December", "January", "February", "March", "April", "May", "June", "July", "August", "September")] + [fy27["October"], nov]
d12 = sum(months12)
print(f"Deficit over the 12 months December 2025-November 2026: ${d12/B:,.1f}B")
gdp = [(r["observation_date"], float(r["GDP"])) for r in csv.DictReader(open("data/fred_GDP.csv"))]
last4 = gdp[-4:]; avg4 = sum(v for _, v in last4) / 4
print(f"  / GDP, latest quarter {last4[-1][0]} annual rate ${last4[-1][1]/1e3:,.3f}T: {100*d12/(last4[-1][1]*B):.2f}%")
print(f"  / GDP, average of the four quarters {last4[0][0]} to {last4[-1][0]} (${avg4/1e3:,.3f}T): {100*d12/(avg4*B):.2f}%")
for f, label in (("mts9_2026-11.json", "FY2027 Oct-Nov"), ("mts9_2025-11.json", "FY2026 Oct-Nov")):
    rows = {r["classification_desc"]: float(r["current_fytd_rcpt_outly_amt"]) for r in J(f) if r["current_fytd_rcpt_outly_amt"] not in ("null", None)}
    ni, de = rows["Net Interest"], rows["National Defense"]
    print(f"{label}: net interest ${ni/B:,.1f}B vs national defense ${de/B:,.1f}B -> interest higher by ${(ni-de)/B:,.1f}B")
r = [{x["classification_desc"]: float(x["current_fytd_rcpt_outly_amt"]) for x in J(f) if x["current_fytd_rcpt_outly_amt"] not in ("null", None)} for f in ("mts9_2026-11.json", "mts9_2025-11.json")]
print(f"Year over year, Oct-Nov: net interest +{100*(r[0]['Net Interest']/r[1]['Net Interest']-1):.1f}%, national defense +{100*(r[0]['National Defense']/r[1]['National Defense']-1):.1f}%")
