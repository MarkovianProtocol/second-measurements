# SM-047 Harness gate review, 30 Dec 2026

Draft reviewed: sm047/body.html. Scripts were run on a scratch copy; sm047/ and harness_recount/ were not changed. Nothing was posted or sent.

Verdict: no FATAL. The headline (28 of 259, 10.8%, median 7.7 days) stands. Eight MUST-FIX.

## MUST-FIX

**MUST-FIX 1. "It is not getting faster" is contradicted by our own rows.** Median wait by year resolved: 13.6 days (2024, 13 incidents), 7.9 (2025, 92), 7.4 (2026, 154). What has not improved is the share inside 48 hours: 23.1%, 12.0%, 9.1%.
Replace: "It is not getting faster: 3 of 13 made it in 2024 (from August), 11 of 92 in 2025 and 14 of 154 in 2026. The number of incidents posted has grown too."
With: "The share inside 48 hours has not improved: 3 of 13 in 2024 (from August), 11 of 92 in 2025 and 14 of 154 in 2026. The middle wait did get shorter, from 13.6 days in 2024 to 7.9 in 2025 and 7.4 in 2026, while the number of incidents posted grew."

**MUST-FIX 2. The draft does not state Harness's best reply.** Two parts of it are on Harness's own pages. (i) The incident page says the status page is for major incidents: "if it turns out to be a major incident with a high blast radius, a message will be posted to Status Page". (ii) It links to the support tiers page, whose table has a row "Post-Incident Reports (RCA)" crossed for Community and Standard and ticked for Premier only. The draft says there is no exception "for a customer's plan" and never mentions that row beside it.
Replace: "It gives the 48 hours no exception for smaller incidents, for faults at a supplier, or for a customer&rsquo;s plan."
With: "It gives the 48 hours no exception for smaller incidents, for faults at a supplier, or for a customer&rsquo;s plan. Harness could answer that it had only major incidents in mind, since the page says those are the ones it posts. For the 63 it marked major or critical, 9 (14.3%) made it. It could also point to its support tiers page, which lists &ldquo;Post-Incident Reports (RCA)&rdquo; for its top tier only <a href="#r7">[7]</a>. But the 48-hour sentence is about the public status page, which anyone can read."

**MUST-FIX 3. "Everything in Harness's favour at once" is not true.** 48 of 210 reproduces, but it is not a ceiling. The draft's own major-and-critical version is higher (31.6%), and it drops three supplier incidents that met 48 hours. Also, "caused by a supplier" is wrong for two of the 28 on the list: 56bz1nnzmrbx (RCA: "primarily due to saturation of our NAT") and hyspxxpswkn1 ("customer specific issue").
Short version, replace: "Counting everything in Harness&rsquo;s favour at once still gives 48 of 210 (22.9%)."
With: "Making several allowances for Harness together gives 48 of 210 (22.9%)."
"How sure we are", replace: "Everything in Harness&rsquo;s favour at once, from the second count: incidents caused by a supplier and those marked as having no impact left out,"
With: "Several allowances for Harness together, from the second count: incidents we judged to have a cause outside Harness and those marked as having no impact left out,"
And replace: "Which incidents had an outside cause is our judgement."
With: "Which incidents had an outside cause, and which updates already gave the cause, is our judgement."

**MUST-FIX 4. "which many vendors don't" has no source in the draft.** The recount looked at 18 other status pages (latest 25 to 50 incidents each): 12 had no postmortem and the highest had 17 of 50. That is a hand-picked list, and some of those vendors publish explanations on a blog or in ordinary updates. The evidence supports "few in our list use the postmortem section this much", not the sentence as worded.
Replace: "Harness does publish an explanation for almost every one, which many vendors don&rsquo;t. But about one in nine came within the 48 hours."
With: "Harness does publish something for almost every one: 256 of 259. But only about one in nine came within the 48 hours."

**MUST-FIX 5. "What the long waits were" reads as the longest three. They are not.** The longest are minor incidents (103, 89, then 83 days). Among major and critical, waits of 31.8 and 28.7 days fall between the second and third listed.
Replace: "<h2>What the long waits were</h2>"
With: "<h2>Three of the long waits</h2>
<p>The two longest among incidents marked major, and the longest among those marked critical:</p>"

