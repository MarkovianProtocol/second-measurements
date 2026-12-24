# SM-041 prior-art search: GitHub runner-images update cadence vs "weekly"

Searched 24 Dec 2026. Nothing was posted or commented anywhere.

**Kill condition:** someone has already published a per-image measurement of actual update intervals against the README's "Images are updated on a weekly cadence" (README lines 71 and 76; line 107 says "We typically deploy weekly updates"; line 192 says "deployment takes 2-3 days").

**Verdict: PARTIAL.** The kill condition did not trip. No per-image gap measurement and no test of the weekly promise was found. There is adjacent work: one aggregate release-rhythm statistic, method write-ups and staleness anecdotes.

## Where I searched
- actions/runner-images issues, via gh search: outdated, stale, not updated, weekly, cadence, image version, rollout, deployment, freeze, delay, holiday, paused, postponed, "change freeze", "deployment delayed". Also every issue labelled Announcement since 1 Jan 2025 (108 issues).
- actions/runner-images discussions, and community/community discussions (GraphQL search).
- Web (WebSearch and Exa, several phrasings); the Hacker News Algolia API; the github.blog changelog.
- Runner vendors: Depot, Blacksmith, BuildJet, Namespace, RunsOn, Ubicloud.
- arXiv/Scholar (CI reproducibility and outdatedness).
- Reddit: no relevant thread surfaced.

## Relevant hits
| Source | What it is | Why it matters |
|---|---|---|
| https://ghe.derekchia.com/repo/actions/runner-images ("GitHub Explorer") | Auto-generated repo statistics: "2d median gap · 155 release days", 1 Jan 2024–31 May 2025, built from GH Archive. | Closest hit. It counts release days for the **whole repo**, not per image, and makes no comparison with the weekly promise. The page sits behind Cloudflare; I read it from the Exa excerpt only. It does not kill the paper, but it should be cited/distinguished. |
| https://dev.to/booyaka101/you-cant-pin-a-github-actions-runner-image-but-you-can-find-out-exactly-what-changed-58hm (5 Aug 2026, "runner-drift") | Notes that the commit log of `images/*/…-Readme.md` is the image-version history, and builds a diff tool on top of it. | Prior art on the **method** (the README commit log as the deployment clock). It does not measure intervals. |
| https://substack.bomfather.dev/p/githubs-ubuntu-latest-runners-have (26 Oct 2025) | Inventory of ubuntu-latest: 1,681 packages; OSV found 63 vulnerabilities (9 high) in the 348 packages it could scan. | Staleness of software **on** the image. No cadence data. |
| https://github.com/actions/setup-node/issues/1236 (Jan–Mar 2025) | Node LTS in the hosted toolcache lagged about 2 weeks. Maintainer erik-bershel, 6 Mar 2025: "most likely up to six days, but there are exceptions, like now with macOS, where the image has not been updated for a month or so." | A maintainer admits a gap of about a month for macOS. |
| https://doi.org/10.1016/j.jss.2023.111827 Decan et al. 2023, "On the outdatedness of workflows in the GitHub Actions ecosystem" | Technical lag of the **Actions** that workflows use. | A different object (action versions, not runner images). It shows the "technical lag" framing has a venue. |
| https://github.com/actions/runner-images/discussions/8428 (Oct 2023) | "What is the release cadence for Large GitHub Runner Images?" Maintainer: there was a rollout problem on larger runners, and they were stuck on win22/20230903.2 for about 3 weeks. | Older anecdote about larger runners. |
| https://github.com/actions/runner-images/issues/847 (May 2020) | Maintainer: "Friday is deployment freeze"; another freeze during GitHub Satellite. | Shows freezes are a standing practice. |
| Vendors: https://buildjet.com/for-github-actions/docs/runners/images ("update our fleet within a couple of hours" of upstream), https://github.com/runs-on/runner-images-for-aws ("replicated and published every 15 days"), Depot Claude-sync blog | Each vendor states its own sync lag. | None measures GitHub's own cadence. |
| arXiv: ActionsRemaker; "Docker Does Not Guarantee Reproducibility" (2601.12811) | CI reproducibility studies. | No measurement of image cadence. |

