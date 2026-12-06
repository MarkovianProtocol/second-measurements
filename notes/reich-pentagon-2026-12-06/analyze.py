# Reich, 1 Dec 2026: recompute of three numbers. Inputs: src/omb_budget_fy2027.pdf (White House FY2027 Budget, Table S-2/S-3 and p.59 text),
# data/ (FRED rows as read 6 Dec 2026; Treasury Debt to the Penny API).
import csv, json, os, subprocess
D = os.path.dirname(os.path.abspath(__file__))
txt = subprocess.run(["pdftotext", "-layout", os.path.join(D, "src", "omb_budget_fy2027.pdf"), "-"], capture_output=True, text=True).stdout
assert "requesting $1.5 trillion for 2027, a 44-percent increase" in " ".join(txt.split())
# Table S-2 (budget authority, $B): Defense 050 base 2026 903 -> 2027 1,154; incl. mandatory 1,058 -> 1,504. Table S-3: 1,058.2 -> 1,503.5.
base26, base27, tot26, tot27 = 903, 1154, 1058.2, 1503.5
print("1. 'a 45 percent increase in one year'")
print("   White House text: 44%%. Table S-3, defense function 050 incl. mandatory: %.1f -> %.1f = +%.1f%%" % (tot26, tot27, 100 * (tot27 / tot26 - 1)))
print("   Base discretionary only (S-2): %d -> %d = +%.1f%%; proposed new mandatory 2027: 350" % (base26, base27, 100 * (base27 / base26 - 1)))
r = lambda f: {row[0][:4]: [] for row in []} or [row for row in csv.reader(open(os.path.join(D, "data", f)))][1:]
def yavg(f, y): v = [float(b) for a, b in r(f) if a.startswith(y)]; return sum(v) / len(v)
n00, n25 = yavg("fred_FDEFX_2000_2025.csv", "2000"), yavg("fred_FDEFX_2000_2025.csv", "2025")
d00, d25 = yavg("fred_A824RD3A086NBEA_2000_2025.csv", "2000"), yavg("fred_A824RD3A086NBEA_2000_2025.csv", "2025")
g00, g25 = yavg("fred_GDPDEF_2000_2025.csv", "2000"), yavg("fred_GDPDEF_2000_2025.csv", "2025")
print("2. 'grew by more than 48 percent over the first 25 years of this century, when adjusted for inflation'")
print("   BEA national defense consumption + investment, $B: 2000 %.1f, 2025 %.1f (nominal x%.3f)" % (n00, n25, n25 / n00))
print("   real, defense price index: +%.1f%%; real, GDP deflator: +%.1f%%" % (100 * (n25 / n00 / (d25 / d00) - 1), 100 * (n25 / n00 / (g25 / g00) - 1)))
dp = {x["record_date"]: float(x["tot_pub_debt_out_amt"]) / 1e12 for x in json.load(open(os.path.join(D, "data", "debt_to_penny_2026-11-24_12-04.json")))["data"]}
print("3. 'today's $40.7 trillion' (1 Dec): Debt to the Penny 1 Dec $%.3fT; range 24 Nov-3 Dec $%.3fT-$%.3fT" % (dp["2026-12-01"], min(dp.values()), max(dp.values())))
