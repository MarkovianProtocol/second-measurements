# Fact-check gate: SM-045 body.html (29 Dec 2026)

Checked against sm045/rows.csv, summary.json and data/, recount/, live GitHub, Docker Hub and its registry, Discuss, Launchpad, the CVE records and the Internet Archive. Read-only. count.py, run on a copy in a scratch folder, reproduces rows.csv and summary.json byte for byte.
Headline set: outcome != too_recent and new_line != 1.

## Title, lead and short version
PASS | Title: 103 of 430 missed; 2025 and 2026; two whole quarterly Java updates.
PASS | Policy aims for 48 hours and says it gives no official SLA (saved and live page).
FIX F1 | "We timed every stable release of nine languages over two years." 24 releases are left out: 23 on lines not yet carried, plus rust 1.101.0. -> `We timed the stable releases of nine languages over two years, on the version lines CircleCI already carried.`
FIX F2 | "Three out of four made it, half of them within 15 hours". The median (14.9 h) is over the 416 images that came, late ones included: 210 of 416 (50.5%). It is 210 of the 327 on-time ones (64%) and 210 of all 430 (48.8%), so "them" is wrong either way. -> `Three out of four made it, half of the images that did come arrived within 15 hours, and the record since July 2026 is much better than before.`
PASS | Record since July 2026 is much better (12.9% against 16.8%, 40.8%, 29.6%).
PASS | April 2025 and January 2026 never got an image (all nine cimg tags absent).
FIX F3 | "one line each for Java, Python..." uses "line" for a language; everywhere else it means a version line. -> `one set each for Java, Python, Node.js, PHP and others`
PASS | Policy quotation, two sentences, word for word.
PASS | 327 of 430 (76%); 89 later; 14 never; 103 (24%).
FIX F4 | "The median wait was 14.9 hours." -> `The median wait, for the images that came, was 14.9 hours.` (Counting the 14 that never came it is 15.9.)
FIX F5 | "July to December 2026: 18 of 139 (12.9%), and 7 of 126 (5.6%) without Java." Does not say what the 18 are, and the period ends 26 December. -> `From July to 26 December 2026, 18 of 139 releases missed the 48 hours (12.9%), or 7 of 126 (5.6%) without Java.`
FIX F6 | "Java is the weak spot: 32 of 42 releases." Can be read as 32 made it. -> `Java is the weak spot: 32 of 42 releases missed.`
PASS | No cimg/openjdk image for either quarter on any Java line then carried that had an update.
FIX F7 | "From 29 January to 18 May 2026 the newest image on every line was older than Java's January security update." True by version number, but by line the usable builds were ready 28 Jan (21), 29 Jan (17, 25), 2 Feb (8) and 3 Feb (11), so on 29 January CircleCI had nothing to build for 8 and 11. First fixed images: 8 and 11 at 22:24 UTC, 17, 21 and 25 at 22:42 UTC on 18 May. Lines 23 and 24 had no January update. -> `From 3 February 2026, when the last of the January builds was ready, to 18 May, the newest <code>cimg/openjdk</code> image on all five lines that got Java&rsquo;s January security update was older than that update.`
FIX F8 | "Making every CircleCI-favourable choice at once still leaves 63 of 369 (17.1%)." Numbers right; "every" cannot be shown. -> `Making all the CircleCI-favourable choices listed below at once still leaves 63 of 369 missed (17.1%).` Also change "The CircleCI-favourable count, everything at once:" to `The CircleCI-favourable count, all of these at once:`

## The claim
PASS | Heading "Release policy" and both sentences.
PASS | Quote: alpha, beta, preview, release candidates.
PASS | Quote: major.minor.patch tagging.
PASS | Quote: "reserve the right".
PASS | Quote: "an announcement will be posted on our Discuss Forum" (source: "In these cases, ...").
PASS | Quote: "ephemeral and isolated", in the separate critical-CVE section.
PASS | 48-hour aim in archived copies of October 2023 (2 Oct 2023, 04:16 UTC, fetched today) and June 2025 (saved copy, 17 Jun). The no-SLA wording was longer then ("this is not an SLA"); the page quotes the current one, dated.
PASS | "It is an aim, and the page says so."

