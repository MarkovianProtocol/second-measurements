# SM-044 blind recount: did the late .NET rebuilds leave a bulletin-named fix out?

Done 26 Dec 2026 without reading `../sm044/`. Input: SM-040's 45 late Linux base updates (`../sm040/out/rows.csv`, `late_12h=True`, Windows excluded).

## Result

12 of the 45 late updates carried at least one fix named in a Debian DSA/DLA or Ubuntu USN. In each case the bulletin came out before the .NET rebuild, and the .NET images that were live in the window still had the vulnerable version. These 12 involve 14 distinct bulletins (4 Debian, 10 Ubuntu) and 32 distinct CVEs. Hours past the promise, per update: median 23.2, max 261.2.

Every qualifying bulletin was published before the base image was published, so the clock always starts at base publish + 12 h. Hours past therefore equals SM-040's lag minus 12, timed to the last vulnerable amd64 image.

Only 16 of the 45 are Debian or Ubuntu, the families that publish formal bulletins. Of those 16, four do not qualify:
- Debian 7 Apr 2026 and 24 Jun 2026 changed no packages.
- Debian 19 May 2026 (glibc deb12u14, systemd, dpkg, sed, libcap2) and Debian 14 Jul 2026 (xz-utils 5.4.1-1+deb12u1) were point-release updates. No bookworm DSA or DLA names those versions.

Two bulletins matched a package change but were excluded:
- **USN-8414-1 (openssl, 9 Jun 2026 17:14).** The .NET images built 9 Jun 21:35 already had `libssl3 3.0.2-0ubuntu1.25` and `libssl3t64 3.0.13-0ubuntu3.11`, because runtime-deps runs `apt-get install libssl3`. That is 4 h after the USN, so this is the Dockerfile caveat in practice. It applies to Ubuntu 22.04 on 22 Jun and 24.04 on 23 Jun.
- **DLA-4867-1 (tzdata 2026f).** It names no CVE.

There is also a partial case: USN-9006-1 (perl, 24.04, 10 Nov). The two sdk images already had the fixed `perl-base`, because `git` pulls in `perl`. runtime-deps, runtime and aspnet did not have it.

### Five worst

| Update | Package / bulletin | Bulletin published | Base published | Last vulnerable .NET rebuild | Hours past |
|---|---|---|---|---|---|
| Ubuntu 26.04 | tar, USN-8477-1 (CVE-2026-5704) | 25 Jun 2026 20:57 | 27 Jun 11:19 | 8 Jul 20:30 | 261.2 |
| Ubuntu 22.04 | tar, USN-8477-1 | 25 Jun 2026 20:57 | 29 Jun 11:30 | 8 Jul 20:30 | 213.0 |
| Ubuntu 24.04 | perl-base, USN-9006-1 (CVE-2026-82560) | 9 Nov 2026 05:05 | 10 Nov 20:13 | 18 Nov 16:29 | 176.3 |
| Ubuntu 22.04 | gnutls28 USN-8284-1, libgcrypt20 USN-8319-1, xz-utils USN-8362-1, systemd USN-8402-1 | 20 May – 8 Jun 2026 | 22 Jun 14:22 | 25 Jun 01:16 | 46.9 |
| Ubuntu 24.04 | the same four USNs | 20 May – 8 Jun 2026 | 23 Jun 01:38 | 25 Jun 01:13 | 35.6 |

The other seven:

| Update | Package / bulletin | Hours past |
|---|---|---|
| Ubuntu 22.04, 4 Nov 2026 | pcre2, USN-8974-1 | 25.8 |
| Debian, 11 Jun 2026 | gnutls28 DSA-6281-1, libgcrypt20 DSA-6294-1 | 20.6 |
| Ubuntu 22.04, 9 Nov 2026 | apt, USN-8996-1 | 15.0 |
| Ubuntu 24.04, 9 Nov 2026 | apt USN-8996-1, pcre2 USN-8974-1 | 11.4 |
| Ubuntu 24.04, 20 May 2026 | dpkg USN-8249-1, sed USN-8229-1 | 6.4 |
| Debian, 8 Apr 2025 | xz-utils, DSA-5895-1 (CVE-2025-31115) | 2.4 |
| Debian, 5 Nov 2026 | apt, DLA-4880-1 | 2.2 |

## Method

1. **Base diffs.** Debian diffs come from SM-040's repo-info package lists (`data/local_hist.json`). Ubuntu diffs come from SM-040's layer diffs (`data/mcr_pkg_diff.json`).
2. **Bulletins.**
   - Debian: the security-tracker `data/DSA/list` and `data/DLA/list` (`dl/debian/`), matched on the `[bookworm]` fixed version. Publish times are the `Date` header of each debian-security-announce or debian-lts-announce message.
   - Ubuntu: every USN from 26 Feb to 25 Dec 2026, from the ubuntu.com notices API (`dl/ubuntu/usn_2026.json`). A USN qualifies when its source fixed version for that release is above the old version and at or below the new one. The `published` field has no time zone; it is read as UTC.
3. **.NET contents.** For each event and each in-scope GA Dockerfile on that OS (runtime-deps, runtime, aspnet and sdk, amd64), I took the image live when the base update appeared, using SM-040's image-info history (`window_images.json`). I pulled 126 images by digest from MCR and read `var/lib/dpkg/status` from the topmost apt layer of each (`dotnet_dpkg.json`). No old-base builds happened inside any window. Only runtime-deps and sdk run apt; runtime and aspnet inherit runtime-deps' status.
4. **Clock.** Start = max(base publish + 12 h, bulletin publish). End = the rebuild time of the last in-scope image whose version was below the fix.

## Alpine / Azure Linux / CBL-Mariner (not in the headline)

These tie the fix to the distro's feed only. The "vulnerable present in .NET" check was **not** done for them.

- **Alpine (secdb, which has no publish dates).**
  - 3.22 and 3.23, 28 Jan 2026: openssl 3.5.5-r0 fixes 12 CVEs. Busybox 1.37.0-r20 on 3.22 fixes 2.
  - 3.23, 22 Jun 2026: openssl 3.5.7-r0 fixes 15 CVEs.
- **Azure Linux 3.0 / CBL-Mariner 2.0 (microsoft/AzureLinuxVulnerabilityData OVAL, `side_azure_mariner.json`).**
  - 7 late updates tie to 28 CVEs. The packages are glibc, openssl, libarchive, zlib, nghttp2, expat, gnupg2 and libsolv. The dates are Azure Linux 3.0 on 8 Apr 2025, 8 Jul 2025, 11 Mar 2026, 6 Apr 2026 and 23 Jul 2026, and Mariner 2.0 on 9 Mar 2026 and 12 Mar 2026.
  - Each OVAL `advisory_date` falls before the .NET rebuild. Some fall after the base publish: 9 Apr 2025, 10 Jul 2025, and 6 Apr 2026 (glibc, 6 minutes after).
  - Azure Linux 4.0 has no package database, so it is unknown.

## Limits

- Only amd64 images were checked.
- The USN CVE lists cover all releases. A few CVEs may not apply to the release in the row.
- Ubuntu USNs before 26 Feb 2026 were not fetched. No Ubuntu late event is earlier than May 2026.
- Debian bulletin matching is exact on the bookworm fixed version, so a point-release fix with no DSA or DLA does not count.
- Excluded the overwritten 20 Nov 2026 Azure Linux tag, which is on time in SM-040.
- Files: `rows.csv` has one row per (update × bulletin fix), 24 rows. `summary.json`. The scripts are in `scripts/`. The layers in `layers_untrusted/` were read as data only and are safe to delete.
