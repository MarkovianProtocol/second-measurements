"""SM-043 finish (26 Dec 2026): adds to out/summary.json the figures the skeptic gate (M1-M6) and the
blind-recount reconciliation asked for. Reads only files already in sm043/ and sm041/; count.py output is untouched.

  - FIXLAG_headline: >14 d lead, pairs + notices, per-USN view (deploy-finish clock)
  - FLOOR_github_favourable: rollout-start clock (release published), the gate's floor table
  - HIGH_CRITICAL: subset of USNs carrying an Ubuntu high/critical CVE (priority lists in data/raw/ubuntu_priority_lists/)
  - STATUS_2026_12_26: per open GA image, every vulnerability USN whose fix is not in its last deployed Readme,
    with Ubuntu priority and CVSS 3 per CVE that applies to the image's release (data/raw/ubuntu_cve/)
  - FREEZE_HISTORY: earlier freezes restated per M5
Run: venv/bin/python -I scripts/finish.py
"""
import csv, glob, json, os, statistics
from collections import defaultdict
from datetime import datetime, timezone
from debian.debian_support import version_compare

B = "/Users/colinwinter/second-measurements/runner/"; S = B + "sm043/"; O = S + "out/"
UTC = timezone.utc
def T(s):
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return (d if d.tzinfo else d.replace(tzinfo=UTC)).astimezone(UTC)
def days(a, b): return (b - a).total_seconds() / 86400
ASOF = T("2026-12-26T17:40:00Z")  # GitHub API check: no Ubuntu release or Readme update after 18 Dec
REL = {"ubuntu24": "noble", "ubuntu24-arm64": "noble", "ubuntu-slim": "noble", "ubuntu26": "resolute", "ubuntu26-arm64": "resolute"}
RANK = {"negligible": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}

rows = [r for r in csv.DictReader(open(O + "rows.csv")) if r["usn_kind"] == "vulnerability"]
for r in rows: r["ex"] = float(r["exposure_days"])
def pairs(rs, val):
    P = {}
    for r in rs:
        k = (r["image"], r["usn"])
        if k not in P or val(r) > val(P[k]): P[k] = r
    return P
def dist(xs):
    xs = sorted(xs)
    return {"n": len(xs), "median": round(statistics.median(xs), 2), "gt7": sum(x > 7 for x in xs), "gt10": sum(x > 10 for x in xs),
            "gt14": sum(x > 14 for x in xs), "gt17": sum(x > 17 for x in xs), "gt28": sum(x > 28 for x in xs), "max": round(xs[-1], 2)}

