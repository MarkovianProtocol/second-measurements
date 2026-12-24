# Independent recount: dotnet-docker "re-built within 12 hours of any updates to their base images"

Done 23 Dec 2026, without reading sm040 until my own numbers were final. Code: `scripts/`. Data: `data/`. My per-event rows: `out_rows.csv`.

## Kill condition
Would be dead if dotnet/versions image-info history had no per-image base digest and build time. It has both (`baseImageDigest`, `created` per platform, 283 file versions from Nov 2024 to 22 Dec 2026). Passed.

## Method (my choices)
- **Unit:** one new amd64 digest of an upstream base tag that appeared 1 Jan 2025 to 23 Dec 2026. Superseded digests are kept, not dropped.
- **Rebuild:** the `created` time of the `dotnet/runtime-deps` **amd64** image for every in-support GA major (8 and 9 until 10 Nov 2026, 10 from 11 Nov 2025; previews and 6.0 excluded) that ships on that family. The lag ends when the last such major is rebuilt onto that digest or a newer one. runtime-deps is the only repo built directly on the OS base, so it stands in for the higher repos.
- **Clocks:**
  - Debian and Alpine: Docker Hub layer `Last Modified` of the amd64 image, from docker-library/repo-info history. That's the push time. .NET pulls `amd64/debian` and `amd64/alpine`; I resolved those per-arch indexes to their amd64 child on registry-1.docker.io. As a check I also ran the repo-info commit time. On bookworm that clock runs about 3 h late, with a median lag of −0.3 h.
  - Ubuntu 24.04: `createdTime` of the image index from the ubuntu.azurecr.io ACR metadata API. I identified noble images from the SBOM artifacts attached to them (`noble-oci-amd64-root.YYYYMMDD`).
  - Azure Linux 3.0: MCR catalog `lastModifiedDate` of the dated tag `3.0.YYYYMMDD`. Per-arch `-amd64`/`-arm64` tags are excluded. lastModifiedDate equals createdDate except where a tag was re-pushed (see below).

## Results (as measured)
| family | updates | >12 h | >24 h | median h |
|---|---|---|---|---|
| debian bookworm-slim | 35 | 7 | 3 | 3.4 |
| alpine 3.20 / 3.21 / 3.22 / 3.23 / 3.24 / 3.25 | 3/3/3/5/3/1 = 18 | 0/1/2/2/0/0 = 5 | 0/0/1/2/0/0 = 3 | 5.5 |
| ubuntu 24.04 (noble) | 40 | 4 | 2 | 3.7 |
| azurelinux 3.0 base/core | 46* | 8 | 2 | 3.3 |
| azurelinux 3.0 distroless/minimal | 33 | 7 | 2 | 3.3 |
| **all** | **172** | **31** | **12** | **3.7** |

\* Includes the overwritten original 3.0.20261120 digest `a3546fb2…`. .NET used it at 2026-11-20T16:51Z, 4.2 h after the tag appeared.

Corrected after reconciling with sm040 (below): the two Alpine Oct-2025 events are not late, so the >12 h count is **29**. Counting arm64 and every repo moves three April 2026 events past 24 h, so the >24 h count is **15**.

