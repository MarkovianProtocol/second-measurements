"""SM-041: does actions/runner-images keep "Images are updated on a weekly cadence"?

Inputs (data/):
  runner-images.git  bare (blobless) clone. The deployment-finished clock is read from the
                     CONTENT of each per-image Readme: the first commit on main (first-parent,
                     merges diffed against their first parent) whose diff adds a new
                     "- Image Version: <v>" line. Commit titles are not used. The extracted
                     diff lines are cached in data/readme_version_lines.txt; if the clone is
                     missing, the cache is used.
  releases.tsv       gh api releases (tag, created, published, prerelease, draft, url, name, sha).
Outputs (out/): summary.json (incl. headline), rows.csv (one row per gap), image_weeks.csv,
match.csv, SHA256SUMS.
Run: python3 -I scripts/measure.py <sm041 dir>

Gate changes 24 Dec 2026 (GATE_skeptic_2026-12-24.md, runner_recount/RECOUNT.md):
 - Readme versions parsed from file content, so the 13 Aug 2025 macOS commits titled
   "macOS 14 (20250811) Image Update (#12742)" etc. and revert 5f2526f9 are handled.
 - Reverted Readme versions COUNT as deployed (they were served: #11697, #13190);
   "reverts dropped" is a sensitivity series.
 - Release clock includes prereleases whose version reached a Readme; an all-prereleases
   variant is reported.
 - Lopsided 10-day row replaced by stale image-days >10 d and gaps >10 d on both clocks.
 - GitHub-favourable floor computed here; open gaps marked in rows.csv and counted apart.
"""
import csv, json, os, re, subprocess, sys, hashlib
from collections import defaultdict
from datetime import datetime, timedelta, timezone

BASE = sys.argv[1]
D = BASE + "/data/"; O = BASE + "/out/"
UTC = timezone.utc
def T(s): return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(UTC)
def day(s): return datetime.fromisoformat(s).replace(tzinfo=UTC)
A0 = day("2025-01-01"); A1 = day("2026-12-24")   # analysis = 1 Jan 2025 .. 23 Dec 2026 inclusive
NOW = day("2026-12-24T12:00:00")
REPO = "https://github.com/actions/runner-images"
FAR = day("2100-01-01")

# GA windows per image tag. Rule: a tag is GA while it backs a GA label in the README image
# table (README history) and is not in an announced deprecation window. Sources in README.md.
GA = {
 "ubuntu20":           ("2025-01-01", "2025-02-01", "#11101 deprecation begins 2025-02-01"),
 "ubuntu22":           ("2025-01-01", "2026-09-17", "#14254 deprecation begins 2026-09-17"),
 "ubuntu24":           ("2025-01-01", None, ""),
 "ubuntu26":           ("2026-09-17", None, "#14747 GA 2026-09-17 (preview from 2026-06-11)"),
 "ubuntu22-arm64":     ("2026-06-03", "2026-09-17", "first in-repo release after #14100 migration; #14254"),
 "ubuntu24-arm64":     ("2026-06-03", None, "first in-repo release after #14100 migration"),
 "ubuntu26-arm64":     ("2026-09-17", None, "#14747"),
 "ubuntu-slim":        ("2026-07-29", None, "GA per README from 2026-05-26 (55441172), but #14413 shows untracked deployments (20260629.59.1 served, no release/readme) before 2026-07-29; start at first tracked release"),
 "win19":              ("2025-01-01", "2025-06-01", "#12045 deprecation begins 2025-06-01"),
 "win22":              ("2025-01-01", None, ""),
 "win25":              ("2025-04-08", "2026-06-08", "#11742 GA; #14017 windows-2025 label moved to VS2026 image from 2026-06-08 (#14461: 'deprecated VS 2022 image')"),
 "win25-vs2026":       ("2026-05-07", None, "#14016 GA; backs windows-latest/windows-2025 per README"),
 "win11-arm64":        ("2026-04-22", "2026-09-21", "first in-repo release; #14602 label move begins 2026-09-21"),
 "win11-vs2026-arm64": ("2026-08-19", None, "#14592 GA; backs windows-11-arm per README"),
 "macos-13":           ("2025-01-01", "2025-09-22", "#13046"),
 "macos-13-arm64":     ("2025-01-01", "2025-09-22", "#13046"),
 "macos-14":           ("2025-01-01", "2026-07-06", "#13518 deprecation began 2026-07-06"),
 "macos-14-arm64":     ("2025-01-01", "2026-07-06", "#13518"),
 "macos-15":           ("2025-04-10", None, "#11486 GA (Intel; macos-15-intel label #13045)"),
 "macos-15-arm64":     ("2025-04-10", None, "#11486 GA"),
 "macos-26":           ("2026-02-26", None, "#13739 GA (Intel; beta from 2026-02-06 #13637)"),
 "macos-26-arm64":     ("2026-02-26", None, "#13739 GA (beta from 2025-09-11 #13008)"),
 "xcode-27-arm64":     ("2026-11-23", None, "#15397 GA (preview from 2026-07-16 #14404)"),
}
BETA_START = {"ubuntu26": "2026-06-11", "ubuntu26-arm64": "2026-06-11", "ubuntu-slim": "2026-01-21",
              "win25": "2025-01-01", "win25-vs2026": "2026-02-10", "win11-vs2026-arm64": "2026-06-11",
              "macos-15": "2025-01-01", "macos-15-arm64": "2025-01-01", "macos-26": "2026-02-10",
              "macos-26-arm64": "2025-09-11", "xcode-27-arm64": "2026-07-16", "xcode-27": "2026-07-15"}
