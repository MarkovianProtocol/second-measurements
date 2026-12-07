"""Late share by half-year of the deadline, and how late. Usage: python3 -I extras.py data/items.json"""
import json, sys, subprocess, collections, datetime as dt
late = {x["id"]: x for x in json.load(open("late_ReceivedDate.json"))}
# re-run analyze's row set to get all registrable entries with deadlines
import importlib.util, io, contextlib
sys.argv = ["analyze.py", sys.argv[1], "ReceivedDate"]
spec = importlib.util.spec_from_file_location("a", "analyze.py"); a = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(a)
rows = [r for r in a.rows if r["registrable"] and r["date"] >= a.START and r["deadline"] <= a.LAST]
h = collections.defaultdict(lambda: [0, 0])
for r in rows:
    k = f"{r['deadline'].year} H{1 if r['deadline'].month <= 6 else 2}"; h[k][0] += 1; h[k][1] += r["reg"] > r["deadline"]
print("by half-year of deadline:"); [print(" ", k, v[1], "/", v[0], f"{100*v[1]/v[0]:.1f}%") for k, v in sorted(h.items())]
b = collections.Counter()
for r in rows:
    if r["reg"] > r["deadline"]:
        d = (r["reg"] - r["deadline"]).days
        b["1-7" if d <= 7 else "8-28" if d <= 28 else "29-90" if d <= 90 else "91-365" if d <= 365 else ">365"] += 1
print("days past deadline:", dict(b))
print("latest register date seen:", max(r["reg"] for r in rows))
