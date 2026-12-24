# SM-041: runner-images "updated on a weekly cadence"

The claim, from the actions/runner-images README (read at HEAD, last changed 27 Nov 2026; the wording has been the same since 2022):
- Line 71 (Beta) and line 76 (GA): "Images are updated on a weekly cadence."
- Line 107, under *Cadence*: "We typically deploy weekly updates to the software on the runner images."
- Line 192: "Usually, image deployment takes 2-3 days, and documentation in the `main` branch is only updated when deployment is finished."

The test is lines 71 and 76, which carry no hedge. Line 107 says "typically". About 68% of GA image-weeks got a new version on the deploy clock (73% on the release clock), which arguably meets "typically", so line 107 is not called broken.

Built 24 Dec 2026; revised the same day after the skeptic gate (`GATE_skeptic_2026-12-24.md`) and the blind recount (`../../runner_recount/RECOUNT.md`). Nothing was posted, commented or sent. Pre-gate copies: `*.bak_20261224_gate`.

## Result (GA images, deployment-finished clock)
- 1 Jan 2025 – 23 Dec 2026: **326 of 1,027 GA image-weeks (31.7%) brought no newly deployed image version.** On the release-publish clock: 278 of 1,027 (27.1%). About two-thirds of image-weeks did get one.
- 775 gaps between consecutive deployed versions: 464 longer than 7 days, 184 longer than 10, 120 longer than 14 and 14 longer than 28. Two of the 120 are open: ubuntu24, live since 4 Dec (20.0 d at 24 Dec 12:00 UTC), and win19, which ran to the end of its GA window on 1 Jun 2025 (17.5 d). Closed gaps over 14 days: 118.
- By platform, weeks missed: macOS including Xcode 190/494 (38.5%), Ubuntu 68/281 (24.2%), Windows 68/252 (27.0%). These sum to 326.
- **None of the 120 gaps over 14 days matches an Announcement issue or changelog post.** 16 of them overlap freezes mentioned only in passing comments.
- The longest: macOS 15 and macOS 26 Intel went 108.1 days without a deployment (28 Aug → 14 Dec 2026). The runner-images team gave the cause after the fact in #15465.

## Kill checks
**(a) Do releases reflect deployments? Not tripped.** 963 image versions were seen in the window.
- 6 Readme versions have no release. Four are rollouts later reverted (macos-15-arm64 20250210.664, ubuntu24 20251014.76 and 20260209.23, ubuntu22 20260209.31); two are xcode-27 previews.
- 23 releases never reached a Readme: 6 ordinary releases and 17 still marked prerelease. Of the 24 prereleases from 2025–26, 7 did reach a Readme (macos-15 20251210.0072 and 20260525.0142, macos-26-arm64 20260907.0351, ubuntu22 and win22 20260112.2, ubuntu24 20250323.1, win11-arm64 20260419.19).
- **Exception: ubuntu-slim.** #14413 shows 20260629.59.1 being served while neither a release nor a Readme existed (Jan–Jul 2026). Slim is therefore counted only from its first tracked release, 29 Jul 2026.
- **Reverted rollouts count as deployed.** They were served: #11697 is a user on macos-14/20250224.833, and #13190 is a kernel regression in ubuntu24 20251014. A revert means "rolled out, then rolled back". 12 Readme versions were later reverted (listed in `summary.json`, `killcheck_a`). Dropping them gives 332 of 1,027 (32.3%).
- Release-publish to Readme commit (deployment finish): median 2.8 days, p90 5.7, max 11.2. This agrees with the README's "2-3 days" and the "5–7 days" given by the runner-images team in #15208.

**(b) Are the gaps announced? Not tripped.** None of the Announcement-labelled issues since Jan 2025 is a freeze notice (`data/announcements.tsv`; `PRIOR_ART.md`). The only announced pause is the 14 May 2026 changelog post / #14100: the Ubuntu arm64 images "won't receive updates" during their migration. Those images' series here begin on 3 Jun 2026, after the pause, so it excludes nothing. Three freezes come up only in comments:
- #11259 (year-end 2024/25). The comment is from an account with no association to the repo (NONE), so it is not a GitHub statement.
- #12173 (macOS, week of ~19 May 2025), from the runner-images team.
- #14104 (before 8 Jun 2026), from the runner-images team.
They are a sensitivity row, not an exclusion.

