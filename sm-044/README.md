# SM-044 (draft, not published): which security fixes sat in the base image while the .NET images were late?

Follow-up to SM-040 (`../sm040/`). SM-040 found 45 of 273 Linux base-image updates where Microsoft's .NET images were not fully rebuilt within the promised 12 hours. This asks: during each late window (base published -> last core GA .NET image rebuilt), which fixes named in a distro security notice were in the new base but not yet in .NET, and for how many hours past the promise.

## Kill check (done first): ALIVE
Kill condition: fewer than ~5 late updates carry a fix named in a published security notice, or the mapping fails for most distros. Result: 21 of 45 late updates carry one (12 if only USN/DSA/DLA count). Mapping worked for Debian, Ubuntu, Alpine, Azure Linux 3 and CBL-Mariner 2. It could not be done for the 6 Azure Linux 4 events (no package database in the image).

## Status (26 Dec 2026): v2 after the skeptic gate, the blind recount and the fact-check gate. Draft, not published. DOI pending.
Page draft: `body.html`. Gate: `GATE_skeptic_2026-12-26.md` (must-fixes A, B, C applied). Reconciliation: `RECONCILE.md`. Script: `scripts/finalize_v2.py` (reads `out/rows_first_count.csv`, the first-count rows; see "Rerunning the count" below).

