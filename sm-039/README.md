# SM-039: Docker Hardened Images version-update SLA

This directory measures Docker's DHI SLA §5.1 promise, "Major within 7 business days, Minor within 2 business days". Each upstream GitHub release in 2026 is compared with the first time the matching exact version appears in the public `docker-hardened-images/log` repo. The code is standard-library Python 3 plus `git` and `gh`. Every call is a read-only GET to a public endpoint.

## Files

| file | what |
|---|---|
| `fetch.py` | Downloads everything into `data/` and `src/`. It is resumable: cached files are skipped. Each cache group records its `retrieved_at` in `data/manifest.json`. |
| `count.py` | Works offline from `data/` and `mapping.csv`. It writes `out/rows.csv`, `out/per_image.csv`, `out/escape.csv`, `out/validation.tsv` and `out/summary.json`, then prints a table. |
| `license_review.csv` | Checked in. Licence class (open source yes/no) for the 34 upstream repos where the GitHub licence API returns NOASSERTION or 404, with the SPDX ids and the basis for each. All other repos are classified from the API's SPDX id. |
| `mapping.csv` | The image → upstream repo table, checked in. `repo` is the repo the census actually uses; `validated` is yes or no. `source` says where each mapping came from. Candidates are tried in order. A repo is accepted only if (a) at least 2, and at least 50%, of the image's 2026 DHI versions appear among its release tags, and (b) at least one of the matching releases was published on or after 1 Jan 2025. Rule (b) stops coincidental overlap with old tags: couchdb once matched erlang/rebar3's 2018 releases. apache/couchdb publishes no GitHub releases, so couchdb is outside the census. |
| `src/` | The SLA PDF (sha256 `1de53789…2ce9`, Last-Modified 08 Dec 2025), its text, and the docker/docs pages quoted, pinned at commit 4649f6e. |
| `data/log_firsts.tsv` | One row per (image, x.y.z). Columns: first log commit of any tag variant, author time, PR number, GitHub run repo and id, first bare-tag commit. |
| `data/releases/` | GitHub releases per upstream repo. |
| `data/calib.tsv` | pytorch/pytorch run id → created_at, used to turn a run id into a time. |
| `data/advisories/` | Repo security advisories, for the late and missing rows. |
| `data/gadv/` | GitHub global Go advisories, for the late and missing rows. |
| `data/vex/` | DHI VEX documents, for the late and missing rows. These are read and summarised but not used to classify. |
| `data/license/` | GitHub licence API result per upstream repo: HTTP status, SPDX id, and the first 1,500 characters of the licence text. |
| `data/advisories/_status.json`, `data/gadv/_status.json` | HTTP status per repo and endpoint, so "no advisories returned" (HTTP 200 with an empty list) can be told apart from a fetch error. |
| `data/recount/` | The independent 25-image recount (`recount.csv`, `RESULT.md`), used only for the match check. |
| `data/log.git` | An APFS copy of the scouts' log clone, fetched forward. `log_meta.json` keeps `cutoff` (the census read, 2026-12-23T05:18:44Z) and `head_time` (the latest read). |

## Rerun

```sh
cd sm039
python3 -I count.py                      # < 1 s, offline; same data/ gives byte-identical out/
python3 -I fetch.py                      # full refresh: docs, log, calib, releases, license, escape
python3 -I fetch.py escape --refresh     # refetch advisories, recording HTTP status
python3 -I fetch.py releases escape      # or individual steps; deleted cache files get refetched
python3 -I fetch.py log --log-git PATH   # reuse an existing clone of the log repo
```

**Fresh fetch times**, with `gh` authenticated and 0.25 s between calls:

| step | time |
|---|---|
| log | about 10 to 15 min. This is a partial clone of about 1 GB (commits only, 749k commits); parsing it takes about 10 s. |
| releases | about 5 to 10 min (about 560 repos) |
| calib | about 5 min (about 730 calls) |
| escape | about 3 min |
| docs | seconds |
| license | about 5 min (328 repos) |

The whole run uses roughly 2,000 API requests, under the 5,000/h limit.

**How this copy was built.** `data/` was seeded with `fetch.py --adopt ../raw`, which copies the scouting caches from 22–23 Dec 2026 and re-derives `log_firsts.tsv` from `../raw/log.git`. `data/vex/` and the docs check came from a live `fetch.py docs releases escape` smoke test on 23 Dec. That run also refetched coredns releases and advisories, and the counts did not change.

**`headline` in summary.json is the base for every number on the page: distinct open-source upstream releases (repo, version).** A release counts as shipped at its earliest image. It is late under a rule only if every image that tagged it was late under that rule. It is missing only if no image tagged it and it is past the limit.

The `headline` section holds:
- every sensitivity: each Docker-favourable choice on its own, all of them at once, elapsed hours, bare tag only, and 0.y.0 at 7 bd;
- the patches-included count;
- the H1/H2 halves and the lateness bands;
- the worst list;
- superseded releases;
- the escape-clause table;
- the missing lists as of 22 Dec and as of the fresh log read;
- the count without open-core projects.

The sections after it are secondary views, per image and/or across all projects.

**What summary.json holds besides the headline:**
- `headline_dedup`: counts by distinct repo+version.
- `licence`: the open-source-only headline and the list of excluded projects.
- `day_rules`: every day-counting variant, including the all-Docker-favourable floor, 0.y.0 counted as major, and 48 elapsed weekday hours, each per image and deduplicated.
- `superseded`.
- `still_missing_22dec` and `still_missing_fresh`: the second one uses the same releases and reads tags up to the log's latest head.
- `escape_clause`: buckets, sources used and sources not used.
- `recount_match`.

**Reproducibility.** Log commits after `log_meta.json:cutoff` (2026-12-23T05:18:44Z) are ignored, and upstream releases outside the window (1 Jan to 22 Dec 2026, 23:59 UTC) are ignored. A later fetch therefore adds data without moving these numbers, unless an upstream project edits `published_at` or deletes releases. `summary.json` embeds each group's `retrieved_at`, so refetched data gives a different file even when the counts are the same.

## Rules (also written into summary.json → parameters)

- **Clock.** The clock starts at the upstream GitHub release `published_at`. Drafts, prereleases and tags that aren't `x.y.z` are dropped. It stops at the first log commit of any DHI tag carrying that x.y.z.
- **Business days.** These are weekdays strictly after the release's UTC date, up to and including the DHI date. A second count also removes US federal holidays (observed dates).
- **Earliest push.** This sensitivity replaces the log time with the estimated start of its build run, when that is earlier.
- **Reading A** (headline) uses semver form: major = x.0.0, minor = x.y.0, patch = x.y.z. `kind_vs_prev` reclassifies each release against the previous release in the same repo, as a check.
- **Reading B** puts every non-major update under the 2-day row.
- **Scope.** A release counts only if DHI already carried that line before the release: the same x.y for a patch, the same x for a minor.
- **Status.** `skipped_superseded` means a later version in the line shipped. `missing` means not shipped and past the limit as of 22 Dec. `pending` means not yet past the limit.
- **Escape clause.** A row is an excused candidate when an advisory was published by the DHI date (or by 22 Dec if still missing) whose bounded range covers the version, and which names a later patched version on the same major. Otherwise the row is `no_public_advisory`, or `unknown_no_advisory_data` if neither source has any advisory for the repo.