# ---------- headline, M1/M2
P = pairs(rows, lambda r: r["ex"])
gt14 = [p for p in P.values() if p["ex"] > 14]
best_usn = defaultdict(list); best_rel = defaultdict(list)
for p in P.values(): best_usn[p["usn"]].append(p["ex"]); best_rel[(p["release"], p["usn"])].append(p["ex"])
FIX = {
    "clock": "USN publication -> deploy-finish (Readme commit) of the first image version carrying the fix",
    "pairs": dist([p["ex"] for p in P.values()]),
    "usns": len(best_usn),
    "pairs_gt14_inside_sm041_gaps_gt14": sum(int(p["overlaps_sm041_gap_gt14"]) for p in gt14),
    "pairs_gt17_inside_sm041_gaps_gt14": sum(int(p["overlaps_sm041_gap_gt14"]) for p in P.values() if p["ex"] > 17),
    "pairs_gt17_by_image": {i: sum(p["image"] == i and p["ex"] > 17 for p in P.values()) for i in sorted({p["image"] for p in P.values()})},
    "pairs_gt17_open": sum(p["ex"] > 17 and p["state"] == "open" for p in P.values()),
    "usns_gt17_on_at_least_one_image": len({p["usn"] for p in P.values() if p["ex"] > 17}),
    "usns_gt17_on_every_image_touched": sum(min(v) > 17 for v in best_usn.values()),
    "usns_gt14_on_every_image_touched": sum(min(v) > 14 for v in best_usn.values()),
    "usns_gt14_on_at_least_one_image": sum(max(v) > 14 for v in best_usn.values()),
    "best_image_per_usn": dist([min(v) for v in best_usn.values()]),
    "best_image_per_release_usn": dist([min(v) for v in best_rel.values()]),
    "gt14_pairs_by_image": {i: sum(p["image"] == i for p in gt14) for i in sorted({p["image"] for p in P.values()})},
    "by_image_table": {i: {"pairs": sum(p["image"] == i for p in P.values()),
                           "median": round(statistics.median([p["ex"] for p in P.values() if p["image"] == i]), 2),
                           "gt14": sum(p["image"] == i for p in gt14),
                           "gt14_inside_sm041_gaps_gt14": sum(p["image"] == i and p["overlaps_sm041_gap_gt14"] == "1" for p in gt14),
                           "gt28": sum(p["image"] == i and p["ex"] > 28 for p in P.values()),
                           "open_at_2026_12_23": sum(p["image"] == i and p["state"] == "open" for p in P.values())}
                       for i in ("ubuntu20", "ubuntu22", "ubuntu22-arm64", "ubuntu24", "ubuntu24-arm64", "ubuntu-slim", "ubuntu26", "ubuntu26-arm64")},
    "gt14_pairs_by_state": {s: sum(p["state"] == s for p in gt14) for s in ("fixed", "open", "ga_ended_unfixed")},
    "gt14_pairs_by_year": {y: sum(p["usn_published"][:4] == y for p in gt14) for y in ("2025", "2026")},
    "gt14_usns": sorted({p["usn"] for p in gt14}),
    "longest_outside_slim": sorted({f'{p["image"]} {p["usn"]} {p["usn_title"]} {p["usn_published"][:10]} -> {p["fixed_in_deploy_time"][:10]} {p["ex"]}'
                                    for p in P.values() if p["image"] != "ubuntu-slim" and p["ex"] == max(q["ex"] for q in P.values() if q["image"] != "ubuntu-slim")}),
    "longest_five": [f'{p["image"]} {p["usn"]} {p["usn_title"]} {p["package"]} {p["usn_published"][:10]} -> {p["fixed_in_deploy_time"][:10]} {p["ex"]}'
                     for p in sorted(P.values(), key=lambda p: -p["ex"])[:5]],
}

# ---------- GitHub-favourable floor (rollout-start clock)
M = {(r["image"], r["version"]): r for r in csv.DictReader(open(B + "sm041/out/match.csv"))}
no_rp = set()
for r in rows:
    if r["state"] == "fixed":
        m = M[(r["image"], r["fixed_in_image_version"])]
        rp = m["release_published"] or m["readme_commit"]
        if not m["release_published"]: no_rp.add(r["image"] + " " + r["fixed_in_image_version"])
        r["fl"] = max(0.0, days(T(r["clock_start"]), T(rp)))  # clock_start = USN publication, or slim first tracked deploy
    else: r["fl"] = r["ex"]
PF = pairs(rows, lambda r: r["fl"])
fu = defaultdict(list); fr = defaultdict(list)
for p in PF.values(): fu[p["usn"]].append(p["fl"]); fr[(p["release"], p["usn"])].append(p["fl"])
fgt14 = [p for p in PF.values() if p["fl"] > 14]; fgt17 = [p for p in PF.values() if p["fl"] > 17]
FLOOR = {
    "choices": ["vulnerability USNs only", "reverted rollouts count as deployed", "clock stops at rollout start (GitHub release published)",
                "images past GA end stop at GA end", "threshold >14 d = GitHub's 'Monday -> Friday next week' (#15589) plus 3-day rollout (README)"],
    "pairs": dist([p["fl"] for p in PF.values()]),
    "pairs_gt14_inside_sm041_gaps_gt14": sum(int(p["overlaps_sm041_gap_gt14"]) for p in fgt14),
    "pairs_gt17_inside_sm041_gaps_gt14": sum(int(p["overlaps_sm041_gap_gt14"]) for p in fgt17),
    "pairs_without_ubuntu_slim": dist([p["fl"] for p in PF.values() if p["image"] != "ubuntu-slim"]),
    "best_image_per_release_usn": dist([min(v) for v in fr.values()]),
    "best_image_per_usn": dist([min(v) for v in fu.values()]),
    "fixing_versions_without_release_used_readme_time": sorted(no_rp),
}