RETIRE = {"ubuntu20": "2025-04-15", "win19": "2025-06-30", "macos-13": "2025-12-04", "macos-13-arm64": "2025-12-04",
          "macos-14": "2026-11-02", "macos-14-arm64": "2026-11-02", "win11-arm64": "2026-11-03", "xcode-27": "2026-07-31"}

# Announced pauses (public notice before or at the start of the gap).
ANNOUNCED = [  # (images regex, start, end, ref)
 (r"ubuntu2[24]-arm64", "2026-05-14", "2026-06-03", "changelog 2026-05-14 / #14100: arm64 images 'won't receive updates' during migration"),
]
# Freezes mentioned only in passing comments (sensitivity, not headline exclusion).
# #11259's comment is from a NONE-association account, not a GitHub statement.
COMMENT_FREEZES = [
 (r".*", "2024-12-20", "2025-01-06", "#11259 year-end deployment freeze (comment, NONE-association account)"),
 (r"macos-.*", "2025-05-17", "2025-05-26", "#12173 deployment freeze week of ~19 May 2025 (comment)"),
 (r".*", "2026-05-30", "2026-06-08", "#14104 deployment freeze before 8 Jun 2026 (comment)"),
]
# Holiday weeks (ISO week start Mondays): Christmas/New Year and US Thanksgiving weeks.
HOLIDAY_MONDAYS = {"2024-12-30", "2025-11-24", "2025-12-22", "2025-12-29", "2026-11-23", "2026-12-21"}
# macOS Intel stall acknowledged after the fact in #15465 (GitHub-favourable floor only).
INTEL_STALL = (r"macos-(15|26)", "2026-08-24", "2026-12-14", "#15465 macOS Intel stall")

def family(img): return "macos" if img.startswith(("macos", "xcode")) else "ubuntu" if img.startswith("ubuntu") else "windows"

def vbase(v):  # readme "20261129.29.1" -> release "20261129.29"
    p = v.split("."); return ".".join(p[:2])
def norm(v):  # "2025.1126.0044" (typo form seen Nov 2025) -> "20251126.0044"
    m = re.fullmatch(r"(\d{4})\.(\d{4})\.(\d+)(\.\d+)?", v)
    return f"{m.group(1)}{m.group(2)}.{m.group(3)}" if m else vbase(v)

