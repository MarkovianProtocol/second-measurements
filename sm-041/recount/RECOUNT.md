# SM-041 independent recount: runner-images "weekly cadence"

Kill check: the claim is real. The README (lines 71, 76) says "Images are updated on a weekly cadence", and both sources were pulled. ALIVE.

Built from scratch without reading `runner/sm041/` first. Scripts: `scripts/ga_timeline.py` (parses the GA status of every README.md revision), `scripts/recount.py`. Data: `data/releases_all.json` (2,458 releases), `data/readme_log.patch` (`git log -p images/*Readme.md` since 2024-10-01), `data/readme_timeline.json`.

## Choices
- **Clock:** UTC. Primary event = first commit to the per-image Readme carrying a new `Image Version` (deploy finished). Secondary = release `published_at`. Prereleases are kept, because several did reach a Readme. Readme updates later reverted with `Revert "..."` are dropped (10 versions, mostly macOS in Feb–Mar 2025).
- **Unit:** ISO weeks (Mon 00:00Z), counted only when the whole week lies inside 2025-01-01..2026-12-23 and inside the GA interval.
- **GA (my primary):** the README Available-Images row is present without a beta or preview badge, from the commit that adds or promotes it to the commit that removes it. Deprecated-badged rows count as GA.
- **Gaps:** consecutive deployed versions, where the later one falls in the window and the earlier one falls after GA start. Open or terminal gaps are reported separately, not in the >14/>28 counts.

## Results (my windows, deploy clock)
443 of 1,174 image-weeks (37.7%) had no new version. Gaps: 126 over 14 d, 16 over 28 d. On the release clock: 372 of 1,174, 119 over 14 d, 18 over 28 d.
By family: Ubuntu 88/328, Windows 99/289, macOS 256/557.

| image | weeks | empty | >14 | >28 | max d | trailing d |
|---|---|---|---|---|---|---|
| ubuntu20 | 15 | 5 | 3 | 0 | 22.6 | 12.7 term |
| ubuntu22 | 102 | 28 | 13 | 1 | 30.8 | 5.5 |
| ubuntu24 | 102 | 27 | 12 | 2 | 29.0 | **19.5 live** |
| ubuntu22-arm64 | 27 | 4 | 2 | 0 | 21.0 | 5.5 |
| ubuntu24-arm64 | 27 | 5 | 2 | 0 | 21.0 | 5.5 |
| ubuntu26 / -arm64 | 13/13 | 2/2 | 0/0 | 0/0 | 13.9 | 5.5 |
| ubuntu-slim | 29 | 15 | 1 | 1 | 50.0 | 6.4 |
| win19 | 54 | 35 | 6 | 0 | 22.5 | 191.9 term |
| win22 | 102 | 28 | 11 | 0 | 24.3 | 5.5 |
| win25 | 64 | 18 | 8 | 0 | 24.3 | 3.0 term |
| win25-vs2026 | 32 | 11 | 2 | 0 | 23.9 | 5.5 |
| win11-arm64 | 20 | 4 | 0 | 0 | 13.8 | 18.2 term |
| win11-vs2026-arm64 | 17 | 3 | 0 | 0 | 10.0 | 5.5 |
| macos-12 | 3 | 3 | 0 | 0 | – | – |
| macos-13 / -arm64 | 49/49 | 17/18 | 2/3 | 0/2 | 30.1 | 95.4 term |
| macos-14 | 98 | 48 | 12 | 2 | 41.2 | 147.0 term |
| macos-14-arm64 | 95 | 44 | 11 | 2 | 65.7 | 57.2 term |
| macos-15 | 88 | 39 | 11 | 1 | 108.1 | 2.7 |
| macos-15-arm64 | 88 | 38 | 14 | 2 | 49.2 | 2.8 |
| macos-26 | 42 | 27 | 7 | 1 | 108.1 | 2.8 |
| macos-26-arm64 | 42 | 20 | 5 | 2 | 38.0 | 2.8 |
| xcode-27-arm64 | 3 | 2 | 1 | 0 | 19.8 | 6.4 |

