# Harness RCA within 48 hours: independent recount (30 Dec 2026)

Policy sentence is live on 30 Dec 2026. Earliest Wayback capture in the CDX list: 9 Aug 2024, and it already has the sentence. Nine of ten captures read and containing it (9 Jul 2025 returned a 302, not followed). "Policy era" = resolved on or after 9 Aug 2024 23:01 UTC.

## Headline
Policy era: 259 incidents, 256 with an RCA published, 28 (10.8%) within 48 h of resolution. Median wait 7.7 days. 3 have none.

## Method
- IDs from history.json?page=1..39 (578 entries); each /incidents/ID.json. 132 planned maintenances dropped; 446 incidents, Feb 2018 to 16 Dec 2026.
- Stop clock: `postmortem_published_at` (what the public page prints), not the last edit.
- Start clock: later of the displayed resolved time (can be back-dated) and when the "resolved" update was entered. Kinder to Harness.
- Every incident has exactly one resolved update; a reopened-then-deleted resolution would not be visible.
- 2 business days = end of 2nd Pacific business day after the resolution day, US federal holidays excluded.
- Scope: page says high-impact incidents are posted on the status page and the RCA sentence says "an incident", so all posted unplanned incidents count; other scopes in floor.txt.
- Outside-cause (28) and "already explained in an update" (17) lists are hand classifications, in scripts/08_floor.py.
- Checks: 15 random public pages matched; in the latest 50, drafts were created minutes before publishing (3 exceptions, 4.5 h, 11 h, 30 h; none changes an outcome at 48 h); two archived pages from inside the wait show no postmortem.

## Doubts
- An RCA unpublished and republished would show only the later time. No sign found; not excluded for older ones.
- RCAs sent privately to customers are invisible here.
- Sentence before 9 Aug 2024 and between captures is not proven.
- The peers table is one snapshot of a hand-picked list; some vendors publish RCAs elsewhere or in ordinary updates.

