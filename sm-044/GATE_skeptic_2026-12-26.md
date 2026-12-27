# SM-044 skeptic gate — 26 Dec 2026

**Verdict: MUST-FIX (not fatal).** The 21-of-45 count stands. Version matching and timing hold on every row I re-derived. One advisory bundle is wrong: the .NET images already had that fix. Fixing it removes 30 of 173 pairs and 1,238 CVE-hours. The headline unit also needs to change.

Kill condition checked first: "the rows can't be traced to SM-040 events or to real package changes." It did not trip. All 21 keys are SM-040 late rows (`late_12h=True`), and every matched package changes in the base digest diff.

Scratch scripts (not part of the count): `/private/tmp/claude-501/s/863230873398/scratchpad/chk/{hand.py,stale.py,deb.py,floor.py}`.

## 1. Hand-checks (21 advisory rows, end to end): pass
I re-read the raw OSV records (`data/raw/osv_*.zip`) and the old/new versions in `data/{hub,mcr}_diffs.json`. Advisory fixed version vs old/new, the publication date, and the h arithmetic all agree with `out/rows.csv` for: DSA-5895-1, DSA-6281-1, DSA-6294-1, DLA-4880-1, USN-8477-1 (26.04 + 22.04), USN-9006-1, USN-8414-1 (x2), USN-8284-1 (x2), USN-8319-1 (x2), USN-8362-1 (x2), USN-8402-1 (x2), USN-8974-1 (x2), USN-8996-1 (x2), USN-8249/8193/8229-1, ALPINE-CVE-2025-15467 (3.22 + 3.23), ALPINE-CVE-2026-34180, AZL-92837, AZL-80279 and AZL-75585.

Worked example: 26.04 tar. Base 27 Jun 11:19:49 + 12 h = 27 Jun 23:19:49. Rebuilt 8 Jul 20:31. That is 261.2 h. ✓

## 2. MUST-FIX A: USN-8414-1 (openssl) is false in two events
The relevance test (item 4) was to pull the stale .NET `runtime-deps` amd64 image in effect during each window from MCR and read its package DB. All 21 headline updates were checked, 2–8 images each.

- Ubuntu 22.04, 22 Jun: the stale images (built 9 Jun 21:35) already have `libssl3 3.0.2-0ubuntu1.25`, which is the fixed version.
- Ubuntu 24.04, 23 Jun: the stale images already have `libssl3t64 3.0.13-0ubuntu3.11`, also fixed.

Cause: the .NET Dockerfiles run `apt-get install … libssl3`, which upgrades a named package to the archive version at build time. USN-8414-1 went out 9 Jun 17:14, about 4 h before that build.

Every other row checks out:
- Each package is present in the stale image at a vulnerable version. That covers busybox, libssl3/libcrypto3 on Alpine, Azure glibc/openssl-libs/zlib/libarchive/ncurses-libs/nghttp2/libsolv/elfutils-libelf, Mariner gnupg2/expat, Debian liblzma5/libgnutls30/libgcrypt20/apt, and Ubuntu tar/perl-base/libpcre2/apt/dpkg/sed/libcap2/libgnutls/libgcrypt/liblzma5/libsystemd0.
- No headline package is removed by the .NET images.

**Fix:** add the stale-image check to the pipeline and drop the two USN-8414-1 rows. Also drop the matching UBUNTU-CVE openssl rows from the broad variant.

Corrected numbers:
- All notices: 21 updates, 83 distinct CVEs (unchanged, because Alpine carries the same CVEs), **143 pairs, 5,085 CVE-hours**.
- Strict (USN/DSA/DLA only): 12 updates, **15 bulletins, 33 CVEs, 75 pairs, 2,751 CVE-hours**, median per update 23.2 h.

Add a method line saying the .NET images apt/apk-install libssl, libc6 and zlib, so the base diff alone over-counts those packages.

## 3. MUST-FIX B: change the headline unit
CVE-hours mostly measure bundle size. In the formal set, three bulletins (USN-8414-1 at 15 CVEs, USN-8284-1 at 13, DSA-6281-1 at 12) account for 2,557 of 3,988 CVE-hours (64%). Each Alpine OpenSSL bump adds 12–15 "advisories".