Live gaps as of 24 Dec 00:00Z: ubuntu24 has had nothing since 20261129.29 (deployed 4 Dec, release 30 Nov). It is 19.5 d on the deploy clock and 23.3 d on the release clock. Every other GA image is at 7 days or less.

Longest 5 gaps (deploy clock):
1. macos-15 Intel 20260824.482→20261207.896, 28 Aug→14 Dec 2026, **108.1 d**. Commits 07cc2190 → 37e7e2d0.
2. macos-26 Intel 20260824.517→20261208.923, same dates, **108.1 d**. Commits 3b5e6b44 → 55a0dc59.
3. macos-14-arm64, 3 Jul→7 Sep 2026, 65.7 d. This one falls in the deprecated phase.
4. ubuntu-slim, 4 Aug→23 Sep 2026, 50.0 d. Commits 066b3201 → ebade26c.
5. macos-15-arm64, 11 Sep→30 Oct 2026, 49.2 d. Commits f95c0c79 → 4da23071.

Commit links have the form https://github.com/actions/runner-images/commit/<sha>; full URLs are in `out/gaps_deployed.csv`. The 108-day Intel gap is also on the release clock: 24 Aug→8 Dec, 105.9 d.

## Comparison with runner/sm041/out
SM-041 totals: 337/1,027 empty weeks, 124 gaps over 14 d, 15 over 28 d. Mine are 443/1,174, 126 and 16. Almost all of the difference is the GA window. SM-041 ends GA at the announced deprecation start or label move, and starts ubuntu-slim at 29 Jul. When I re-run my code with SM-041's windows (`out_alt/`), I get 332/1,026, 120 and 15. The top 8 gaps then match SM-041 to the minute, so no top gap differs by more than 1 day.

On windows, **SM-041 is right**:
- **ubuntu-slim:** issue #14413 shows version 20260629.59.1 was served with no release and no Readme entry. My May–Jul empty weeks, and the 195-d "gap" I first computed, come from that tracking hole.
- **win25:** the label moved to VS2026 on 8 Jun (#14017), not on the README edit of 6 Jul.
- **win11-arm64:** the label moved on 21 Sep (#14602).
- **Deprecated phases** (win19, macos-13, macos-14): updates stop by design. My 192-d win19 and 147-d macos-14 "terminal gaps" aren't cadence misses.
- Ending ubuntu22 at its 17 Sep deprecation is a scope choice. It drops 14 weeks (2 empty).

Remaining differences, where **I am right**:
1. **SM-041 misses five 2025-08-11 macOS deployments** (macos-13, 13-arm64, 14, 15, 15-arm64). Their Readme commits carry a different bot title: "macOS 14 (20250811) Image Update", e.g. c78176e4, ef8b4f5a. SM-041 lists them as "release_without_readme". Result: +1 false empty week on each image (5 total). It also merges two gaps that should be split, adding 2 spurious >14 d gaps (macos-14 from 6 Aug 2025, macos-15-arm64 from 4 Aug 2025).
2. **SM-041 keeps macos-15-arm64 20250210.664**, which was reverted in 5f2526f9 under a nonstandard title. This has no effect on the counts.
3. **SM-041 puts open and terminal gaps into its >14 count** (ubuntu24 live 20.0 d, win19 terminal 17.5 d). That is defensible if labelled; it isn't wrong, but the headline should say so.
4. **On the release clock, SM-041 drops prerelease releases.** Copying that choice gives exactly their 284. Including them gives 268. Several prereleases did reach a Readme, so dropping all of them undercounts deployments slightly.
5. xcode-27-arm64 covers 4 weeks in SM-041 and 3 in mine, because GA was 23 Nov 16:39Z, mid-Monday. This is trivial.

Recommended fix to SM-041: re-parse Readme history by `Image Version` content rather than commit title. Expected effect: empty weeks 337 → ~332, gaps over 14 d 124 → ~122, and the over-28 count and top gaps unchanged.
