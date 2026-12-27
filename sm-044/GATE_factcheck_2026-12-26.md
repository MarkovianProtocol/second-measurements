# SM-044 fact-check gate, 26 Dec 2026

Draft: `body.html` (not edited). Checked against `out/summary.json`, `out/rows.csv`, RECONCILE.md, the recount (`../sm044_recount/`, `window_images.json`, `dotnet_dpkg.json`; `layers_untrusted/` not opened), SM-040 `out/rows.csv` and the live sm-040 page, plus live ubuntu.com notice/CVE JSON, security-tracker.debian.org, and dotnet/dotnet-docker (README and #7258 via `gh api`).

## Verdict: PASS WITH FIXES

The arithmetic holds. Four things a .NET maintainer would call wrong have to change before publication: M1, M2, M3 and M4. M1 changes headline numbers.

## What checks out

- **Counts.** 12 of 45 updates, 15 bulletins, 33 distinct CVEs, 75 pairs and 2,751 CVE-hours all recompute from rows.csv. The median is 23.2 (= (20.6 + 25.8) / 2) and the maximum 261.2. The total is 816.8 recomputed from the unrounded rows; summary.json says 816.9. There are 6 updates over 24 h and 3 over 7 days. The 16 Debian/Ubuntu late updates and the 4 non-qualifiers (2 no-change re-pushes, plus the point releases of 19 May and 14 Jul) match SM-040 rows.csv.
- **Floor.** 9 updates, 11 bulletins, median 15.0, maximum 213.0, perl 176.2. The total is 471.8 (471.9 if you add the rounded values). The rule "every DSA/DLA more than 12 h before clock start" holds: DLA-4880-1 at the end of 4 Nov is still about 21 h before 5 Nov 20:49.
- **Rows recomputed by hand (all 12).** Hours past promise = rebuild − max(base + 12 h, bulletin), using SM-040 `all_core_ga_rebuilt`:
  - 26.04 27 Jun: 261.19
  - 22.04 29 Jun: 213.02
  - 24.04 10 Nov: 176.28
  - 22.04 22 Jun: 46.90
  - 24.04 23 Jun: 35.59
  - 22.04 4 Nov: 25.75
  - bookworm 11 Jun: 20.64
  - 22.04 9 Nov: 15.05
  - 24.04 9 Nov: 11.38
  - 24.04 20 May: 6.44
  - bookworm 8 Apr 2025: 2.42
  - bookworm 5 Nov: 2.16

  Each equals SM-040 lag − 12.
- **Bulletin dates and fixed versions match live sources** for USN-8477-1 (25 Jun 20:57:32; resolute 1.35+dfsg-4ubuntu0.1, jammy ...22.04.3), USN-9006-1 (9 Nov 05:05; noble 5.38.2-3.2ubuntu0.7), USN-8414-1 (9 Jun 17:14), USN-8974-1, USN-8996-1, USN-8284-1 (13 CVEs), USN-8249-1, USN-8229-1, DSA-5895-1 (5 Apr 2025), DSA-6281-1 (19 May, 12 CVEs), DSA-6294-1 (22 May) and DLA-4880-1 (4 Nov; bookworm apt 2.6.2). Every bulletin predates its base image.
- **Presence.** I re-read `dotnet_dpkg.json` for the live images in each window:
  - tar 1.35+dfsg-4 is in all 10 images on 26.04.
  - tar ...22.04.2 is in all 4 images on 22.04.
  - libcap2 2.2 / sed 4.9-2build1 / dpkg 6.5 are in all 13 images on 24.04 (20 May).
  - libgnutls30 deb12u6 / libgcrypt20 1.10.1-3 are in all 8 bookworm images.
  - apt 2.6.1 is in all 8 bookworm images (5 Nov), and apt 2.4.14 in the 4 images on 22.04.
  - libpcre2-8-0 ubuntu0.1 is in all 4 images on 22.04.
  - libssl3 ...1.25 and libssl3t64 ...3.11 were already in every image, so the USN-8414-1 exclusion is correct.
  - For perl, perl-base 0.6 is in runtime-deps, runtime and aspnet; both sdk images have 0.7.
- **Image total.** 126 images across 16 windows, confirmed.
- **Quotes.** The README sentence is verbatim, under "Image Update Policy". #7258 is "Alpine critical CVE fix not available". The comment by lbussell (MEMBER) at 24 Jun 23:58 UTC reads: "we are in the middle of migrating to a new system for tracking base image versions this week and it looks like these got missed". The paraphrase is fair. Of the three updates in the 22–28 June week, 22 Jun and 23 Jun come before the comment and 27 Jun after it. The 29 Jun update falls outside the week and was rebuilt 8 Jul. The disclosure is accurate.
- **Side table.** Hours check against SM-040 lag − 12. CBL-Mariner 12 Mar: 91.5 − 12 = 79.5, presence "not checked". This matches the data.
- **Close date.** SM-040's day 30 is 23 Jan 2027, which matches the sm-040 page. SM-040's title and DOI 10.5281/zenodo.25587421 match the live page.

## MUST-FIX

### M1. The perl case counts a flaw that is not in the images said to lack the fix (changes the headline)

USN-9006-1 / CVE-2026-82560 is a flaw in **Pod::Text**. Ubuntu's CVE text: "Pod::Text versions before 6.1.1 for Perl allow CPU and memory exhaustion...". Pod::Text ships in `perl-modules-5.38`. Ubuntu's noble `perl-base` file list (packages.ubuntu.com/noble/amd64/perl-base/filelist) contains no Pod files.

In the window, runtime-deps, runtime and aspnet carry only `perl-base` (dpkg_json: no `perl`, no `perl-modules-5.38`). The only images that carry Pod::Text are the two sdk images, and both already had the fix. The match is right at the version level (same source package), but the flawed code was not in any image that lacked the fix. This is the same logic the draft uses to drop USN-8414-1.

Recommended: take the 24.04 10 Nov update out of the headline and keep it as a stated note. Recomputed without USN-9006-1:
- 11 updates, 14 bulletins, 32 CVEs, 74 pairs, 2,575 CVE-hours
- median **20.6**, max 261.2, total 640.5
- 5 over 24 h, 2 over 7 days
- Debian 3 / Ubuntu 8
- Floor: 8 updates, 10 bulletins, median **13.1** ((15.0 + 11.2) / 2), max 213.0, total 295.6

Changes this needs:
- **Headline.** Current: "12 of the 45 late .NET image rebuilds found in SM-040 left a fix ... The median was 23.2 hours ..." Change to "11 of the 45 ..." and "The median was 20.6 hours ...".
- **Short-version bullets.**
  - "12 of the 45 late updates carried a fix ..." becomes "11 of the 45 ...".
  - "15 bulletins in all." becomes "14 bulletins in all."
  - "median 23.2, longest 261.2. 6 of the 12 went more than 24 hours past it, 3 more than 7 days." becomes "median 20.6, longest 261.2. 5 of the 11 went more than 24 hours past it, 2 more than 7 days."
- **"The longest three" bullet.** Replace with: "The longest two: tar (USN-8477-1) in Ubuntu 26.04, 261.2 hours, and Ubuntu 22.04, 213.0 hours."
- **Note to add.** "Ubuntu 24.04 on 10 November 2026 is left out. Its base brought USN-9006-1 for perl, and runtime-deps, runtime and aspnet kept the older perl-base for 176.3 hours past the promise. But the flaw is in Pod::Text, which perl-base does not contain. The only images that had Pod::Text were the two sdk images, and both already had the fix."
- **Table.** Remove the perl row or move it below a rule.
- **Totals sentence.** Change to "Total: 640.5 hours ... the 11 updates carry 32 distinct CVEs, 74 update–CVE pairs and 2,575 CVE-hours".
- **Floor paragraph.** Change to "That leaves 8 updates and 10 bulletins, median 13.1 hours past the promise, longest 213.0 (Ubuntu 22.04 tar), total 295.6." Delete "The perl update stays at 176.2."
- **How sure we are.** "found the same 12 updates, median 23.2" becomes "the same 12 updates; without the perl case, 11, median 20.6". The recount's numbers stay as they are.
- **"Read" table row.** Change to 11 | 20.6 | 261.2.
- **Data files.** summary.json, rows.csv (`in_headline`, `excluded_reason`), README and RECONCILE need the same change.

If Colin prefers to keep it in the headline, then at minimum replace "perl (USN-9006-1) in Ubuntu 24.04, 176.3 hours, in runtime-deps, runtime and aspnet but not sdk" with "perl (USN-9006-1) in Ubuntu 24.04, 176.3 hours. runtime-deps, runtime and aspnet had the old perl-base package, but the flaw is in Pod::Text, which perl-base does not ship. The sdk images, which do ship it, already had the fix." Keeping it this way is weaker: the headline would then count a fix whose flawed code was not in any image that lacked it.

### M2. "The policy does not single out security fixes" is false

The same README section has a "Critical CVEs" rule, a "Monthly Re-builds ... in order to pick up lower-severity CVE fixes" rule, and a CVE Update Policy. Under that policy, an image is rebuilt when a Critical CVSS CVE is in a package added in the Dockerfile layers and a fix is available.

- **Current:** "The policy does not single out security fixes. SM-040 measured it for every update."
- **Corrected:** "The same section also promises rebuilds for Critical CVEs in packages the .NET Dockerfiles install, and monthly rebuilds for lower-severity fixes. None of the bulletins here is rated critical by its distro, and most are in base packages the Dockerfiles do not install, so the 12-hour base-update rule is the one that applies. SM-040 measured it for every update."

Bulletin priorities from the rows: Ubuntu low/medium/high, Debian "not yet assigned". Check against CVSS before using "none ... critical"; if that can't be checked, say "rated critical by its distro".

### M3. Questions 2 and 3 are partly answered by the published policy, and Q3 misreads the 9 June build

9 June 2026 was the second Tuesday, the scheduled monthly rebuild. The libssl3 fix came in through that routine rebuild, and libssl3 is a package the Dockerfile installs, so it is under the CVE Update Policy.

- **Q2 current:** "Does the rebuild pipeline treat a base update that carries a published USN or DSA fix any differently from one that does not?"
- **Q2 corrected:** "Outside the Critical-CVE rule for packages the Dockerfiles install, does a base update that carries a published USN, DSA or DLA fix get rebuilt any sooner than one that does not?"
- **Q3 current:** "The runtime-deps Dockerfiles upgrade libssl3 at build time with apt-get install, which closed USN-8414-1 before the base did. Is that upgrade intended as a security measure between base rebuilds?"
- **Q3 corrected:** "The 9 June 2026 monthly rebuild picked up the USN-8414-1 OpenSSL fix through the Dockerfile's apt-get install of libssl3, two weeks before the Ubuntu base carried it. For packages the Dockerfiles do not install, such as tar, is the 12-hour base-update rebuild the only route by which a distro fix reaches the images between monthly rebuilds?"
- **Q1 (optional neutral form):** "What held the Ubuntu 26.04 and 22.04 updates of 27 and 29 June 2026 until 8 July? Was it the base-image tracking change described in #7258?"

### M4. USN-8193-1 is not served by ubuntu.com

`https://ubuntu.com/security/notices/USN-8193-1` and `.json` both return 404. So do USN-8192-1 and USN-8195-1, two of the 27 notices the recount lacked. The ubuntu.com CVE-2026-4878 record lists only USN-8193-2, which says "USN-8193-1 fixed a vulnerability in libcap". The OSV record USN-8193-1 is present: published 21 Apr 15:45, noble fixed 1:2.66-5ubuntu2.4.

A reader who clicks through will hit a 404, and RECONCILE's "offset paging drifting" explanation is probably wrong: the gap is on Ubuntu's site, not in the download.

- **Current:** "The second count's download of Ubuntu notices was missing 27 of 2,239 notices for the period, this one among them."
- **Corrected:** "The second count read Ubuntu's own notice list, which lacks 27 of the 2,239 notices in OSV for the period, this one among them. ubuntu.com returns no page for USN-8193-1 (checked 26 December 2026), though USN-8193-2 cites it and the OSV record gives the 24.04 fix."

Also fix RECONCILE.md's paging explanation. My OSV count for 26 Feb–25 Dec 2026 is 2,240, a boundary difference.

## Should fix (not blocking)

- **S1. systemd USN-8402-1.** Its two CVEs are in systemd-nspawn (CVE-2026-40226) and systemd-resolved (CVE-2023-7008). The .NET images carry only libsystemd0 and libudev1, so the same source-vs-binary issue as M1 applies. It changes no update and no hours, because those updates also qualify through gnutls, libgcrypt and xz. Either drop it (bulletins 13 if M1 is applied, CVEs 30, pairs 70, CVE-hours 2,410) or add to Limits: "Fixes are matched by source package, not by which binary holds the flaw. USN-8402-1's two systemd flaws are in nspawn and resolved, which the .NET images do not contain."
- **S2.** "The .NET images built at 21:35 that day" should read "The .NET images built that evening, from 21:35 UTC". The 24.04 images were built between 21:35 and 22:36. Also add "libssl3 (libssl3t64 on 24.04)".
- **S3.** In the side table, "That shortens those rows" is true of the two 2025 rows (7.8 → 1.4 and 30.4 → 1.4) but not of 6 Apr 2026 (33.1 either way). Use "That shortens the two 2025 rows; the 6 April 2026 row is unchanged."
- **S4.** "Neither is a dated bulletin. Alpine's secdb has no dates at all." OVAL does carry `advisory_date`, and the page uses it. Use "Neither is a formal bulletin. Alpine's secdb has no dates; the OVAL files carry an advisory_date, used below."
- **S5.** "the xz-utils fix in the 254-hour July 2026 Debian update": 254 h is SM-040's lag, not hours past the promise, which is 241.9. Use "the 254-hour (SM-040 lag) July 2026 Debian update".
- **S6.** The 9 Nov updates on 22.04 and 24.04 were rebuilt on 10 Nov, the monthly second-Tuesday rebuild. You could mention it, because it shows the late window closing through the monthly run, not a base-triggered one.
- **S7.** USN-8477-1 was followed by regression fixes USN-8477-2 (16 Jul) and -3 (22 Jul). This doesn't change any count; it's worth one clause only if the worked case gets scrutiny.

## Register

Plain and unloaded. The "Several are in tools a .NET app rarely runs" caveat is good. No editorialising found beyond M2.

---

# Pass 2 (26 Dec 2026, changed parts only)

## Verdict: PASS WITH FIXES (3 must-fix, all one-line)

## Verified
- **Numbers.** From rows.csv (`in_headline`, `cve_ids_counted`): 11 updates, 13 bulletins, 26 distinct CVEs, 61 pairs, 2,169 CVE-hours, median 20.64, max 261.2, total 640.5, 5 over 24 h, 2 over 7 days. The floor checks out: 8 updates, 10 bulletins, median (15.0 + 11.2) / 2 = 13.1, max 213.0, total 295.5. The table's CVE column checks out: 14, 15, 5, 13, 6, 3. The prose about the recount (its 12/14/32, and "ours less one bulletin") is correct.
- **Component-test decisions**, checked against OSV UBUNTU-CVE records and live ubuntu.com:
  - **USN-9006-1:** drop is correct (Pod::Text).
  - **USN-8402-1:** drop is correct. The flaws are in nspawn and resolved; the images carry only libsystemd0 and libudev1.
  - **CVE-2026-5419 on 22.04:** drop is correct. There is no 22.04 entry. It still counts for 24.04 and for Debian.
  - **CVE-2026-89157 and -89158:** drops are correct. Both descriptions say "on 32-bit platforms".
  - **CVE-2026-89162:** drop is correct. jammy and noble are "not-affected (code not present)".
  - **CVE-2026-41990:** drop is correct. jammy is "not-affected"; for noble, the only fix listed is the Pro FIPS-updates build (1.12.0…~Fips1). See S2.
  - **CVE-2026-4878 (counted):** correct. The flaw is a TOCTOU in `cap_set_file()`, in the libcap2 library.
- **GnuTLS NVD scores.** Saved NVD records give CVE-2026-42010 9.8 and CVE-2026-33845 9.1, both CRITICAL. Both are Primary scores from nvd@nist.gov. Red Hat (secalert, the CNA) scores them 7.1 and 7.5. Ubuntu priority is medium for both. Across all 26 counted CVEs, no other score in any NVD-listed source is ≥ 9.0. "No other counted CVE is rated Critical by any source" holds.
- **Fix dates.** DSA-6281-1 (19 May) and USN-8284-1 (20 May 12:57) both list 33845 and 42010 with fixes for bookworm, jammy and noble.
- **Images, from `dotnet_dpkg.json`:**
  - Every live image in the three windows was built 9 Jun between 21:35 and 22:36, and all had the pre-fix library: bookworm 8/8 at deb12u6, jammy 4/4 at 1.8, noble 13/13 at 3.5.
  - The Debian 12 Jun rebuild has deb12u7 (8/8, seen in the 24 Jun window). The jammy 25 Jun rebuild has 1.9 (4/4, seen in the 29 Jun window).
  - The noble 25 Jun fix is taken from SM-040's rebuild time and was not seen in a pulled image. The noble images of 5 Nov have 3.6.
  - The sdk images carry libcurl3-gnutls (noble: libcurl3t64-gnutls). That supports the transitive-dependency reading.
- **Reading of the README.** The three quoted bullets and the CVE Update Policy wording are verbatim. "Not clear from its wording" is a fair hedge.

## MUST-FIX
**P2-1. Wrong count.**
- Current: "The last two tests remove four bulletins."
- Corrected: "The last two tests remove three bulletins." Only three are listed: USN-8414-1, USN-9006-1 and USN-8402-1.

**P2-2. NVD's scoring dates are knowable, and they matter.**
The NVD CVE History API (`services.nvd.nist.gov/rest/json/cvehistory/2.0?cveId=…`) shows when NVD added each Critical score, at "Initial Analysis":
- CVE-2026-33845 (9.1): 5 May 2026 03:03 UTC
- CVE-2026-42010 (9.8): 13 May 2026 13:54 UTC

Both dates are before the 19/20 May fixes and before the 9 June rebuild. Copies are at /private/tmp/claude-501/s/863230873398/scratchpad/h_CVE-2026-33845.json and h_CVE-2026-42010.json; save them to data/raw/nvd/.
- Current: "We also cannot tell from NVD's record when it assigned the Critical scores."
- Corrected: "NVD's change history shows it added the Critical scores on 5 May (CVE-2026-33845) and 13 May 2026 (CVE-2026-42010), before both distro fixes and the 9 June rebuild."

**P2-3. The GnuTLS bullet in the short version reads as a policy breach without the hedge the body gives.**
- Current: "Two of the counted flaws, both in GnuTLS, carry a Critical CVSS score from NVD (9.8 and 9.1). The .NET images built in the June 2026 monthly rebuild still had them, three weeks after Debian and Ubuntu shipped the fix."
- Corrected: "Two of the counted flaws, both in GnuTLS, carry a Critical CVSS score from NVD (9.8 and 9.1, assigned in early May); Red Hat, which issued them, scores them High. The .NET images built in the June 2026 monthly rebuild still had them, three weeks after Debian and Ubuntu shipped the fix. Whether Microsoft's Critical-CVE rule covers a library that comes with the base image is not clear from its wording (see below)."

## Should fix
- **S1.** "because apt-get install upgrades only the packages it names" overstates it, since apt also upgrades a dependency when a named package requires a newer version. Use: "apt-get install upgrades only the packages it names and dependencies they need at a newer version; GnuTLS came from the base image and nothing required a newer one."
- **S2.** "CVEs that Ubuntu's CVE records list as not fixed for that release (… one libgcrypt CVE on both releases …)". For 24.04, Ubuntu lists a fix only in the Pro FIPS build. Use: "…list as not affected, or fixed only in Ubuntu Pro's FIPS build, for that release…". The drop note in rows.csv should say the same.
- **S3.** Question 3 holds three questions. Split it. Keep the libssl3/tar route question as Q3, and make "Does the Critical-CVE rule cover GnuTLS in the sdk images, where it arrives as a dependency of git?" a separate Q4. Once P2-2 is in, Q4 could add "NVD scored both flaws Critical on 5 and 13 May".
- **S4.** "Ubuntu 22.04 and Ubuntu 24.04 (both on 25 June)": the 24.04 fix date comes from SM-040's rebuild record, not a pulled image. That's fine to state, but say so in README.
