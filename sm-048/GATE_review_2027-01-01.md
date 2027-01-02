# Gate review, SM-048 draft (body.html), 1 Jan 2027

**Verdict: no FATAL finding. The counts reproduce. Eight MUST FIX items, all wording or framing except M4 (one recalculated percentage). Do not publish until M1 to M8 are settled.**

## MUST FIX

**M1. "We found no later count of packages, so we made one."** (opening paragraph)
Wrong, and the draft's own reference [6] shows it. Zhang et al. tracked the share of Maven libraries whose latest version is affected by Log4Shell up to 1 April 2023, and report it crossing 50% in October 2022 (refs/2308.03419.txt lines 273-360). That is later than Google's July 2022 figure.
It also leaves a conflict unexplained: they had half fixed by October 2022; this draft has 45.2% fixed in January 2027. The likely reasons are different populations and definitions, but I did not test that.
Replace: "Researchers tracked it to April 2023 and found half were fixed by October 2022 [6]. We made a new count, of a smaller group."
Add under Earlier work: "Our fixed share is lower than theirs. They include indirect users and packages affected in any past version; we take only packages whose last release before the flaw was affected. We have not tested how much of the gap that explains."

**M2. The headline, and where the list bias appears.**
"1,935 of 3,532 Java packages that used a vulnerable Log4j" reads as all such packages. It is the ones on one list. The draft's own test says the list leans towards unfixed packages and that "about half" is all it supports, but that comes in the last bullet of "How sure we are". the house writing rules: a limitation goes in the same paragraph as the claim.
Replace the title: "Five years after Log4Shell, about half of the Java packages we could trace to a vulnerable Log4j have never fixed it. Of those that released again, 96% did"
Add to the first short-version bullet: "The list we started from misses some packages that were fixed; allowing for that, the share is nearer half."

**M3. Most of the unfixed packages were inactive before the flaw was known. The draft gives the number but not what it means.**
An Apache or Sonatype reader will say this first. All 1,546 exposed packages whose last release came before 2021 are unfixed by construction: with no later release they cannot be anything else. They are 80% of the 1,935.
Among packages with a stable release in the year before disclosure (from 10 Dec 2020), 1,819 were exposed and 21.1% are unfixed.
Replace bullet 3: "Of the 1,935, 1,862 have released nothing since, and 1,546 had already stopped before 2021 began. Among the 1,819 packages that had a release in the year before the flaw, 21% are unfixed."
Also, "kept releasing" in the title means one release or more of any kind since 18 Dec 2021, pre-releases included. "Released again" is accurate.

**M4. "Without them it is 1,724 of 3,321 (51.9%)."**
The 211 test/optional/provided packages are removed from the unfixed side only. 152 fixed packages meet the same test and stay in, which pulls the share down. Cause: `count.py`, `without_soft`, which filters on `r["st"] == "STILL" and soft(r)`.
Removing them from both sides gives 1,724 of 3,169 (54.4%).
Replace: "211 of the 1,935, and 152 of the fixed ones, only mark Log4j as needed for testing, optional, or supplied by someone else. Without either group it is 1,724 of 3,169 (54.4%)."

**M5. "deps.dev stopped building new graphs on 14 December 2026, so a fix released after that is not counted."**
That is the announced date. In this data the newest graph is dated 10 November 2026. 395 exposed packages are judged on an older release than their newest; of all 395, 377 have a newest release dated 7 Nov 2026 or later, and 18 are older (back to 2022). The blind recount found the same cutoff (RESULT.md).
Only 3 of the 395 are counted unfixed. One of them, `org.apache.kudu:kudu-hive`, has a newer release (1.17.2, 2 Dec 2026) whose build file names log4j-core 2.25.3, test scope.
Replace: "deps.dev announced it would stop building graphs on 14 December 2026 [5]; the newest we could read is from 10 November. For 395 packages we therefore judged an earlier release than the newest. Three of those are counted as unfixed, and at least one may since have been fixed."
The title and table should not say "newest release" without this; bullet 1 ("newest release we could read") is right.

**M6. "We will count again before the API closes on 20 May 2027 and add a row."**
Two errors. Issue 427 says existing graphs are served until 20 May 2027; versions and direct requirements (`GetRequirements`) continue, so the API does not close. And no new graphs are being built, so the same method would return nearly the same answer in May and could not see new fixes.
Replace: "Google stops serving these graphs on 20 May 2027 and is building no new ones, so the next count will read each package's own build file instead." If that method is not decided, drop the promise and the one-row table.

**M7. "Of the 3,532, 1,922 still name Log4j there with a version number; it matches Google's answer in 1,916."**
1,922 is not that count. 1,947 name it with a version number. 1,922 is the subset where deps.dev also lists Log4j; the other 25 (mostly test or optional entries) are where deps.dev lists none.
Replace: "In 1,922 packages both the build file and Google's answer give a Log4j version, and they match in 1,916."

**M8. 'They expected "a long wait, likely years"'**
The source says "so we **might** be in for a long wait, likely years", about critical flaws in general, and then "things are looking promising on the log4j front".
Replace: 'They wrote that "we might be in for a long wait, likely years".'

