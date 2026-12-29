# Skeptic gate: CircleCI cimg 48-hour finding (29 Dec 2026)

Kill conditions checked first: (a) the policy does not cover these releases; (b) a fixed JDK was in cimg/openjdk before 18 May 2026. Neither trips.
**Verdict: no FATAL. The count stands. Do not publish until the MUST-FIX items are done; the CVE wording (1) is the most serious.**

## MUST-FIX

**1. The CVE sentence overstates relevance to CI.**
The facts are right. OpenJDK's 20 Jan 2026 advisory lists CVE-2026-21945 (7.5), -21932 (7.4), -21933 (6.1), -21925 (4.8), affecting "25.0.1, 21.0.9, 17.0.17, 11.0.29, 8u472, and earlier", all five lines. Those are exactly the newest cimg versions of the time.
But Oracle's CVE record for the 7.5 (availability only, C:N/I:N/A:H) and for the 7.4 says it "does not apply to Java deployments, typically in servers, that load and run only trusted code". -21933 and -21925 can be reached "by using APIs in the specified Component, e.g., through a web service"; -21933 also needs user interaction. "Highest CVSS 7.5" alone invites an easy rebuttal.
Fix: say the 7.5 is a denial-of-service score and that Oracle limits it to Java running untrusted sandboxed code, or drop the score. Do not imply CI jobs were exploitable. Say that Temurin's fix is for four OpenJDK CVEs; the advisory's six OpenJFX CVEs are separate.
April 2025 advisory: CVE-2025-21587 (7.4, reachable through APIs), -30698 (5.6), -30691 (4.8), all of 8/11/17/21/24.

**2. Quote CircleCI's patching position beside the Java case.**
"In most cases, due to the ephemeral and isolated nature of the containers in the environment, it is not necessary to patch these images." This is in the section on critical CVEs and patching images. The 48-hour aim is a separate section, about new releases. State both. None of the four January CVEs is rated critical, so do not suggest CircleCI broke its promise to post its stance on Discuss.

**3. The Java 25 line is unfair as written.**
"Java 25 got 25.0.1, the October version, on 21 January" reads as if 25.0.2 was available. Temurin 25.0.2 first appeared 22 Jan (x64) and 29 Jan (arm64). Add that, or say only that 25.0.1 arrived 85 days after its own Temurin builds.

**4. "Never published" must be "never published under cimg/".**
CircleCI's public staging namespace has ccitest/openjdk:11.0.30 (pushed 23 Mar 2026), ccitest/openjdk:8.0.482 (28 Apr 2026), ccitest/python:3.14.4 (14 Apr 2026) and ccitest/php:8.4.10 (2 Jul 2025). Docker Hub describes ccitest/openjdk as "CircleCI test images for OpenJDK". They are not the supported images, but "never published" without the namespace is false. 17.0.18, 21.0.10, 25.0.2, 17.0.15 and 21.0.7 are 404 there today.

**5. Say cimg/openjdk, not "CircleCI's Java images".**
cimg/android installs openjdk-8/17/21 from Ubuntu apt. Ubuntu (jammy) published 17.0.18, 21.0.10 and 8u482 on 2-3 Feb 2026; cimg/android:2026.03.1 was pushed 5 Mar. It very probably had the January fixes (inferred from dates, not read from the image). cimg/clojure is built FROM cimg/openjdk, so it inherits the gap.

**6. Lead with carried lines, and print the good half next to it.**
452 includes later patches on lines CircleCI had not opened. Use 430 / 103 / 24.0%. Always give: median 14.9 h, 2026 H2 12.9% (5.6% without openjdk), and that openjdk is 32 of the 103 misses.

**7. Personal data: do not publish the raw folders.**
sm045/data/gh (issues, pulls, comments, events), sm045/data/ci, sm045/data/discuss, sm045/data/git, sm045/data/up/gh_*.json, recount/repos and recount/raw/git carry usernames, and some carry email addresses, including staff and outside commenters and who closed each pull request. sm045/scout is internal notes and names an outside author's handle. No email address found in rows.csv, summary.json, handcheck.csv, count.py, fetch.py, handcheck.py, RECOUNT.md or recount/rows.csv. count.py needs data/, so ship a trimmed extract. In text say "closed unmerged", never by whom.

## NOTE

**8. The policy reading is fair.** The text says "new releases of languages"; the same page says each image carries a specific major.minor.patch. The wording was the same in the June 2025 Wayback copy, but the no-SLA sentence was longer then: "This is not an SLA ... We can not, and do not, provide an official SLA turnaround time". Quote the current one and date it. Never write "promise", "violated" or "failed to meet its commitment"; write "aim".

**9. CircleCI's best reply:** "It is an aim, we say so, most images land the same day, the Java JDKs come from a third party that trickles binaries, patching ephemeral containers is rarely needed, and we have fixed the process: 5.6% since July outside Java." All true. The piece survives only if it says these things first. With them it is not nitpicky: a whole quarter of Java updates skipped, twice, is a matter of scale.

**10. "New releases" meaning only new language versions makes it worse.** First x.0 of each line: 18 releases, 8 missed (44%): Java 24, 25, 26, 27; Python 3.14.0 (8 d); Ruby 4.0.0 (16 d); Elixir 1.19.0 and 1.20.0 (64 d). Small n; keep it for the reply.

**11. Java 24.0 and 26.0.** Tags of those names exist, first created holding 24.0.2 and 26.0.1. Config today: tag 24.0 = 24.0.2, tag 26.0 = 26.0.2. "Never" is right for the GA builds but looks wrong to anyone checking Hub. Carried lines drops both.

