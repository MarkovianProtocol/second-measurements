"""Hidden share before and from the 30 June 2026 release post, by severity, for bugs first listed more than 60 days before the read.
Usage: python3 -I by_period.py data/fixes_2026.json data/visibility_20261207.jsonl 2026-12-07 2026-06-30 [broad]"""
import json, sys, collections, importlib.util, io, contextlib
SPLIT = sys.argv[4]; KEY = "third_broad" if len(sys.argv) > 5 and sys.argv[5] == "broad" else "third_strict"
sys.argv = ["analyze.py"] + sys.argv[1:4]
spec = importlib.util.spec_from_file_location("a", "analyze.py"); a = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(a)
o = [r for r in a.rows if r["age"] > 60 and not r[KEY]]
out = {}
for lab, sel in (("before " + SPLIT, [r for r in o if r["first_post"] < SPLIT]), ("from " + SPLIT, [r for r in o if r["first_post"] >= SPLIT])):
    out[lab] = {s: [sum(r["hidden"] for r in sel if r["severity"] == s), sum(1 for r in sel if r["severity"] == s)] for s in ("Critical", "High", "Medium", "Low")}
    out[lab]["all"] = [sum(r["hidden"] for r in sel), len(sel)]
    out[lab]["Low, Google-found"] = [sum(r["hidden"] for r in sel if r["severity"] == "Low" and r["google"]), sum(1 for r in sel if r["severity"] == "Low" and r["google"])]
    out[lab]["Low, external"] = [sum(r["hidden"] for r in sel if r["severity"] == "Low" and not r["google"]), sum(1 for r in sel if r["severity"] == "Low" and not r["google"])]
    out[lab]["posts"] = sorted({r["first_post"] for r in sel})
print(json.dumps(out, indent=1))
