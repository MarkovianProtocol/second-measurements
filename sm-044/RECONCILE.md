# SM-044: our count vs the blind recount (26 Dec 2026)

Recount: `../sm044_recount/` (RECOUNT.md, rows.csv, summary.json), written without reading ours.
Ours after the gate fixes: `out/summary.json` (`headline`, `reconciliation_with_recount`), produced by `scripts/finalize_v2.py`.

| | late updates | bulletins | CVEs | median h past promise | max h |
|---|---|---|---|---|---|
| ours before the component test | 12 | 15 | 33 | 23.2 | 261.2 |
| recount | 12 | 14 | 32 | 23.2 | 261.2 |
| ours final (v2 + fact-check component test) | 11 | 13 | 26 | 20.6 | 261.2 |

The comparison below is on the pre-component-test basis, where both counts used the same rules. The component test (fact-check gate, 26 Dec) is applied afterwards; see the last section.

## Same 12 updates
Both counts name the same 12 late updates (Debian 3, Ubuntu 9). Per-update hours agree to within 0.1 h on all 12. The 0.1 h differences come from the clock end: ours ends when all core GA images were rebuilt on every architecture (SM-040 `all_core_ga_rebuilt`); the recount ends at the last vulnerable amd64 image. Example: Ubuntu 22.04, 9 Nov 2026: ours 15.1 h, recount 15.03 h. The median is the same, (20.6 + 25.8) / 2 = 23.2 h, because both medians sit between the same two updates.

## The one bulletin that differs: USN-8193-1 (libcap2, CVE-2026-4878). Ours is right.
- Update: Ubuntu 24.04, published 20 May 2026 02:19 UTC, .NET rebuilt 20 May 20:45 (6.4 h past the promise).
- The base moved `libcap2` 1:2.66-5ubuntu2.2 -> 1:2.66-5ubuntu2.4. USN-8193-1 (published 21 Apr 2026 15:45 UTC) fixes 24.04 at 1:2.66-5ubuntu2.4. So 2.2 < fixed <= 2.4. Source: `data/raw/osv_Ubuntu.zip`, record `USN-8193-1.json`.
- Every live .NET image in the window still had `libcap2 1:2.66-5ubuntu2.2`: runtime-deps 3/3, runtime 3/3, aspnet 3/3, sdk 4/4. Source: the recount's own pull, `../sm044_recount/dotnet_dpkg.json`. The gate's separate pull of runtime-deps (`data/gate_stale_runtime_deps.json`) shows the same version.
- Why the recount missed it: the recount read Ubuntu's own notice list (`dl/ubuntu/usn_2026.json`, ubuntu.com `notices.json`). That list lacks 27 of the 2,239 notices OSV has for 26 Feb to 25 Dec 2026 (USN-8192-1, 8193-1, 8195-1, 8196-1, 8207-1 to 8211-1, 8429-1 to 8448-1 and others). The gap is on Ubuntu's site, not in the download: the fact-check found `https://ubuntu.com/security/notices/USN-8193-1` (and `.json`) returns 404 (26 Dec 2026), as do USN-8192-1 and USN-8195-1. ubuntu.com's CVE-2026-4878 page lists only USN-8193-2, which says "USN-8193-1 fixed a vulnerability in libcap" (OSV `USN-8193-2.json`, published 23 Jun 2026, covers 14.04-20.04 only). The OSV record `USN-8193-1.json` (published 21 Apr 2026 15:45 UTC) gives the 24.04 fix 1:2.66-5ubuntu2.4. Cite USN-8193-1 via OSV and USN-8193-2. (Fact-check counts 2,240 OSV notices for the period; a boundary difference.) Of the 27, only USN-8193-1 names a package that changed in a late base update.
- Component: the flaw (CVE-2026-4878) is in `cap_set_file()` in the libcap2 library, which the images carry. It passes the component test.
- Effect: one bulletin and one CVE (CVE-2026-4878). The update count, the hours and the median do not change, because the same update already qualified through USN-8229-1 (sed) and USN-8249-1 (dpkg).

