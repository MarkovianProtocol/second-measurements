# Independent recount: CircleCI convenience images against the 48-hour aim

Snapshot: 29 December 2026. Upstream stable releases dated 1 Jan 2025 to 26 Dec 2026 (UTC). Eight images: node, python, ruby, php, go, rust, elixir, openjdk.

## Result (419 releases, version lines the repo already carried)

| | releases | within 48 h | late | never |
|---|---|---|---|---|
| 2025 | 187 | 135 (72.2%) | 46 (24.6%) | 6 (3.2%) |
| 2026 | 232 | 183 (78.9%) | 40 (17.2%) | 9 (3.9%) |
| both | 419 | 318 (75.9%) | 86 (20.5%) | 15 (3.6%) |

At 72 hours: 330 (78.8%). At 7 days: 372 (88.8%).
Without openjdk: 309 of 378 (81.7%) within 48 h, 63 late, 6 never.

| language | releases | within 48 h | late | never | median lag of published images (h) | within 72 h | within 7 d |
|---|---|---|---|---|---|---|---|
| node | 117 | 101 (86.3%) | 16 | 0 | 16.5 | 107 | 114 |
| ruby | 36 | 31 (86.1%) | 5 | 0 | 12.6 | 32 | 34 |
| go | 54 | 45 (83.3%) | 9 | 0 | 21.3 | 46 | 52 |
| php | 75 | 59 (78.7%) | 12 | 4 | -27.9 | 59 | 63 |
| python | 56 | 43 (76.8%) | 12 | 1 | 30.2 | 45 | 53 |
| rust | 28 | 21 (75.0%) | 6 | 1 | 18.9 | 22 | 27 |
| elixir | 12 | 9 (75.0%) | 3 | 0 | 27.3 | 9 | 10 |
| openjdk | 41 | 9 (22.0%) | 23 | 9 | 148.8 | 10 | 19 |

PHP's median is negative because the image is often built from the git tag about two days before the official release, which is when the clock here starts.

## Never published (as of the snapshot), then ten longest lags among carried lines

| language | version | upstream | carried at release |
|---|---|---|---|
| openjdk | 24.0 | 2025-03-20 | no |
| openjdk | 17.0.15 | 2025-04-16 | yes |
| openjdk | 24.0.1 | 2025-04-16 | no |
| openjdk | 11.0.27 | 2025-04-17 | yes |
| openjdk | 21.0.7 | 2025-04-17 | yes |
| openjdk | 8.0.452 | 2025-04-17 | yes |
| openjdk | 21.0.10 | 2026-01-28 | yes |
| openjdk | 25.0.2 | 2026-01-29 | yes |
| openjdk | 17.0.18 | 2026-01-29 | yes |
| openjdk | 8.0.482 | 2026-02-02 | yes |
| openjdk | 11.0.30 | 2026-02-03 | yes |
| openjdk | 26.0 | 2026-03-31 | no |
| php | 8.4.10 | 2025-07-03 | yes |
| php | 8.3.23 | 2025-07-03 | yes |
| php | 8.4.20 | 2026-04-09 | yes |
| php | 8.5.5 | 2026-04-09 | yes |
| python | 3.14.4 | 2026-04-08 | yes |
| ruby | 4.1.0 | 2026-12-25 | no |
| rust | 1.101.0 | 2026-12-24 | yes |

| language | version | upstream | image | lag days |
|---|---|---|---|---|
| openjdk | 25.0.1 | 2025-10-28T10:47 | 2026-01-21T21:07 | 85.4 |
| php | 8.2.29 | 2025-07-03T13:18 | 2025-09-24T21:23 | 83.3 |
| php | 8.1.33 | 2025-07-03T15:56 | 2025-09-24T21:23 | 83.2 |
| python | 3.13.13 | 2026-04-08T15:08 | 2026-05-28T16:31 | 50.1 |
| elixir | 1.18.3 | 2025-03-06T10:11 | 2025-04-22T21:44 | 47.5 |
| python | 3.13.14 | 2026-06-10T20:12 | 2026-07-21T19:31 | 41.0 |
| openjdk | 8.0.514 | 2026-11-24T16:53 | 2026-12-18T21:28 | 24.2 |
| openjdk | 11.0.31 | 2026-04-29T07:28 | 2026-05-18T22:26 | 19.6 |
| openjdk | 25.0.3 | 2026-04-30T10:52 | 2026-05-18T22:44 | 18.5 |
| openjdk | 21.0.11 | 2026-04-30T10:53 | 2026-05-18T22:44 | 18.5 |