# ---------- high/critical subset (Ubuntu priority lists per source package)
hc = set()
for f in glob.glob(S + "data/raw/ubuntu_priority_lists/*.json"):
    for c in json.load(open(f)).get("cves", []):
        if c.get("priority") in ("high", "critical"): hc.add(c["id"])
hc_usns = sorted({r["usn"] for r in rows if hc & set(r["cves"].split())})
HP = {k: v for k, v in P.items() if k[1] in hc_usns}; HF = {k: v for k, v in PF.items() if k[1] in hc_usns}
hfu = defaultdict(list)
for p in HF.values(): hfu[p["usn"]].append(p["fl"])
HIGH = {"note": "Ubuntu priority lists per source package, newest 100 per list; apt and tar matched by substring: near-complete, not exhaustive",
        "usns": len(hc_usns), "pairs": len(HP), "headline": dist([p["ex"] for p in HP.values()]), "floor": dist([p["fl"] for p in HF.values()]),
        "floor_usns_gt14_on_every_image": sum(min(v) > 14 for v in hfu.values()),
        "floor_pairs_gt14": sorted(f'{p["image"]} {p["usn"]} {p["package"]} {round(p["fl"],2)} {p["state"]}' for p in HF.values() if p["fl"] > 14)}

# ---------- status at 26 Dec: every vulnerability USN not in each open GA image
usns = {}
for f in glob.glob(S + "data/raw/usn_api/page_*.json"):
    for n in json.load(open(f)).get("notices", []): usns[n["id"]] = n
cve = {}
for f in glob.glob(S + "data/raw/ubuntu_cve/CVE-*.json"):
    try: cve[os.path.basename(f)[:-5]] = json.load(open(f))
    except Exception: pass
last = {}
for x in json.load(open(S + "data/apt_tables.json")):
    if x["image"] in REL and (x["image"] not in last or T(x["deploy"]) > T(last[x["image"]]["deploy"])): last[x["image"]] = x
def applies(rec, rel, have=None):
    """CVE still applies to an image on `rel` whose listed version is `have`: Ubuntu marks it affecting the release, and
    if it is 'released' the image's version is below the version it was released in (fact-check F1: curl CVE-2026-8926
    was fixed on resolute in June by USN-8487-1)."""
    st = [s for p in rec.get("packages", []) for s in p.get("statuses", []) if s.get("release_codename") == rel]
    for s_ in st:
        if s_.get("status") in ("not-affected", "DNE"): continue
        fx = (s_.get("description") or "").strip()
        if s_.get("status") == "released" and have and fx and version_compare(have, fx) >= 0: continue
        return True
    return False
PROV = {"libcurl4": "libcurl4t64", "libgtk-3-0": "libgtk-3-0t64", "netcat": "netcat-openbsd"}
STATUS = {"as_of": ASOF.isoformat(), "images": {}, "usns": {}}
HAVE = {}
for img, rel in REL.items():
    x = last[img]; out = []
    for uid, n in usns.items():
        t_ = n["title"].lower()
        if "regression" in t_ or "vulnerab" not in t_: continue
        pub = T(n["published"])
        if pub > ASOF: continue
        bins = {e["name"]: e["version"] for e in n.get("release_packages", {}).get(rel, []) if not e.get("is_source") and e.get("pocket") in ("security", "updates")}
        pk = [(P_, v, bins.get(P_) or bins.get(PROV.get(P_, ""))) for P_, v in x["packages"].items()]
        pk = [(a, v, f) for a, v, f in pk if f and version_compare(v, f) < 0]
        if pk: out.append((pub, uid, sorted({a for a, _, _ in pk})))
    out.sort()
    STATUS["images"][img] = {"last_deploy": x["deploy"], "last_version": x["version"],
                             "unshipped": [{"usn": u, "published": p.isoformat(), "packages": pk, "days_without_fix_at_asof": round(days(p, ASOF), 2),
                                            "published_after_last_deploy": p > T(x["deploy"])} for p, u, pk in out]}
    for p, u, pkl in out:
        hv = min((x["packages"][q] for q in pkl), key=__import__("functools").cmp_to_key(version_compare))
        HAVE.setdefault(u, {}).setdefault(rel, []).append(hv)
        if u in STATUS["usns"]: STATUS["usns"][u]["images"].append(img); continue
        ids = usns[u].get("cves_ids") or []; per = {}
        for c in ids:
            rec = cve.get(c)
            if not rec: per[c] = {"retrieved": False}; continue
            sc = rec.get("cvss3")
            per[c] = {"retrieved": True, "priority": rec.get("priority"), "cvss3": sc, "rec": rec}
        def summ(rel_, per=per):
            ok = [v for v in per.values() if v.get("retrieved") and v.get(f"applies_{rel_}")]
            return {"cves_applying": len(ok), "max_priority": max((v["priority"] for v in ok), key=lambda q: RANK.get(q, -1)) if ok else None,
                    "max_cvss3": max((v["cvss3"] for v in ok if v["cvss3"] is not None), default=None)}
        STATUS["usns"][u] = {"title": usns[u]["title"], "published": p.isoformat(), "cves": len(ids), "cves_retrieved": sum(v.get("retrieved", False) for v in per.values()),
                             "per_cve": per, "images": [img], "_summ": summ}
