# SM-040: does Microsoft rebuild the .NET container images within 12 hours of a base-image update?

The promise, from the dotnet/dotnet-docker README ("Image Update Policy"):

> Base Image Updates: Images are re-built within 12 hours of any updates to their base images (e.g. ubuntu:noble, windows/nanoserver:ltsc2025, etc.).

Period: 1 Jan 2025 to 23 Dec 2026. Numbers are in `out/summary.json`. There is one row per base update in `out/rows.csv`.

## Result

On Linux, 45 of 273 base updates (16.5%) were not fully rebuilt within 12 hours. 26 took more than 24 hours and 15 took more than 48. The median lag is 3.1 h, so the promise usually holds and the misses sit in the tail. The worst lag was 273 h (11.4 days). When misses within 24 h of each other are grouped, the 45 events make 21 separate episodes. Microsoft acknowledged one of the 45 in public (#7258).

Corrected 24 Dec 2026 after the review gate (`GATE_skeptic_2026-12-24.md`) and the blind recount (`../../dotnet_recount/RECOUNT.md`). The first run counted 46 of 272. The difference is one MCR tag: `azurelinux/base/core:3.0.20261120` was created 20 Nov 2026 12:42 and overwritten 22 Nov 17:43 (its `lastModifiedDate`). The first run timed the replacement digest from the creation date, which made a false 55.9 h miss. Now the original digest (`sha256:a3546fb2…`, no longer in the catalog) is its own base update, rebuilt in 4.2 h, and the replacement (`sha256:a333b323…`) is another, clocked at `lastModifiedDate` and rebuilt in 2.9 h. Both are on time. That is why the total rose by one (272 → 273) while the late count fell by one. The review gate dropped the event instead and so reports 45 of 271; every count below that depends on the total is two higher here for the same reason. It is the only dated tag in the period whose `lastModifiedDate` differs from its `createdDate`.

| Base family | updates | >12 h | >24 h | >48 h | median h | max h |
|---|---|---|---|---|---|---|
| Debian bookworm-slim | 35 | 7 | 3 | 1 | -0.3 | 253.9 |
| Alpine 3.20–3.25 | 18 | 3 | 3 | 3 | 1.4 | 67.6 |
| Ubuntu 22.04/24.04/26.04 (ubuntu.azurecr.io) | 92 | 9 | 7 | 4 | 3.3 | 273.2 |
| Azure Linux 3.0 / 4.0 | 95 | 21 | 10 | 6 | 3.4 | 131.6 |
| CBL-Mariner 2.0 | 33 | 5 | 3 | 1 | 3.5 | 91.5 |
| Windows (reference only, see below) | 162 | 10 | 9 | 9 | 3.1 | 365.0 |

Kill check (does a late base update change any package?): it passed. Of the 45 late Linux events, 26 carried real package updates. 11 changed only the `*-release` marker package (Azure Linux and CBL-Mariner). 2 changed nothing: both are Debian bookworm-slim re-pushes, on 7 Apr and 24 Jun 2026. 6 are unknown, because Azure Linux 4.0 images contain no package database. (Before the 24 Dec fix this read 27 / 11 / 2 / 6 of 46; the removed 20 Nov event updated expat, krb5 and sqlite-libs.)

The package diff for Ubuntu, Azure Linux and CBL-Mariner was run only on late events. Debian and Alpine have package lists for every event. So dropping marker-only events shrinks the late count but leaves the on-time marker-only events in the total. Any sensitivity row that drops them is biased toward Microsoft.

## Method

**Unit.** The unit is the base update event: one new digest published for one upstream base tag, such as `debian:bookworm-slim`, `alpine:3.23`, `azurelinux/base/core:3.0` or Ubuntu 24.04. Lag is measured from publication until every in-scope .NET image on that base has a build on that digest or a newer one. In-scope images are the GA, in-support images of runtime-deps, runtime, aspnet and sdk, across all .NET versions and architectures. This unit was chosen because the promise is stated per base update. Counting per image instead would weight a Debian update by the 24 images built on it. As a secondary unit, (event × .NET image family) gives 521 of 2,796 late (`secondary_unit_event_x_image_family`).

**Scope rules.**
- An image counts only if it existed and was on that base family at the time of the update. New OS versions such as Alpine 3.23 or Windows ltsc2025 are introductions, not rebuilds.
- An image whose .NET version was out of support is excluded (.NET 8 and 9 from 10 Nov 2026).
- Preview and RC images are excluded.
- An update superseded by a newer digest within 12 h is dropped, because its successor carries the obligation.
- Images that are still unrebuilt are counted at their age so far.

**Microsoft's build time.** This is the `created` time of each platform image in the git history of dotnet/versions `build-info/docker/image-info.dotnet-dotnet-docker-main.json`: 287 snapshots since November 2024, 26,351 build records. Images built on top of other .NET images are traced back to their external base through the image digests (all 19,975 links resolved).

**Base publication time, by family.**
- *Debian and Alpine (Docker Hub).* The commit time in docker-library/repo-info `repos/*/remote/<tag>.md` when the per-architecture digest changes. That commit comes after the image goes live, so these lags are minimums. .NET pins `amd64/debian@<index>`, which is resolved to its child digest through the Docker Hub registry. Package lists come from `repos/*/local/<tag>.md`, keyed by the amd64 Image ID.
- *Azure Linux, CBL-Mariner and Windows.* The `createdDate` of the dated tag in the MCR catalog API (`mcr.microsoft.com/api/v1/catalog/<repo>/tags`). For more than 97% of tags, `lastModifiedDate` equals `createdDate`. Where a dated tag was overwritten (the two differ), the replacement digest is a separate base update clocked at `lastModifiedDate`, and .NET builds on a digest that is missing from the catalog and was first used between the two dates are credited to the original publication. In the period this applies only to `azurelinux/base/core:3.0.20261120`. For current tags, the floating tag moved within seconds of the dated tag. 99% of the digests .NET used are in the catalog.
- *Ubuntu.* The scout run called this unmeasurable, but it is measurable. Canonical's ACR answers anonymous `metadata_read` requests (`ubuntu.azurecr.io/acr/v1/ubuntu/_manifests`), which give a `createdTime` for every index. Each index is assigned to a release by its config label `org.opencontainers.image.version`. All Ubuntu digests .NET used matched. Lags are mostly 1–5 h, which fits a pipeline that watches ACR.

For Ubuntu and Azure Linux, package changes were checked by pulling the amd64 layers of each late digest and of the digest before it, then comparing `var/lib/dpkg/status`, `rpmdb.sqlite` or `rpmmanifest` (`data/mcr_pkg_diff.json`).

## Sensitivity (`summary.json` → `sens`)

- Timing the first image rebuilt instead of the last: 44 late of 273.
- Excluding the announced problem windows (#6527 Jul 2025 MAR publishing; #7233 9–10 Jun 2026; the #7258 tracking-system migration week, 22–28 Jun 2026): 34 of 260 late, worst 253.9 h.
- Including preview images: 60 of 300. Also including monitor, aspire-dashboard and yarp: 61 of 300. Monitor, aspire-dashboard and yarp with GA images only: 46 of 273.
- Without Azure Linux 4.0: 39 of 257 late, 22 over 24 h, 11 over 48 h (`without_azurelinux_4`).
- Microsoft-favourable sequence (`microsoft_favourable_sequence`, computed in `analyze.py`, cumulative):

  | step | late / n | >24 h | >48 h | episodes | max h |
  |---|---|---|---|---|---|
  | as counted | 45/273 | 26 | 15 | 21 | 273.2 |
  | drop no-package-change re-pushes | 43/257 | 25 | 15 | 20 | 273.2 |
  | drop `*-release`-marker-only | 32/246 | 20 | 13 | 19 | 273.2 |
  | drop Azure Linux 4.0 | 26/230 | 16 | 9 | 17 | 273.2 |
  | drop announced windows (#6527, #7233, #7258) | 21/223 | 11 | 6 | 14 | 253.9 |

  The review gate's table ends at 21/221; the two extra events are the two on-time halves of the overwritten 20 Nov tag (see Result). The last row leans toward Microsoft because of the one-sided package check.
- Snapshot-provable (`snapshot_provable`): for 10 of the 45, a dotnet/versions image-info commit taken more than 12 h after the base update still lists every in-scope image without its rebuild: Azure Linux 3.0 base and distroless 8 Apr 2025; Azure Linux 3.0 base and distroless and CBL-Mariner 2.0 base and distroless 8–9 Jul 2025; Ubuntu 26.04 27 Jun 2026; Ubuntu 22.04 29 Jun 2026; Debian bookworm-slim 14 Jul 2026; Ubuntu 24.04 10 Nov 2026. In each case the rebuild's `created` time is also after that snapshot. The other 35 rely on no build being overwritten between commits. Commits follow each publish run (median 2.1 h from build to commit), and the gaps around these events contain no commits at all. An overwrite could only make a lag look longer. The review gate counted 9; we could not tell which of the 10 it left out.
- Starting the Docker Hub clock somewhere else (Debian and Alpine only, 10 late in every version):
  - repo-info commit: 10 of 53.
  - Newest layer `Last-Modified` on Docker Hub (push time): 10 of 51.
  - docker-library/official-images merge commit: 10 of 51.
- Lag distribution, Linux: 23 events rebuilt before the clock started, 109 in 0–3 h, 80 in 3–6 h, 16 in 6–12 h, 19 in 12–24 h, 11 in 24–48 h, 11 in 2–7 days, and 4 over 7 days.

## Windows

The policy's own example names `windows/nanoserver:ltsc2025`. But automatic base-image rebuilds are **not enabled** for Windows images on main: dotnet/dotnet-docker#5062, open since 14 Dec 2023, and confirmed by the maintainer in triage comments. That is a gap between the policy text and practice in itself. Leaving Windows out of the headline is generous to Microsoft. Windows images are rebuilt by hand on the Patch Tuesday schedule. The 10 late Windows events are therefore reported as "no automatic rebuild", not as timing failures. Of those 10:
- 6 are the April 2025 Windows rollback that Microsoft announced (discussion #6367).
- 4 are the 13 Nov 2026 Windows release, which was rebuilt 118 h later.

## Prior art and acknowledgements

- Tekin et al., IEEE S&P 2026 (see PRIOR_ART.md), measured rebuild lag for Docker Official Images after a base update: median 1 day, mean 3.7 days, over 640,527 implicit updates. .NET is not in their data set. .NET's median is 3.1 h, so its typical case is much faster than that baseline. Its tail still misses its own 12 h promise about one time in six.
- Blind recount (`../../dotnet_recount/RECOUNT.md`), done without reading this folder, on five families (Debian bookworm-slim, Alpine 3.20–3.25, Ubuntu 24.04, Azure Linux 3.0 base and distroless), amd64 runtime-deps only: after reconciliation, 29 late over 12 h and 15 over 24 h, against 29 and 14 here. The one >24 h difference is Debian bookworm-slim 24 Jun 2026: 24.7 h on the recount's Docker Hub layer clock, 22.2 h on our repo-info clock. The recount found the 20 Nov 2026 overwritten tag, which is fixed above.
- #7258 (24 Jun 2026) matches the Alpine 3.23 event of 22 Jun 2026 (51.2 h). The maintainer cited a migration to a new tracking system.
- The Ubuntu 26.04 event of 27 Jun (273 h) and the 22.04 event of 29 Jun (225 h) were both rebuilt on 8 Jul. They fall in or just after that migration week, but no issue mentions them.
- No issue or announcement covers the Debian event of 14 Jul 2026 (254 h) or the Ubuntu 24.04 event of 10 Nov 2026 (188 h, rebuilt 18 Nov). For the latter, the 20 Nov comment on #7504 says the Ubuntu base "still contain[s] the vulnerable versions". That is about a later glibc fix, not this miss.
- #7448 (aspnet:10.0-alpine-composite stale for about 25 days) is **not** in the count. It is a floating-tag mapping defect: `10.0-alpine-composite` is missing from every image-info snapshot from at least 26 Aug to 6 Nov 2026. Meanwhile the alpine3.24-composite images it should point to were rebuilt 2.7 h and 2.1 h after the 21 Oct and 5 Nov Alpine updates. A build-time measurement cannot see a stale floating tag.

## Limits

- Microsoft's build log is image-info as committed to dotnet/versions. The publish pipeline commits it after each publish run. Since 2025 there have been 276 commits: the median gap is 28 h and the longest is 400 h. If a build was ever overwritten before it was committed, it is invisible, and that could only overstate a lag.
- The `created` time is when the image was built. Publishing to MCR comes later, so measuring "available to users" would give longer lags.
- For Docker Hub, the repo-info clock makes lags minimums. For MCR and ACR, the dated-tag or index creation time is taken as the moment the floating tag moved. This was verified for current tags only, because floating-tag history is not public.
- Azure Linux 4.0 GA (`azurelinux/core:4`) is in the count from the first GA .NET 11 images built on it, 10 Nov 2026; before that its .NET images were RC builds and out of scope. It contributes 16 events and 6 late, all between 11 and 17 Nov 2026, the first one day after the images entered scope. Its dated tags arrive almost daily; two of the six (11 and 12 Nov) were never built on and were superseded after more than 24 h, and four were closed by one build at 17 Nov 04:34. Package change is unknown for all six (no rpm database). Without it: 39 of 257.
- No public timestamp exists for azurelinux-beta (4.0 preview, Jul–Oct 2026; the catalog returns 404), so it is unmeasured. The images that start from scratch (chiseled, which have no base image) are out of scope.
- The package check uses amd64 only.
- `straggler_example` names the last image rebuilt, which is not always the only late one.

## Files

- `scripts/dotnet_hist.py`: image-info history → `data/dotnet_rows.json`
- `scripts/remote_hist.py`, `scripts/local_hist.py`: repo-info digests, Image IDs, layer Last-Modified, package lists
- `scripts/oi_hist.py`: official-images merge commits
- `scripts/resolve_hub.py`: Docker Hub per-architecture index → child digest
- `scripts/fetch_acr.py`, `scripts/fetch_acr_idx.py`, `scripts/fetch_acr_tags.py`: Ubuntu ACR metadata
- MCR catalog JSON in `data/mcr/` (fetched with curl from `https://mcr.microsoft.com/api/v1/catalog/<repo>/tags?reg=mar`)
- `scripts/fetch_pkgs.py`: layer pulls and package diffs for late MCR/ACR events
- `scripts/analyze.py`: events, lags and all outputs. Run with `python3 -I scripts/analyze.py <sm040 dir>`.
- `out/SHA256SUMS`: checksums of `out/`. Pre-fix copies: `scripts/analyze.py.bak_20261224_gate`, `out.bak_20261224_gate/`, `README.md.bak_20261224_gate`.
- `data/gh/`: the issue and discussion JSON that was read
- `data/layers/` (1.2 GB): cached image layers. Safe to delete; `fetch_pkgs.py` downloads them again.

## What is in this folder (sm-040/ on the site, Zenodo and GitHub)

- `README.md`, `body.html` (the page text), `make_page.py`, `scripts/`, `out/` (with `out/SHA256SUMS`) and the saved data `analyze.py` needs: `data/dotnet_rows.json`, `data/mcr/`, `data/mcr_pkg_diff.json`, `data/local_hist.json`, `data/local_hist_kill.json`, `data/remote_hist.json`, `data/oi_hist.json`, `data/hub_idx.json`, `data/hub_idx_seed.json`, `data/image-info-head.json`, `data/gh/`. `python3 -I scripts/analyze.py .` run in this folder reproduces `out/summary.json` and `out/rows.csv` byte for byte (checked 24 Dec 2026).
- The review gate reports `GATE_skeptic_2026-12-24.md` and `GATE_factcheck_2026-12-24.md`, and `PRIOR_ART.md`.
- `recount/`: the blind recount (`RECOUNT.md`, its scripts and `out_rows.csv`). References above to `../../dotnet_recount/RECOUNT.md` mean `recount/RECOUNT.md`. Its 455 MB of cached downloads are not included; its scripts fetch them again.
- Not included, because they are large public sources or caches that the fetch scripts rebuild: the git clones `data/versions` (github.com/dotnet/versions), `data/repo-info` (github.com/docker-library/repo-info) and `data/official-images` (github.com/docker-library/official-images), which `git clone` into `data/` brings back; `data/layers/` (1.2 GB, `scripts/fetch_pkgs.py`); and `data/scout_raw/` (the scout run's raw notes). The `.bak` files named under Files are kept in the working folder only.
- `SHA256SUMS`: checksums of every file here.