## What we counted
PASS | Nine images; range 1 Jan 2025 to 26 Dec 2026.
FIX F9 | "A release counts if it belongs to a version line the image already carried." rust 1.101.0 (24 Dec, 14:03 UTC, carried line) meets this rule but is not in the 430, and "line" is not explained. -> `A release counts if it belongs to a version line, such as Java 21 or Python 3.13, that the image already carried. Releases with no image yet that were less than a week old when we read the data are left out.`
PASS | Exclusions: deployment images have a monthly schedule in the policy; database images are not languages.
PASS | Java clock: upload of the later of the x64 and arm64 Temurin builds.
PASS | Python clock: later of the release and its pyenv recipe.
PASS | Date-only upstreams start at the end of the day.
PASS | Clock stops at the release commit.
FIX F10 | "For the 305 versions pushed to Docker Hub only once". 305 is the versions named by one commit, not pushed once: openjdk 25.0 and 8.0.512 are in the 305 and were pushed again later (8.0.512 was republished on 17 Nov, issue 279). Median 1.4 min is right. -> `For the 305 versions that only one commit in the repository names, the last push to Docker Hub follows that commit by a median of about a minute`
PASS | Table: node 117/101/16/0, 13.7%.
PASS | Table: ruby 36/31/5/0, 13.9%.
PASS | Table: go 55/47/8/0, 14.5%.
PASS | Table: python 56/45/10/1, 19.6%.
PASS | Table: php 77/61/12/4, 20.8%.
PASS | Table: rust 27/21/6/0, 22.2%.
PASS | Table: elixir 12/9/3/0, 25.0%.
PASS | Table: clojure 8/2/6/0, 75.0%.
PASS | Table: openjdk 42/10/23/9, 76.2%.
PASS | Table: all 430/327/89/14, 24.0%.
PASS | Half-year table: Jan-Jun 2025, 95, 16 (16.8%), 12 of 86 (14.0%).
PASS | Half-year table: Jul-Dec 2025, 98, 40 (40.8%), 33 of 88 (37.5%).
PASS | Half-year table: Jan-Jun 2026, 98, 29 (29.6%), 19 of 88 (21.6%).
PASS | Half-year table: Jul-26 Dec 2026, 139, 18 (12.9%), 7 of 126 (5.6%).
PASS | 37 of 89 late images more than a week after.
PASS | PHP 8.1.33 and 8.2.29, 83 days; Python 3.13.13, 50 days (82.9 and 50.0).
FIX F11 | "Outside Java and Clojure, the longest waits were..." Elixir 1.20.0 (64 days) and 1.20.1 (58 days) were longer than Python's but are outside the headline count. -> `Outside Java and Clojure, the longest waits in this count were PHP 8.1.33 and 8.2.29, 83 days, and Python 3.13.13, 50 days.`

