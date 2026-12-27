# SM-043 (working): how long GA Ubuntu runner images ran without published Ubuntu security fixes

Built 26 Dec 2026. Nothing was published, posted, sent or filed. Results are in `out/`. Scripts are in `scripts/` and run with `venv/bin/python -I` (the venv only adds python-debian, for dpkg version comparison). Order: `extract_apt.py`, `srcmap.py`, `count.py`, then `finish.py` (gate views + status; adds keys to `out/summary.json`). Gates: `GATE_skeptic_2026-12-26.md`, `GATE_factcheck_2026-12-26.md` (F1–F9 applied 26 Dec). Recount reconciliation: `RECONCILE.md`. Draft page: `body.html`.

## Claims under test
- actions/runner-images README: "Images are updated on a weekly cadence."
- GitHub Docs: "When you use a GitHub-hosted runner, machine maintenance and upgrades are taken care of for you." and "The software tools included in our GitHub-owned images are updated weekly."
- actions/runner-images#15589, maintainer comment of 25 Dec 2026 10:32 UTC: "Image deployments are on freeze until January 3 (unless there are CVEs - then we will deploy fixes even during freeze)".

A job cannot pick up these fixes unless it runs its own `apt upgrade`. The full Ubuntu images' build script purges unattended-upgrades (`images/ubuntu/scripts/build/configure-apt.sh` lines 70–71 at ea8eb228). ubuntu-slim's configure-apt.sh has no such step, and its Readme does not list the package. #13271 is a user report on this, not a confirmation. The image is therefore the only source of fixes. In-job upgrades are not modelled.

## Sources (raw copies are under `data/raw/`, one folder per source)
- **USNs:** `https://ubuntu.com/security/notices.json?limit=20&offset=N&order=newest`, retrieved 2026-12-26 between 17:18:51Z and 17:32:06Z (`data/raw/usn_api/`).
  - 191 pages hold 3,800 notices with unique ids, from 26 Sep 2024 to 25 Dec 2026. Since no id repeats, the pages did not shift during the download.
  - The API's `published` field has no time zone. It was taken as UTC, which matches OSV's `published` to the second for USN-9926-1 and USN-9888-3 (`data/raw/osv_check/`).
- **Binary to source package map:** Ubuntu `dists/{focal,jammy,noble,resolute}/{main,universe}/binary-amd64/Packages.gz`, retrieved 2026-12-26T17:20Z (`data/raw/ubuntu_packages/`). The result is in `data/srcmap.json`.
  - In the end every match came straight from a binary package named in the USN, so the source-name shortcut was never used.
- **Image package versions:** the "Installed apt packages" table of each Readme, read at the commit that finished each deploy.
  - Commits come from SM-041 `out/match.csv` (bare clone `../sm041/data/runner-images.git`, HEAD ea8eb228 of 24 Dec 2026). The tables are in `data/apt_tables.json`, built by `scripts/extract_apt.py`.
  - Readme paths: `images/ubuntu/Ubuntu{2004,2204,2404,2604}-Readme.md`, `images/ubuntu/Ubuntu{2204,2404,2604}-Arm64-Readme.md` and `images/ubuntu-slim/ubuntu-slim-Readme.md`.
- **SM-041:** deploy events, GA windows (`summary.json` `ga_windows`) and gaps (`rows.csv`, deploy-finish clock, GA scope).
- **Ubuntu CVE records** for every CVE of a vulnerability USN still unshipped in a GA image: `https://ubuntu.com/security/cves/<id>.json` (`data/raw/ubuntu_cve/`, 101 of 102 retrieved; CVE-2026-41256 timed out). Per-package high/critical lists: `data/raw/ubuntu_priority_lists/`.
- **Commits and releases after the clone's HEAD:** checked through the GitHub API at 26 Dec 17:40Z. No Ubuntu release and no Ubuntu Readme update appeared after 18 Dec.

