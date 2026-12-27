# SM-043 blind recount: Ubuntu runner images vs USN fixes

415 (image, USN, binary package) pairs; median exposure 9.73 days; >7 d: 352, >14 d: 90, >28 d: 5. Fixed at publication: 5. Still open at 2026-12-23: 49.

## Per image

| image | pairs | median d | >7 | >14 | >28 | open | last Readme deploy |
|---|---|---|---|---|---|---|---|
| ubuntu22 | 91 | 9.60 | 73 | 18 | 0 | 0 | 2026-12-18 (20261213.390.1) |
| ubuntu22-arm64 | 34 | 9.79 | 28 | 7 | 0 | 0 | 2026-12-18 (20261213.219.1) |
| ubuntu24 | 119 | 10.18 | 105 | 30 | 0 | 19 | 2026-12-04 (20261129.29.1) |
| ubuntu24-arm64 | 64 | 9.19 | 51 | 10 | 0 | 8 | 2026-12-18 (20261213.212.1) |
| ubuntu-slim | 43 | 8.90 | 36 | 11 | 5 | 8 | 2026-12-17 (20261213.83.1) |
| ubuntu26 | 32 | 10.04 | 30 | 12 | 0 | 7 | 2026-12-18 (20261214.36.1) |
| ubuntu26-arm64 | 32 | 8.70 | 29 | 2 | 0 | 7 | 2026-12-18 (20261213.214.1) |

## Five longest

| image | package | USN | published | fixed image deployed | days |
|---|---|---|---|---|---|
| ubuntu-slim | systemd-coredump | USN-8626-1 | 2026-08-10 | 2026-09-23 | 44.15 |
| ubuntu-slim | dnsutils | USN-8648-1 | 2026-08-19 | 2026-09-23 | 35.23 |
| ubuntu-slim | curl | USN-8651-1 | 2026-08-19 | 2026-09-23 | 35.03 |
| ubuntu-slim | curl | USN-8670-1 | 2026-08-24 | 2026-09-23 | 30.04 |
| ubuntu-slim | libssl-dev | USN-8678-1 | 2026-08-25 | 2026-09-23 | 28.99 |

All five: ubuntu-slim had no Readme update between 2026-08-04 (20260728.2.1) and 2026-09-23 (20260922.6.5).

## After 15 Dec 2026 (USNs published 2026-12-15 00:00 UTC onward, unfixed at 2026-12-23)

- **ubuntu24** (last deploy 2026-12-04): USN-9923-1 locales (2026-12-23); USN-9782-2 jq (2026-12-21); USN-9886-1 curl (2026-12-18); USN-9815-1 dpkg (2026-12-16); USN-9815-1 dpkg-dev (2026-12-16); USN-9811-1 wget (2026-12-16); USN-9804-1 sudo (2026-12-15)
- **ubuntu24-arm64** (last deploy 2026-12-18): USN-9923-1 locales (2026-12-23); USN-9782-2 jq (2026-12-21); USN-9886-1 curl (2026-12-18); USN-9815-1 dpkg (2026-12-16); USN-9815-1 dpkg-dev (2026-12-16); USN-9811-1 wget (2026-12-16); USN-9804-1 sudo (2026-12-15)
- **ubuntu-slim** (last deploy 2026-12-17): USN-9923-1 locales (2026-12-23); USN-9782-2 jq (2026-12-21); USN-9886-1 curl (2026-12-18); USN-9815-1 dpkg (2026-12-16); USN-9815-1 dpkg-dev (2026-12-16); USN-9811-1 wget (2026-12-16); USN-9804-1 sudo (2026-12-15)
- **ubuntu26** (last deploy 2026-12-18): USN-9923-1 locales (2026-12-23); USN-9886-1 curl (2026-12-18); USN-9815-1 dpkg (2026-12-16); USN-9815-1 dpkg-dev (2026-12-16); USN-9811-1 wget (2026-12-16); USN-9804-1 sudo (2026-12-15)
- **ubuntu26-arm64** (last deploy 2026-12-18): USN-9923-1 locales (2026-12-23); USN-9886-1 curl (2026-12-18); USN-9815-1 dpkg (2026-12-16); USN-9815-1 dpkg-dev (2026-12-16); USN-9811-1 wget (2026-12-16); USN-9804-1 sudo (2026-12-15)
- ubuntu22 / ubuntu22-arm64: outside GA window after 2026-09-17, not counted.

Also open from before 15 Dec, all ubuntu24 (x64), whose last Readme update is 2026-12-04: USN-9210-1 libicu-dev; USN-9222-1 rsync; USN-9259-2 libsqlite3-dev; USN-9259-2 sqlite3; USN-9289-1 zip; USN-9292-1 jq; USN-9466-1 libssl-dev; USN-9584-1 libicu-dev; USN-9728-1 dbus; USN-9730-1 locales; USN-9755-1 tar; USN-9794-1 binutils. Other images: ubuntu-slim USN-9794-1 binutils; ubuntu24-arm64 USN-9794-1 binutils; ubuntu26 USN-9794-1 binutils; ubuntu26-arm64 USN-9794-1 binutils.

## Method
- Notices: ubuntu.com/security/notices.json, all pages newest→2024-11-21 (3660 notices, raw in raw/). Window 2025-01-01 → 2026-12-23 23:59 UTC, intersected with each image's GA window from sm041 summary.json `ga_windows` (end = deprecation start; open-ended → 2026-12-23).
- Vulnerability filter: dropped titles containing "regression" (96) and notices with no CVE IDs (41); 3445 remained.
- Fixed versions: binary (is_source=false) entries for jammy / noble (24.04 and ubuntu-slim) / resolute (26.04), pockets `security` or `updates` only. Fixes only in esm-*/fips/realtime were dropped (59 pairs): a stock runner can't get them.
- Pair = package name in the "Installed apt packages" table of the image version current at publication. Deploy = committer time of the commit on `main` changing that image's Readme (consecutive identical states collapsed; revert commits are new states; reverted versions keep their deploy).
- Exposure = publication until the first later Readme state with table version >= fixed (own dpkg version comparison, scripts/analyze.py), 0 if already fixed, open = cutoff minus publication (included in median). Fixes deployed after a GA window ended still count. Package dropped from the table would end exposure (happened 0 times).
- Caveat: Readme commit time stands in for rollout; sm041 notes untracked slim deployments.