## Totals, impact (critical/major/minor/none = policy era; "all x" = 2018 on), quarters
```
ALL                    n= 446 <=48h=  68 (15.2%) 72h=85 (19.1%) 2bd=103 (23.1%) 7d=175 (39.2%) 14d=272 30d=309 never=111 median=157.4h p90=619h max=5262h
PRE-POLICY             n= 187 <=48h=  40 (21.4%) 72h=49 (26.2%) 2bd=52 (27.8%) 7d=64 (34.2%) 14d=69 30d=71 never=108 median=46.1h p90=775h max=5262h
POLICY ERA             n= 259 <=48h=  28 (10.8%) 72h=36 (13.9%) 2bd=51 (19.7%) 7d=111 (42.9%) 14d=203 30d=238 never=3 median=185.9h p90=602h max=2475h
critical               n=  18 <=48h=   2 (11.1%) 72h=2 (11.1%) 2bd=3 (16.7%) 7d=10 (55.6%) 14d=16 30d=18 never=0 median=164.6h p90=338h max=641h
major                  n=  45 <=48h=   7 (15.6%) 72h=10 (22.2%) 2bd=13 (28.9%) 7d=20 (44.4%) 14d=37 30d=41 never=1 median=176.1h p90=584h max=1990h
minor                  n= 169 <=48h=  16 (9.5%) 72h=21 (12.4%) 2bd=30 (17.8%) 7d=70 (41.4%) 14d=131 30d=155 never=1 median=194.8h p90=633h max=2475h
none                   n=  27 <=48h=   3 (11.1%) 72h=3 (11.1%) 2bd=5 (18.5%) 7d=11 (40.7%) 14d=19 30d=24 never=1 median=197.3h p90=538h max=1369h
all critical           n=  32 <=48h=   5 (15.6%) 72h=5 (15.6%) 2bd=7 (21.9%) 7d=16 (50.0%) 14d=22 30d=25 never=7 median=137.2h p90=338h max=641h
all major              n=  90 <=48h=  20 (22.2%) 72h=26 (28.9%) 2bd=30 (33.3%) 7d=41 (45.6%) 14d=59 30d=63 never=22 median=115.3h p90=584h max=4572h
all minor              n= 261 <=48h=  39 (14.9%) 72h=50 (19.2%) 2bd=60 (23.0%) 7d=104 (39.8%) 14d=169 30d=193 never=54 median=166.4h p90=561h max=2475h
all none               n=  63 <=48h=   4 (6.3%) 72h=4 (6.3%) 2bd=6 (9.5%) 7d=14 (22.2%) 14d=22 30d=28 never=28 median=237.5h p90=1369h max=5262h
2018Q1                 n=   6 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=6 median=0.0h p90=0h max=0h
2018Q2                 n=   2 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=2 median=0.0h p90=0h max=0h
2018Q3                 n=   2 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=2 median=0.0h p90=0h max=0h
2018Q4                 n=   8 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=8 median=0.0h p90=0h max=0h
2019Q1                 n=   7 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=7 median=0.0h p90=0h max=0h
2019Q2                 n=   4 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=4 median=0.0h p90=0h max=0h
2019Q3                 n=   8 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=8 median=0.0h p90=0h max=0h
2019Q4                 n=   4 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=4 median=0.0h p90=0h max=0h
2020Q1                 n=   8 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=8 median=0.0h p90=0h max=0h
2020Q2                 n=   2 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=2 median=0.0h p90=0h max=0h
2020Q3                 n=   3 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=3 median=0.0h p90=0h max=0h
2020Q4                 n=   4 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=4 median=0.0h p90=0h max=0h
2021Q1                 n=   6 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=6 median=0.0h p90=0h max=0h
2021Q2                 n=   2 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=2 median=0.0h p90=0h max=0h
2021Q3                 n=   3 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=3 median=0.0h p90=0h max=0h
2021Q4                 n=   4 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=4 median=0.0h p90=0h max=0h
2022Q1                 n=   7 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=7 median=0.0h p90=0h max=0h
2022Q2                 n=   8 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=8 median=0.0h p90=0h max=0h
2022Q3                 n=  12 <=48h=   0 (0.0%) 72h=0 (0.0%) 2bd=0 (0.0%) 7d=0 (0.0%) 14d=0 30d=0 never=12 median=0.0h p90=0h max=0h
2022Q4                 n=   7 <=48h=   2 (28.6%) 72h=2 (28.6%) 2bd=2 (28.6%) 7d=3 (42.9%) 14d=3 30d=3 never=4 median=13.7h p90=123h max=123h
2023Q1                 n=   7 <=48h=   2 (28.6%) 72h=3 (42.9%) 2bd=3 (42.9%) 7d=5 (71.4%) 14d=5 30d=5 never=1 median=79.3h p90=5262h max=5262h
2023Q2                 n=  10 <=48h=   7 (70.0%) 72h=7 (70.0%) 2bd=7 (70.0%) 7d=7 (70.0%) 14d=9 30d=9 never=0 median=29.4h p90=4572h max=4572h
2023Q3                 n=  15 <=48h=   5 (33.3%) 72h=7 (46.7%) 2bd=8 (53.3%) 7d=8 (53.3%) 14d=8 30d=10 never=1 median=72.8h p90=1036h max=1710h
2023Q4                 n=  24 <=48h=  12 (50.0%) 72h=16 (66.7%) 2bd=18 (75.0%) 7d=20 (83.3%) 14d=23 30d=23 never=1 median=26.4h p90=190h max=286h
2024Q1                 n=  13 <=48h=   7 (53.8%) 72h=8 (61.5%) 2bd=8 (61.5%) 7d=13 (100.0%) 14d=13 30d=13 never=0 median=46.1h p90=124h max=128h
2024Q2                 n=   7 <=48h=   5 (71.4%) 72h=6 (85.7%) 2bd=6 (85.7%) 7d=7 (100.0%) 14d=7 30d=7 never=0 median=42.2h p90=161h max=161h
2024Q3                 n=   8 <=48h=   1 (12.5%) 72h=1 (12.5%) 2bd=1 (12.5%) 7d=2 (25.0%) 14d=4 30d=4 never=2 median=325.3h p90=1583h max=1583h
2024Q4                 n=   9 <=48h=   2 (22.2%) 72h=2 (22.2%) 2bd=2 (22.2%) 7d=3 (33.3%) 14d=4 30d=5 never=0 median=395.1h p90=2475h max=2475h
2025Q1                 n=  24 <=48h=   1 (4.2%) 72h=2 (8.3%) 2bd=2 (8.3%) 7d=16 (66.7%) 14d=19 30d=19 never=0 median=143.9h p90=1849h max=2129h
2025Q2                 n=  17 <=48h=   1 (5.9%) 72h=2 (11.8%) 2bd=2 (11.8%) 7d=3 (17.6%) 14d=8 30d=15 never=0 median=360.6h p90=883h max=1162h
2025Q3                 n=  22 <=48h=   3 (13.6%) 72h=4 (18.2%) 2bd=4 (18.2%) 7d=8 (36.4%) 14d=15 30d=19 never=0 median=233.4h p90=764h max=1006h
2025Q4                 n=  29 <=48h=   6 (20.7%) 72h=6 (20.7%) 2bd=8 (27.6%) 7d=15 (51.7%) 14d=26 30d=29 never=0 median=165.8h p90=341h max=470h
2026Q1                 n=  39 <=48h=   6 (15.4%) 72h=7 (17.9%) 2bd=11 (28.2%) 7d=20 (51.3%) 14d=35 30d=38 never=0 median=150.9h p90=348h max=788h
2026Q2                 n=  49 <=48h=   5 (10.2%) 72h=6 (12.2%) 2bd=8 (16.3%) 7d=13 (26.5%) 14d=38 30d=46 never=0 median=241.0h p90=652h max=1931h
2026Q3                 n=  39 <=48h=   1 (2.6%) 72h=4 (10.3%) 2bd=7 (17.9%) 7d=20 (51.3%) 14d=34 30d=39 never=0 median=163.8h p90=420h max=633h
2026Q4                 n=  27 <=48h=   2 (7.4%) 72h=2 (7.4%) 2bd=6 (22.2%) 7d=12 (44.4%) 14d=21 30d=25 never=2 median=192.8h p90=388h max=638h
```
## Alternative readings and floor
```
main                                                                   28/259 = 10.8%
displayed resolved time                                                20/259 = 7.7%
edit time (last edited)                                                23/259 = 8.9%
placeholders do not count                                              27/259 = 10.4%
drop outside-cause                                                     25/231 = 10.8%
drop impact none                                                       25/232 = 10.8%
major+critical only                                                    9/63 = 14.3%
cause already explained in an update counts                            45/259 = 17.4%
2 business days end of day                                             51/259 = 19.7%
FLOOR all: drop outside+none, explained, 2bd                           48/210 = 22.9%
FLOOR major+critical                                                   18/57 = 31.6%
FLOOR 48h strict all (no 2bd)                                          31/210 = 14.8%
deciles days [1.4, 3.9, 5.6, 6.4, 7.7, 10.2, 12.3, 14.2, 25.2] quartiles [4.5, 7.7, 13.3]
bands [28, 8, 75, 92, 35, 18] >60d 8
within48 & after-the-fact (typed-shown>1h): [('2535xlnfjt4n', 0.0), ('4dvdj496y422', 45.5), ('yt3w7qwywljh', 0.0), ('nyf6r90mwyw9', 28.0), ('zwhmzr8s7h5l', 23.4), ('b688y7q8chtm', 0.2), ('zt6w50v9l6ky', 0.0), ('3tx4gfz0nxql', 0.0), ('2jkj4ryrktd8', 0.1), ('y0ggcqglf0cc', 0.4), ('r6kn1txbvt66', 0.0), ('nymqm377s82l', 0.0), ('j1tc4qrbwlp9', 0.0)]
placeholders outcome Counter({'late': 8, 'within_48h': 1}) [('14wd7nkgxlh4', '2026-11-16'), ('96kl099bnr4f', '2026-11-16'), ('1jrlfkr6kdmq', '2026-10-12'), ('lzyf2l092dnb', '2026-06-23'), ('2xqkbbjy2rhn', '2026-06-23'), ('50xzg8kw6wyn', '2026-06-23'), ('1s3ysy1t054n', '2025-11-24'), ('2kz3bhyqq8kj', '2025-11-18'), ('20bc41tsx8rz', '2026-10-22')]
batch days [('2025-03-11', 8), ('2026-06-23', 7), ('2025-04-23', 7), ('2026-05-19', 6), ('2026-03-02', 6), ('2025-12-09', 5), ('2026-11-10', 4), ('2026-10-02', 4)]
words median 241.5 <60 words 20
first RCA ever 2022-12-05 14:26:33.048000-08:00 RCA share since that incident Counter({True: 334, False: 8})
12 months before first capture                                         27/60 = 45.0%
```
## Peers, latest incidents.json (max 50)
```
www.githubstatus.com                 closed=50 with postmortem=0 oldest=2026-10-30
status.circleci.com                  closed=50 with postmortem=16 oldest=2026-06-24
status.gitlab.com ERR HTTP Error 404: Not Found
www.cloudflarestatus.com             closed=49 with postmortem=0 oldest=2026-12-05
status.datadoghq.com ERR HTTP Error 403: Forbidden
status.launchdarkly.com              closed=50 with postmortem=0 oldest=2026-03-03
status.vercel.com ERR Expecting value: line 1 column 1 (char 0)
www.vercel-status.com                closed=50 with postmortem=0 oldest=2026-06-25
www.netlifystatus.com                closed=50 with postmortem=0 oldest=2026-05-08
status.hashicorp.com                 closed=25 with postmortem=0 oldest=2026-09-23
status.snyk.io                       closed=50 with postmortem=0 oldest=2026-07-10
status.jfrog.io                      closed=50 with postmortem=0 oldest=2024-03-27
www.buildkitestatus.com              closed=50 with postmortem=5 oldest=2026-05-30
bitbucket.status.atlassian.com       closed=50 with postmortem=17 oldest=2024-09-09
jira-software.status.atlassian.com   closed=50 with postmortem=16 oldest=2026-02-03
status.twilio.com                    closed=50 with postmortem=0 oldest=2026-12-14
status.travis-ci.com ERR <urlopen error [Errno 8] nodename nor servname provided, or 
status.octopus.com                   closed=50 with postmortem=5 oldest=2023-12-06
www.dockerstatus.com                 closed=25 with postmortem=0 oldest=2026-08-24
status.newrelic.com                  closed=50 with postmortem=0 oldest=2024-12-05
status.pagerduty.com ERR HTTP Error 404: Not Found
status.npmjs.org                     closed=50 with postmortem=0 oldest=2024-06-11
status.split.io ERR Expecting value: line 1 column 1 (char 0)
status.sonarqube.com                 closed=50 with postmortem=1 oldest=2025-10-20
```
