# Blind recount: Log4j in Maven packages
sample_2000.txt holds 2,000 Maven package names (group:artifact), drawn at random from a longer list. Classify each with your OWN code.
Source: Google deps.dev API v3, https://api.deps.dev/v3/systems/maven/packages/{urlencoded name} (versions + publishedAt) and .../versions/{version}:dependencies (resolved graph).
Definitions
- Stable release: has a publishedAt and its version string is not a pre-release (alpha, beta, rc, snapshot, milestone/M1, cr, preview, nightly).
- Disclosure: 2021-12-10 00:00 UTC. Package = org.apache.logging.log4j:log4j-core.
- Affected log4j-core versions (CVE-2021-44228 or CVE-2021-45046): 2.0-beta9 up to and including 2.15.0, except the back-ported fixes 2.3.1, 2.3.2, 2.12.2, 2.12.3, 2.12.4.
- EXPOSED: the newest stable release (by date) before disclosure resolves to an affected log4j-core, direct or indirect.
- For exposed packages look at stable releases from disclosure on, newest first, and take the first that has a dependency graph. If there is none at all, use the old release.
  Outcome: STILL (affected log4j-core in it), UPDATED (log4j-core there, not affected), REMOVED (no log4j-core).
- Also record whether any release of any kind was published after 2021-12-18, and whether log4j-core was DIRECT or INDIRECT in the old release.
Output: recount/rows.csv (name, class, old_version, old_log4j, new_version, new_log4j, released_after_20211218, relation; class also covers the non-exposed and the unresolvable, with the reason) and recount/RESULT.md (counts; every judgement call; anything odd in the source).