## The Java updates
PASS | Two of the eight quarterly updates (Jan, Apr, Jul, Oct in 2025 and 2026).
PASS | April 2025 versions: 8.0.452, 11.0.27, 17.0.15, 21.0.7.
PASS | January 2026 versions: 8.0.482, 11.0.30, 17.0.18, 21.0.10, 25.0.2.
PASS | Builds ready between 28 January (21.0.10) and 3 February (11.0.30), on the later-of-two-processors clock. The first x64 builds were up on 21 January.
FIX F12 | "opened nine pull requests for them between 21 January and 23 March 2026. All nine were closed". The nine are 250-255 and 257-259, all closed unmerged. PR 262 (28 April, closed unmerged) also names 8.0.482. -> `CircleCI&rsquo;s own release bot opened nine pull requests for them between 21 January and 23 March 2026, and a tenth on 28 April that listed one of them, 8.0.482, beside the April versions. All ten were closed without being merged <a href="#r3">[3]</a>.`
FIX F13 | "The ones we read give no reason". All ten were read for this check: none has a comment, and the nine have no review. -> `None carries a comment giving a reason, and we found no announcement on CircleCI&rsquo;s forum.`
PASS | No forum announcement found (ten searches of Discuss today, plus saved searches).
PASS | 18 May move straight to the April versions (PRs 264, 265).
PASS | Ready for 14 to 20 days: 8.0.492 14.4, 17.0.19, 21.0.11 and 25.0.3 18.5, 11.0.31 19.6.
PASS | Newest images on 8, 11, 17 and 21 were October 2025 versions (registry configs read again today: 8.0.472, 11.0.29, 17.0.17, 21.0.9).
PASS | 25.0.1 is the October version, published 21 January, 85 days after its builds (28 Oct to 21 Jan, 85.4).
PASS | 385 tags (recount listing and live count today).
FIX F14 | "No other tag of cimg/openjdk held a newer build: ... between 20 January and that release". Hub shows only the last push, so a tag such as 25.0, pushed again in November, cannot be ruled out from push dates alone; "that release" is unclear. The missing support is that no release commit was made in between. -> `We found no sign that any other tag held a newer build: of the 385 <code>cimg/openjdk</code> tags, only 25.0.1 and its two variants show a last push between 20 January and the 18 May release, and the repository has no release commit between the one for 25.0.1 and that one <a href="#r4">[4]</a>.`
PASS | ccitest holds 11.0.30 (23 March) and 8.0.482 (28 April), amd64 and arm64; 17.0.18, 21.0.10 and 25.0.2 are not there.
FIX F15 | "The Android image takes Java from Ubuntu and is not affected by this gap." Supported (Dockerfile; Ubuntu published the January fixes 2-3 February; cimg/android pushed 5 March), but cimg/clojure is built on cimg/openjdk and is not mentioned. -> `The Android image installs Java from Ubuntu&rsquo;s packages, so this gap does not apply to it. The Clojure image is built on <code>cimg/openjdk</code>, so it does.`
PASS | Four OpenJDK vulnerabilities on all five lines, four identifiers.
PASS | None is rated critical (7.5, 7.4, 6.1, 4.8).
PASS | Oracle's trusted-code sentence is in the records for the two highest-scored, CVE-2026-21945 and CVE-2026-21932, and not in the other two.
FIX F16 | "which is what most build jobs do" has no source, and leaving out the other two CVEs is one-sided. -> `Oracle&rsquo;s records for the two highest-scored say they do not apply to Java that runs only trusted code. The other two can also be reached through Java&rsquo;s own programming interfaces, for example by data sent to a web service.`
PASS | "The case for the update" sentence is argument, not overstated.

## November
PASS | Disclosed 17 November; workaround applied the next day (PR 280 merged 14:43 UTC on 18 November).
FIX F17 | "applied the vendor's workaround to its Java images". Only the 17, 21, 25 and 27 images; Java 8 and 11 were not affected. CircleCI moved cimg/android to fixed builds, which should be said. -> `CircleCI applied the vendor&rsquo;s workaround to its Java 17, 21, 25 and 27 images the next day (Java 8 and 11 are not affected), and explained it on its forum:` and after the quotation add `The same post says the Android image already had the fixed builds.`
PASS | Forum quotation, word for word. It refers to cimg/openjdk and cimg/clojure.
PASS | Fixed builds have four-part numbers such as 21.0.13.1.
FIX F18 | "The policy promises tags for three-part versions only, so none of the 11 four-part releases is in our count." "Promises" is the word to avoid, and one of the 11, 27.0.1.0.2, has five parts. -> `The policy describes three-part version tags, so none of the 11 releases with four or more parts is in our count.`
PASS | On 29 December no cimg/openjdk tag carried one.