## User reports of stale or slow images (runner-images)
| Issue | Opened | Image | Report | Maintainer response |
|---|---|---|---|---|
| #15465 | 6 Dec 2026 | macOS 15/26 Intel | No Intel deployment since August | v-SergeiRadich, 7 Dec: software dropped Intel in August; fixes done; update "this or next week". Still open. |
| #15208 | 1 Nov 2026 | macos-26 arm64 | Jobs landed on images up to 18 days old after newer ones were released | v-sergei-pyshnoi, 3 Nov: "Image rollouts typically take 5–7 days". Closed 10 Nov. |
| #14461 | 28 Jul 2026 | windows-2025 (VS2026) | Stuck at 20260714.173 for two cycles | v-GeorgyPuzakov, 29 Jul: build failing ~20–26 Jul, image "skipped for the last two cycles". |
| #12720 | 8 Aug 2025 | ubuntu-24.04 (all OSes labelled) | Badge said deployed, but the old image was still served | erik-bershel: progressive rollout, "3 days at min". 19 Sep 2025: process changed so a deployment is not marked complete until every runner has updated. |
| #15186 | 29 Oct 2026 | all macOS | /etc/ssl/cert.pem dated 2021-09-30 | "We will take a look." Open. |
| #15191 / #15564 | 29 Oct / 20 Dec 2026 | macOS (Intel for #15564) | Homebrew cacert.pem outdated; eMudhra root still present | "We are looking at it." Open. |
| #15018 | 21 Oct 2026 | Ubuntu, macOS | Compromised eMudhra intermediates still trusted. A user comment on 17 Dec says the next Ubuntu 24.04 x64 update will likely wait until Jan 2027 "because holiday". | (user comment, not a maintainer) |
| community #216000 | 19 Dec 2026 | ubuntu-24.04 x64 | 20261129.29.1 lacks USN-9293-1, USN-9466-1 and USN-9886-1 (1–18 Dec) | No staff reply yet. |
| #14810 | 28 Sep 2026 | windows-2022 | Edge not updating | awaiting-deployment |

## Announced freezes and delays, 2025–2026
**No issue labelled Announcement and no github.blog changelog post announces a runner-image deployment freeze or delay** in 2025–2026. Of the 108 Announcement issues since 1 Jan 2025, none is a freeze notice. Freezes show up only as passing mentions in comments:

| Date of comment | Where | Text |
|---|---|---|
| 1 Jan 2025 | #11259 (lakshminarayana02, NONE association, acting as triage) | "we are under a deployment freeze period" (year-end freeze) |
| 16 May 2025 | #12173 (v-aartis17, CONTRIBUTOR) | macOS 14 arm64 / 15 / 15 arm64: deployment pushed to "the week after next, due to a deployment freeze next week" (week of about 19 May 2025) |
| 29 May 2026 | #14104 (v-GeorgyPuzakov) | Az PowerShell target moved from 1–7 Jun to 8–15 Jun 2026 "due to deployment freeze" |
| 14 May 2026 (changelog) | https://github.blog/changelog/2026-05-14-github-actions-upcoming-image-migrations | Ubuntu 22.04/24.04 **arm** images: "During the transition, these images won't receive updates". This is an announced pause in updates, starting 14 May 2026. |
| 15 Dec 2026 | #15509 (v-davit-ioramashvili) | discard fix "planned to roll out in January" (an implied year-end freeze) |

Implication for the kill check: freezes are real but unannounced (year-end, about 19 May 2025, about 1 Jun 2026). Apart from the arm64 transition, any gap they cause in the count cannot be excused by a public notice. The paper should list them as known causes, not exclusions.
