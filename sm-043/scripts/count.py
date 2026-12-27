"""SM-043 count: exposure of GA GitHub-hosted Ubuntu runner images to published Ubuntu security fixes
for packages listed in each image's Readme "Installed apt packages" table.

Inputs (read-only): data/apt_tables.json (extract_apt.py), data/srcmap.json (srcmap.py),
data/raw/usn_api/page_*.json (ubuntu.com/security/notices.json), SM-041 out/summary.json + out/rows.csv.
Run with: venv/bin/python -I scripts/count.py   (needs python-debian for dpkg version comparison)
"""
import csv, glob, json, statistics, sys
from collections import defaultdict, Counter
from datetime import datetime, timedelta, timezone
from debian.debian_support import version_compare

B = "/Users/colinwinter/second-measurements/runner/"
S = B + "sm043/"; O = S + "out/"
UTC = timezone.utc
def T(s):
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return (d if d.tzinfo else d.replace(tzinfo=UTC)).astimezone(UTC)  # USN 'published' is naive: taken as UTC (checked vs OSV, README)
A0 = T("2025-01-01T00:00:00Z"); A1 = T("2026-12-23T00:00:00Z")  # SM-041 window; USNs published in [A0, A1)
END = A1  # open exposures measured to the end of the window
RELEASE = {"ubuntu20": "focal", "ubuntu22": "jammy", "ubuntu22-arm64": "jammy", "ubuntu24": "noble", "ubuntu24-arm64": "noble",
           "ubuntu-slim": "noble", "ubuntu26": "resolute", "ubuntu26-arm64": "resolute"}
POCKETS = {"security", "updates"}  # what a non-Pro image can install; esm-*, fips, realtime excluded
DROP_REVERTS = "--drop-reverts" in sys.argv

s41 = json.load(open(B + "sm041/out/summary.json"))
GA = {k: (T(v["start"] + "T00:00:00Z"), T(v["end"] + "T00:00:00Z") if v["end"] else None) for k, v in s41["ga_windows"].items() if k in RELEASE}
srcmap = json.load(open(S + "data/srcmap.json"))

# ---- image timelines
tl = defaultdict(list)
for x in json.load(open(S + "data/apt_tables.json")):
    if DROP_REVERTS and x["reverted"]: continue
    tl[x["image"]].append((T(x["deploy"]), x["version"], x["packages"], x["reverted"]))
for k in tl: tl[k].sort(key=lambda e: e[0])

def live_at(img, t):  # last deployed version at or before t
    cur = None
    for e in tl[img]:
        if e[0] <= t: cur = e
        else: break
    return cur

# ---- SM-041 gaps (deploy clock, GA), headline convention (reverts counted)
gaps = defaultdict(list)
for r in csv.DictReader(open(B + "sm041/out/rows.csv")):
    if r["series"] == "deploy_finish_readme" and r["scope"] == "ga" and r["image"] in RELEASE:
        a = T(r["from_time"]); b = T(r["to_time"]) if r["to_time"] else END
        gaps[r["image"]].append((a, b, float(r["gap_days"]), r["from_version"], r["to_version"], r["comment_freeze"]))

def overlap(img, a, b, min_gap=14.0):
    """days of [a,b) inside SM-041 gaps longer than min_gap; plus the gaps touched"""
    tot = 0.0; hit = []
    for g in gaps[img]:
        if g[2] <= min_gap: continue
        lo, hi = max(a, g[0]), min(b, g[1])
        if hi > lo: tot += (hi - lo).total_seconds() / 86400; hit.append(f"{g[3]}->{g[4] or 'open'} ({g[2]}d)")
    return tot, hit

# ---- USNs
usns = {}
for f in sorted(glob.glob(S + "data/raw/usn_api/page_*.json")):
    for n in json.load(open(f)).get("notices", []):
        usns[n["id"]] = n

def fixes(n, rel):
    """binary name -> version, source name -> version, for security/updates pockets of `rel`"""
    b, s = {}, {}
    for e in n.get("release_packages", {}).get(rel, []):
        if e.get("is_source") or e.get("pocket") not in POCKETS: continue
        b[e["name"]] = e["version"]
        src = (e.get("source_link") or "").rstrip("/").rsplit("/", 1)[-1]
        if src:
            if src in s and s[src] != e["version"]: s[src] = None  # mixed binary versions: do not use the source shortcut
            else: s.setdefault(src, e["version"])
    for e in n.get("release_packages", {}).get(rel, []):  # true source version, when the notice gives one
        if e.get("is_source") and e["name"] in s: s[e["name"]] = e["version"]
    return b, s

