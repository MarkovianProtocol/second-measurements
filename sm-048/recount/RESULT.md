# Blind recount: result
Run 1 Jan 2027 (21:44-22:10 MST), deps.dev API v3. All 2,000 names found and classified; none missing.

## Counts
| class | n | note |
|---|---|---|
| STILL | 259 | 247 have had no stable release since disclosure; 12 have |
| UPDATED | 191 | |
| REMOVED | 41 | |
| **Exposed total** | **491** | 425 DIRECT, 66 INDIRECT |
| NOT_EXPOSED | 747 | 741 no log4j-core, 6 log4j-core present but not affected |
| NO_STABLE_BEFORE | 758 | 724 first released on/after 2021-12-10, 34 only pre-releases before it |
| UNRESOLVABLE | 4 | old release has no usable graph |

- STILL among exposed: 259/491 = 52.7% (95% sampling interval about +/-4.4 points)
- Exposed with any release after 2021-12-18: 241. Fixed (UPDATED + REMOVED): 231 = 95.9%. Not fixed: 10.
- Exposed with no release after 2021-12-18: 250 (249 STILL, 1 REMOVED).
- DIRECT 425: 248 STILL, 149 UPDATED, 28 REMOVED. INDIRECT 66: 11 STILL, 42 UPDATED, 13 REMOVED.

## Judgement calls
1. Pre-release = alpha, beta, snapshot, milestone, preview, nightly anywhere; rc, cr, M+digits as separate tokens. Other tags (pre1, b1, ea, dev, SR) count as stable. In the exposed set this touches only common-excel 1.0.3-SR (a real release) and MiraiMC 1.10-pre1 (UPDATED).
2. "Newest" = latest publishedAt, not highest version number. The two differ for 123 old releases and 67 outcome releases (49 UPDATED, 17 REMOVED, 1 STILL). Not rerun the other way. Ties go to the higher version (1 case, not material).
3. Before disclosure = before 2021-12-10T00:00Z. "After 2021-12-18" = 2021-12-19T00:00Z on; no exposed package changes if the 18th is included.
4. Failed resolution is not a graph. Where deps.dev returns 200 with a top-level error and only the package itself, it is treated as no graph. First pass counted these as "no log4j-core"; 9 packages refetched: 4 NOT_EXPOSED became UNRESOLVABLE, 1 REMOVED became UPDATED, 4 stayed REMOVED on an older release.
5. Graphs with errors on some nodes but otherwise populated are accepted.
6. The old release is strict: if the newest has no graph, UNRESOLVABLE. No older release of those 4 (up to 8 tried) had a graph either.
7. Old release used for the outcome when there is no stable release since disclosure (247). No package had stable releases since with none resolvable.
8. Any log4j-core node in the graph counts, whatever its scope.
9. An empty graph with no error is taken at face value in rows.csv, even where the POM shows it is wrong (below).

## Odd in the source
- No graphs for recent releases: every 404 (187) is a release from 7 Nov 2026 or later, and the newest release with a graph is 10 Nov 2026. 59 exposed packages (43 UPDATED, 16 REMOVED) are therefore judged on an older release than their newest.
- Silently empty graphs (200, one node, no error) although the POM declares compile/runtime dependencies:
  - backtrace-log4j2 0.9.7: POM has log4j-core 2.20.0. rows.csv says REMOVED; true answer UPDATED. Fixed share unchanged.
  - api-artifactory-sample, common-auth-v3, plugin-trigger, api-store-image-sample (com.tencent.bk.devops.ci) at 1.7.43-RELEASE: REMOVED rests on an empty graph; unproven.
  - 15 of 145 single-node NOT_EXPOSED packages. At least one, com.wuyushuo:wuyu-plugin-wlog4j 1.0.0, declares log4j-core 2.3 and was really exposed (and STILL: its only release). The other 14 could hide an indirect one.
- provided scope counted: 29 of the 425 DIRECT packages declare log4j-core only as `provided` in their POM (e.g. io.vertx:vertx-core 3.9.10), so the package does not pull it in for its users. Without them: 462 exposed, STILL 239 = 51.7%; fixed among those releasing later 223/233 = 95.7%. For 9 more the declaration is in a parent POM and the scope was not checked.
- Late-2026 dates can be load dates: 4 of 25 sampled releases stamped 02:00-02:59 UTC were about 4 days later than Maven Central. None of the 95 other dates compared differed by 2 days or more.
- 60 sampled "no stable release since" packages: Maven Central lists the same versions as deps.dev for all 60.
- weid-build-tools is one of the 10 not fixed, but everything it released after 18 Dec 2021 was a release candidate; its last stable release is 11 Dec 2021 with 2.15.0.

## Files
rows.csv (one extra last column, reason). collect.py, classify.py, common.py = the count; raw.jsonl = one line per package. audit.py/.log and pomcheck.py, pomsum.py, pom.jsonl = Maven Central checks. raw_first_pass_failed_graphs.jsonl = the 9 before refetch.