# ---------------------------------------------------------------- releases
rel_raw = defaultdict(dict); relurl = {}; PRE = []
for t, c, p, pre, dr, url, name, tc in csv.reader(open(D + "releases.tsv"), delimiter="\t"):
    img, ver = t.split("/", 1)
    if dr == "true": continue
    relurl[(img, ver)] = url
    if pre == "true": PRE.append((img, ver, T(p))); continue
    rel_raw[img][ver] = T(p)

# ---------------------------------------------------------------- Readme content
README_TAG = {  # Readme file name -> image tag
 "macos-12-Readme.md": "macos-12", "macos-13-Readme.md": "macos-13", "macos-13-arm64-Readme.md": "macos-13-arm64",
 "macos-14-Readme.md": "macos-14", "macos-14-arm64-Readme.md": "macos-14-arm64", "macos-15-Readme.md": "macos-15",
 "macos-15-arm64-Readme.md": "macos-15-arm64", "macos-26-Readme.md": "macos-26", "macos-26-arm64-Readme.md": "macos-26-arm64",
 "xcode-27-Readme.md": "xcode-27", "xcode-27-arm64-Readme.md": "xcode-27-arm64", "ubuntu-slim-Readme.md": "ubuntu-slim",
 "Ubuntu2004-Readme.md": "ubuntu20", "Ubuntu2204-Readme.md": "ubuntu22", "Ubuntu2204-Arm64-Readme.md": "ubuntu22-arm64",
 "Ubuntu2404-Readme.md": "ubuntu24", "Ubuntu2404-Arm64-Readme.md": "ubuntu24-arm64", "Ubuntu2604-Readme.md": "ubuntu26",
 "Ubuntu2604-Arm64-Readme.md": "ubuntu26-arm64", "Windows2019-Readme.md": "win19", "Windows2022-Readme.md": "win22",
 "Windows2025-Readme.md": "win25", "Windows2025-VS2026-Readme.md": "win25-vs2026",
 "Windows11-Arm64-Readme.md": "win11-arm64", "Windows11-VS2026-Arm64-Readme.md": "win11-vs2026-arm64",
}
CACHE = D + "readme_version_lines.txt"
GITDIR = D + "runner-images.git"
if os.path.isdir(GITDIR):
    g = lambda *a: subprocess.run(["git", "--git-dir", GITDIR, *a], capture_output=True, text=True, check=True).stdout
    paths = sorted({p for p in g("log", "--since=2024-10-01", "--name-only", "--format=", "HEAD", "--", "images/").split()
                    if p.endswith("Readme.md") and os.path.basename(p) in README_TAG})
    raw = g("log", "--first-parent", "-m", "-U0", "-p", "--since=2024-10-01", "--format=@@C %H %cI %s", "HEAD", "--", *paths)
    keep = [l for l in raw.splitlines() if l.startswith(("@@C ", "+++ ")) or re.match(r"[-+]- Image Version:", l)]
    open(CACHE, "w").write("\n".join(keep) + "\n")
lines = open(CACHE).read().splitlines()
commits = []  # chronological: (time, sha, subject, {img: (removed[], added[])})
cur = None; f_img = None
for l in lines:
    if l.startswith("@@C "):
        _, h, ci, *subj = l.split(" ", 3)
        cur = (T(ci), h, subj[0] if subj else "", defaultdict(lambda: ([], []))); commits.append(cur); f_img = None
    elif l.startswith("+++ "):
        f_img = README_TAG.get(os.path.basename(l[4:].strip()))
    else:
        m = re.match(r"([-+])- Image Version:\s*(\S+)", l)
        if m and f_img and cur:
            cur[3][f_img][0 if m.group(1) == "-" else 1].append(norm(m.group(2)))
