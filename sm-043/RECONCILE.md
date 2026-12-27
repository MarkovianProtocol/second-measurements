# SM-043: our count vs the blind recount (`../sm043_recount/`)

Done 26 Dec 2026. Scratch script: `/private/tmp/claude-501/s/863230873398/scratchpad/sm043rc/rec.py` (reads both `rows.csv` files; changes nothing).

**Outcome.** Five adjustments turn the recount's numbers into ours exactly: 354 pairs, median 9.73 d, 297 over 7 d, 74 over 14 d and 6 over 28 d. This was re-run after fact-check F5 added ubuntu-slim USN-8625-1. Before F5 the figures were 353 / 296 / 73 / 5, and they also matched exactly. After them no (image, USN) pair differs by more than 0.02 d. Two of the five were recount errors, and our count keeps its choice on the other three. One finding goes the recount's way: our freeze list was incomplete, and it is fixed below.

| step | n | median | >7 d | >14 d | >28 d |
|---|---|---|---|---|---|
| recount as published (image × USN × package rows) | 415 | 9.73 | 352 | 90 | 5 |
| 1. collapse to (image, USN) pairs, max over packages | 345 | 9.73 | 293 | 70 | 5 |
| 2. our cutoff: 23 Dec 00:00Z, not 23:59 (drops USN-9923-1; open pairs −1 d) | 340 | 9.74 | 283 | 69 | 5 |
| 3. unescape `\~` in Readme versions (5 rows) | 340 | 9.74 | 287 | 69 | 5 |
| 4. stop at GA end (ubuntu22, ubuntu22-arm64) | 340 | 9.73 | 285 | 67 | 5 |
| 5. add vulnerability USNs with no CVE id, and ubuntu20 | 354 | 9.73 | 297 | 74 | 6 |
| ours | 354 | 9.73 | 297 | 74 | 6 |

## Each difference

1. **Unit, 415 vs 354, and 90 vs 74 over 14 d. Explained.** The recount counts one row per (image, USN, package). Ours counts one per (image, USN) and takes the longest package. A USN that covers two listed packages, such as sqlite3 + libsqlite3-dev or dpkg + dpkg-dev, counts twice in the recount. Collapsing its rows gives 345 pairs and 70 over 14 d. We keep pairs. The page says "image-notice pairs" and gives the notice count with it.
2. **Cutoff. Explained, ours kept.** The recount measures open items to 23 Dec 23:59Z and so includes glibc USN-9923-1 (23 Dec 21:12Z, 5 pairs). Ours stops at 23 Dec 00:00Z, the end of the SM-041 window. USN-9923-1 is on the page as current status, not in the headline.
3. **Fixed at publication, 5 vs 0. A recount error.** The recount read Readme versions with the Markdown escape left in (`2:21.1.4-2ubuntu1.7\~22.04.15`). `\` sorts above `~`, so five xvfb/libgbm-dev rows (USN-7299-1, 7573-1 and 7846-1 on ubuntu22; USN-8427-1 on ubuntu22 and ubuntu22-arm64) looked already fixed. Unescaped, they are one revision behind, as ours has them. Ours is right.
4. **GA end. Explained, ours kept.** ubuntu22 and ubuntu22-arm64 left GA on 17 Sep 2026 (#14254). For USN-8737-1 (glibc) and USN-8775-1 (SQLite) ours stops the clock at GA end, which favours GitHub. The recount runs on to the 25 Sep deploy.
5. **Notices without CVE ids, and ubuntu20. A recount omission.** The recount dropped every notice with no CVE id. Three of those are titled "vulnerability": USN-8092-1 sudo, USN-8625-1 OpenSSL and USN-8945-1 XZ, 12 pairs between them. Since F5 these include ubuntu-slim USN-8625-1. We time it from slim's first tracked deploy on 4 Aug, not from publication on 30 Jul, which gives 49.98 d (`clock_start` column). The recount has no such rule. It would have skipped the pair anyway, for two reasons: the notice has no CVE id, and the recount has no slim Readme state before 4 Aug. So this is a difference of scope, and our extra pair is a choice the recount cannot check. The recount also has no ubuntu20 history, which leaves out 2 pairs in Jan 2025, before the 1 Feb 2025 GA end. Ours keeps all of them.
6. **ESM, FIPS and realtime fixes (59 pairs dropped by the recount). No change.** Every one of our 424 vulnerability rows takes its fixed version from the `security` or `updates` pocket of the USN; the check found 0 exceptions. `count.py` filtered these pockets from the start, so ours never included any ESM, FIPS or realtime fix.
7. **Freeze list. The recount is right, and ours is fixed.** Our `freeze_test.json` listed only the USNs published after each image's last deploy (curl 9886-1, jq 9782-2, glibc 9923-1). Images deployed on 17–18 Dec were built on 13–14 Dec, so they lack every fix published in between. The Readme at each image's last deploy against each USN's fixed version (`finish.py` → `STATUS_2026_12_26`) shows:
   - **Unshipped in all five open GA images** (ubuntu24, ubuntu24-arm64, ubuntu-slim, ubuntu26, ubuntu26-arm64): binutils USN-9794-1 (14 Dec), sudo USN-9804-1 (15 Dec), wget USN-9811-1 (16 Dec), dpkg USN-9815-1 (16 Dec), curl USN-9886-1 (18 Dec) and glibc/locales USN-9923-1 (23 Dec). The recount's ≥15 Dec list omits binutils only because of its date filter; its "before 15 Dec" list has binutils on all five.
   - **jq USN-9782-2** (21 Dec): unshipped in the three 24.04-based images. 26.04 is not in the notice.
   - **ubuntu24 x64 only**, ten more: rsync 9222-1, zip 9289-1, ICU 9210-1 and 9584-1, jq 9292-1, SQLite 9259-2, OpenSSL 9466-1, glibc 9730-1, D-Bus 9728-1 and tar 9755-1. That is 17 in all on ubuntu24. The recount has the same set.

   Both lists were right for the question each asked. The page now reports what each image is missing, not only what came out after its last deploy.

## Also corrected in passing
- Reverts-dropped sensitivity: `out/summary_reverts_dropped.json` gives median 9.73, 74 pairs over 14 d and 7 over 28 d after F5 (73 and 6 before it).
- README "longest outside slim": USN-8565-1 SQLite shares the 25.04 d with jq USN-8202-1 (23 Apr → 18 May 2026, ubuntu22 and ubuntu24).
- `data/raw/ubuntu_cve/`: replaced the 504 HTML files from the first run with JSON records. Retrieved: 101 of the 102 distinct CVEs needed for the status table. Missing: CVE-2026-41256, part of jq USN-9292-1 (504 three times). The 3 June-freeze OpenSSL records (CVE-2026-34182, -34183, -7383) are still HTML; nothing on the page uses them. Backup: `data/raw/ubuntu_cve.bak_20261226_fix/`.