rows = []; unmatched = Counter(); per_usn_rel = Counter()
for uid, n in usns.items():
    pub = T(n["published"])
    for img, rel in RELEASE.items():
        ga0, ga1 = GA[img]
        if not (A0 <= pub < A1) or pub < ga0 or (ga1 and pub >= ga1): continue
        b, s = fixes(n, rel)
        if not b: continue
        cur = live_at(img, pub)
        if img == "ubuntu-slim" and (not cur or cur[0] < GA[img][0]):
            # Coordinator ruling 26 Dec (after fact-check F5): slim is GA from 29 Jul (SM-041), but nothing shows what slim served
            # before its first Readme deploy-finish on 4 Aug (20260728.2; #14413 shows untracked deployments). A slim notice
            # published before then is counted against 20260728.2, with its clock starting at that deploy (4 Aug), the first
            # moment we can show the deployed image lacked the fix. Affects USN-8625-1 only.
            cur = next((e for e in tl[img] if e[0] >= GA[img][0]), None)
            if cur and cur[0] > pub and pub < GA[img][0]: cur = None
        if not cur: continue
        for P, ver_pub in cur[2].items():
            m = srcmap[rel].get(P)
            if not m: continue
            src = m["source"]; prov = m.get("provider")
            if P in b: fixed, how = b[P], "binary"
            elif prov and prov in b: fixed, how = b[prov], f"provider {prov}"
            elif src in s:
                if m["binver_differs_from_source"] or s[src] is None:
                    unmatched[(rel, P, src)] += 1; continue
                fixed, how = s[src], f"source {src}"
            else: continue
            # exposure
            if version_compare(ver_pub, fixed) >= 0:
                fix_e, end, state = cur, pub, "already_fixed"
            else:
                fix_e = None; state = "open"; end = None
                for e in tl[img]:
                    if e[0] <= pub: continue
                    if ga1 and e[0] >= ga1: break
                    if e[0] >= END: break
                    if P not in e[2]: fix_e, end, state = e, e[0], "package_removed"; break
                    if version_compare(e[2][P], fixed) >= 0: fix_e, end, state = e, e[0], "fixed"; break
                if state == "open":
                    if ga1 and ga1 < END: end, state = ga1, "ga_ended_unfixed"
                    else: end = END
            start = max(pub, cur[0]) if img == "ubuntu-slim" else pub  # slim: no clock before its first tracked deploy (see above)
            days = (end - start).total_seconds() / 86400
            sens = max(0.0, (end - max(start, pub + timedelta(days=7))).total_seconds() / 86400) if state != "already_fixed" else 0.0
            ov, hit = overlap(img, start, end) if days > 0 else (0.0, [])
            t_ = n["title"].lower(); kind = "regression" if "regression" in t_ else "vulnerability" if "vulnerab" in t_ else "other"
            bd = lambda e: datetime.strptime(e[1].split(".")[0], "%Y%m%d").replace(tzinfo=UTC)  # build date from version prefix
            fb = next((e for e in tl[img] if bd(e).date() > pub.date() and (not ga1 or e[0] < ga1) and e[0] < END), None)
            fbfix = (int(P in fb[2] and version_compare(fb[2][P], fixed) >= 0) if fb else "")
            d_build = round((bd(fix_e) - pub).total_seconds() / 86400, 2) if state == "fixed" else ""
            d_dep = round((fix_e[0] - bd(fix_e)).total_seconds() / 86400, 2) if state == "fixed" else ""
            rows.append(dict(image=img, release=rel, usn=uid, usn_kind=kind, usn_title=n["title"], cves=" ".join(n.get("cves_ids") or []), package=P, source=src, match=how,
                             fixed_version=fixed, usn_published=pub.isoformat(), image_version_at_publication=cur[1],
                             version_in_image_at_publication=ver_pub, fixed_in_image_version=fix_e[1] if fix_e and state != "already_fixed" else "",
                             fixed_in_version_reverted=fix_e[3] if fix_e and state != "already_fixed" else "",
                             fixed_in_deploy_time=end.isoformat() if state in ("fixed", "package_removed") else "",
                             state=state, exposure_days=round(days, 2), exposure_after_7d_grace=round(sens, 2),
                             days_inside_sm041_gaps_gt14=round(ov, 2), overlaps_sm041_gap_gt14=int(ov > 0), sm041_gaps_touched="; ".join(hit),
                             fixing_build_date=bd(fix_e).date().isoformat() if state == "fixed" else "", days_usn_to_fixing_build=d_build,
                             days_fixing_build_to_deploy=d_dep, first_build_after_usn=fb[1] if fb else "", first_build_after_usn_had_fix=fbfix, clock_start=start.isoformat()))

