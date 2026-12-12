#!/usr/bin/env python3
"""Count breached domains serving security.txt, by Scott Helme's 2023 rules and with redirects followed. python3 -I analyze.py"""
import json, os, re, collections
H = os.path.dirname(os.path.abspath(__file__))
rows = [json.loads(l) for l in open(os.path.join(H, "data/scan_2026-12-11.jsonl"))]
def ct_plain(ct): return ct.split(";")[0].strip().lower() == "text/plain"
def ct_strict(ct): return ct_plain(ct) and re.search(r"(?i)charset\s*=\s*\"?utf-8", ct) is not None
def rule(r, strict, follow, contact):
    if "error" in r or not r["hops"]: return False
    h = r["hops"]
    if not follow and len(h) > 1: return False
    if r["final_status"] != 200 or r.get("looks_html"): return False
    if not (ct_strict if strict else ct_plain)(r["content_type"]): return False
    if contact and not r["has_contact"]: return False
    return True
def table(sel, label):
    n = len(sel)
    print(f"\n{label}: {n} domains")
    for name, kw in (("Helme's rule, relaxed (first response 200, text/plain)", dict(strict=False, follow=False, contact=False)),
                     ("Helme's rule, strict (+ charset=utf-8)", dict(strict=True, follow=False, contact=False)),
                     ("Redirects followed, text/plain, Contact field", dict(strict=False, follow=True, contact=True)),
                     ("Redirects followed, strict, Contact field", dict(strict=True, follow=True, contact=True))):
        k = sum(rule(r, **kw) for r in sel); print(f"  {name}: {k} ({100*k/n:.1f}%)")
    first = collections.Counter(("error" if "error" in r and not r["hops"] else str(r["hops"][0]["status"])) for r in sel)
    print("  first response:", dict(first.most_common(8)))
    return [r["domain"] for r in sel if rule(r, strict=False, follow=True, contact=True)]
helme = [r for r in rows if r["in_helme2023"]]
hibp = [r for r in rows if r["in_hibp"]]
h_ok = table(helme, "Scott Helme's 641 domains (2023: 11 relaxed, 6 strict)")
a_ok = table(hibp, "Every domain in HIBP's breach list, 11 Dec 2026")
prev = {l.split(":")[1].split(" - ")[0].strip().lower() for l in open(os.path.join(H, "data/helme2023_securityTxtSitesRelaxed.txt")) if l.startswith("PASS")}
print("\nHelme's 2023 relaxed passes:", sorted(prev))
print("  still pass (redirects followed, Contact):", sorted(set(prev) & set(h_ok)))
print("  no longer pass:", sorted(set(prev) - set(h_ok)))
json.dump({"pass_follow_contact_hibp": sorted(a_ok), "pass_follow_contact_helme641": sorted(h_ok)}, open(os.path.join(H, "results.json"), "w"), indent=1)
# Timing against HIBP: was the file published before HIBP loaded the breach, after, or can't be told?
import datetime as dt
W = json.load(open(os.path.join(H, "data/wayback2_2026-12-11.json")))
W1 = json.load(open(os.path.join(H, "data/wayback_2026-12-11.json")))
B = collections.defaultdict(list)
for b in json.load(open(os.path.join(H, "data/hibp_breaches_20261211.json"))):
    if b.get("Domain", "").strip(): B[b["Domain"].strip().lower()].append(b["AddedDate"][:10].replace("-", ""))
cls = collections.Counter(); detail = {}
for d in a_ok:
    added = min(B[d]); w = W.get(d, {}); ab = w.get("last_absent_before_that")
    e1 = W1.get(d, {}).get("earliest"); e1 = e1 if isinstance(e1, str) and e1[:1].isdigit() else None   # wayback.py: earliest text/plain 200, no day-collapse
    fg = min([x for x in (w.get("first_text_plain_200"), e1) if x], default=None)
    if ab and fg and ab[0] >= fg: ab = None   # an "absent" capture after the true first copy doesn't count
    if fg and fg[:8] <= added: c = "archived before HIBP loaded the breach"
    elif ab and ab[0][:8] >= added: c = "absent after the breach was loaded, published later"
    elif w.get("errors"): c = "not in the archive (Wayback returned 403)"
    else: c = "can't tell (first archived copy is after the breach; no earlier capture showing no file)"
    cls[c] += 1; detail[d] = {"hibp_added": added, "first_archived": fg[:8] if fg else None, "last_absent": ab[0][:8] if ab else None, "class": c}
print("\nTiming, the", len(a_ok), "HIBP domains that serve security.txt today (redirects followed, Contact field):")
for k, v in cls.most_common(): print(f"  {v:3d}  {k}")
for d, x in sorted(detail.items()):
    if x["class"].startswith("absent"): print(f"    {d}: HIBP added {x['hibp_added']}, no file seen {x['last_absent']}, first file {x['first_archived']}")
json.dump(detail, open(os.path.join(H, "timing.json"), "w"), indent=1)
first = collections.Counter("none" if not r["hops"] else str(r["hops"][0]["status"]) for r in hibp)
print("\nHIBP domains: first response a redirect:", sum(v for k, v in first.items() if k in ("301", "302", "307", "308")), "; no HTTPS answer:", first["none"], "; answered:", len(hibp) - first["none"], f"; 60 of answered = {100*len(a_ok)/(len(hibp)-first['none']):.1f}%")

# Helme's two 2023 lists come from different runs: what each recorded for the same domains
rel = {l.split(":",1)[1].split(" - ")[0].strip().lower(): l.strip() for l in open(os.path.join(H, "data/helme2023_securityTxtSitesRelaxed.txt")) if ":" in l}
st = {l.split(":",1)[1].split(" - ")[0].strip().lower(): l.strip() for l in open(os.path.join(H, "data/helme2023_securityTxtSitesStrict.txt")) if ":" in l}
plain_strict = [d for d, l in st.items() if re.search(r" - 200( - text/plain\s*$|$)", l) or l.startswith("PASS")]
redir_rel = [d for d in plain_strict if re.search(r" - 30[1278]", rel.get(d, ""))]
print(f"\nHelme 2023: strict list records 200 text/plain (pass, or fail only on charset) for {len(plain_strict)} domains; of those, his relaxed list records a redirect for {len(redir_rel)} (e.g. {', '.join(sorted(set(redir_rel) & {'facebook.com','adobe.com','dropbox.com'}))})")
# Strength of each "absent after" case: what the no-file capture was, and whether an archived file exists at all
W2 = json.load(open(os.path.join(H, "data/wayback2_2026-12-11.json")))
kinds = collections.Counter()
for d, x in detail.items():
    if not x["class"].startswith("absent"): continue
    ab = W2[d]["last_absent_before_that"]
    kinds["404/410 capture" if ab[1] in ("404", "410") else "HTML page captured (soft 404)"] += 1
    if not x["first_archived"]: kinds["no archived file at all (today's live file only)"] += 1
print("\nThe 18 'absent after' cases:", dict(kinds))
