# SM-043 adversarial gate (skeptic), 26 Dec 2026

Checked against `out/rows.csv`, `out/summary.json` and `out/freeze_test.json` as generated 2026-12-26T17:43:57Z, the raw USN pages, the Readmes in `../sm041/data/runner-images.git`, and live GitHub (gh API, 17:53Z). Count files were not edited. Scratch scripts: `/private/tmp/claude-501/s/863230873398/scratchpad/verify.py`, `floor.py`.

## VERDICT: MUST-FIX (not fatal)

The arithmetic holds up. All 23 sampled rows (18 random plus the 5 longest) re-derive exactly from the raw USN JSON and the Readme at the deploy commits: fixed version, pocket, version at publication, fixing image version and exposure to 0.01 d. Version comparison is correct. The problem is the framing. The draft headline puts ">7 d" against a weekly-cadence claim that GitHub has now defined more loosely, and the freeze paragraph overstates in three places.

## What passed

1. **Matching.** All 460 rows are exact binary-name matches; the source shortcut was never used. No epoch mismatch exists between a Readme version and the USN version (0 of 460). python-debian `version_compare` is right on the edge cases: epoch `1:9.18.39…` > `9.18.40-1`; `1.0~rc1` < `1.0`; `1.0+dfsg` > `1.0`; `ubuntu8.6` < `ubuntu8.10`; `+esm1` > base; `1:2.3` < `2:1.0`. Codenames are right (resolute = 26.04; stonking, 26.10, is unused). ESM, FIPS and realtime are excluded.
2. **Re-issues and double counting.** The four -1/-2 families (8670, 8737, 9259, 9782) each split by release, so none hits the same image twice. No (image, package, fixed version) appears under two USNs. A pair is the max over its packages (283 pairs with 1 package, 70 with 2), so a USN that covers several packages counts once per image.
3. **The slim gap is real.** #14633 (filed 25 Aug 2026) reports ubuntu-slim serving **20260728.2.1** mid-gap. It was closed 28 Sep "with the recent deployment". Cite it on the page.
4. **Readme as the installed version.** The table is generated at build time from the image, and K1 matched all 299 versions. "already_fixed = 0" is plausible because builds are dated before USNs. Reverts counted is GitHub's side: dropping reverts gives 74 >14 d and 7 >28 d.
5. **Coverage biases toward GitHub.** The Readme table omits packages that are certainly installed: zlib1g (USN-8706-1 and USN-8954-1 were missed for that reason), the libssl3 runtime, python3 and libxml2. ubuntu22 after its 17 Sep GA end is excluded, although it is still built and served (ubuntu22/20261213.390). Every count is therefore a floor. Say so.

## MUST-FIX

**M1. Drop ">7 d: 296" and "16.1% within 7 days" as the test of "weekly".** On #15589 (25 Dec) the maintainer wrote: "Weekly cadence is being tracked per image. If version 1 was deployed on Monday and version 2 - on Friday next week, it still counts as weekly update." The README FAQ adds "image deployment takes 2-3 days". Under GitHub's own definition, a USN can wait up to about 11 days for a build plus 3 days of rollout, about 14 days in all, and still be "weekly". A GitHub engineer would call ">7 d" a straw man. Your own decomposition already says the median of about 9.7 d is what a weekly build plus rollout produces.
**Fix:** lead with **>14 d** as the line beyond the stated cadence: 73 of 353 pairs, 44 of them in SM-041 gaps >14 d. Keep the median of 9.7 d with the sentence "about what a weekly build plus a 2–3 day rollout gives". Move >7 d to the method section as a descriptive figure, not a verdict.

**M2. Say "pairs" with the USN count every time, and give a per-USN view.** The 353 pairs are 113 USNs × up to 8 images. amd64, arm64 and slim on the same release share one fix. Taking the best image per USN, 8 USNs exceed 14 d.
**Fix:** "113 Ubuntu security notices for listed packages, 353 image-notice pairs". Add the per-USN line from the floor table.