ruby 4.1.0 (25 Dec) and rust 1.101.0 (24 Dec) are recent and had open release PRs. They missed 48 h but may still be published; rust's 7-day window was still open.
openjdk 24.0 and 26.0: a tag of that name exists, but it was first created holding 24.0.2 and 26.0.1.

## Method

- Scope: the policy sets the 48 h aim for "new releases of languages", excludes alpha/beta/preview/RC, says tags use major.minor.patch, and says there is no SLA. Deployment images follow a monthly schedule and are out. clojure and android were not counted.
- Clock start is where the Dockerfile gets the language: node = later of nodejs.org SHASUMS256.txt Last-Modified and GitHub release; python = pyenv master commit that added the version; ruby, go, rust = Last-Modified at cache.ruby-lang.org, dl.google.com, static.rust-lang.org; php, elixir = GitHub release publication; openjdk = upload of the later of the x64 and arm64 Temurin JDK assets.
- Image time: Hub shows only the last push. If that push falls within 8 h of the first `[release]` commit that builds the tag, it is used. Otherwise the end of that commit's successful Deploy job is used where still public (mid-2026 on), else the commit time.
- Cross-check: Docker Hub tag ids rise with creation time. Each id was bracketed by about 11,000 other public tags, which shows whether a re-pushed tag was first created at the claimed deploy. This caught python 3.13.13, merged 15 April without `[release]` and not pushed until 28 May.
- Carried line: the line's directory was on main when upstream released (node, rust, openjdk by major; others by major.minor).

## How the result moves (48 h, base 75.9%)

| other reading | within 48 h |
|---|---|
| Count first releases of new lines too (446 releases) | 330 (74.0%), late 97, never 19 |
| Earliest upstream clock everywhere (git tag, python.org, Adoptium release page) | 280 (66.8%) |
| - only php moved / only python / only openjdk | 71.8% / 71.8% / 74.9% |
| Latest possible image time | 312 (74.5%) |
| Both harsher readings together | 276 (65.9%) |
| One hour of grace (49 h) | 322 (76.8%) |
| Saturday and Sunday hours not counted | 329 (78.5%) |
| Add 11 four-part Temurin releases (e.g. 21.0.12.1) as never | 74.0% |

## Doubts

- The upstream clock matters most: about nine points between the kindest and strictest start.
- The carried-line rule removes 27 releases, including slow ones: elixir 1.20.0 (64 days), 1.20.1, 1.20.2, openjdk 27.0 (34 days), ruby 4.0.0 (16 days). All are in rows.csv, marked `no`.
- Four late rows are within an hour of the line: go 1.26.11 (48.01 h), python 3.13.16 (48.03), openjdk 8.0.472 (48.08), ruby 3.4.4 (48.96).
- For 25 of the 427 published rows the image time is a commit time, which slightly favours CircleCI.
- Last-Modified and asset times can be reset by a re-upload. openjdk 24.0.2 shows this (its arm64 asset is dated after the image); it is in the uncarried set.
- Tag ids are not perfectly ordered: a small inversion on 29 July 2026 touches four rows, none near 48 h.
- php 8.3.18, 8.3.34 and 8.4.9 were tagged but have no GitHub release, so they are not counted.
- Releases cluster: the 419 rows fall on 251 language-days, 187 of them entirely within 48 h.
- A tag published and later deleted would look like "never". Git history shows no build line for any of the missing versions on main except python 3.14.4 (merged, not deployed) and the two open PRs.

## Files

rows.csv, scripts/ (upstream.py, images.py, rows.py, report.py, handcheck.sh and fetchers), raw/ (all downloads, report.txt, report_all_lines.txt, handcheck.txt).