The unit a Microsoft engineer would accept is the **late update carrying a fix from a published bulletin**, plus **hours past the promise per update**. Hours per update = rebuild − max(base + 12 h, earliest qualifying bulletin).

Proposed headline: "12 of 45 late updates carried a fix from a published USN/DSA/DLA (15 bulletins). Median 23 h past the promise per update, max 261 h (Ubuntu 26.04 tar, USN-8477-1)."

Keep the CVE counts and CVE-hours as secondary figures, with the bundle caveat. Don't count Alpine/AZL "advisories", because they are per-CVE feed records.

## 4. Advisory dates: no flips
- **DSA/DLA end of day (23:59:59):** no event flips. Every DSA/DLA date is more than 12 h before base + 12 h. The closest is DLA-4880-1: 4 Nov at the latest, against a clock start of 5 Nov 20:49.
- **Alpine:** the fix is in the base image itself, so the repo had it by base time. Only the date of the secdb entry is unknowable. That is why the floor leaves Alpine out.
- **Azure OVAL `advisory_date`:** it is already later than the OSV `published` date. For example, AZL-80279 is 20 Mar on OSV and 6 Apr in OVAL; AZL-75585 is 27 Jan on OSV and 24 Feb in OVAL. So the current choice already favours Microsoft.

## 5. SM-040 consistency: OK
- All 21 updates are within the 45.
- Lags come unchanged from SM-040 `rows.csv`.
- No window overlaps another in the same family.
- None of the 45 was superseded within 12 h, so no supersession rule is needed.
- The class split 3/3/9/5/1 = 21 checks out.

## 6. What a .NET maintainer would call wrong (MUST-FIX C, disclosure)
- 3 of the 12 formal updates fall in the announced #7258 migration week: 22.04 on 22 Jun, 24.04 on 23 Jun and 26.04 on 27 Jun. That includes the 261 h headline worst case.
- 22.04 on 29 Jun (213 h) falls just outside that window but was rebuilt in the same 8 Jul batch. Say so next to the worst case.
- Several fixes are in tools a runtime container rarely runs (tar, perl, apt, dpkg, sed). The README's note that exploitability isn't assessed should sit beside the headline, not only under Weak points.

## Microsoft-favourable floor
All choices at once: formal bulletins only, DSA/DLA at 23:59:59, clock ends at the first .NET image rebuilt, announced windows dropped, USN-8414-1 dropped, and the clock starts at max(base + 12 h, bulletin).

**9 late updates, 11 bulletins, 28 CVEs, 38 pairs, 999 CVE-hours. Per update: median 15.0 h past the promise, total 472 h, max 213.0 h.**

| h past promise | update | bulletins |
|---|---|---|
| 213.0 | Ubuntu 22.04, 29 Jun 2026 | USN-8477-1 (tar) |
| 176.2 | Ubuntu 24.04, 10 Nov 2026 | USN-9006-1 (perl) |
| 25.7 | Ubuntu 22.04, 4 Nov 2026 | USN-8974-1 (pcre2) |
| 20.6 | Debian bookworm-slim, 11 Jun 2026 | DSA-6281-1, DSA-6294-1 |
| 15.0 | Ubuntu 22.04, 9 Nov 2026 | USN-8996-1 (apt) |
| 11.2 | Ubuntu 24.04, 9 Nov 2026 | USN-8974-1, USN-8996-1 |
| 5.8 | Ubuntu 24.04, 20 May 2026 | USN-8193/8229/8249-1 |
| 2.3 | Debian bookworm-slim, 8 Apr 2025 | DSA-5895-1 (xz) |
| 2.1 | Debian bookworm-slim, 5 Nov 2026 | DLA-4880-1 (apt) |

The step-by-step sequence, in CVE-hours from formal bulletins:

| step | CVE-hours |
|---|---|
| draft | 3,988 |
| DSA/DLA end of day | 3,988 |
| first image rebuilt | 3,977 |
| drop announced windows | 999 |
| drop USN-8414-1 | 999 (already gone with the windows) |