**M3. Freeze CVE priorities: the current sentence is wrong as written.**
- "None of those retrieved is high or critical" is true only of **Ubuntu priority**. By NVD CVSS, several are HIGH (7.0–7.5) and CVE-2026-8926 (curl) is **CRITICAL 9.1**, which Ubuntu rates low.
- I retrieved the 6 missing records into `scratchpad/cve/`, so all 20 of 20 are now in hand. Ubuntu priority: 0 critical, 0 high, 18 medium, 1 low (CVE-2026-8926) and 1 negligible (CVE-2025-9403). Max CVSS: glibc 7.4, jq 6.2, curl 9.1.
- USN-9886-1's "12 CVEs" overstates the exposure of 24.04. Ubuntu marks 9 of the 12 **not-affected on noble and jammy** (the version is below the affected range, or the libssh2 backend is not built). Only CVE-2026-111951, CVE-2026-125700 and CVE-2026-8926 apply to ubuntu24 and slim. All 12 apply to resolute; 8926 was already fixed there in 2ubuntu2.2.

**Fix:** "Ubuntu rates all 20 CVEs medium or below. By NVD CVSS one curl CVE that applies to 24.04 scores 9.1." Replace "12 CVEs" with "3 of its 12 CVEs apply to 24.04". Copy the 6 records into `data/raw/ubuntu_cve/` and overwrite the 504 HTML files.

**M4. The freeze test can't say "not honoured" yet. State what it does show.**
- The freeze runs to 3 Jan, and the glibc USN was 2.8 days old at retrieval. A normal rollout takes 2–3 days.
- The same comment says "we expect new rollouts starting on January 4". So GitHub has publicly judged that nothing pending triggers the exception.
- "Unless there are CVEs" read literally covers every vulnerability USN, which would make the freeze void for Ubuntu. The reasonable reading is that it is a severity call.

**The freeze finding that holds even on the high-only reading.**
- ubuntu24 (amd64) has gone without two notices that Ubuntu rates **high**:
  - USN-9730-1, glibc CVE-2026-136270, priority high, CVSS 7.8;
  - USN-9728-1, D-Bus CVE-2026-143951, priority high, CVSS 8.8.
- Both were published 8 Dec. Both are `released` for noble.
- The other four GA images got both fixes in their 13–14 Dec builds, deployed 17–18 Dec, 8.9–9.7 d after the notices. ubuntu24's last deploy is still 20261129.29 (4 Dec).
- At 26 Dec 17:53Z that is about 18 days and still open. GitHub's 25 Dec comment says no rollout before 4 Jan, which would make it about 27 days.
- Both notices predate the freeze comment, but the exception says "we will deploy fixes even during freeze". So this is the one case where even the high/critical reading of "CVEs" is being tested.
- Records: `scratchpad/cve/CVE-2026-136270.json` and `CVE-2026-143951.json`. Copy them into `data/raw/ubuntu_cve/`.

**Fix:** lead the freeze section with this ubuntu24 case, not with curl, jq and glibc 9923, which are medium. Still phrase it as status, not breach: the freeze isn't over.

**Honest sentence:** "As of 26 Dec 17:53Z no Ubuntu image has been released since 14–15 Dec (deploys finished 17–18 Dec; ubuntu24 last on 4 Dec). Three Ubuntu notices for listed packages (curl, jq, glibc) are unshipped. Ubuntu rates their CVEs medium or below, but one curl CVE scores CVSS 9.1. GitHub says rollouts resume 4 Jan." Report this as status, not breach. Re-measure on 4 Jan.