**12. Near-the-line rows.** Three on-time rows flip to late on push time: python 3.12.15 (49.6 h), 3.13.16 (48.03 h), go 1.26.11 (48.01 h). openjdk 8.0.472 is late by 5 minutes, ruby 3.4.4 by under an hour. Net effect is under one point. Do not name any of these as examples.

**13. Clojure.** Five versions, one stall, all released on 9 July 2026. It adds 6 misses in 8 rows. Dropping it moves carried lines from 24.0% to 23.0%. The clock is the CLI installer, a proxy.

**14. PHP 8.4.10 / 8.4.9.** cimg/php:8.4.9 exists (23 Jul 2025), though php.net never announced 8.4.9. 8.4.10 is correctly "never", but users had a neighbour tag. PR 286 names 8.4.10 and 8.3.23 in its title and was merged, yet built 8.4.12 and 8.3.25. Expect someone to cite that title.

**15. Four-part Temurin emergency releases (11) are left out.** This favours CircleCI. For Java4Shell it shipped a workaround on 18 Nov 2026 and said so on Discuss. Counting them as missed would be unfair; leave out and say so.

**16. The security flag for openjdk is set by rule** (every non-.0 release). "Security releases only, 30.8%" leans on that. Use the figure without openjdk (18.8%) or omit it.

**17. "Bot pull requests were closed unmerged" is correct.** #226, #227 (April 2025) and #250-255, #257-259 (Jan-Mar 2026) are from the image bot account, none merged. No reason is given on the ones read, and build status is no longer available, so do not guess why. Note ccitest pushes show 11.0.30 and 8.0.482 did build.

## FAILED ATTACKS

**18. Was a fixed JDK in cimg/openjdk between 20 Jan and 18 May 2026? No.** Of all 385 tags in the recount's full Hub list, only 25.0.1, 25.0.1-node and 25.0.1-browsers have a last push from 20 Jan up to the 18 May release. All 27 possible tags (nine missing January and April versions, plain, -node, -browsers) returned 404 today. Registry configs read for amd64 and arm64: 8.0.472, 11.0.29, 17.0.17, 21.0.9 (built 31 Oct 2025) and 25.0.1 (built 14 Nov 2025) all carry the matching JAVA_VERSION and JAVA_HOME. First later images: 8.0.492, 11.0.31, 17.0.19, 21.0.11, 25.0.3, built and pushed 18 May. No [release] commit between 21 Jan and 18 May. Limit: an overwritten floating tag cannot be re-read, but no release build exists that could have filled one.

**19. Other tags or mirrors.** No variant, dated or oddly named tag on cimg/openjdk holds a missing version. public.ecr.aws has no cimg/openjdk or circleci/openjdk. ghcr.io refuses anonymous tokens for the two names tried; that is not proof of absence.

**20. Clocks.** Java waits for the later of x64 and arm64, which is generous (17.0.18: x64 21 Jan, clock starts 29 Jan). PHP and Go start at end of day. pyenv is where the Dockerfile gets Python. Commit to push is 1.2 min median. The blind recount used other clocks and lands on 24.1% missed for its carried set. Earliest upstream clocks everywhere would give 33.2%.

**21. Superseded within hours or days.** None of the 17 "never" versions was replaced upstream in under 27 days. Dropping every version superseded within 7 days does not lower the rate.

**22. Withdrawn upstream releases.** None found among the 17. No separate search was made for every late row.

**23. Prior art.** Fresh searches on the web and Discuss found no one who measured this, and no CircleCI statement explaining the Java gaps. Closest: single-image complaints (cimg/openjdk #224, #236; Discuss 53420, 54126, 54936) and academic work on package lag in Docker Hub images. CircleCI's help centre says "You may encounter times where our images in the cimg DockerHub namespace are not up-to-date".

## Clustering

| unit | n | missed |
|---|---|---|
| versions, carried lines | 430 | 103 (24.0%) |
| language-days, carried | 254 | 66 with any miss (26.0%), 65 all missed (25.6%) |
| **release events, carried** | **214** | **50 with any miss (23.4%), 44 all missed (20.6%)** |
| release events, carried, no clojure | 206 | 44 any (21.4%), 38 all (18.4%) |
| release events, all lines | 231 | 61 any (26.4%), 55 all (23.8%) |

An event is one language's releases chained by gaps of up to 3 days (21 days for Java, whose builds arrive over two weeks). That is the fairest unit. The rate barely moves, so clustering does not inflate it; it widens the uncertainty. Bootstrap by language-month (152 groups): 17.8% to 30.8% for carried lines. The 103 misses cleared on 51 distinct language-dates, so do not present them as 103 separate failures.

## Headline options

| cut | missed |
|---|---|
| all | 117/452, 25.9% |
| **carried lines** | **103/430, 24.0%** |
| without clojure | 111/444, 25.0% |
| carried, without clojure | 97/422, 23.0% |
| carried, without openjdk | 71/388, 18.3% |
| carried, without clojure or openjdk | 65/380, 17.1% |
| release events, carried | 50/214, 23.4% |

**Floors** (carried, no clojure, kinder of the two counts' clocks per row, 1 h grace, weekends and US holidays not counted):

| floor | with openjdk | without |
|---|---|---|
| A, as above | 78/422, 18.5% | 49/380, 12.9% |
| C, also dropping versions superseded within 7 d and the 1 Apr-18 May 2026 stall | 63/369, 17.1% | 39/332, 11.7% |

Defend: "CircleCI aims for 48 hours and says it is not an SLA. On the lines it already carried, about one release in four missed it (103 of 430) over two years; half arrived within 15 hours, and since July it is about one in eight."

By half year, carried lines: 16.8%, 40.8%, 29.6%, 12.9%. Without openjdk: 14.0%, 37.5%, 21.6%, 5.6%.