## Five worst
1. **bookworm-slim, 14 Jul 2026, 257.6 h.** Last major: .NET 9, rebuilt 24 Jul 17:52Z. Base: https://github.com/docker-library/repo-info/commit/19aa9237d7b3404500a8dafc53881235ce05c396. Rebuild: https://github.com/dotnet/versions/commit/5c438aa6fc473df4a4e030e559d8e0344d65b3e7
2. **noble 20261110.1, 10 Nov 2026 20:13Z, 188.3 h.** .NET 10 rebuilt 18 Nov 16:28Z. Base: https://ubuntu.azurecr.io/acr/v1/ubuntu/_manifests/sha256:c7961894220d8080d1cfe3e885299049fe90eed4715f78ff9a9a784e5d800359. Rebuild: https://github.com/dotnet/versions/commit/55dceb8fb60d8cfb96d6ece15ef219ae3c5bd691
3. **alpine 3.22 and 3.23 (same push), 28 Jan 2026, 71.2 h.** Rebuilt 31 Jan 00:32Z. Base: https://github.com/docker-library/repo-info/commit/e1faf3908e1fa4aad4068be2c5e34c423ed9577f. Rebuild: https://github.com/dotnet/versions/commit/42f047f7d5811fa0c69fe71edece08a3713f6413
4. **alpine 3.23, 22 Jun 2026, 61.1 h** (51.2 h on the repo-info clock). Base: https://github.com/docker-library/repo-info/commit/f5d45a2849a028bf1713441aca5ba9362558c25a. Rebuild: https://github.com/dotnet/versions/commit/9154325671f5f7de0ed8eb143658bbe4262c1812
5. **azurelinux 3.0.20260616, core and distroless, 22 Jun 2026, 51.8 h.** Same rebuild commit 9154325. Base: https://mcr.microsoft.com/api/v1/catalog/azurelinux/base/core/tags?reg=mar

## Comparison with sm040/out/rows.csv (same families)
sm040 for these families, with superseded events dropped: 167 events, 30 >12 h, 15 >24 h. I matched events by amd64 digest (`scripts/compare.py`). 9 differ:

| event | me | sm040 | who is right |
|---|---|---|---|
| azurelinux core 3.0.20261120 (`a333b323…`) | 2.8 h | 55.9 h, late | **Me.** The tag was created at 2026-11-20 12:42Z with digest `a3546fb2…`, and .NET rebuilt on that at 16:51Z (dotnet/versions commit f416fb7f22deae8a619441d4e8876d4e32a870b6). The tag was re-pushed at 2026-11-22 17:43Z (lastModifiedDate) with `a333b323…`, and .NET rebuilt at 20:29Z (commit d31411c4). sm040 dates the new digest from the tag's createdDate, which produces a false >12/>24/>48 h event. |
| alpine 3.21 `41c81533…`, Oct 2025 | 12.0 h, late | −2.3 h | **sm040, on the verdict.** My layer Last-Modified (8 Oct 12:54Z) is earlier than the official-images merge (8 Oct 20:57Z, from sm040's merge_time), so the layer blob was reused and the clock is invalid. The real lag is between 0 and about 4 h from the merge. Not late. |
| alpine 3.22 `85f2b723…`, Oct 2025 | 12.9 h, late | −2.3 h | **sm040.** Same reason. |
| bookworm `13cb01d5…`, 7 Apr 2026 | 20.4 h | 31.5 h (43.7 h on the push clock) | **sm040, on scope.** amd64 runtime-deps was rebuilt 7 Apr 20:35Z. arm64 runtime-deps, runtime, aspnet and sdk weren't rebuilt until 8 Apr 20:4xZ. My amd64-only proxy misses that. Late either way; it differs at 24 h. |
| azurelinux core and distroless 3.0.20260401, 6 Apr 2026 | 21.0 h | 45.1 h | **sm040, on scope.** Same arm64 straggler on 8 Apr 20:4xZ. |
| noble `b2908db4…`, 21 Mar 2025 | not in my stream | 4.1 h, superseded | **sm040.** This index has no SBOM artifact, so my noble filter missed it. Not late, so no count changes. |
| alpine 3.21 / 3.22 arm-only digest changes, 8 Oct 2025 | out of scope (amd64) | 2.6 h, superseded | No verdict change. |

Net: one sm040 row needs fixing (azurelinux 3.0.20261120). After that, sm040's counts for these families are 29 >12 h and 14 >24 h, against my corrected 29 and 15. The one >24 h gap is my 24 Jun 2026 bookworm event (24.7 h on my clock), which falls under 24 h on sm040's repo-info clock.

Caveat for sm040: Docker Hub layer Last-Modified can predate the tag push when a blob is reused. Don't use it as a clock without a merge-time floor.