# per release, using the oldest listed version among the images missing the notice on that release
for u, v in STATUS["usns"].items():
    for c, pc in v["per_cve"].items():
        rec = pc.pop("rec", None)
        if rec is None: continue
        for rel in ("noble", "resolute"):
            hv = HAVE[u].get(rel)
            pc[f"applies_{rel}"] = applies(rec, rel, min(hv, key=__import__("functools").cmp_to_key(version_compare))) if hv else None
    summ = v.pop("_summ")
    v["noble"] = summ("noble") if "noble" in HAVE[u] else None
    v["resolute"] = summ("resolute") if "resolute" in HAVE[u] else None
all5 = set(REL)
STATUS["unshipped_in_all_open_images"] = sorted(u for u, v in STATUS["usns"].items() if set(v["images"]) == all5)
STATUS["unshipped_in_all_noble_images"] = sorted(u for u, v in STATUS["usns"].items() if {"ubuntu24", "ubuntu24-arm64", "ubuntu-slim"} <= set(v["images"]))
STATUS["ubuntu24_only"] = sorted(u for u, v in STATUS["usns"].items() if v["images"] == ["ubuntu24"])
STATUS["ubuntu_high_or_critical_unshipped"] = sorted(f'{u} on {",".join(v["images"])}' for u, v in STATUS["usns"].items()
                                                     if max(RANK.get((v[r] or {}).get("max_priority"), -1) for r in ("noble", "resolute")) >= 3)
# the ubuntu24 lead case: glibc USN-9730-1, D-Bus USN-9728-1
lead = {}
for u in ("USN-9730-1", "USN-9728-1"):
    others = {r["image"]: r["fixed_in_deploy_time"] for r in rows if r["usn"] == u and r["state"] == "fixed"}
    lead[u] = {"published": T(usns[u]["published"]).isoformat(), "ubuntu24_days_without_fix_at_asof": round(days(T(usns[u]["published"]), ASOF), 2),
               "ubuntu24_days_if_rollout_starts_2027_01_04T00Z": round(days(T(usns[u]["published"]), T("2027-01-04T00:00:00Z")), 2),
               "other_images_fix_deployed": others,
               "other_images_days": {k: round(days(T(usns[u]["published"]), T(v)), 2) for k, v in others.items()}}
STATUS["ubuntu24_lead_case"] = lead

FREEZE_HISTORY = {
    "June 2026 (#14104)": "12 Jun deploys were built 20260607. systemd USN-8402-1 (8 Jun), rsync regression USN-8349-2 (8 Jun) and OpenSSL USN-8414-1 (9 Jun) were published after that build was cut, so no build in that deploy could carry them. XZ USN-8362-1 (2 Jun) was carried. inetutils/telnet USN-8387-1 (4 Jun, ubuntu24 and ubuntu24-arm64) is the only notice published before the build and not carried; it shipped 19 Jun, 14.6 d.",
    "Christmas 2025": "GnuPG USN-7946-1 (8 Jan 2026) was published after build 20260105 was cut. Not a miss.",
    "Year-end 2024 (#11259)": "No USN for listed packages fell in the gap.",
    "note": "Neither earlier freeze had a stated CVE exception (#14104 says only 'due to deployment freeze').",
}