## USN-8414-1 (openssl): both exclude it
Both counts drop it from Ubuntu 22.04 (22 Jun) and 24.04 (23 Jun). Every live .NET image already had the fixed libssl3 / libssl3t64, because the runtime-deps Dockerfile runs `apt-get install libssl3` and those images were built 9 Jun 21:35, about 4 h after the USN. Our rows now carry `excluded_reason` for these 2 notice rows (and the matching UBUNTU-CVE record rows).

## Per-image-repo presence (perl, USN-9006-1)
Our rows now have `net_presence` and `net_repos_vulnerable` for every Debian and Ubuntu row, per repo (runtime-deps, runtime, aspnet, sdk), computed from the 126 images the recount pulled. For USN-9006-1 (Ubuntu 24.04, 10 Nov 2026) the result is runtime-deps 1/1, runtime 1/1, aspnet 1/1 vulnerable; sdk 0/2, both already fixed (`git` pulls in `perl`). The fact-check gate later dropped it: the flaw is in Pod::Text (perl-modules-5.38), which runtime-deps, runtime and aspnet do not carry; see the last section. In the other 11 updates every repo carried every vulnerable version.

Cross-check: the gate pulled runtime-deps itself, separately from the recount. On all 96 Debian/Ubuntu rows where both have a runtime-deps version, the two agree (74 vulnerable, 22 already fixed).

## Side feeds (not in either headline)
- Alpine: same three updates, same CVE counts (3.22 Jan: 14; 3.23 Jan: 12; 3.23 Jun: 15).
- Azure Linux 3.0 / CBL-Mariner 2.0: both find 7 updates. The CVE lists differed:
  - Our first count used the OSV Azure Linux dump, which lacks some OVAL entries. It missed Mariner 2.0 on 12 Mar 2026 (openssl 1.1.1k-39, CVE-2025-69421) and three openssl CVEs on Mariner 9 Mar (CVE-2025-69419, CVE-2026-22795, CVE-2026-22796). v2 reads the OVAL files directly and includes them.
  - The recount missed elfutils CVE-2025-1352 (Azure Linux 8 Jul 2025) and ncurses CVE-2025-6141 / CVE-2025-69720 (6 Apr 2026). Both are in OVAL with versions inside the diff.
  - Union, now in `out/summary.json` `side_feeds_not_in_headline`: 7 updates, 31 distinct CVEs.
- Presence in .NET for the side feeds: the recount did not check it. The gate checked runtime-deps only, for 6 of the 7 Azure/Mariner updates and all 3 Alpine updates; all vulnerable. Mariner 12 Mar 2026 is unchecked. runtime, aspnet and sdk are unchecked for all side-feed updates.

## After the fact-check component test (26 Dec 2026)
The fact-check gate (`GATE_factcheck_2026-12-26.md`, M1/S1) asked whether the binary holding each flaw is in the images, not only the source package. Applied to every bulletin (decisions in README, "Component test"):
- USN-9006-1 (perl, 24.04 10 Nov): dropped. Pod::Text is in perl-modules-5.38; runtime-deps/runtime/aspnet have perl-base only; sdk has Pod::Text but was already fixed. The update leaves the headline (12 -> 11).
- USN-8402-1 (systemd): dropped. nspawn and resolved are not in the images (libsystemd0, libudev1 only). No update changes.
- CVE-level drops, no update or hour changes: pcre2 CVE-2026-89157 (32-bit only) and CVE-2026-89158 (libpcre2-32-0, absent); release-not-fixed per the distro CVE record: CVE-2026-5419 (22.04), CVE-2026-41990 (22.04, 24.04), CVE-2026-89162 (22.04, 24.04).
- Applied to the recount's set, the same tests give 11 updates and 12 bulletins; ours is those plus USN-8193-1.

## Unresolved
None in the headline. Side feed: Mariner 2.0 on 12 Mar 2026 has no presence check; the component test was not applied to side-feed rows.
