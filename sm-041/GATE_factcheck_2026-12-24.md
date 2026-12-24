# SM-041 final fact-check — 24 Dec 2026

Target: `body.html` (draft). Checked against `out/summary.json`, recomputed from `out/image_weeks.csv` / `out/rows.csv` / `out/match.csv`, and against primary sources via gh (live releases, 2,458; per-Readme commit history; issue/discussion threads with author_association). Nothing posted, commented or sent. body.html not edited. Scratch: /private/tmp/claude-501/s/321544399136/scratchpad/fc/

**Verdict: PASS WITH FIXES.** Every headline number recomputes. 4 must-fix wording/fact items, none touches a count.

## Recomputed (all match)
- 326/1,027 deploy, 278/1,027 release; 701 = 68.3%. Platform 190/494, 68/281, 68/252 (release 168, 61, 49). 23 GA tags.
- 776 gaps; >10: 185; >14: 121 (119 closed + ubuntu24 live 20.0 d + win19 17.5 d); >28: 14. rows.csv rounds win19 13 Feb→27 Feb 2025 to 14.0 but it is 14 d 2 min, so a naive `>14` on the CSV gives 120 — not an error.
- 0 of the >14 d gaps announced; 16 overlap comment freezes.
- Christmas 2025: 8/8 missed both weeks, both clocks. Week of 1 Jun 2026: 11/12 deploy (only macos-15-arm64), 12/12 release.
- Favourable floor: 154/924 recomputed from image_weeks flags; release incl. prereleases 200/924 (summary key).
- Median release→Readme lag 2.77 d (968 pairs). Stale days 20.8%/21.1%; gaps >10 23.8%/23.7%. 12 reverted versions; 7 prereleases reached a Readme.
- Live: every other GA image ≤6.9 d on deploy clock.

## Primary-source spot checks (gh, 24 Dec)
- macos-15 Intel: Readme 07cc2190 (28 Aug) → 37e7e2d0 (14 Dec); releases 24 Aug → 8 Dec, none between. ✓
- macos-26 Intel: 3b5e6b44 → 55a0dc59, same. ✓
- ubuntu-slim: 066b3201 (4 Aug) → ebade26c (23 Sep); releases 29 Jul → 22 Sep. ✓
- macos-15-arm64: f95c0c79 (11 Sep) → 4da23071 (30 Oct); 1fe6f117 (31 Jul) → b3f8da29 (7 Sep). ✓
- macos-26-arm64: 0af81b6d (11 Sep) → d490982a (19 Oct); 8d3ea005 → 68958364. ✓
- ubuntu22: 72475160 (17 Apr) → 719b7933 (18 May). ✓
- ubuntu24 live: ab6736e9 4 Dec (20261129.29.1); no ubuntu24 release after 30 Nov; ubuntu22/ubuntu24-arm64/win22 released 8 + 14 Dec, ubuntu26 15 Dec. ✓
- README live: lines 71, 76, 107 (under *Cadence*), 192 verbatim; last README commit c61a8632 27 Nov. ✓
- libssl-dev: ubuntu24 Readme 3.0.13-0ubuntu3.16, arm64 Readme 3.0.13-0ubuntu3.18. ✓

## Quotes and attribution
- #15465: opener mayeut (NONE) — quote exact; reply v-SergeiRadich (CONTRIBUTOR) 7 Dec. ✓
- #14633: opened 25 Aug (account now `ghost`); closed 28 Sep by v-dunjadenic (CONTRIBUTOR), quote exact. ✓
- #14104: v-GeorgyPuzakov (CONTRIBUTOR), target moved from 1–7 Jun to 8–15 Jun "due to deployment freeze". ✓
- #11259: lakshminarayana02, NONE, 1 Jan 2025. ✓ ("no role in the repository" accurate per API.)
- #12720: erik-bershel (CONTRIBUTOR) 19 Sep 2025: "doesn't complete until all runners have updated". ✓
- #11697 macos-14/20250224.833 ✓; #13190 "Version: 20251014.76.1", rolled back 21 Oct ✓; #15208 macos-26 arm64 ✓; #14461 windows-2025 ✓. #12173 not cited on page (only in freeze set) ✓.
- #216000: asker sclutter88 (NONE) 19 Dec; all replies NONE; no staff reply. libssl 3.18 figure from user vishalhabib99. ✓
- setup-node#1236: quote exact, erik-bershel 6 Mar 2025 — but his association in setup-node is NONE (see MUST-FIX 4).