## Kill checks
- **K1, not tripped.** All 299 Ubuntu image versions that reached a Readme (8 image tags, Dec 2024 to Dec 2026) have an apt table, with 69–93 packages each. The Image Version line matches the version for all 299.
- **K2, not tripped.** The USN API gives a per-release binary version, a pocket and an exact publish time. In the window, 113 vulnerability USNs touch listed packages for jammy, noble or resolute (26.04).

## Method
- **Timeline per image.** Each deployed version is live from its Readme deploy-finish commit until the next one. SM-041's headline convention applies: reverted rollouts count as deployed. `*_reverts_dropped.*` is the sensitivity run.
- **Release mapping.** ubuntu20 = focal; ubuntu22 and ubuntu22-arm64 = jammy; ubuntu24, ubuntu24-arm64 and ubuntu-slim = noble; ubuntu26 and ubuntu26-arm64 = resolute.
- **Which USNs count.** A USN counts if it was published from 2025-01-01T00:00Z up to 2026-12-23T00:00Z and inside the image's SM-041 GA window.
  - Only binaries in the `security` or `updates` pocket are used. ESM, FIPS and realtime pockets are dropped, because a non-Pro image cannot install them.
  - A row is a (image, USN, listed package) triple. A package matches when the USN names the same binary for that release. For virtual names in the Readme (libcurl4 → libcurl4t64, libgtk-3-0 → libgtk-3-0t64, netcat → netcat-openbsd), the providing binary is matched.
- **Exposure.** Exposure runs from USN publication to the deploy-finish of the first later image version whose listed version is at or above the fixed version (dpkg ordering, python-debian `version_compare`). If the image already had the fixed version at publication, exposure is 0; this never happened.
  - Exposures still running at 2026-12-23T00:00Z are marked `open`, with days counted so far.
  - If an image's GA window ended before a fixed version was deployed, the exposure is marked `ga_ended_unfixed` and stops at the GA end.
  - Pair exposure for an (image, USN) pair is the maximum over its matched packages.
- **Gap overlap.** For each row, the script records the days of exposure that fall inside SM-041 deploy gaps longer than 14 days, and which gaps those are.
- **Sensitivity.** Exposure is also counted from USN publication + 7 days, so it starts at the next weekly opportunity.
- **Decomposition.** The image version string starts with its build date (YYYYMMDD). Each exposure is split into:
  - USN → build date of the fixing version;
  - that build date → deploy-finish.

  The script also records whether the first build dated after the USN day already contained the fix.

## Headline (after the skeptic gate and the fact-check, 26 Dec; `out/summary.json` → `FIXLAG_headline_M1_M2`, `FLOOR_github_favourable`, `HIGH_CRITICAL_subset`)
`count.py` produces the counts. After fact-check F5, a slim notice published before slim's first tracked deploy (4 Aug) is counted with its clock starting at 4 Aug. This adds USN-8625-1 at 49.98 d. `finish.py` adds the gate views (M1–M6). In the paper, "exposure" appears only as a column name. A pair is a stretch where the image ran *without the fix*, which does not prove the image was exploitable (M6).

- **Unit (M2).** 113 Ubuntu vulnerability notices (USNs) for listed packages, giving 354 image-notice pairs and 424 package rows. States: 311 fixed, 38 open at 23 Dec 00:00Z and 5 where GA ended unfixed.
- **Lead line, >17 days (fact-check F3).** 43 of 354 pairs ran more than 17 days without the fix.
  - 36 of the 43 fall inside SM-041 gaps longer than 14 days. 6 were still open, all on ubuntu24.
  - 6 of the 113 notices passed 17 days on every image they touched; 28 did on at least one.
  - Why 17: on #15589 GitHub calls deploys up to "Monday ... Friday next week" apart weekly, which allows about 11 days between deploys. A notice that just missed a build waits for the next deploy, which finishes a median 4.58 d after its build. On the deploy-finish clock that puts the ceiling near 16 days. The skeptic gate's 14 (11 + 3-day rollout) understated it on this clock.