## Rerunning the count (added 27 Dec 2026)
`python3 -I scripts/finalize_v2.py` writes `out/rows.csv` and `out/summary.json`. It needs only files in this folder (plus SM-040's `out/rows.csv` at `../sm040/`); in the second-measurements repository, `python3 rerun.py sm-044` sets that up from the two Zenodo archives and compares the numbers.

The first published version could not be rerun from its Zenodo archive. `finalize_v2.py` read two files that were never published (`out/rows.csv.bak_20261226_fix` and `out/summary.json.bak_20261226_fix`) and opened the full OSV dumps (`data/raw/osv_Ubuntu.zip`, 1.0 GB, and `osv_Debian.zip`), which the archive leaves out. Fixed without changing any output: `out/rows.csv` and `out/summary.json` are byte-identical before and after.
- `out/rows_first_count.csv` is the first-count file `finalize_v2.py` starts from. It is byte-identical to the `out/rows.csv` that `scripts/finalize.py` writes from `data/match_raw.json`.
- `out/summary_first_count.json` is the first-count summary. It is `finalize.py`'s summary plus four things added during the first count by a step that is not in the scripts: the `strict_usn_dsa_dla_only` block and, under `headline_notice_backed`, `severity_by_distinct_cve`, `worst_five_updates` and an empty `cve_hours_by_update`. `finalize_v2.py` only copies these into `first_count_before_gate`, `meta.dropped_no_cve_advisories` and `coverage`.
- `data/advisories_used.json` holds the 152 OSV records the count uses: the advisory record behind each of the 199 candidate matches in `data/match_raw.json` (including the ones later dropped or excluded) and, for Debian and Ubuntu, the distro CVE record of every CVE they name. Each record is the exact text of the dump member, with its sha256; the sha256 and size of all four dumps are under `sources`. `scripts/extract_advisories.py` writes it from the dumps, and `--verify` checks every record against them. `finalize_v2.py` now always reads this file, never the dumps.
- `finalize_v2.py` reads the recount files from `../sm044_recount/` if that folder exists, else from `recount/` here (byte-identical copies).
- `scripts/match.py`, which built `data/match_raw.json`, still needs all four dumps. They are in the site folder.

## Headline (out/summary.json `headline`), after the fact-check gate (GATE_factcheck_2026-12-26.md)
- Unit: a late update carrying a fix from a formal USN/DSA/DLA bulletin, published before the .NET rebuild, while the binary package holding the flaw was still at the vulnerable version in at least one live .NET image, and the distro's CVE record lists a fix for that release.
- **11 of 45 late updates** (Debian 3, Ubuntu 8), **13 bulletins**. Hours past the 12 h promise per update: **median 20.6, max 261.2** (Ubuntu 26.04 tar, USN-8477-1), total 640.5. 5 over 24 h, 2 over 7 days.
- Every qualifying bulletin predates its base image, so hours past promise = SM-040 lag - 12.
- Secondary only (bundle-size caveat): 26 distinct CVEs, 61 update-CVE pairs, 2,169 CVE-hours.
- Disclosure: 3 of the 11 (22.04 22 Jun, 24.04 23 Jun, 26.04 27 Jun, incl. the max) fall in the #7258 week (22-28 Jun 2026). The 213 h Ubuntu 22.04 update of 29 Jun is outside it but was rebuilt in the same 8 Jul batch.
- Microsoft-favourable floor: 8 updates, 10 bulletins, median 13.1 h, max 213.0 h, total 295.5 h.
- Critical-CVE check (`critical_cve_check`, NVD JSON in `data/raw/nvd/`): of 26 counted CVEs, two are Critical in NVD's own score: CVE-2026-42010 (9.8) and CVE-2026-33845 (9.1), both GnuTLS (DSA-6281-1, USN-8284-1). Red Hat: 7.1 / 7.5; Ubuntu priority medium; Debian unassigned. The images live in the Debian 11 Jun, Ubuntu 22 Jun and 24 Jun windows were all built 9 Jun 2026 (monthly second-Tuesday rebuild) with pre-fix GnuTLS, although the fix was in the archive from 19 May (Debian) / 20 May (Ubuntu). GnuTLS comes from the base; in sdk it is also a dependency of libcurl3-gnutls (via git), so the CVE Update Policy's "transitive dependencies" wording may cover sdk. NVD's CVE History API (`data/raw/nvd/h_CVE-2026-*.json`) shows the Critical scores were added at Initial Analysis on 5 May 2026 03:03 UTC (CVE-2026-33845) and 13 May 2026 13:54 UTC (CVE-2026-42010), before both distro fixes and the 9 Jun rebuild. Fix dates for the rebuilt images: Debian 12 Jun and Ubuntu 22.04 25 Jun are seen in pulled images (deb12u7, 1.9); the Ubuntu 24.04 25 Jun fix is taken from SM-040's rebuild record, not a pulled image.

## Component test (fact-check M1/S1), every headline bulletin
Images carry (from `../sm044_recount/dotnet_dpkg.json`, 126 images): libsystemd0, libudev1, perl-base, libpcre2-8-0, liblzma5, libgnutls30(t64), libgcrypt20, libcap2, dpkg, sed, tar, apt/libapt-pkg in all four repos; perl, perl-modules-5.38 (24.04), git, libcurl3-gnutls in sdk only; never systemd, systemd-container, systemd-resolved, libpcre2-16-0, libpcre2-32-0, libcap2-bin, xz-utils.
- KEEP DSA-5895-1, USN-8362-1 (xz): flaws in liblzma decoder/index code -> liblzma5 present.
- KEEP DSA-6281-1, USN-8284-1 (gnutls28): all flaws in the library -> libgnutls30 present. Drop CVE-2026-5419 on 22.04 only (Ubuntu record: no 22.04 fix).
- KEEP DSA-6294-1, USN-8319-1 (libgcrypt20): CVE-2026-41989 in gcry_pk_decrypt (library). Drop CVE-2026-41990 (Dilithium) on Ubuntu: 22.04 not affected; 24.04 fixed only in the Ubuntu Pro FIPS-updates build.
- KEEP USN-8193-1 (libcap2): cap_set_file() is in the libcap2 library.
- KEEP USN-8229-1 (sed), USN-8249-1 (dpkg-deb ships in dpkg), USN-8477-1 (tar), DLA-4880-1/USN-8996-1 (apt client).
- KEEP USN-8974-1 (pcre2), less CVE-2026-89157 (32-bit platforms only; amd64 measured), CVE-2026-89158 (pcre2_compile_32, libpcre2-32-0 absent), CVE-2026-89162 (no 22.04/24.04 fix in Ubuntu record).
- DROP USN-8402-1 (systemd): CVE-2026-40226 is nspawn (systemd-container), CVE-2023-7008 is resolved; neither binary is in any image.
- DROP USN-9006-1 (perl): CVE-2026-82560 is in Pod::Text (perl-modules-5.38). runtime-deps/runtime/aspnet have perl-base only; sdk has it but was already fixed. Update 24.04 10 Nov leaves the headline (176.3 h on perl-base alone).
- Recorded per row in `out/rows.csv` (`cve_ids_counted`, `cve_drop_notes`, `excluded_reason`, `in_headline`) and in summary.json `headline.component_test_drops`.
- Not applied to side-feed (Alpine/Azure/Mariner) rows.

## What changed from the first count
- Gate fix A: USN-8414-1 (openssl) dropped in Ubuntu 22.04 22 Jun and 24.04 23 Jun. Every live .NET image already had the fixed libssl3/libssl3t64 (runtime-deps runs `apt-get install libssl3`; images built 9 Jun 21:35, USN 9 Jun 17:14). Rows carry `excluded_reason`.
- New row columns: `net_presence` (per repo: runtime-deps, runtime, aspnet, sdk), `net_repos_vulnerable`, `net_presence_source`, `last_vulnerable_amd64_rebuild`, `gate_runtime_deps_crosscheck`, `excluded_reason`, `in_headline`.
  - Debian/Ubuntu presence: dpkg status of the 126 live .NET images pulled from MCR by the recount (`../sm044_recount/dotnet_dpkg.json`, `window_images.json`), matched on source package. Cross-checked against the gate's own runtime-deps pull (`data/gate_stale_runtime_deps.json`): 96 rows, all agree.
  - perl USN-9006-1 (24.04, 10 Nov): vulnerable in runtime-deps/runtime/aspnet, already fixed in both sdk images (git pulls perl). Superseded by the component test: the flaw is in Pod::Text, not in perl-base, so the update is out of the headline.
  - Alpine/Azure/Mariner presence: runtime-deps only (gate pull); runtime/aspnet/sdk not checked; Mariner 12 Mar 2026 not checked.
- Side feeds now read Azure Linux / Mariner OVAL directly: the OSV Azure dump missed Mariner 12 Mar 2026 (openssl CVE-2025-69421) and three openssl CVEs on Mariner 9 Mar. Side feeds: Alpine 3 updates / 29 CVEs; Azure Linux 3.0 + Mariner 2.0 7 updates / 31 CVEs. Not in the headline.
- Recount reconciliation (before the component test): same 12 updates, same median and max. Recount has 14 bulletins / 32 CVEs; the difference is USN-8193-1 (libcap2, CVE-2026-4878, 24.04 20 May), which is missing from ubuntu.com's notice list (404) but in OSV and cited by USN-8193-2. Ours is right; see RECONCILE.md.

## First count (superseded; kept in out/summary.json `first_count_before_gate`)
- Late updates carrying a noticed fix whose notice existed before the .NET rebuild: **21 of 45** (Debian 3, Alpine 3, Ubuntu 9, Azure Linux 3.0 5, CBL-Mariner 1).
- Distinct CVEs: **83**; update-CVE pairs: 173.
- CVE-hours beyond the 12 h promise: **6,323** total; median per pair **35.6 h**.
- Strict variant (USN/DSA/DLA only): 12 updates, 48 CVEs, 3,988 CVE-hours, median 35.6 h.
- Broad variant (adding Debian/Ubuntu CVE-tracker fixes with no notice): 23 updates, 92 CVEs, 7,633 CVE-hours.
- Worst five late updates (hours beyond promise): ubuntu 26.04 tar CVE-2026-5704, USN-8477-1, 261 h; ubuntu 22.04 same, 213 h; ubuntu 24.04 perl CVE-2026-82560, USN-9006-1, 176 h; alpine 3.22 openssl 3.5.5 + busybox (14 CVEs) 55.6 h; alpine 3.23 openssl 3.5.5 (12 CVEs) 55.6 h.

## Sources (retrieved 2026-12-26T17:40:17Z, data/raw/)
- OSV dumps: https://osv-vulnerabilities.storage.googleapis.com/{Ubuntu,Debian,Alpine,Azure%20Linux}/all.zip (USN-, DSA-, DLA-, ALPINE-CVE-, AZL- records; UBUNTU-CVE-/DEBIAN-CVE- records used for severity and the broad variant).
- Alpine secdb https://secdb.alpinelinux.org/v3.2x/main.json. This is a cross-check: every Alpine match agrees with secdb.
- microsoft/AzureLinuxVulnerabilityData `azurelinux-3.0-oval.xml` and `cbl-mariner-2.0-oval.xml` give severity and `advisory_date`.
- Debian security-tracker JSON (urgency) and data/DSA/list.
- Package diffs: Debian/Alpine from SM-040's docker-library/repo-info package lists (`scripts/hub_diffs.py`). Ubuntu/Azure Linux/Mariner from amd64 layers. The script re-reads dpkg status (with Source) and rpmdb/rpmmanifest (with source rpm) and reuses SM-040's layer cache (`scripts/mcr_diffs.py`). SM-040 had truncated its diffs to 8 or 15 packages; these are complete.
- Late-window times come unchanged from SM-040 out/rows.csv: `base_update_time`, and `all_core_ga_rebuilt` as the rebuild time.

## Judgement calls
1. A fix counts if old < fixed_version <= new (dpkg, rpm and apk version ordering in `scripts/match.py`), matched on source package and release.
2. A fix counts only if the advisory was published before the .NET rebuild finished. Exposure = rebuilt - max(base + 12 h, advisory published). No pair had zero hours after this rule.
3. Advisory dates differ by distro. USN dates are exact. DSA/DLA dates are day-only (00:00Z), which can overstate exposure by up to 24 h. Alpine secdb has no dates, so the CVE publication date is used. Azure Linux/Mariner use the OVAL `advisory_date`, the date Microsoft marked the fix, which is usually just after the base publication. That choice shrinks the hours.
4. DLA-4867-1 (tzdata) names no CVE and is dropped. Release-marker packages and tzdata are not counted as security changes.
5. CVE-hours are counted per (late update, CVE). The same CVE in two base families (e.g. Ubuntu 22.04 and 24.04) counts twice in pairs and once in distinct CVEs.
6. Debian point-release fixes with no DSA/DLA are in the broad variant only. That covers the 19 May 2026 glibc/systemd/dpkg/libcap2/sed batch and the xz-utils fix in the 254 h July 2026 event. So are Ubuntu fixes recorded only in UBUNTU-CVE records (perl CVE-2026-42496/8376 in the 26.04/22.04 June events, where OSV has no USN for those releases).
7. Severity is the distro's own: Ubuntu priority, Azure OVAL severity, Debian urgency (mostly "not yet assigned"). Alpine gives none. For multi-CVE USNs the column lists the set of priorities across the advisory's CVEs.

## Weak points
- Alpine and Azure "advisories" are per-CVE feed records, not formal bulletins. v2 keeps them out of the headline (12, not 21).
- The amd64-only diff assumes the arm images changed the same way.
- The Azure Linux 4 late events (6, up to 132 h) are unmeasurable here.
- CVE-hours are dominated by a few multi-CVE OpenSSL bundles and three long Ubuntu tails. Exploitability inside a .NET container is not assessed.
