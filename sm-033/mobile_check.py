"""Low bugs listed from 30 June 2026 (>60 days before the read): closed share in components named iOS, Android or Mobile, and without them.
Usage: python3 -I mobile_check.py data/fixes_2026.json data/visibility_20261207.jsonl 2026-12-07"""
import re, sys, importlib.util, io, contextlib
sys.argv = ["analyze.py"] + sys.argv[1:4]
spec = importlib.util.spec_from_file_location("a", "analyze.py"); a = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(a)
L = [r for r in a.rows if r["age"] > 60 and not r["third_strict"] and r["severity"] == "Low" and r["first_post"] >= "2026-06-30"]
mob = [r for r in L if re.search(r"\b(ios|android|mobile)\b", r["component"].lower())]
rest = [r for r in L if r not in mob]
print("mobile", sum(r["hidden"] for r in mob), "of", len(mob), "| without them", sum(r["hidden"] for r in rest), "of", len(rest))