- **>14 days, next line down.** 74 pairs, 45 of them inside gaps over 14 d. 65 were fixed later and 9 still open. 14 of the 113 notices passed 14 days on every image they touched; 41 did on at least one.
- **Context.** The median is 9.73 days (IQR 7.81–13.26). 297 pairs ran past 7 days.
  - Decomposition, fixed pairs: a median 4.61 d from the USN to the fixing build date, then 4.58 d from build to deploy-finish.
  - The first build dated after the USN day carried the fix in 294 of 311 cases.
- **Floor, every choice in GitHub's favour** (the clock stops at rollout start, when the release is published):
  - 45 of 354 pairs over 14 d, 38 of them inside gaps over 14 d. All 28 pairs over 17 d are inside such gaps. Median 6.45 d.
  - Best image per notice: 8 of 113 over 14 d. Without ubuntu-slim: 34 of 315 pairs.
- **Severity (M3).**
  - Ubuntu priority lists show 12 of the 113 notices carry a high or critical CVE, 36 pairs in all.
  - On the headline clock, 6 of those pairs ran over 14 d and none over 17 d.
  - On the floor clock, 3 ran over 14 d: ubuntu24 telnet USN-7992-1 (15.9 d) and the open glibc USN-9730-1 and D-Bus USN-9728-1.
  - CVSS was retrieved only for the notices still unshipped (status below), not for all 113.