commits.reverse()
rdm = defaultdict(dict); rdmurl = {}; REVERTED = {}; PLACEHOLDERS = set()  # (img, ver) -> revert commit url
HANDMADE = {"(#13957)"}  # hand-made "Add ... Readme file" PRs, not rollout-finished commits (fact-check 24 Dec: win11-arm64 20260419.19 is still a prerelease)
for t, h, subj, per in commits:
    if any(k in subj for k in HANDMADE): continue
    for img, (rem, add) in per.items():
        for v in add:
            if not re.fullmatch(r"\d{8}\.\d+", v):  # placeholder such as ubuntu-slim "1.0" in its definition commit
                PLACEHOLDERS.add((img, v, h[:8])); continue
            if v not in rdm[img]:
                rdm[img][v] = t; rdmurl[(img, v)] = f"{REPO}/commit/{h}"
            else:  # an already-seen version re-added: every removed newer version was reverted
                for r in rem:
                    if r in rdm[img] and rdm[img][r] > rdm[img][v] and r != v:
                        REVERTED.setdefault((img, r), f"{REPO}/commit/{h}")
rdm_norev = {img: {v: t for v, t in vs.items() if (img, v) not in REVERTED} for img, vs in rdm.items()}
odd_versions = sorted(PLACEHOLDERS)

# Release clock: non-prerelease releases + prereleases whose version reached a Readme.
rel = {img: dict(vs) for img, vs in rel_raw.items()}
pre_reached = []; pre_never = []
for img, ver, p in PRE:
    if ver in rdm.get(img, {}):
        rel.setdefault(img, {})[ver] = p; pre_reached.append((img, ver, p))
    else:
        pre_never.append((img, ver, p))
rel_allpre = {img: dict(vs) for img, vs in rel.items()}
for img, ver, p in pre_never: rel_allpre.setdefault(img, {})[ver] = p
rel = defaultdict(dict, rel); rel_allpre = defaultdict(dict, rel_allpre)

# ---- Kill check (a): deployed versions without a release, and releases without a deployed readme
match = []
for img in sorted(set(rel_allpre) | set(rdm)):
    for ver in sorted(set(rel_allpre[img]) | set(rdm[img])):
        r = rel_allpre[img].get(ver); m_ = rdm[img].get(ver)
        ts = min(x for x in (r, m_) if x)
        if ts < day("2024-12-01"): continue
        match.append(dict(image=img, version=ver, release_published=r.isoformat() if r else "",
                          release_prerelease=int(any(x[0] == img and x[1] == ver for x in PRE)),
                          readme_commit=m_.isoformat() if m_ else "", readme_reverted=int((img, ver) in REVERTED),
                          lag_days=round((m_ - r).total_seconds() / 86400, 2) if r and m_ else "",
                          release_url=relurl.get((img, ver), ""), readme_url=rdmurl.get((img, ver), "")))
