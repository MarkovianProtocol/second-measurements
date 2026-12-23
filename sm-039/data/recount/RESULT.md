# DHI version-update SLA: independent recount (25 random images)

**Result: 16 of 81 in-window minor releases that reached a DHI tag got there more than 2 business days late (19.8%, Wilson 95% CI 12.5–29.7%). The census's 16.8% (261/1,552) falls inside that interval. The only in-window major release that was tagged, k6 2.0.0, arrived in 4 bd, so none was over 7.** This sample can't test the claim that 4 of 18 majors were late.

## Their words
docker.com/static/support-service-level-agreement-for-dhi.pdf (saved at sla/sla.pdf), §5.1 "Version Updates for Open Source Components": "Major — Within 7 business days; Minor — Within 2 business days. Docker will only adhere to the above schedule if the update does not introduce any new and unfixed vulnerabilities." The SLA doesn't define "Major", "Minor", the clock start or "business day".

## Method
- **Frame.** There are 4,255 directories under `dhi/` in docker-hardened-images/log. I dropped the 3,201 `pkg-*` package directories, which leaves 1,054 images. I shuffled them with `random.Random(20261222)` (shuffled.txt) and walked that order, keeping the first 25 images that have an identifiable upstream GitHub repo carrying the same version numbers (map.tsv). I skipped three: nginx-s3-gateway (calver), hermes-agent-sessions (upstream unclear) and etcd-chart (no upstream found). clickhouse-server and amazon-eks-pod-identity-webhook were kept but have no x.y.0 in 2026.
- **Upstream releases.** These are x.y.0 tags (minor if y>0, major if x.0.0) published since 1 Jan 2026. The publish time is the GitHub release's `published_at`. If there is no release object, I used the tag's commit date instead: this applies to trivy 0.69.0, vllm 0.33.0 and forklift. That gives 180 releases (upstream.csv).
- **First DHI tag.** This is the first log commit that adds a file named `<ver>` or `<ver>-*`, any variant. I extracted the adds in a single `git log --diff-filter=A` pass over a blobless clone (adds.txt). The log was read up to 2026-12-23T06:01Z.
- **Catalog window.** A release counts only if it came after the image's first log commit. 79 releases came earlier and are excluded.
- **Business days.** I count the weekdays d with pub_date < d ≤ dhi_date, using UTC calendar dates and leaving out the 2026 US federal holidays (observed dates: 1/1, 1/19, 2/16, 5/25, 6/19, 7/3, 9/7, 10/12, 11/11, 11/26, 12/25). A same-day tag counts as 0.

## Numbers (recount.csv)
| | in window | tagged | >2 bd | >7 bd | no tag, past deadline |
|---|---|---|---|---|---|
| Minor | 99 | 81 | 16 | 3 | 17 |
| Major | 2 | 1 | – | 0 | 1 (forklift 5.0.0) |

The five slowest minors (bd = business days, cd = calendar days):

| Image | Version | Business days | Calendar days | Released → first DHI tag |
|---|---|---|---|---|
| litellm | 1.84.0 | 24 | 34.9 | 14 May → 18 Jun |
| vllm-openai | 0.34.0 | 13 | 18.1 | — |
| trivy | 0.70.0 | 11 | 17.6 | — |
| trivy | 0.73.0 | 7 | 8.6 | — |
| vllm-openai | 0.33.0 | 6 | 9.3 | — |
| ktls-utils | 1.4.0 | 6 | 8.1 | — |

vllm-openai 0.33.0 and ktls-utils 1.4.0 are tied at 6 bd, so six rows are shown.

**No exact x.y.0 tag past the deadline (17 minors):**
- litellm: 1.85, 1.86, 1.87, 1.88, 1.89, 1.95, 1.97, 1.104, 1.105, 1.108, 1.111, 1.113. For four of these (1.89, 1.104, 1.108, 1.113), DHI shipped x.y.1–3 instead.
- trivy: 0.72.0, 0.75.0, 0.76.0. No tag at all on those lines.
- cilium-clustermesh-apiserver 1.19.0. DHI started that line at 1.19.2, 36 bd later.
- vllm-openai 0.35.0, at 11 bd so far.

**Alternative reading.** If any x.y.* tag counts as fulfilment, 21 of 86 tagged minors were over 2 bd, 4 were over 7, and 13 never got a tag.

## Row-by-row comparison with ../dhi/census.csv (compare.csv)
- **Timing.** 71 rows are tagged in both files, and the business-day counts match on all 71 (my rule equals the census's `bdays_ushol`). The census never counts the 79 releases that predate the catalog, so both files apply the same window.
- **Mapping.** I have 12 minors and one major that the census lacks:
  - adminer was mapped to timwolla/docker-adminer and rejected; the right repo is vrana/adminer.
  - php was mapped to docker-library/php and rejected; the right repo is php/php-src.
  - ktls-utils was rejected because of its `ktls-utils-` tag prefix.
  - vllm-openai and forklift-controller have no mapping.
  - prometheus-adapter-chart is excluded because charts are out of scope.
  - trivy 0.69.0 has no GitHub release object, so a releases-only census can't see it.

  Four of those 12 were late (vllm 0.32/0.33/0.34 and ktls 1.4.0). That makes mapping gaps the main reason my share is higher. On the overlapping rows it is 12 of 71 (16.9%), against the census's 16.8%.
- **Classification.** 15 of my untagged rows are `skipped_superseded` in the census, which counts as "missing" only when nothing later in the line shipped. This changes the missing count but not the >2 bd share.
- **Open question.** forklift 5.0.0: DHI carries only 2.12.x, and it's unclear whether 5.0 is a new major or a renumbering.

## Caveats
- Both paths use the same two sources: commit times in the log repo and GitHub `published_at`. The sampling, mapping and enumeration are independent; the data sources are not.
- The "unless it introduces unfixed vulnerabilities" exemption isn't checked here.
- The sample is small (n=81 tagged minors), so the interval is wide.