- **Longest.** All six pairs over 28 d are on ubuntu-slim. They fall in its 50-day gap (4 Aug → 23 Sep 2026; #14633 reports 20260728.2.1 being served mid-gap):
  - OpenSSL USN-8625-1: 49.98 d (published 30 Jul; clock from 4 Aug)
  - systemd USN-8626-1: 44.15 d
  - Bind USN-8648-1: 35.23 d
  - curl USN-8651-1: 35.03 d
  - curl USN-8670-1: 30.04 d

  Outside slim, the longest is 25.04 d. Two notices tie: jq USN-8202-1 (23 Apr → 18 May 2026, ubuntu22 and ubuntu24) and SQLite USN-8565-1 (20 Jul → 14 Aug 2026, ubuntu22, ubuntu22-arm64 and ubuntu24).
- **Reverts dropped:** median 9.73, 74 pairs over 14 d and 7 over 28 d (`out/summary_reverts_dropped.json`).
- **Blind recount:** after five stated adjustments it matches ours exactly, still true after F5. See `RECONCILE.md`.

## Status at 26 Dec 17:40Z (`STATUS_2026_12_26`; replaces the earlier freeze paragraph, M4)
This is status, not breach. The freeze runs to 3 Jan, and GitHub expects rollouts to start on 4 Jan (F7).
- **Lead case, ubuntu24 (x64).** It has gone without glibc USN-9730-1 and D-Bus USN-9728-1 for 17.99 and 17.98 days.
  - Each notice includes one CVE that Ubuntu rates **high** (F6): CVE-2026-136270, CVSS 7.8, and CVE-2026-143951, CVSS 8.8. The others are medium.
  - ubuntu-slim got both fixes on 17 Dec (8.9 d). ubuntu24-arm64, ubuntu26 and ubuntu26-arm64 got them on 18 Dec (9.7 d).
  - ubuntu24 has been on 20261129.29 since 4 Dec. If its first rollout starts at 4 Jan 00:00Z, the gap reaches at least 26.26 d.
  - Both notices predate the freeze comment. That comment also says "we will deploy fixes even during freeze".
- **Unshipped in all five open GA images:** binutils USN-9794-1, sudo USN-9804-1, wget USN-9811-1, dpkg USN-9815-1, curl USN-9886-1 and glibc USN-9923-1.
  - Also jq USN-9782-2 on the three 24.04-based images.
  - Also ten more on ubuntu24 only, so 17 notices in all there.
  - Every one of these carries Ubuntu priority medium or below. Max CVSS: curl 9.1 on the 24.04 images only. 3 of its 12 CVEs apply there, and 11 apply on 26.04. The twelfth, CVE-2026-8926 (9.1, Ubuntu low), was fixed on resolute in June by USN-8487-1, so the 26.04 max is 7.5 (F1). wget is 6.5 on 24.04 and 6.1 on 26.04. rsync 9.1, OpenSSL 8.1. One jq CVE (CVE-2026-41256) could not be retrieved, so the high/critical statement holds only for the CVEs retrieved.
- **Correction.** The earlier list (curl, jq, glibc 9923-1) counted only notices published after each image's last deploy. Images deployed on 17–18 Dec were built on 13–14 Dec, so they also lack binutils, sudo, wget and dpkg. The blind recount found this. See `RECONCILE.md` §7.
- **Earlier freezes are not misses (M5).**
  - June 2026 (freeze mentioned only in a 29 May comment on #14104, F2): systemd (8 Jun), the rsync regression (8 Jun) and OpenSSL USN-8414-1 (9 Jun) were all published after the 20260607 build that ended the freeze. Only inetutils USN-8387-1 (4 Jun, ubuntu24 and ubuntu24-arm64) is a real miss: the 20260607 builds lacked it, and it shipped on 19 Jun (14.6 d).
  - Christmas 2025 (no freeze notice found): GnuPG USN-7946-1 (8 Jan) came after build 20260105.
  - Neither freeze stated a CVE exception.
  - `out/freeze_test.json` keeps the raw per-gap lists. Its `fixed_by_next_deploy: 0` flags for USNs published after the next build are expected, not misses.

## Judgement calls and limitations
- **Coverage.** Every count is a floor. Installed packages that the table omits (zlib1g, which missed USN-8706-1 and USN-8954-1; the libssl3 runtime; python3; libxml2) are not counted, and neither is ubuntu22 after its 17 Sep GA end, although it is still built and served. Only the packages in the Readme apt table, about 70–93 of them, are covered. The kernel, Docker/Moby, containerd, language runtimes and anything installed outside apt are not. The suggested cross-checks (#13877 kernel, #9349 and #14554 Docker) cannot be made from these tables.
- **Dev and transitional names.** Some packages stand in for a library: libssl-dev for OpenSSL, libsqlite3-dev for SQLite, locales and libc6-dev for glibc. USNs list these binaries, so the match is exact, but the runtime library (libssl3t64, for example) is assumed to move in step. Transitional names (ssh, dnsutils, gnupg2, telnet) are matched by name.
- **Release codenames.** 26.04 is "resolute". The API also lists "stonking", which is 26.10 and not used.
- **No priority filter.** Each vulnerability USN counts once per image, whatever its priority. USNs without CVE ids but titled "vulnerability" (USN-8625-1, USN-8092-1, USN-8945-1) are counted. Regression and CA-update notices are excluded from the headline.
- **Clock.** Exposure starts at USN publication. Packages can reach the archive a little before the USN.
- **Image build date.** This comes from the version prefix and is a date, not a time.
- **ubuntu-slim.** Slim is GA from 29 Jul 2026 (SM-041), but #14413 shows untracked deployments, and nothing shows what slim served before its first Readme deploy-finish on 4 Aug 17:44Z (20260728.2). Rule (coordinator, 26 Dec): no slim clock starts before 4 Aug. A slim notice published earlier is compared against 20260728.2 and timed from 4 Aug, the first moment the deployed image can be shown to lack the fix. This affects only USN-8625-1 (OpenSSL, 30 Jul): 49.98 d, not the 55.16 d it would get from publication. The `clock_start` column in rows.csv records the start of each pair's clock.
- **arm64.** arm64 images are compared with the same USN versions as amd64. Ubuntu builds the same version for both.
- **Cut-off for open exposures.** Open exposures are cut at 23 Dec 00:00Z to match SM-041. The freeze test uses all USNs up to retrieval.