# ---- pairs: (image, USN): exposure = until every matched package is fixed (max over packages)
pairs = {}
for r in rows:
    k = (r["image"], r["usn"])
    if k not in pairs or r["exposure_days"] > pairs[k]["exposure_days"]: pairs[k] = r
P = list(pairs.values())
ex = sorted(p["exposure_days"] for p in P)
def q(xs, f): return round(statistics.quantiles(xs, n=100)[f - 1], 2) if len(xs) > 1 else None
def dist(xs):
    xs = sorted(xs)
    return {"n": len(xs), "zero": sum(1 for x in xs if x == 0), "median": round(statistics.median(xs), 2) if xs else None,
            "p25": q(xs, 25), "p75": q(xs, 75), "p90": q(xs, 90), "max": max(xs) if xs else None,
            "gt7": sum(1 for x in xs if x > 7), "gt14": sum(1 for x in xs if x > 14), "gt28": sum(1 for x in xs if x > 28),
            "mean": round(statistics.mean(xs), 2) if xs else None}
def block(P, rows_):
    ex = sorted(p["exposure_days"] for p in P)
    out = {"rows_image_usn_package": len(rows_), "pairs_image_usn": len(P), "usns_touching_listed_packages": len({p["usn"] for p in P}),
           "states": dict(Counter(p["state"] for p in P)),
           "exposure_days_all_pairs": dist(ex),
           "share_pairs_within_7d": round(sum(1 for x in ex if x <= 7) / len(ex), 3) if ex else None,
           "exposure_after_7d_grace_all_pairs": dist([p["exposure_after_7d_grace"] for p in P]),
           "pair_days_total": round(sum(ex), 1),
           "pair_days_inside_sm041_gaps_gt14": round(sum(p["days_inside_sm041_gaps_gt14"] for p in P), 1)}
    for th in (7, 14, 28):
        L = [p for p in P if p["exposure_days"] > th]
        out[f"exposures_gt{th}d_overlapping_sm041_gap_gt14"] = {"total": len(L), "overlap": sum(p["overlaps_sm041_gap_gt14"] for p in L),
                                                                "no_overlap_normal_cadence": sum(1 - p["overlaps_sm041_gap_gt14"] for p in L)}
    F = [p for p in P if p["state"] == "fixed"]
    out["decomposition_fixed_pairs"] = {"n": len(F), "days_usn_to_fixing_build": dist([p["days_usn_to_fixing_build"] for p in F]),
        "days_fixing_build_to_deploy": dist([p["days_fixing_build_to_deploy"] for p in F]),
        "first_build_after_usn_had_fix": dict(Counter(str(p["first_build_after_usn_had_fix"]) for p in P))}
    out["by_image"] = {img: dict(dist([p["exposure_days"] for p in P if p["image"] == img]), usns=len({p["usn"] for p in P if p["image"] == img}))
                       for img in RELEASE if any(p["image"] == img for p in P)}
    out["by_package_rows"] = dict(Counter(r["package"] for r in rows_).most_common())
    K = ("image", "usn", "usn_title", "package", "cves", "fixed_version", "usn_published", "version_in_image_at_publication", "fixed_in_image_version", "fixed_in_deploy_time", "exposure_days", "state", "sm041_gaps_touched")
    out["open_at_window_end"] = [dict((k, p[k]) for k in K) for p in sorted(P, key=lambda p: -p["exposure_days"]) if p["state"] == "open"]
    out["longest_any"] = [dict((k, p[k]) for k in K) for p in sorted(P, key=lambda p: -p["exposure_days"])][:10]
    return out
VULN = [p for p in P if p["usn_kind"] == "vulnerability"]
summary = {"generated": datetime.now(UTC).isoformat(timespec="seconds"), "variant": "reverts dropped" if DROP_REVERTS else "headline (reverted rollouts counted as deployed, SM-041 convention)",
           "usn_window": "published 2025-01-01T00:00Z .. 2026-12-23T00:00Z, within each image's SM-041 GA window; open exposures measured to 2026-12-23T00:00Z",
           "usns_downloaded": len(usns), "usns_in_window": sum(1 for n in usns.values() if A0 <= T(n["published"]) < A1),
           "pair_rule": "(image, USN) exposure = until every matched listed package in that image is at or above the fixed version (max over packages)",
           "HEADLINE_vulnerability_notices": block(VULN, [r for r in rows if r["usn_kind"] == "vulnerability"]),
           "all_notices_incl_regression_and_ca_updates": block(P, rows),
           "usn_kinds_pairs": dict(Counter(p["usn_kind"] for p in P))}