**M5. The June 2026 and Christmas 2025 freezes are not misses.**
- systemd (8 Jun 13:17), rsync (8 Jun) and OpenSSL USN-8414-1 (9 Jun) were all published **after the build date 20260607** of the 12 Jun deploy that ended the freeze. GnuPG USN-7946-1 (8 Jan) came after build 20260105.
- No pipeline could have carried them. The only genuine miss is inetutils/telnet USN-8387-1 (4 Jun) on ubuntu24.
- Neither freeze had a stated CVE exception (#14104 says only "due to deployment freeze").

**Fix:** delete "Only the XZ fix was in the 12 Jun deploy" and the 2025 line. If kept, say "published after the build that ended the freeze was cut".

**M6. "Exposure" means a fix had not shipped, not that the image was exploitable.** Several CVEs are not exploitable in context (systemd-coredump in the slim container, for example), and the slim item is a dev package standing in for the library.
**Fix:** use "ran without the fix" or "fix lag" in the headline and keep "exposure" as a column name only.

## Minor (OK to fix in passing)
- "44 of the 73 inside SM-041 gaps": checked, and all 44 have most of their days inside the gap (the minimum overlap is 14.08 d). "Inside" is fair.
- Christmas 2026: ubuntu24-arm64 and ubuntu26 deployed 18 Dec 11:32, after the curl USN (02:25). They lack the fix but count as normal pipeline lag, not freeze. The `freeze_test.json` "usns" list correctly leaves them out, and the README wording matches that.
- Three fixing versions have no release_published; the floor uses the Readme time for them: ubuntu22 20260209.31, ubuntu24 20260209.23, ubuntu24 20251014.76.

## GitHub-favourable floor
Every choice goes GitHub's way at once:
- vulnerability USNs only;
- reverts count as deployed;
- the clock stops at **rollout start** (GitHub release published), not deploy-finish;
- GA-ended images stop at GA end;
- the threshold is GitHub's own "Monday → Friday next week" plus a 3-day rollout, i.e. **>14 d**.

| view | n | median | >10 d | >14 d | >17 d | >28 d | max |
|---|---|---|---|---|---|---|---|
| headline (deploy-finish), pairs | 353 | 9.73 | 154 | 73 | 42 | 5 | 44.15 |
| floor, pairs | 353 | 6.44 | 77 | **44** (37 in gaps >14 d) | 27 (all in gaps) | 4 | 42.97 |
| floor, pairs, no ubuntu-slim | 315 | 6.33 | 66 | 34 | 17 | 0 | 22.32 |
| floor, best image per (release, USN) | 206 | 6.10 | 30 | 15 | 7 | 0 | 21.89 |
| floor, best image per USN | 113 | 6.10 | 15 | **8** | 3 | 0 | 21.88 |

On the rollout-start clock, the five longest are still the ubuntu-slim Aug–Sep gap (43.0, 34.1, 33.9, 28.9 and 27.8 d), and the longest outside slim is ubuntu24 rsync USN-9222-1 (open, 22.3 d). **Addendum: high/critical-only floor.** Built from Ubuntu's priority lists per source package (`cves.json?package=X&priority=high&priority=critical`), saved under `scratchpad/pp/`. Caveat: the tar and apt lists match by substring and only the newest 100 entries were read, so they are near-complete rather than exhaustive.
- 12 of the 113 USNs carry at least one Ubuntu high or critical CVE; there are 36 pairs.
- Headline clock: median 9.81 d, 6 pairs >14 d, none >17 d.
- GitHub-favourable floor: median 6.74 d, **3 pairs >14 d**, and per USN only 1 of 12 exceeded 14 d on every image.
- The three are:
  - ubuntu24 inetutils USN-7992-1 (Feb 2026, 15.9 d);
  - ubuntu24 glibc USN-9730-1 (open);
  - ubuntu24 D-Bus USN-9728-1 (open).
- Under the strictest reading, the high-severity tail is small, and two of its three cases are the current freeze.

**Floor headline that survives a GitHub engineer:** "Even with every choice in GitHub's favour, 44 image-notice pairs (8 of 113 notices ran past 14 days on every image they touched) went more than 14 days without a published Ubuntu fix. All 27 that went more than 17 days fall inside deploy gaps longer than two weeks."