## NOTE

**N1. "about 25% after a week"** matches the December 2021 post ("After less than a week, around 25%"). The July 2022 post, reference [2], revises it: about 13% a little under a week in, about 25% at ten days. Use "about 25% within ten days".

**N2. cas-server-core "made its last release in November 2016 with Log4j 2.3".** True by date (4.1.10, 4 Nov 2016, 2.3). But the highest version is 4.2.7 (3 Nov 2016), which uses 2.6.2, and that is what a reader will find first. Both are affected. Suggest: "made its last releases in November 2016, with Log4j 2.3 and 2.6.2".

**N3. "Newest" means by date, not by version number.** Google used version order. The draft does not say so. The recount found the two differ for 67 outcome releases in its sample, 1 of them unfixed. Add one sentence.

**N4. The 54.8% to 48% adjustment mixes groups.** It adds direct users only to a total that includes 483 indirect ones. I get 48.7% that way, so "about 49%" is closer than "about 48%". On direct users alone, 61.3% (1,870 of 3,049) comes down to about 52%. Two limits are unstated: the 120 groups were drawn only from groups already holding an exposed package, and the sibling test was not rechecked for empty deps.dev answers, the mistake found in the main count.

**N5. Affected versions.** Checked against logging.apache.org/security.html. CVE-2021-44228: 2.0-beta9 to before 2.3.1, 2.4 to before 2.12.2, 2.13.0 to before 2.15.0. CVE-2021-45046: fixed in 2.3.1, **2.12.3** and 2.16.0. The code treats 2.12.2 as repaired; Apache lists it as open to 45046. No package in the data resolves to 2.12.2, so no count changes. Correct the comment in `fetch.py`. 24 of the 1,935 are on 2.15.0, open only to the second flaw; "Log4Shell or the follow-up" covers that, "Log4Shell" alone would not.

**N6. "Fixed" means fixed for these two flaws.** 36 fixed packages are on 2.16.0 and 86 on 2.17.0, which have later, lesser CVEs (CVE-2021-45105, CVE-2021-44832; from my own knowledge, I did not pull those two entries). Add: "Later, less serious Log4j flaws are not counted."

**N7. Second count.** It agrees on all but three, as stated. But it used the same list and the same deps.dev source, so it checks the code, not the data. Say so. "On the same 2,000 we have 493 and 261" is after the correction; say that too.

**N8. "We rechecked 998 such answers".** 994 were empty or failed; 4 were packages with a release but no graph. `fixups.py` also reads the build file when there was an error, not only where there was none.

**N9. "fetch.py downloads it all again, which takes about an hour".** It does not fetch everything: `regraph.py`, `fixups.py`, `poms.py` and `siblings_full.py` are needed too. The logs show 48 minutes for the first 10,500 packages alone. List the scripts in order.

**N10. Language.** "Most are old", "Nobody will do it for them, though" and the opening are clear. Would lose a non-specialist: "dependency graph" (say "the list of everything a release pulls in"), "Redrawing the sample by publisher gives a range", "parent file". "It ends for users when the tools they build with warn..." is a shaped closing line (the house writing rules slop test); cut it or move it to question 2. The copy uses "we" throughout where the house writing rules asks for impersonal site copy; check against earlier SM papers.

**N11. Strongest objections, by reader.**
- deps.dev: a generic graph is not what a real build resolves (they say so in issue 427). The draft answers this for applications; add that it applies to the count.
- Sonatype: packages published is not packages used. The usage table answers it; 17 of the top 100 is the number to lead with for that reader.
- Apache: M3, and `provided` scope (M4): 179 of the 211.

## What was re-derived
My own script, from data/*.jsonl, list.json, siblings_full.json and recount/rows.csv; affected-version test rewritten from scratch.
**Match:** 13,964; 3,532 / 1,935 / 1,337 / 260; 54.8% and 45.2%; 1,655 / 1,582 / 95.6%; 1,862; 1,546; every cell of the usage table; top 100 = 17; 211; 1,724 of 3,321; 998, 57, 22, 54.7%; 1,916; three later dates on Maven Central; publisher range (48.1% to 60.9%, own seed); 2,775 / 106 / 36 / 34.0% / 70 of 70 / 64 Alluxio; scaled range 34% to 62%; recount 491 / 259 / 52.7% / 231 of 241 / 95.9%; ours on the sample 493 / 261; three disagreements.
**Do not match as worded:** 1,922 (M7), 51.9% (M4), "about 48%" (N4, 48.7%).
**Checked live:** both Google posts (17,000; 3,500; 25%; 40%), issue 427, Sonatype's post of 8 Dec 2026 (10.3%, 2.49 of 24.3 million), Apache's security page, both named packages on Maven Central, the newest files of the three re-indexed packages (Infinispan: January 2020; Visallo: December 2017). In refs/: 308 days, 2,210 updates, 95.07%.
**Not checked:** the ecosyste.ms list and its repository counts at source (470 matches the saved copy only); the 3,532 deps.dev answers were not refetched; the publication dates of references [1] to [8] beyond those above; that CAS "carried on" as org.apereo.cas.