summary["unmatched_source_only_binver_differs"] = [list(k) + [v] for k, v in unmatched.items()]
suffix = "_reverts_dropped" if DROP_REVERTS else ""
json.dump(summary, open(O + f"summary{suffix}.json", "w"), indent=1)
with open(O + f"rows{suffix}.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader()
    for r in sorted(rows, key=lambda r: (r["image"], r["usn_published"], r["package"])): w.writerow(r)
h = summary["HEADLINE_vulnerability_notices"]
print(json.dumps({k: v for k, v in h.items() if k not in ("by_package_rows", "open_at_window_end", "longest_any", "by_image")}, indent=1))

# ---- freeze test (headline run only). Freeze = the deploy gap per image around a dated freeze; start is not stated by GitHub,
# so the freeze is taken to run from each image's last deploy before it. All downloaded USNs are used (not window-limited).
if not DROP_REVERTS:
    RETRIEVED = T(open(S + "data/raw/usn_api/RETRIEVED_AT.txt").read().split()[0])
    FREEZES = {"year-end 2024 (#11259 comment)": ("2024-12-20", "2025-01-06"),
               "Christmas 2025 (SM-041 christmas_2025: no versions weeks of 22 + 29 Dec)": ("2025-12-22", "2026-01-04"),
               "June 2026 (#14104 comment, freeze before 8 Jun)": ("2026-06-01", "2026-06-08"),
               "Christmas 2026 (#15589 comment 25 Dec: freeze until 3 Jan, CVE exception)": ("2026-12-24", "2027-01-03")}
    def first_after(img, t):
        for e in tl[img]:
            if e[0] > t: return e
    ft = {}
    for name, (d0, d1) in FREEZES.items():
        f0 = T(d0 + "T00:00:00Z"); f1 = T(d1 + "T00:00:00Z")
        res = {}
        for img, rel in RELEASE.items():
            ga0, ga1 = GA[img]
            if f1 <= ga0 - timedelta(days=30) or (ga1 and f0 >= ga1): continue
            last = live_at(img, f0)
            if not last: continue
            nxt = first_after(img, last[0])
            g_end = nxt[0] if nxt else RETRIEVED
            items = []
            for uid, n in usns.items():
                pub = T(n["published"])
                if not (last[0] < pub < g_end): continue
                b, s_ = fixes(n, rel)
                for P, ver in last[2].items():
                    m = srcmap[rel].get(P)
                    if not m: continue
                    prov = m.get("provider")
                    fx = b.get(P) or (b.get(prov) if prov else None) or (s_.get(m["source"]) if not m["binver_differs_from_source"] else None)
                    if not fx or version_compare(ver, fx) >= 0: continue
                    items.append(dict(usn=uid, published=pub.isoformat(), package=P, fixed_version=fx, image_version=ver,
                                      cves=" ".join(n.get("cves_ids") or []), title=n["title"],
                                      fixed_by_next_deploy=(int(version_compare(nxt[2].get(P, "0"), fx) >= 0) if nxt else None)))
            res[img] = dict(last_deploy=last[0].isoformat(), last_version=last[1], next_deploy=nxt[0].isoformat() if nxt else None,
                            next_version=nxt[1] if nxt else None, gap_days=round((g_end - last[0]).total_seconds() / 86400, 2),
                            usns=sorted({i["usn"] for i in items}), items=items)
        ft[name] = dict(window=[d0, d1], images=res)
    ft["_note"] = ("No image version is deployed inside a gap by construction; the test is whether USNs for listed packages were published "
                   "inside the gap (the stated CVE exception would have produced a deploy). Last deploy before freeze stands in for its start. "
                   f"Current freeze measured to USN retrieval time {RETRIEVED.isoformat()}; runner-images commits/releases checked via GitHub API.")
    json.dump(ft, open(O + "freeze_test.json", "w"), indent=1)
    for name, v in ft.items():
        if name.startswith("_"): continue
        print(name, {img: (r["last_version"], r["gap_days"], len(r["usns"])) for img, r in v["images"].items()})