s = json.load(open(O + "summary.json"))
s["FIXLAG_headline_M1_M2"] = FIX
s["FLOOR_github_favourable"] = FLOOR
s["HIGH_CRITICAL_subset"] = HIGH
s["STATUS_2026_12_26"] = STATUS
s["FREEZE_HISTORY_M5"] = FREEZE_HISTORY
s["PAGE_CONSTANTS"] = {
    "source_note": "figures on body.html that come from other files, copied here so every page number is in summary.json",
    "readme_apt_table_size_range": "69-93 packages per image version (README K1; data/apt_tables.json)",
    "ubuntu_slim_gap": "20260728.2 deployed 4 Aug 2026 -> 20260922.6 deployed 23 Sep 2026, 49.98 d (SM-041 rows.csv; #14633)",
    "github_definition_ceiling_deploy_finish_clock_days": "about 16: up to ~11 d between deploys (#15589 'Monday ... Friday next week') + median 4.58 d from build to deploy-finish (HEADLINE decomposition); fact-check F3",
    "unattended_upgrades_source": "images/ubuntu/scripts/build/configure-apt.sh lines 70-71 'apt-get purge unattended-upgrades' at ea8eb228; images/ubuntu-slim/scripts/build/configure-apt.sh has no such step (fact-check F4)",
    "slim_first_tracked_deploy": "GA from 2026-07-29 (SM-041); first tracked deploy 2026-08-04T17:44Z (20260728.2). No slim clock starts before it: USN-8625-1 (published 2026-07-30) runs from 2026-08-04 (coordinator ruling after fact-check F5)",
    "ga_ended_unfixed_pairs": "5: ubuntu20 USN-7241-1; ubuntu22 + ubuntu22-arm64 USN-8737-1 and USN-8775-1",
    "june_2026_inetutils_USN-8387-1": "ubuntu24 + ubuntu24-arm64: first build after notice 20260607 lacked fix; shipped 2026-06-19, 14.6 d (rows.csv)",
    "recount": {"rows": 415, "rows_gt14": 90, "pairs_after_collapse": 345, "pairs_gt14_after_collapse": 70, "after_all_adjustments": {"pairs": 353, "median": 9.73, "gt7": 296, "gt14": 73, "gt28": 5}, "max_pair_difference_days": 0.02, "fixed_at_pub_rows_due_to_escape": 5},
    "gate_rederived_rows": {"n": 23, "random": 18, "longest": 5, "tolerance_days": 0.01},
    "reverts_dropped": {k: json.load(open(O + "summary_reverts_dropped.json"))["HEADLINE_vulnerability_notices"]["exposure_days_all_pairs"][k] for k in ("median", "gt14", "gt28")},
    "cve_records": {"distinct_needed": 102, "retrieved": 101, "missing": ["CVE-2026-41256 (USN-9292-1, jq)"]},
}
s["RECONCILE_recount"] = "see RECONCILE.md; recount reproduces 353 pairs, median 9.73, >7 296, >14 73, >28 5 exactly after five stated adjustments"
s["finish_generated"] = datetime.now(UTC).isoformat(timespec="seconds")
json.dump(s, open(O + "summary.json", "w"), indent=1)
print(json.dumps({k: s[k] for k in ("FIXLAG_headline_M1_M2", "FLOOR_github_favourable", "HIGH_CRITICAL_subset")}, indent=1))
st = {k: v for k, v in STATUS.items() if k != "usns"}
print(json.dumps(st, indent=1))
for u, v in sorted(STATUS["usns"].items(), key=lambda kv: kv[1]["published"]):
    print(u, v["title"], v["published"][:16], "cves", v["cves"], "got", v["cves_retrieved"], "noble", v["noble"], "resolute", v["resolute"], v["images"])