## How sure we are
UNVERIFIED U1 | "written without seeing ours": the recount has its own scripts and downloads, but nothing on disk proves it was blind. The author must confirm.
PASS | 446 versions in both, 441 agree.
FIX F19 | "Three of the other five ... finished within two hours of the 48-hour line. Two came out on 24 and 25 December and are too recent to judge." Go 1.26.11 is 40.7 h in ours, over seven hours inside; it is 48.01 h only in the second count. Both December releases were already past 48 hours with no image when read; the week's grace is our rule, and the second count calls them missed. -> `Three of the other five are Python 3.12.15, Python 3.13.16 and Go 1.26.11, which we count as on time and the second count puts less than two hours late. The last two came out on 24 and 25 December and had no image when we read the data. The second count calls them missed; we leave them out because they were less than a week old.`
PASS | Second count total: 101 of 419 (24.1%).
PASS | 214 release events, 50 (23.4%) with a miss (reproduced: gaps up to 3 days, 21 for Java). Worth stating that rule in the bullet.
FIX F20 | "Counting also the first releases of lines CircleCI had not opened yet: 117 of 452". The extra 22 include later releases such as Elixir 1.20.1, 1.20.2 and Java 24.0.1, 26.0.1. -> `Counting also releases on lines CircleCI had not opened yet: 117 of 452 missed (25.9%).`
PASS | Favourable count, 63 of 369 (17.1%), reproduced from both counts with the stated choices. The code also treats 24 to 31 December as holidays, in CircleCI's favour.
PASS | Favourable count without Java, 39 of 332 (11.7%), reproduced.
FIX F21 | "all 17 versions without a tag ... were checked by hand". The check is a script (handcheck.py), and two of the 17, Java 24.0 and 26.0, do have tags, which hold later versions. Counts 44, 17 and 20 are right. -> `All 44 waits over a week, all 17 versions that never got an image and 20 random rows of the wider count of 452 were checked again against a second source. No outcome changed.`
PASS | No outcome changed (all 81 rows of handcheck.csv read).

## Limits, earlier work, questions, ending
PASS | Docker Hub shows only the last push of a tag.
PASS | Images not run; nothing shows harm; users can install Java themselves.
UNVERIFIED U2 | "We found no earlier count": rests on the skeptic's searches; not repeated here. The wording is suitably limited.
FIX F22 | "Users have reported single cases ... Python 3.13.13 and 3.14.4 [7], and Java 27 [7]." PR 305 is the bot's and PR 309 is CircleCI staff's own fix; neither is a user report. Users did comment on 305 (8 and 13 April) and on 306 (27 May, 3.13.13 not on Docker Hub). Issue 273 is a one-line request for Java 27, six days after its builds. -> `Users have raised single cases in CircleCI&rsquo;s repositories: comments about Python 3.13.13 and 3.14.4, and a request for Java 27 <a href="#r7">[7]</a>.`
PASS | Questions 1 to 3 rest on facts checked above.
PASS | January 2027 Java update falls inside 30 days.
PASS | Recount row: 430, 103 (24.0%), 14.

## Run it yourself and references
FIX F23 | "count.py ... writes summary.json with the counts". It does not produce the favourable count, the 214 events, the comparison with the second count, or the tables by language and half year on the 430; summary.json gives those tables for the 452. A reader will get different numbers. -> ship a script for these and name it, or add `The language and half-year tables come from the rows of <code>rows.csv</code> with <code>new_line</code> 0 and an outcome other than <code>too_recent</code>. The favourable count, the release events and the comparison with the second count are not in this script.`
UNVERIFIED U3 | "Everything, with checksums: sm-045/": no such folder found yet. Raw data holds usernames, so "Everything" will not be true if a trimmed set is shipped.
PASS | r1 link, read date, archive dates.
PASS | r2 sources.
FIX F24 | r3 omits PR 262. -> `CircleCI-Public/cimg-openjdk pull requests 250 to 255, 257 to 259 and 262 (January 2026 versions), 226 and 227 (April 2025), 264 to 266 (18 May 2026).`
PASS | r4 tags and configurations.
PASS | r5 advisory of 20 January 2026 and Oracle's records.
PASS | r6 topic 55015, 21 November 2026 (00:28 UTC; the post's own changelog says November 20); PR 280.
FIX F25 | r7. -> `CircleCI-Public/cimg-python pull requests 305 and 306 (user comments) and 309 (CircleCI&rsquo;s fix); cimg-openjdk issue 273.`

## Tone and plain language
PASS | No individual is named.
PASS | No "promise broken" or "violated"; the one "promises" is F18.
FIX F26 | Terms unexplained for a general reader: tag, commit, CVE. Add at first use: `tag (the version label on an image)`, `release commit (the recorded change that adds the version)`, `critical CVEs (publicly listed security flaws)`.

Fairness note, not a fix: for Python 3.13.13 and 3.14.4 CircleCI did give a reason in public (PR 305, 14 April: the ARM build was failing), and it later wrote that 3.13.13 "never got pushed to Dockerhub" (PR 309). Worth half a sentence beside the 50 days.