## MUST-FIX
1. **Hand-check sentence is literally false.** Page: "No version, hotfix or Readme change falls inside any of them." c61a8632 (27 Nov, "Remove retired macOS 14 documentation") changed macos-15-Readme.md and macos-26-Readme.md inside the Intel gaps (the skeptic gate noted it). → "No new version or hotfix falls inside any of them; the only Readme commit inside one (27 November) removed macOS 14 documentation and left the version line unchanged."
2. **win19 date.** Page: "windows-2019 before its deprecation in May 2025." #12045: deprecation began 2025-06-01; the gap runs to that date. → "windows-2019, at the start of its deprecation on 1 June 2025."
3. **USN timing.** Page: "three Ubuntu 24.04 security notices published since then". "Then" reads as the 4 Dec rollout; USN-9293-1 (1 Dec) and USN-9466-1 (3 Dec) predate it. → "three Ubuntu 24.04 security notices published after that image was built".
4. **Attribution in setup-node#1236.** Page: "a maintainer wrote". erik-bershel is NONE in actions/setup-node (CONTRIBUTOR on runner-images). Per the gate's own rule → "a member of the runner-images team wrote".

## NOTES
- **win11-arm64 (task item 4): should not stay as a deployment.** #13957 is a hand-written "Add Windows Desktop 11 Arm64 Readme file" PR (one file, staff onboarding, merged 51 min after the release), not the bot's "Updating readme file…" commit, and release 20260419.19 is still flagged prerelease — i.e. per README line 98 its rollout was never marked finished. Line 192's "updated only when deployment is finished" doesn't cover it. Recommend starting the deploy series at c47d2b0e (8 May); keep the window start. Effect: gaps 776→775, >10 185→184, >14 121→120 (118 closed), >28 unchanged, missed weeks unchanged (W18 still has no version). It would also make the recount agree on gaps (reverts dropped: 120). If kept, the page's disclosure is honest, but the "121" then rests on a non-deployment.
- "Every figure is given on both" overstates the page: gap counts, longest gaps, Christmas/June weeks are deploy-clock only on the page. → "The main figures are given on both; all are in summary.json."
- "Both run on one build pipeline." is inferred from simultaneous releases, not shown. → "The two move together: their versions were released on the same days."
- "its 8 longest gaps match ours to the minute": the recount drops reverts, so it matches our reverts-dropped top 8 (with macos-14-arm64 48.0 / macos-14 41.2), not the reverts-counted list the page shows. Add "with reverts dropped".
- "The 8 longest gaps … checked by hand": the skeptic gate checked the pre-patch top 8. This check re-verified 6 of the current top 7 plus the live gap, so the claim now holds for those; the 37.0 d macos-14-arm64 2025 gap was not re-checked.
- README.md says xcode-27 GA "16:39 UTC"; commit 6d72cf29 is 15:39:36Z. Page ("Monday afternoon") is fine either way; fix the README.
- "30 days after publication" = 23 Jan only if published 24 Dec; update the date if it slips.
- Prior art lines match PRIOR_ART.md (derekchia excerpt disclosed as excerpt; dev.to 5 Aug 2026 "runner-drift", method only).

## VOICE
No coined phrases or contentless closers found. "Some weeks miss everywhere at once." is a borderline aphorism. Plainer: "In some weeks every GA image missed." The overclaims are MUST-FIX 1 and the two NOTES above ("every figure", "one build pipeline").