**MUST-FIX 6. "about 240 words" does not match the files we ship.** The words column in sm047/rows.csv has a median of 230. The 241.5 comes from the recount, which counts words differently.
Replace: "about 240 words in the middle case"
With: "about 230 words in the middle case"

**MUST-FIX 7. The recount folder must not be published as it stands.** harness_recount/raw/ holds full RCA text; inc/5lyw19gsxg7q.json and api_v2_incidents.json contain the names and work email addresses of two Harness staff. The other RCA texts were searched for harness.io addresses only, not for every possible name. Leave raw/ out of sm-047/. 08_floor.py needs raw/ to run, so say how to get it.
Replace: "The favourable count is in the second count&rsquo;s folder: <a href="sm-047/">sm-047/</a>."
With: "The count with allowances is <code>08_floor.py</code> in the second count&rsquo;s folder, <a href="sm-047/">sm-047/</a>; run that folder&rsquo;s download scripts first. We left the downloaded reports out because at least one names Harness staff."

**MUST-FIX 8. References 7 and 8 are not specific enough.**
Reference 7, with: "<li id="r7">Harness, &ldquo;Support Tiers and Definitions&rdquo;, harness.io/support/tiers-and-definitions, row &ldquo;Post-Incident Reports (RCA)&rdquo;; and &ldquo;Customer Success Terms&rdquo;, harness.io/legal/customer-success-terms, section 2 table, row &ldquo;Post Incident Reports&rdquo;: Standard &ldquo;-&rdquo;, Premier &ldquo;✓&rdquo;. Both read 30 December 2026.</li>"
Reference 8, with: "<li id="r8">sevanalysis.com/vendors/harness, &ldquo;With a postmortem on the status page: 88%&rdquo;, last 90 days, read 30 December 2026.</li>"
Earlier work, replace: "One site lists the share of Harness incidents that have a postmortem, without the delay"
With: "One site lists the share of Harness incidents in the last 90 days that have a postmortem, without the delay"

## Part 1, attacks

- (a) **FAILED ATTACK**, the promise covers only major incidents. "What is a Production Incident?" includes "partial service disruptions" and "a partial incident", the RCA sentence says "an incident", and every row is one Harness chose to post. The narrow reading gives 14.3%. The draft must still state it (MUST-FIX 2).
- (b) **PASS**, no public statement found with a different RCA deadline. Read: support tiers, FAQs, release process, quality process, uptime page, support home, uptime computation, status portal docs, Customer Success Terms, Support Terms of 17 June 2025, subscription terms, status page. The Japanese version of the policy page also says 48 hours.
- (b) **UNVERIFIED**, trust centre documents behind a request form, the community forum beyond search results, and the Harness engineering blog on Medium (403, not retried).
- (c) **FAILED ATTACK**, resolved vs entered. The draft uses the later one. 41 incidents were entered over an hour after the displayed time; using the displayed time gives 20 of 259.
- (c) **FAILED ATTACK**, weekends and holidays. Resolved Monday to Wednesday (Pacific): 22 of 150 (14.7%). Two business days: 51 of 259.
- (c) **FAILED ATTACK**, time zones. All timestamps carry offsets. No wait lies between 45.5 and 49.6 hours, so rounding or an hour's shift changes nothing.
- (c) **FAILED ATTACK**, edits reset the clock. 32 RCAs were edited more than an hour after publication and kept the earlier publication time.
- (c) **UNVERIFIED**, whether unpublishing and republishing resets postmortem_published_at. No test is possible from outside; the draft already says so.
- (d) **FAILED ATTACK**, batching and shared causes. Merged versions (clock from the last resolution in the group to the first RCA):

| Grouping | Met | Rate |
|---|---|---|
| Each incident (draft) | 28/259 | 10.8% |
| Resolved within 2 h of each other | 27/246 | 11.0% |
| Within 6 h | 28/220 | 12.7% |
| Within 6 h, or same RCA text | 28/213 | 13.1% |
| Within 12 h | 28/197 | 14.2% |
| Within 24 h | 28/171 | 16.4% |

  Requiring every RCA in the group on time gives 7.0% to 9.4%. The groups are chained by time, so they merge some unrelated incidents. 162 RCAs came out on a day with at least one other.