## Unit and rules
- **Deploy clock (primary).** The first commit on `main` (first-parent; merges diffed against their first parent) whose diff adds a new `- Image Version:` line to the image's Readme. This reads the Readme content, not commit titles, so the 13 Aug 2025 macOS updates titled "macOS 14 (20250811) Image Update (#12742)" etc. and the revert in cb8e8e7b / 5f2526f9 are handled. A version that reappears after a revert is not a new deployment. Placeholder versions (ubuntu-slim "1.0" in its definition commit) are ignored.
- **Release clock (secondary).** Release `published_at`, excluding drafts. Prereleases are included when their version reached a Readme (7 versions); a variant with all prereleases is reported.
- **GA rule.** A tag counts as GA while it backs a GA label in the README image table and is outside an announced deprecation window. The windows and sources are in `scripts/measure.py` (`GA`) and in `summary.json` (`ga_windows`). The recount checked them against the sources and agreed (RECOUNT.md, "On windows, SM-041 is right"). In short:
  - Deprecated phases are out (updates stop by design): ubuntu20 ends 1 Feb 2025 (#11101), win19 1 Jun 2025 (#12045), macos-13 22 Sep 2025 (#13046), macos-14 6 Jul 2026 (#13518), ubuntu22 17 Sep 2026 (#14254; it never got a "deprecated" badge in the table).
  - Label moves end a window: win25 (VS2022) 8 Jun 2026 (#14017), win11-arm64 21 Sep 2026 (#14602).
  - GA starts: win25 8 Apr 2025 (#11742), macos-15 10 Apr 2025 (#11486), macos-26 26 Feb 2026 (#13739), ubuntu26 17 Sep 2026 (#14747), win11-vs2026-arm64 19 Aug 2026 (#14592), xcode-27-arm64 23 Nov 2026 (#15397).
  - The arm64 Ubuntu images start at their first in-repo release (3 Jun 2026, after the #14100 migration); ubuntu-slim at 29 Jul 2026 (#14413).
- **"All" scope.** Beta and preview periods plus deprecation windows, up to retirement. The README promises a weekly cadence for Beta images too.
- **Image-week.** An ISO week (Mon–Sun, UTC) wholly inside the image's window and the analysis window. The last week counted is 2026-W51.
- **Gap.** Time between consecutive new versions. For images GA before 2025, the gap crossing 1 Jan 2025 is included. `rows.csv` marks each gap's `gap_kind`: `closed`, `open_live` (to 24 Dec 2026 12:00 UTC) or `open_to_window_end`. `summary.json` counts closed and open gaps over 14 days separately.

## Sensitivity (GA; deploy clock, release clock in brackets)
| Variant | Missed weeks / weeks | Share |
|---|---|---|
| Headline | 326 / 1,027 [278] | 31.7% [27.1%] |
| Reverted rollouts dropped | 332 / 1,027 | 32.3% |
| Release clock with all prereleases | [268 / 1,027] | [26.1%] |
| Excluding announced pauses | 326 / 1,027 (nothing to exclude) | 31.7% |
| Excluding announced pauses and comment-mentioned freezes | 305 / 991 [256] | 30.8% [25.8%] |
| Excluding holiday weeks (Thanksgiving, Christmas, New Year) | 304 / 990 [259] | 30.7% [26.2%] |
| All images (beta, preview and deprecated included) | 472 / 1,323 [406] | 35.7% [30.7%] |
| **GitHub-favourable floor** (see below) | 154 / 924 [200] | 16.7% [21.6%] |

Two weekday-neutral readings of "weekly", on both clocks:
- Stale image-days (UTC midnights more than 10 days after the image's last new version): 1,531 of 7,346 (20.8%) [1,551, 21.1%].
- Gaps longer than 10 days: 184 of 775 (23.7%) [181 of 768, 23.6%].

The earlier "10-day window" row was dropped: Readme commits cluster on Fridays and releases on Mondays and Tuesdays, so a 3-day look-back moved the two clocks by different amounts.

**GitHub-favourable floor.** Every choice that helps GitHub at once: content parser, reverted rollouts counted, a week passes if a version finished in it or in the 3 days before it, and holiday weeks, comment-mentioned freezes and the macOS 15/26 Intel weeks of 24 Aug–14 Dec 2026 (#15465) are excluded. Result: 154 of 924 GA image-weeks (16.7%), about 1 in 6. The same on the release clock with all prereleases: 200 of 924 (21.6%).

**Family view.** Weeks in which no image of a family got a new version (deploy [release]): macOS 22/102 [22], Ubuntu 19/102 [20], Windows 21/102 [16].

Every GA image (8) missed both Christmas 2025 weeks (22 and 29 Dec), on both clocks. In the week of 1 Jun 2026, 11 of 12 GA images missed on the deploy clock (only macos-15-arm64 finished a deployment) and 12 of 12 on the release clock. The June week falls inside the #14104 comment-mentioned freeze. No freeze mention was found for Christmas 2025; #11259 covers 2024/25.

## Ten longest gaps (GA, deploy clock, closed)
| Image | From → to (Readme commit dates) | Days | Gap opens | Gap closes |
|---|---|---|---|---|
| macos-26 (Intel) | 28 Aug → 14 Dec 2026 | 108.1 | [3b5e6b4](https://github.com/actions/runner-images/commit/3b5e6b447abb7eadff4a19ac472e806b1e063f42) | [55a0dc5](https://github.com/actions/runner-images/commit/55a0dc593cc39a9e2f82530372ef884eaabbccd0) |
| macos-15 (Intel) | 28 Aug → 14 Dec 2026 | 108.1 | [07cc219](https://github.com/actions/runner-images/commit/07cc2190cd4d100d9f69478219017720c02c40f6) | [37e7e2d](https://github.com/actions/runner-images/commit/37e7e2d0e511494b4a6d715bede306ad4e7f3d60) |
| ubuntu-slim | 4 Aug → 23 Sep 2026 | 50.0 | [066b320](https://github.com/actions/runner-images/commit/066b3201a74f4551f70c221a71c49746d02c0864) | [ebade26](https://github.com/actions/runner-images/commit/ebade26c60adcb867918b31c8f8caa37343a3d39) |
| macos-15-arm64 | 11 Sep → 30 Oct 2026 | 49.2 | [f95c0c7](https://github.com/actions/runner-images/commit/f95c0c791f690fa64eaf9788bea06643a4176db5) | [4da2307](https://github.com/actions/runner-images/commit/4da2307112a0fad2fd2ecaca8ba7d08683b8c581) |
| macos-26-arm64 | 11 Sep → 19 Oct 2026 | 38.0 | [0af81b6](https://github.com/actions/runner-images/commit/0af81b6d930d02b52941d584bee9214c4bc228c6) | [d490982](https://github.com/actions/runner-images/commit/d490982abb0217949a4cca2950c8d9903137280a) |
| macos-15-arm64 | 31 Jul → 7 Sep 2026 | 37.6 | [1fe6f11](https://github.com/actions/runner-images/commit/1fe6f11765eedf01d0f944f935fda7fa94389510) | [b3f8da2](https://github.com/actions/runner-images/commit/b3f8da29e4eecf94200523e31be621984c1bdb6e) |
| macos-26-arm64 | 31 Jul → 7 Sep 2026 | 37.5 | [8d3ea00](https://github.com/actions/runner-images/commit/8d3ea005fa2d87f3cbc9255c27fdfed9e901a043) | [6895836](https://github.com/actions/runner-images/commit/689583644fcdf6eda0505d21b63875b0316859df) |
| macos-14-arm64 | 22 Jan → 28 Feb 2025 | 37.0 | [f12b993](https://github.com/actions/runner-images/commit/f12b993a3aac70db2c9f881e7e904c0a045e9175) | [e8fc6d0](https://github.com/actions/runner-images/commit/e8fc6d05aef167f7209a417f97c064642fbb601b) (reverted 2 Mar) |
| macos-14 | 5 Oct → 7 Nov 2025 | 33.2 | [468c712](https://github.com/actions/runner-images/commit/468c712108149904da5a584b8edf963197e77515) | [c88ab81](https://github.com/actions/runner-images/commit/c88ab81ef3bf413204b2338d121df25e795abf72) |
| ubuntu22 | 17 Apr → 18 May 2026 | 30.8 | [7247516](https://github.com/actions/runner-images/commit/7247516018279d82cb46ded6f4280187f5d43295) | [719b793](https://github.com/actions/runner-images/commit/719b7933682afe5a3744ec9e1dd12342a4a2b93c) |

Counting reverts changes the early-2025 macOS rows: with reverts dropped, macos-14-arm64 runs 22 Jan → 11 Mar 2025 (48.0 d) and macos-14 29 Jan → 11 Mar (41.2 d); counted, they are 37.0 d and 30.1 d, closed by the 24–25 Feb versions that were rolled back on 2 Mar. ubuntu24 in Oct 2025 is 15.0 d + 14.0 d (the 20251014.76 rollout of #13190 splits it) instead of 29.0 d. Release URLs for each gap are in `out/rows.csv` (release_publish rows). On the release clock the Intel gap is 24 Aug → 8 Dec 2026, 105.9 d.

Hand verification (skeptic gate): the 8 longest gaps and the live ubuntu24 gap were checked against fresh releases (including prerelease and draft flags) and each Readme file's commit history. No version, hotfix tag or Readme content change falls inside any of them. The Intel and arm64 builds of each macOS version move together, so the 108-day figure is one pipeline stall hitting two images.

## Live, 24 Dec 2026 12:00 UTC
- **ubuntu24 (ubuntu-24.04).** The last deployment finished on 4 Dec (20261129.29), 20.0 days earlier; its release was 30 Nov, 23.8 days earlier. Meanwhile ubuntu22, ubuntu24-arm64, ubuntu26-arm64 and win22 got releases on 8 and 14 Dec, and ubuntu26 on 15 Dec.
- Community discussion #216000 (19 Dec, a user question; no staff reply) lists three Ubuntu 24.04 security notices published after that image: USN-9293-1 (Python, 1 Dec), USN-9466-1 (OpenSSL, 3 Dec), USN-9886-1 (curl, 18 Dec). The ubuntu24 Readme at HEAD lists libssl-dev 3.0.13-0ubuntu3.16; the ubuntu24-arm64 Readme lists 3.0.13-0ubuntu3.18, the fixed version a reply in the discussion gives for USN-9466-1. The curl fix of 18 Dec is in no released image yet, so it does not bear on the ubuntu24 gap.
- **Every other GA image** finished a deployment within the last 7 days.

## Recount agreement
An independent recount (`../../runner_recount/`; `recount/` in the published folder; written without reading this folder) parsed Readme content and dropped reverts. On its own GA windows it got 443/1,174; most of the difference is window choice, and it found ours right on the windows. Re-run with our windows: 332/1,026 empty weeks, 120 closed gaps over 14 d, 15 over 28 d, and the top 8 gaps match ours to the minute. Ours, reverts dropped: 332/1,027, 120 closed over 14 d, 15 over 28 d. The remaining week is xcode-27-arm64 (GA at 15:39 UTC on Monday 23 Nov, commit 6d72cf29; we count that week). The win11-arm64 Readme added by hand on 22 Apr 2026 (#13957, version 20260419.19, still a prerelease) is not counted as a deployment (fact-check 24 Dec); its series starts at the first rollout commit, 8 May 2026 (c47d2b0e).

## Limits
- A Readme commit marks when GitHub *declared* the rollout finished. #12720 (Aug 2025) shows old images still served after that point; the team changed the process on 19 Sep 2025 so a deployment is not marked complete until all runners have updated. Before that, real staleness can be longer than measured here.
- GA windows are hand-coded from announcements and README history.
- ubuntu-slim before 29 Jul 2026 cannot be measured: deployments happened that left no trace in this repo.
- Strict ">7 days" is a noisy test because a Monday-to-Tuesday cycle is already 8 days. The figures to lead with are missed ISO weeks and gaps over 14 days.
- Azure DevOps hosted agents and GitHub's larger runners are not covered; they may run on a different schedule. This measures only what the repo records.

## Files
- `data/`: `releases.tsv` (gh API, 2,458 releases), `readme_version_lines.txt` (cache of the Readme `Image Version` diff lines, rebuilt from the clone on each run), `readme_commits.tsv` (old title-based input, no longer used), `announcements.tsv`, `readme_table_history.txt`, `issue_notes.txt`, and a bare blobless clone in `runner-images.git`. The published folder leaves the clone out (33 MB). Without it, `measure.py` reads the cached `readme_version_lines.txt` and reproduces `out/` byte for byte (checked 24 Dec 2026). To rebuild the cache from source, clone first: `git clone --bare --filter=blob:none https://github.com/actions/runner-images data/runner-images.git`. A fresh clone also carries commits after 23 December 2026, so the cache then gains rows past the window.
- `scripts/measure.py`: `python3 -I scripts/measure.py <this dir>`. Writes everything in `out/`, including the `headline` key and `SHA256SUMS`.
- `out/summary.json`: headline, every series and sensitivity row, GitHub-favourable floor, top gaps (reverts counted and dropped), page facts, per-image results, kill check (a), live status.
- `out/rows.csv`: one row per gap (series × scope × image), with versions, URLs, `gap_kind`, revert flags and announcement and freeze flags.
- `out/image_weeks.csv`: one row per image-week, with holiday, freeze, Intel-stall and 3-day look-back flags.
- `out/match.csv`: each version's release time against its Readme time (kill check a).
- `out/SHA256SUMS`.
