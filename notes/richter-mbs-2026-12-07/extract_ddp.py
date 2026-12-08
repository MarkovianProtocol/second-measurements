"""Extract the H.4.1 series used in this note from the Fed's Data Download Program package.
Package: https://www.federalreserve.gov/datadownload/Output.aspx?rel=H41&filetype=zip
(downloaded 7 Dec 2026, prepared 2026-12-03T13:28:40Z). Usage: python3 extract_ddp.py H41_data.xml
Writes data/h41_ddp_wednesday_levels.csv (millions of dollars, Wednesday levels)."""
import re, sys, csv, os
SERIES = {
    "RESPPMA_N.WW": "total_assets",
    "RESPPALGASMO_N.WW": "mbs_held_outright",
    "RESPPALGUO_N.WW": "treasury_securities",
    "RESPPALGUOB_N.WW": "treasury_bills",
    "RESPPALSP_N.WW": "unamortized_premiums",
    "RESPPALDP_N.WW": "primary_credit",
}
x = open(sys.argv[1], encoding="utf-8").read()
cols = {}
for m in re.finditer(r'<kf:Series SERIES_NAME="([^"]+)"(.*?)</kf:Series>', x, re.S):
    name, body = m.groups()
    if name in SERIES:
        cols[SERIES[name]] = {d: v for v, d in re.findall(r'OBS_VALUE="([^"]+)" TIME_PERIOD="([^"]+)"', body)}
dates = sorted(set().union(*[c.keys() for c in cols.values()]))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "h41_ddp_wednesday_levels.csv")
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    names = list(SERIES.values())
    w.writerow(["date"] + names)
    for d in dates:
        w.writerow([d] + [cols[n].get(d, "") for n in names])
print(out, len(dates), "rows")
