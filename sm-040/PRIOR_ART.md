# SM-040 prior art: .NET container rebuild lag vs "re-built within 12 hours of any updates to their base images"

Searched 2026-12-23. Kill condition: a published systematic measurement of how long MCR .NET images take to rebuild after a base-image update. **Not tripped.**

## Verdict: NO PRIOR ART for the specific test. There is one adjacent academic paper to cite.

Nobody has published a timed, systematic test of the .NET 12-hour promise. The evidence that does exist is (a) anecdotal user reports in dotnet/dotnet-docker issues and (b) ecosystem-wide studies of Docker Official Images, which do not include .NET. MCR .NET images are not Docker Official Images.

## Relevant hits

1. **Tekin, Suciu, Kwag, Kwon, Dumitraș, "Death Is Not the End: A Longitudinal Study on the Impact of Automatic Updates on Container Vulnerability Lifespans", IEEE S&P 2026.** https://obj.umiacs.umd.edu/security-paper/docker_patching_sp26.pdf
   - Measures "implicit supply chain update delays" (base image republished → derived image rebuilt) over 640,527 implicit updates: mean 3.7 days, **median 1 day**. Explicit base-tag bumps: mean 242 d, median 74 d. Upstream app release → image: mean 5.7 d, median 2.3 d.
   - Scope: Docker Official Images (137 apps, 756k images) plus 16 unofficial images scanned daily Jun–Jul 2025. The text never mentions dotnet, .NET, aspnet, Microsoft or MCR, and it tests no vendor SLA.
   - Why it matters: this is the methodological prior art, and SM-040 should cite it. It also gives a baseline: the Docker Official Images median is about 1 day, while Microsoft promises 12 hours.
2. **Zerouali et al., technical lag in Docker images** (Alpine official images 2018/2019; "A multi-dimensional analysis of technical lag in Debian-based Docker images", EMSE 2021, https://dl.acm.org/doi/abs/10.1007/s10664-020-09908-6). These measure package-version lag, not rebuild latency, and do not cover .NET.
3. **Docker Hub Image Inheritance Network (VUB tech report 2023)**, https://soft.vub.ac.be/Publications/2023/vub-tr-soft-23-14.pdf. Reports outdated parent images with a median lag above 5 months. It is ecosystem-wide, with no .NET-specific result.
4. **Microsoft .NET blog, "Staying safe with .NET containers" (Feb 2021)**, https://devblogs.microsoft.com/dotnet/staying-safe-with-dotnet-containers, and **"Investigating Alpine Linux CVEs in .NET container images" (May 2021)**, https://devblogs.microsoft.com/dotnet/show-dotnet-investigating-alpine-linux-cves-in-net-container-images/. The vendor describes its base-image watcher and rebuild infrastructure but publishes no timing data. The 2021 post concludes that most scanner hits come from stale user tags, not stale MCR images.
5. **Chainguard .NET migration guides / cve.chainguard.dev directory.** These are vendor marketing claims about CVE counts. They contain no freshness or latency measurement of MCR images.
6. **HN / Reddit.** Nothing found.

## dotnet/dotnet-docker reports of late or missing rebuilds

These are user reports that the .NET images lagged a base-image update:

| # | Opened | Base | What happened | Maintainer response |
|---|---|---|---|---|
| [#7258](https://github.com/dotnet/dotnet-docker/issues/7258) | 2026-06-24 | Alpine 3.23 | User: Alpine images with a critical CVE fix had been out more than a day and aspnet:10.0-alpine-extra was not rebuilt, citing the 12 h promise | lbussell: missed during migration to a new base-image tracking system; rebuilt the evening of 6/24 |
| [#7448](https://github.com/dotnet/dotnet-docker/issues/7448) | 2026-10-27 | Alpine (floating tag) | `aspnet:10.0-alpine-composite` not updated since 2 Oct, while the versioned tags kept moving | "Probably a mistake on my part"; tag restored 11/13. This is a tag-publishing bug, about 25 days stale |
| [#2665](https://github.com/dotnet/dotnet-docker/issues/2665) | 2021-03-10 | Debian buster (buildpack-deps) | sdk:3.1-buster still had old openssl | Cause was upstream buildpack-deps not yet updated; auto-rebuilt 3/12 once it was |
| [#6664](https://github.com/dotnet/dotnet-docker/issues/6664) | 2025-09-11 | Debian bookworm | Claimed aspnet:9.0 not rebuilt after the Debian perl fix | Not late: the image had updated 2 days earlier and the user had pulled a stale copy |
| Discussion [#6367](https://github.com/dotnet/dotnet-docker/discussions/6367) | 2025-04-09 | Windows Server | April 2025 Windows base rolled back; .NET Windows images delayed to 4/24 | Upstream Windows issue, announced by maintainers |
| Discussion [#3764](https://github.com/dotnet/dotnet-docker/discussions/3764) | 2022 | Windows | May Windows servicing publish blocked | Upstream Windows containers issue |

## Related issues on the CVE policy (package-only fixes, not base-image lag)

These are out of scope for the 12 h promise but useful context:
- #7384 (2026-09-30, Ubuntu OpenSSL USN-8847; rebuilt about 2 days later), #7504 (2026-11-17, glibc HIGH; maintainer said the Ubuntu base was still vulnerable and the CVE was below the bar; rebuilt 11/24), #7544 (2026-12-09, glibc HIGH; rebuilt 12/15, maintainer: "considering updates to the policy"), #7466 (2026-11-05, noble libbrotli; rebuilt next day), #5862, #5520, #5653, #4229, #3781, #2473, #6223, #7089.
- Open infra issues: #1455 (detect package updates and rebuild, open since 2019) and #5062 (automatic base-image rebuild is **not enabled for Windows images on main**, open since 2023). #5062 is a direct caveat to the promise for Windows.
- #2787 (2021): the original wording of the promise, "We update the supported .NET images within 12 hours of any updates to their base images".

## Search log
- gh issue search in dotnet/dotnet-docker for: rebuild, stale, base image, 12 hours, out of date, outdated, not rebuilt, vulnerability scanner, alpine, debian, CVE. GraphQL discussion search. Cross-repo search: "dotnet-docker base image rebuild delay", "mcr.microsoft.com/dotnet stale base image".
- Web: "rebuilt within 12 hours" + dotnet; container rebuild lag empirical study; arXiv downstream rebuild latency; Chainguard/.NET CVE comparisons; Reddit/HN dotnet image not rebuilt.
- Not searched directly: Google Scholar UI (it blocks automated clients; arXiv and general web covered it), Snyk/Anchore blogs individually (no hits surfaced in the general searches).