- (d) **NOTE**, worth adding to "How sure we are": "Some incidents share a cause. Merging those resolved within six hours of each other, or given the same explanation, gives 28 of 213 (13.1%)."
- (e) **PASS**, 48 of 210 reproduces from 08_floor.py.
- (e) **NOTE**, all 28 outside-cause and 17 explained-in-an-update entries were read against the public incident data. 26 of 28 are fair or generous; the other two are in MUST-FIX 3, and putting them back gives 48 of 212 (22.6%). The 17 are fair or generous: several give only a trigger or a mechanism.
- (e) **NOTE**, borderline omissions. Outside cause: pxl6nhjdnlwj and jz74ws9b5d9q (cloud provider recycled a node), 2rtzv97j78zg (slow Looker calls), k186f6s42p57 (weak; impact "none", so already out). Explained in an update: 7b855rhrfhxn, w5hw4zgqd3v0, tcm9phc0cyvn, pfwc0bsmwp9q, ln23b7gxg6hj, y2gcjf6qph7x, h0mqzxn24wwj (all weak). Adding all of them gives 55 of 207 (26.6%). Also keeping every excluded incident that met the test gives 71 of 223 (31.8%), and 22 of 58 (37.9%) for major and critical. Even then most miss.
- (e) **FAILED ATTACK**, RCAs that only point to another incident's RCA. The four linked RCAs came out 5 to 13 days after their own incidents, so counting from them rescues none.
- (f) **FAILED ATTACK**, trivial. Affected: teams whose builds, deployments, logins or feature flags failed and who need the cause to decide whether to change something or explain it to their own customers. 18 incidents were critical and 45 major. The harm is a late explanation, not a longer outage, and nothing shows money owed. The draft does not claim more.
- (g) **PASS**, no earlier test found in five differently worded searches. pingoru.io and isdown.app show individual postmortem times without comparing them with the promise. Academic work on cloud incident reports studies content, not lateness.
- (h) See MUST-FIX 4.
- **NOTE**, 11 of the 28 on-time RCAs were posted within half an hour of the resolved entry, mostly for incidents entered after the fact. The draft's clock is generous there.
- **NOTE**, in the 12 months before the first archived copy the recount finds 27 of 60 (45.0%) inside 48 hours. Harness used to be faster. It is outside the period where the promise is proven, so leave it out or say that.

## Part 2, line by line

1. PASS, title and plain paragraph: 28 of 259, 7.7 days, "about one in nine" (1 in 9.25).
2. PASS, the 48-hour quotation, word for word, live 30 Dec 2026.
3. PASS, "All production incidents with high blast radius or impact are posted on our status page", live and in the 9 Aug 2024 copy.
4. PASS, 28 on time, 228 later, 3 none, total 259.
5. PASS, 18 over 30 days; longest 103.
6. PASS, major and critical 9 of 63 (14.3%).
7. PASS, impact table, all five rows and columns, against summary.json.
8. PASS, archived copies: 9 Aug 2024 plus eight later ones to 9 Aug 2026 all carry the sentence. The 9 July 2025 entry only redirects to the October 2025 copy, so "eight later copies we could read" is right.
9. PASS, yearly counts 3/13, 11/92, 14/154 (the sentence around them: MUST-FIX 1).
10. PASS, none: 16 Aug 2024, 7 Dec 2026, 16 Dec 2026; still none live.
11. PASS, 83 days, nqqh2khjyxry, major; description matches the RCA.
12. PASS, 42 days (41.8), ygyvjt1b9mg2, major; description matches.
13. PASS, 27 days (26.7), y2gcjf6qph7x, critical; description matches.
14. PASS, nine placeholders, all checked live; eight late, one on time.
15. PASS, second count: same 259 ids, same impact, waiting times equal to rounding.
16. PASS, two business days 51 of 259 (19.7%).
17. PASS, 48 of 210 (22.9%) and 18 of 57 (31.6%) as arithmetic.
18. PASS, displayed time 20 of 259 (7.7%).
19. PASS, post-incident reports for the top tier with no deadline, in both places cited in MUST-FIX 8.
20. PASS, reference 8 page gives a share (88%) and no delay.
21. PASS, count.py reruns and reproduces rows.csv and summary.json byte for byte.
22. PASS, 33 live incident checks (30 distinct incidents): publication time, impact and resolved time all match.
23. PASS, no person, email address or customer named in body.html, rows.csv or incidents.json.
24. PASS, wording is readable by a non-specialist; RCA is explained at first use.
25. NOTE, question 1 could add the plan: "Does the 48 hours apply to every incident on the status page and every customer, or only to some? If only some, which?"