with open(O + "match.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(match[0])); w.writeheader(); w.writerows(match)

def in_ranges(img, a, b, ranges):
    hits = []
    for rx, s, e, ref in ranges:
        if re.fullmatch(rx, img) and a < day(e) and b > day(s): hits.append(ref)
    return hits

def analyse(series_name, events, windows):
    gaps = []; weeks = []; stale = []
    for img, (S, E) in sorted(windows.items()):
        ev = sorted(events.get(img, {}).items(), key=lambda kv: kv[1])
        times = [t for _, t in ev]
        before = [x for x in ev if x[1] < S]
        inside = [x for x in ev if S <= x[1] < E]
        seq = ([before[-1]] if before and S == A0 else []) + inside  # leading gap only for images GA before the window
        if not seq: continue
        for (v0, t0), (v1, t1) in zip(seq, seq[1:]):
            gaps.append((img, v0, t0, v1, t1, "closed"))
        v0, t0 = seq[-1]
        if E >= A1: gaps.append((img, v0, t0, "(none yet)", NOW, "open_live"))
        else: gaps.append((img, v0, t0, "(window end)", E, "open_to_window_end"))
        # ISO weeks fully inside [S, min(E, A1))
        wk = S + timedelta(days=(7 - S.weekday()) % 7)
        endw = min(E, A1)
        while wk + timedelta(days=7) <= endw:
            nxt = wk + timedelta(days=7)
            n = sum(1 for t in times if wk <= t < nxt)
            n3 = sum(1 for t in times if wk - timedelta(days=3) <= t < nxt)
            weeks.append(dict(series=series_name, image=img, family=family(img),
                              iso_week=f"{wk.isocalendar()[0]}-W{wk.isocalendar()[1]:02d}",
                              week_start=wk.date().isoformat(), new_versions=n, missed=int(n == 0),
                              missed_with_3day_lookback=int(n3 == 0),
                              holiday=int(wk.date().isoformat() in HOLIDAY_MONDAYS),
                              announced=int(bool(in_ranges(img, wk, nxt, ANNOUNCED))),
                              comment_freeze=int(bool(in_ranges(img, wk, nxt, COMMENT_FREEZES))),
                              intel_stall=int(bool(re.fullmatch(INTEL_STALL[0], img)) and day(INTEL_STALL[1]) <= wk < day(INTEL_STALL[2]))))
            wk = nxt
        # image-days: each UTC midnight in [S, min(E, A1)) with a prior version
        d = S; i = 0
        while d < min(E, A1):
            while i < len(times) and times[i] <= d: i += 1
            if i: stale.append((img, (d - times[i - 1]).total_seconds() / 86400))
            d += timedelta(days=1)
    return gaps, weeks, stale

def windows(kind):
    w = {}
    for img, (s, e, _) in GA.items():
        if kind == "ga":
            w[img] = (max(A0, day(s)), day(e) if e else FAR)
        else:  # all: beta/preview + GA + deprecation window, until retirement
            w[img] = (max(A0, day(BETA_START.get(img, s))), day(RETIRE[img]) if img in RETIRE else FAR)
    if kind == "all":
        w["xcode-27"] = (day(BETA_START["xcode-27"]), day(RETIRE["xcode-27"]))
    return w

L = lambda g: (g[4] - g[2]).total_seconds() / 86400
def pct(a, b): return round(a / b, 3) if b else None
def wsel(weeks, pred): s = [x for x in weeks if pred(x)]; m = sum(x["missed"] for x in s); return {"weeks": len(s), "missed": m, "share": pct(m, len(s))}

def stats(sname, ev, kind):
    gaps, weeks, stale = analyse(sname, ev, windows(kind))
    rg = [g for g in gaps if g[4] > A0 and g[2] < A1]
    def cnt(th, excl=(), kinds=None):
        return sum(1 for g in rg if L(g) > th and (kinds is None or g[5] in kinds)
                   and not any(in_ranges(g[0], g[2], g[4], r) for r in excl))
    W = len(weeks); M = sum(x["missed"] for x in weeks)
    per_img = {}
    for img in sorted({x["image"] for x in weeks}):
        s = [x for x in weeks if x["image"] == img]
        ig = [L(g) for g in rg if g[0] == img]
        per_img[img] = {"weeks": len(s), "missed": sum(x["missed"] for x in s), "gaps_gt7": sum(1 for x in ig if x > 7),
                        "gaps_gt14": sum(1 for x in ig if x > 14), "gaps_gt28": sum(1 for x in ig if x > 28),
                        "max_gap_days": round(max(ig), 1) if ig else None}
    fam = {f: wsel(weeks, lambda x, f=f: x["family"] == f) for f in ("macos", "ubuntu", "windows")}
    s10 = sum(1 for _, a in stale if a > 10)
    open_gt14 = [dict(image=g[0], from_version=g[1], from_time=g[2].isoformat(), kind=g[5], days=round(L(g), 1))
                 for g in rg if g[5] != "closed" and L(g) > 14]
    out = {
        "image_weeks": W, "missed_weeks": M, "missed_share": pct(M, W),
        "gaps_total": len(rg), "gaps_closed": sum(1 for g in rg if g[5] == "closed"),
        "gaps_gt7": cnt(7), "gaps_gt10": cnt(10), "gaps_gt10_share": pct(cnt(10), len(rg)),
        "gaps_gt14": cnt(14), "gaps_gt14_closed": cnt(14, kinds=("closed",)), "gaps_gt14_open": len(open_gt14),
        "gaps_gt14_open_list": open_gt14, "gaps_gt28": cnt(28), "gaps_gt28_closed": cnt(28, kinds=("closed",)),
        "stale_image_days_gt10": {"days": len(stale), "stale": s10, "share": pct(s10, len(stale))},
        "sens_excl_announced": wsel(weeks, lambda x: not x["announced"]),
        "sens_excl_announced_and_comment_freezes": wsel(weeks, lambda x: not x["announced"] and not x["comment_freeze"]),
        "sens_excl_holiday_weeks": wsel(weeks, lambda x: not x["holiday"]),
        "gaps_gt14_excl_announced": cnt(14, (ANNOUNCED,)),
        "gaps_gt14_excl_announced_and_comment_freezes": cnt(14, (ANNOUNCED, COMMENT_FREEZES)),
        "gaps_gt14_closed_overlapping_comment_freezes": sum(1 for g in rg if L(g) > 14 and g[5] == "closed" and in_ranges(g[0], g[2], g[4], COMMENT_FREEZES)),
        "gaps_gt14_announced": sum(1 for g in rg if L(g) > 14 and in_ranges(g[0], g[2], g[4], ANNOUNCED)),
        "by_family": fam, "per_image": per_img,
    }
    # GitHub-favourable floor: 3-day look-back; holiday, announced, comment-freeze and Intel-stall weeks excluded
    fl = [x for x in weeks if not (x["holiday"] or x["announced"] or x["comment_freeze"] or x["intel_stall"])]
    out["github_favourable_floor"] = {"weeks": len(fl), "missed": sum(x["missed_with_3day_lookback"] for x in fl),
                                      "share": pct(sum(x["missed_with_3day_lookback"] for x in fl), len(fl))}
    return out, rg, weeks

SERIES = {"deploy_finish_readme": (rdm, rdmurl), "release_publish": (rel, relurl),
          "deploy_finish_readme_reverts_dropped": (rdm_norev, rdmurl), "release_publish_incl_all_prereleases": (rel_allpre, relurl)}
PRIMARY = ("deploy_finish_readme", "release_publish")
summary = {"generated": NOW.isoformat(), "analysis_window": "2025-01-01..2026-12-23 (ISO weeks fully inside)",
           "ga_windows": {k: {"start": v[0], "end": v[1], "source": v[2]} for k, v in GA.items()}}
allrows = []; allweeks = []; RG = {}; WK = {}
for sname, (ev, urls) in SERIES.items():
    for kind in (("ga", "all") if sname in PRIMARY else ("ga",)):
        st, rg, weeks = stats(sname, ev, kind)
        summary[f"{sname}/{kind}"] = st; RG[(sname, kind)] = rg; WK[(sname, kind)] = weeks
        if sname not in PRIMARY: continue
        gw = windows("ga")
        for g in rg:
            img, v0, t0, v1, t1, gk = g
            allrows.append(dict(series=sname, scope=kind, image=img,
                                ga_image=int(img in gw and gw[img][0] <= t1 and t0 < gw[img][1]),
                                from_version=v0, from_time=t0.isoformat(), to_version=v1, to_time=t1.isoformat(),
                                gap_days=round(L(g), 2), gap_kind=gk, open=int(gk != "closed"),
                                from_reverted=int((img, v0) in REVERTED), to_reverted=int((img, v1) in REVERTED),
                                announced="; ".join(in_ranges(img, t0, t1, ANNOUNCED)),
                                comment_freeze="; ".join(in_ranges(img, t0, t1, COMMENT_FREEZES)),
                                from_url=urls.get((img, v0), ""), to_url=urls.get((img, v1), "")))
        allweeks += [dict(w_, scope=kind) for w_ in weeks]

with open(O + "rows.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(allrows[0])); w.writeheader(); w.writerows(allrows)
with open(O + "image_weeks.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(allweeks[0])); w.writeheader(); w.writerows(allweeks)

# ---- top gaps (GA, closed) on the deploy clock, reverts counted and dropped
def top(sname, n=12):
    rg = sorted((g for g in RG[(sname, "ga")] if g[5] == "closed"), key=L, reverse=True)[:n]
    urls = SERIES[sname][1]
    return [dict(image=g[0], from_version=g[1], from_time=g[2].isoformat(), to_version=g[3], to_time=g[4].isoformat(),
                 days=round(L(g), 1), from_url=urls.get((g[0], g[1]), ""), to_url=urls.get((g[0], g[3]), ""),
                 comment_freeze="; ".join(in_ranges(g[0], g[2], g[4], COMMENT_FREEZES))) for g in rg]
summary["top_gaps_deploy_ga"] = top("deploy_finish_readme")
summary["top_gaps_deploy_ga_reverts_dropped"] = top("deploy_finish_readme_reverts_dropped")
summary["top_gaps_release_ga"] = top("release_publish", 5)

# ---- facts used on the page
def week_fact(monday, sname="deploy_finish_readme"):
    s = [x for x in WK[(sname, "ga")] if x["week_start"] == monday]
    return {"ga_images": len(s), "missed": sum(x["missed"] for x in s),
            "got_a_version": sorted(x["image"] for x in s if not x["missed"])}
summary["facts"] = {
    "week_2026_06_01": {"deploy": week_fact("2026-06-01"), "release": week_fact("2026-06-01", "release_publish")},
    "christmas_2025": {m: week_fact(m) for m in ("2025-12-22", "2025-12-29")},
    "christmas_2025_release": {m: week_fact(m, "release_publish") for m in ("2025-12-22", "2025-12-29")},
    "thanksgiving": {m: week_fact(m) for m in ("2025-11-24", "2026-11-23")},
    "prereleases_2025_2026": {"total": sum(1 for x in PRE if A0 <= x[2] < A1),
                              "reached_readme": sorted((i, v, p.date().isoformat()) for i, v, p in pre_reached if A0 <= p < A1),
                              "never_reached_readme": sum(1 for x in pre_never if A0 <= x[2] < A1)},
    "family_weeks_with_no_version_in_any_image": {},
}
for sname in PRIMARY:
    wins = windows("ga"); ev = SERIES[sname][0]; res = {}
    for fname in ("macos", "ubuntu", "windows"):
        imgs = [i for i in wins if family(i) == fname]; wk = day("2024-12-30"); M = W = 0
        while wk + timedelta(days=7) <= A1:
            nxt = wk + timedelta(days=7)
            act = [i for i in imgs if wins[i][0] <= wk and nxt <= wins[i][1]]
            if act:
                W += 1; M += not any(wk <= t < nxt for i in act for t in ev.get(i, {}).values())
            wk = nxt
        res[fname] = {"weeks": W, "missed": M}
    summary["facts"]["family_weeks_with_no_version_in_any_image"][sname] = res

# kill-check (a) tallies over the analysis window
def ina(r):
    t = r["readme_commit"] or r["release_published"]; return "2025-01-01" <= t[:10] <= "2026-12-23"
mw = [r for r in match if ina(r)]
lags = sorted(float(r["lag_days"]) for r in mw if r["lag_days"] != "")
summary["killcheck_a"] = {
    "readme_parser": "content (Image Version line), first-parent main",
    "reverted_readme_versions_counted_as_deployed": sorted([i, v, u] for (i, v), u in REVERTED.items()),
    "readme_placeholder_versions_ignored": odd_versions,
    "versions": len(mw),
    "readme_without_release": [(r["image"], r["version"], r["readme_commit"][:10]) for r in mw if not r["release_published"]],
    "release_without_readme": [(r["image"], r["version"], r["release_published"][:10], "prerelease" if r["release_prerelease"] else "release")
                               for r in mw if not r["readme_commit"]],
    "lag_days_median": lags[len(lags) // 2], "lag_days_p90": lags[int(len(lags) * 0.9)], "lag_days_max": lags[-1],
}
k = summary["killcheck_a"]
k["release_without_readme_count"] = {"release": sum(1 for x in k["release_without_readme"] if x[3] == "release"),
                                     "prerelease": sum(1 for x in k["release_without_readme"] if x[3] == "prerelease")}
# live gaps
live = {}
for sname in PRIMARY:
    ev = SERIES[sname][0]
    for img, (S, E) in windows("ga").items():
        if E < A1 or not ev.get(img): continue
        v, t = max(ev[img].items(), key=lambda kv: kv[1])
        live.setdefault(img, {})[sname] = {"last_version": v, "at": t.isoformat(), "days_since": round((NOW - t).total_seconds() / 86400, 1)}
summary["live"] = live

# ---- headline (generated)
d = summary["deploy_finish_readme/ga"]; r = summary["release_publish/ga"]
dn = summary["deploy_finish_readme_reverts_dropped/ga"]; ra = summary["release_publish_incl_all_prereleases/ga"]
t0 = summary["top_gaps_deploy_ga"][0]; lv = live["ubuntu24"]["deploy_finish_readme"]
fmt = lambda x: f"{x:,}"
summary["headline"] = {
    "text": (f"GA images, 1 Jan 2025-23 Dec 2026: {d['missed_weeks']} of {fmt(d['image_weeks'])} image-weeks "
             f"({d['missed_share']:.1%}) brought no newly deployed version (Readme deploy-finish clock, reverted rollouts counted); "
             f"{r['missed_weeks']} ({r['missed_share']:.1%}) on the release-publish clock. "
             f"{d['gaps_gt14']} of {d['gaps_total']} gaps >14 d ({d['gaps_gt14_closed']} closed, {d['gaps_gt14_open']} open), "
             f"{d['gaps_gt28']} >28 d; {d['gaps_gt14_announced']} of the >14 d gaps announced. "
             f"Worst: {t0['image']} {t0['days']} d ({t0['from_time'][:10]} to {t0['to_time'][:10]}). "
             f"Live: ubuntu24 {lv['days_since']} d since last deployment ({lv['at'][:10]}). "
             f"GitHub-favourable floor: {d['github_favourable_floor']['missed']}/{d['github_favourable_floor']['weeks']} "
             f"({d['github_favourable_floor']['share']:.1%})."),
    "deploy_missed": [d["missed_weeks"], d["image_weeks"], d["missed_share"]],
    "release_missed": [r["missed_weeks"], r["image_weeks"], r["missed_share"]],
    "deploy_missed_reverts_dropped": [dn["missed_weeks"], dn["image_weeks"], dn["missed_share"]],
    "release_missed_incl_all_prereleases": [ra["missed_weeks"], ra["image_weeks"], ra["missed_share"]],
    "github_favourable_floor_deploy": d["github_favourable_floor"],
    "github_favourable_floor_release_incl_all_prereleases": ra["github_favourable_floor"],
}
json.dump(summary, open(O + "summary.json", "w"), indent=1, default=str)

# ---- checksums
with open(O + "SHA256SUMS", "w") as f:
    for fn in sorted(os.listdir(O)):
        if fn == "SHA256SUMS" or not os.path.isfile(O + fn): continue
        f.write(f"{hashlib.sha256(open(O + fn, 'rb').read()).hexdigest()}  {fn}\n")

print(summary["headline"]["text"])
for key in [k_ for k_ in summary if "/" in k_]:
    v = summary[key]
    print(key, {kk: vv for kk, vv in v.items() if kk not in ("per_image", "gaps_gt14_open_list", "by_family")})
