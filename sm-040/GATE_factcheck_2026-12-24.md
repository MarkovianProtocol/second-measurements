# SM-040 fact-check gate — 2026-12-24

Draft checked: `body.html` (15,840 bytes, 23 Dec 19:05). body.html not edited.

Verdict: **PASS WITH FIXES** (4 must-fix, all wording/labels; no number in the headline changes).

## What was checked and held

**Recomputed from `out/rows.csv`** (filter: not superseded within 12 h, ≥1 core GA image in scope):
- Linux 273 / late 45 (16.5%) / >24 h 26 / >48 h 15 / median 3.13 / max 273.19. Windows 162 / 10 / max 365.0.
- Per-family table: every cell matches (Debian 35/7/3/1/−0.25/253.9; Alpine 18/3/3/3/1.38/67.6; Ubuntu 92/9/7/4/3.33/273.2; Azure Linux 95/21/10/6/3.43/131.6; CBL-Mariner 33/5/3/1/3.47/91.5). Columns sum to totals.
- Buckets 12–24 / 24–48 / 2–7 d / >7 d = 19 / 11 / 11 / 4.
- Package classes of the 45: 37 changed (11 marker-only → 26 real), 2 no change (bookworm 7 Apr, 24 Jun), 6 unknown (all AL4).
- 44 of 45 with first rebuild >12 h; bookworm 7 Apr 2026 per-arch from events_debug: amd64 7.4 h (8 images), arm32 31.4 h, arm64 31.4–31.5 h.
- Announced-window tags on late rows: #7258 ×7, #6527 ×4 = 11; minus the acknowledged Alpine 3.23 = "ten others". Correct.
- Favourable sequence: 16 no-change events in total (273→257), 11 marker-only (→246), 16 AL4 events / 6 late (→230, 26 late), last step drops 7 events / 5 late (1 left in #6527, 4 in #7258) → 21/223 = 9.42%. Matches summary.json. 39/257 without AL4, snapshot-provable 10 (includes the four longest), episodes 21: from summary.json.
- Overwritten tag rows: a3546fb2 4.22 h, a333b323 2.85 h ("within 5 hours" holds).
- 287 image-info commits since Nov 2024 (git log in data/versions) and 26,351 build records (data/dotnet_rows.json).

**Primary sources, top 4 plus two more:**
- ubuntu.azurecr.io `_manifests` (live): 26.04 b5d8146c createdTime 2026-06-27T11:19:49Z; 22.04 9ef2baf8 2026-06-29T11:30:01Z; 24.04 c7961894 2026-11-10T20:13:11Z.
- repo-info commit 19aa9237 (gh): 2026-07-14T03:57:04Z, bookworm-slim.md lists amd64 index 63a496b5. local/bookworm-slim.md at 857995d vs parent: xz-utils 5.4.1-1 → 5.4.1-1+deb12u1, base-files deb12u14 → u15.
- dotnet/versions raw image-info at 40886c6, 5c438aa, 55dceb8: runtime-deps resolute/jammy/noble carry the new base digests; max core-repo `created` = 8 Jul 20:31:21 (resolute), 8 Jul 20:30:58 (jammy), 24 Jul 17:53:18 (bookworm), 18 Nov 16:30:10 (noble).
- Ubuntu package versions match data/mcr_pkg_diff.json (perl-base 5.40.1-7ubuntu0.1, tar 1.35+dfsg-4ubuntu0.1; perl-base 5.34.0-3ubuntu1.7; perl-base 5.38.2-3.2ubuntu0.7).
- MCR catalog (live): cbl-mariner/base/core 2.0.20260311 created 2026-03-12T21:00:35; azurelinux/core 4-2026111101-distroless-minimal 2026-11-11T16:55:48.

**Quotes / references:**
- Live README line 104: policy quote is exact.
- #5062 (issue, OPEN, created 2023-12-14, lbussell): quote exact; triage comments 2023-12-15, 2024-10-14, 2025-01-06 ("last in January 2025" holds).
- #7258 (issue, 24 Jun 2026, "Alpine critical CVE fix not available"): maintainer "Apologies for the delay - we are in the middle of migrating to a new system for tracking base image versions this week and it looks like these got missed." Quote fragment exact; "apologised" holds; rebuilt and closed.
- #6367, #6527, #7233: all discussions in category Announcements. #6367 = April 2025 Windows update rolled back by the Windows Containers team, done 24 Apr; #6527 = Microsoft Artifact Registry publishing issue, 8–10 Jul 2025; #7233 = publishing infrastructure delay 9 Jun 2026, resolved 10 Jun 05:37. Descriptions hold.
- #7448: issue, 27 Oct 2026, aspnet:10.0-alpine-composite. Holds.
- Tekin, Suciu, Kwag, Kwon, Dumitraș, "Death Is Not the End: A Longitudinal Study on the Impact of Automatic Updates on Container Vulnerability Lifespans", IEEE S&P 2026. §4.2: "640,527 implicit updates … within 3.7 days on average (median: 1 day)". Holds.
- Recount comparison (29/15 vs 29/14; bookworm 24 Jun 24.7 vs 22.2 h; 55.9 h false miss): matches RECOUNT.md.

## MUST-FIX

1. **Debian label is wrong.** All 35 counted Debian updates are `debian:bookworm-slim`; no trixie or bullseye-slim update is in the count.
   - Page: `Debian bookworm, trixie, bullseye-slim`
   - Fix: `Debian bookworm-slim`. README.md table has the same label.

2. **Ubuntu 26.04, 27 June contradicts "ten others".** The row is tagged with the #7258 window (22–28 Jun) and is one of the ten, and it is dropped in the last favourable step (that is why the worst becomes 254 h). The next sentence then says no announcement covers it.
   - Page: `Ten others fall inside the announced problem windows described below. We found no issue or announcement covering the Ubuntu updates of 27 and 29 June, the Debian update of 14 July or the Ubuntu 24.04 update of 10 November.`
   - Fix: `Ten others fall inside the announced problem windows described below, among them the Ubuntu 26.04 update of 27 June, though no issue names it. We found no issue or announcement covering the Ubuntu 22.04 update of 29 June, the Debian update of 14 July or the Ubuntu 24.04 update of 10 November.`

3. **#7258 reporter did not quote the policy.** The issue says "Your documentation says images are rebuild within 12 hours after base image is changed."
   - Page: `In June 2026 a user quoted it in an issue about a late Alpine rebuild`
   - Fix: `In June 2026 a user cited it in an issue about a late Alpine rebuild`

4. **Date arithmetic.** 23 Jan 2027 is 31 days after 23 Dec 2026.
   - Page: `or on 23 January 2027, 30 days after this count.`
   - Fix: `or on 22 January 2027, 30 days after this count.`

## NOTES

- "The longest" list skips AL4 12 Nov (107.9 h) and 13 Nov (83.8 h, two families), so 108 h ranks above the listed CBL-Mariner 92 h and 84 h above the listed Alpine 68 h. Either say "The longest in each family" or add "two more Azure Linux 4.0 updates on 12 and 13 November took 108 and 84 hours" to the AL4 line.
- #7258 is a maintainer reply in an issue, not an announcement; the 22–28 June "week" is inferred from "this week" on Wed 24 June. "Microsoft's announced problem windows" stretches for that one; consider "announced or acknowledged".
- "`out/summary.json` with every number on this page": 287 commits, 26,351 records, 2.1 h build-to-commit median, recount and Tekin figures are not in it. Say "the numbers on this page" or "the measured numbers".
- 2.1 h median build-to-commit was not recomputed here (taken from the skeptic gate).
- Times are truncated, not rounded (22.04 rebuild 20:30:58 shown as 20:30). Consistent across the list; fine.
- VOICE: "So the policy text covers Windows and the pipeline does not." restates the paragraph and is an X/Y-not inversion; cut it, the paragraph already says both facts. "We found no earlier measurement of the .NET 12-hour policy." is a search result, not a "first" claim; acceptable. "This leans further toward Microsoft than it looks:" acceptable; could be "This still favours Microsoft:". No other coined phrases or empty closers found.
