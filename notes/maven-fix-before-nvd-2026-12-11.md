# Hasan et al. on Maven fixes released before NVD disclosure (arXiv 2610.36603): recompute, 11 Dec 2026

The finding holds, and on a second clock it is a little larger. Hasan, Pan, Tian, Guizani and Ding report that "the fixed release comes before NVD disclosure for about 82% of CVEs": 271 of 332 silent fixes and 216 of 261 transparent ones, 487 of 593 together. Taking the same 832 CVEs and timing the release by when GitHub's first patched version appeared on Maven Central, the fixed release came before NVD publication for 367 of 416 measurable CVEs (88.2%). Counting a CVE as fixed only once every release line GitHub lists had a patched version on Central, it is 354 of 415 (85.3%).

Our path:
- CVE list: Wu, Yu, Wen, Li, Zou and Jin, ICSE 2023, the dataset the paper builds on (Zenodo 10.5281/zenodo.7578703): PATCH.csv (832 CVEs, each with its upstream artifact), read unchanged.
- Fixed version: GitHub Advisory Database, first_patched_version for the CVE's upstream artifact (gh api /advisories, read 11 Dec 2026).
- Release time: the Maven Central search index upload time for that version (search.maven.org), with the repo1 .pom Last-Modified header as a cross-check. For all 506 versions that have both, the two agree within a day. One CVE (CVE-2014-3600) has no index time and is timed by Last-Modified.
- Disclosure time: the NVD published date in the GitHub advisory, or from the NVD API for the 110 CVEs whose advisories lack one.

| | CVEs measured | Fixed release before NVD | Share |
|---|---|---|---|
| The paper (release = first upstream release with all fix commits) | 593 | 487 | 82.1% |
| Exact upstream artifact, first fixed release line | 416 | 367 | 88.2% |
| Exact upstream artifact, every listed release line fixed (index times only) | 415 | 354 | 85.3% |
| Any artifact in the same Maven group, first fixed release line | 596 | 531 | 89.1% |
| Same group, every listed release line fixed | 596 | 511 | 85.7% |

Coverage, exact artifact: of 832 CVEs, 43 have no GitHub advisory, 316 have no patched version listed for the upstream artifact, and 57 list a patched version that is not on Maven Central.

Where the release came after NVD (49 CVEs, exact artifact): a median of 43 days after; 28 over 30 days, 11 over 120. The longest is CVE-2014-0114: NVD published it 30 April 2014, and GitHub's first patched commons-beanutils, 1.9.4, reached Central on 28 July 2019. Where it came before, the median lead was 30 days; 14 led by less than a day (CVE-2021-44228, Log4Shell, by 16 hours). Requiring a lead of at least one day, the share is 353 of 416 (84.9%).

What this does and doesn't show: it confirms the paper's direction on a different clock, for CVEs drawn from the same 832 (the paper does not list its 593, so the overlap with our 416 is unknown). It cannot say why our share runs higher: 85% to 89% depending on the cut, against 82%. The paper dates the first release containing all fix commits; GitHub's patched version is a separate judgement, and the paper does not publish its per-CVE dates for a row-by-row comparison.

We sent a copy to the five authors on 11 December 2026, seven days before publication; nobody else saw it.

Files: fetch.py, fetch2.py (GitHub advisories, Maven Central, NVD), fetched.json and fetched2.json (every response used), analyze2.py (every number above), analyze2_output.txt, results2.json (per-CVE dates), SHA256SUMS.
