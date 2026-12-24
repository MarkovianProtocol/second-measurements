# SM-041 skeptic gate — 24 Dec 2026

Adversarial review of README.md / out/ against primary sources (gh API on actions/runner-images, live 24 Dec). Nothing posted. All experiments ran on a scratch copy; out/ untouched.
Scratch: /private/tmp/claude-501/s/321544399136/scratchpad/ (sm041/ = clean rerun, patch/ = parser fix, an/alt.py = alternative units, live_releases.tsv = fresh gh pull).

**Verdict: no FATAL. The finding survives every defence. 6 MUST-FIX items, all small number or wording corrections. The lowest figure GitHub could defend is about 1 in 6 GA image-weeks.**

## FATAL
None.

## MUST-FIX

1. **The `headline` key is lost on rerun (confirmed).** I reran `python3 -I scripts/measure.py` on the scratch copy. rows.csv, image_weeks.csv and match.csv came out byte-identical, and summary.json matched in every key except `headline`, which the rerun drops. Either generate it in measure.py or delete it.

2. **The parser misses 5 deployments.** On 13 Aug 2025 the Readme updates for the 20250811 macOS images went in under PR titles, not the bot's "Updating readme file for…" wording:
   - c14182f5 "macOS 15 (20250811) Image Update (#12739)" (gh confirms it touches images/macos/macos-15-Readme.md)
   - ef8b4f5a (macOS 14)
   - 8527ff0e (macOS 13)
   - d808baff (macOS 13 arm64)
   - c78176e4 (macOS 15 arm64)

   The same gap lets "Revert "macOS 15 arm64 (20250210) Image Update"" (5f2526f9) slip through. That revert is why macos-15-arm64 20250210.664 shows up as "deployed without a release".

   Patched rerun (scratch/patch):

   | | Before | After |
   |---|---|---|
   | Missed weeks | 337/1,027 | 332/1,027 (32.3%) |
   | Gaps >7 d | 460 | 459 |
   | Gaps >10 d | 190 | 185 |
   | Gaps >14 d | 124 | 122 (106 excluding freezes) |
   | Gaps >28 d | 15 | 15 |
   | Total gaps | 764 | 769 |
   | 10-day row | 218 | 213 |
   | Release clock | | unchanged |
   | Kill check (a), "releases that never got a Readme" | 23 | 18 |

   Fix: match `^(macOS|Ubuntu|Windows).*\((\d{8})\) Image Update` and the `releases/<img>/<date>-docs` merges.

3. **Reverted versions were served to users.** #11697 is a user running macos-14/20250224.833. #13190 is a kernel regression in ubuntu24 20251014. A revert therefore means "rolled out, then rolled back", not "never deployed".
   - Count them, or footnote every affected row. Counted: 331/1,027 (32.2%); with the item 2 patch: 326 (31.7%).
   - The top-10 table changes:
     - macos-14: 41.2 d becomes 30.1 d (29 Jan → 28 Feb).
     - macos-14-arm64: 48.0 d becomes 37.0 d (22 Jan → 28 Feb). Its prerelease 20250127.794 also started a rollout that never finished.
     - ubuntu24, Oct 2025: 29.0 d becomes 15.0 d + 14.0 d.

4. **Wrong facts on the page:**
   - "Week of 1 Jun 2026, 12 of 13 GA images missed." The data says **11 of 12**; only macos-15-arm64 got a deployment.
   - The platform split leaves out xcode-27-arm64 (2/4): 196 + 71 + 68 = 335, not 337. Either use macOS incl. Xcode = 198/494 or add a row.
   - "24 prereleases… rollout never marked finished" is wrong for 6 of them, which do have Readme commits: macos-15 20251210.0072 and 20260525.0142, macos-26-arm64 20260907.0351, ubuntu22 and win22 20260112.2, ubuntu24 20250323.1.

5. **The 10-day row depends on the weekday each clock lands on.** Readme commits cluster on Fridays (421 of 941), while releases land mostly Mon/Tue (729 of 957). The 3-day look-back therefore cuts the Readme clock to 21.2% but leaves the release clock at 27.6%, and the bracketed figures look contradictory. Replace the row with one of these:
   - Stale image-days (>10 d since the last version): 21.8% Readme / 21.6% release.
   - Gaps >10 d: 24.9% / 24.0%.

6. **Attribution:**
   - v-SergeiRadich (#15465), v-sergei-pyshnoi (#15208) and v-GeorgyPuzakov (#14104, #14461) show as CONTRIBUTOR. Write "the runner-images team replied", not "a maintainer".
   - The #11259 freeze comment comes from a NONE-association account. Don't present it as GitHub's statement.

## NOTE

- **Hand-verification passed.** I checked the 8 longest gaps and the live ubuntu24 gap against fresh releases (including prerelease and draft flags) and each Readme file's commit history (`commits?path=`). There was no version, hotfix tag or Readme content change inside any of them. The only Readme commit between is c61a8632 (27 Nov), which removes the macOS 14 docs.
  - **macOS Intel:** releases 20260824.0482/.0517 (24 Aug) → 20261207.0896 / 20261208.0923 (8 Dec). #15465 corroborates it.
  - **ubuntu-slim:** releases 29 Jul → 22 Sep. #14633 corroborates it (a Git 2.54 regression, closed 28 Sep "with the recent deployment").
  - **ubuntu24 live:** last release 20261129.29 on 30 Nov, Readme ab6736e9 on 4 Dec. Meanwhile ubuntu22, the arm64 images and win22 got releases on 8 and 14 Dec, and ubuntu26 on 15 Dec.
- **GA windows match their sources:** #14254 (17 Sep), #13518 (deprecation began 6 Jul), #14017 (8–15 Jun rollout; cutting off at 8 Jun favours GitHub), #11742, #11486, #13739, #14747, #14592, #14602, #15397, #13046, #11101, #12045.
  - No alias tags exist: releases are tagged per image, so ubuntu-latest is not double counted.
  - The Intel and arm64 builds of each macOS version move together. The 108-day figure is one pipeline stall hitting two images.
- **The "weekly cadence" wording held for the whole window.** It is unchanged at 1 Jan 2025, 1 Sep 2025 and 1 Jun 2026; the last change was in 2022.
  - Lines 71 and 76 carry no hedge. Line 107 says "typically", and hitting ~68–72% of weeks arguably satisfies "typically". Test lines 71/76 and don't call line 107 broken.
- **Family-level view (robust to the per-image objection):** weeks in which no image of the family got a release:

  | Family | Release clock | Readme clock |
  |---|---|---|
  | macOS | 22/102 | 23/102 |
  | Ubuntu | 20/102 | 20/102 |
  | Windows | 16/102 | 21/102 |

- **Scope of "unannounced":** say "no Announcement issue or changelog post". No Intel pause notice exists in the Aug–Dec Announcement issues.

## Most GitHub-favourable defensible headline

The assumptions, all at once:
- Parser fixed and reverted rollouts counted.
- A cycle passes if a version finished in that week or the 3 days before it.
- Holiday weeks, comment-mentioned freezes and the macOS Intel weeks from 24 Aug to 14 Dec are excluded.

**Result: 154 of 924 GA image-weeks (16.7%) had no deployment.** Other GitHub-favourable variants:

| Variant | Result |
|---|---|
| Release clock incl. prereleases, same exclusions | 200/924 (21.6%) |
| Gaps >14 d, release clock incl. prereleases, all Intel images dropped | 88/624 (14.1%) |
| Stale image-days >10 d, same clock, Intel dropped | 17.1% |

The lowest figure GitHub could defend is ≈ 1 in 6 GA image-weeks.
