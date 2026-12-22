# SM-038: Binance proof-of-reserves, BTC rows recomputed on-chain

The pipeline is standard-library Python 3 (tested on 3.9), with no keys and no logins. It makes read-only requests to public endpoints only.

| step | script | network | time (this run, 21 Dec 2026) |
|---|---|---|---|
| 1 | `python3 fetch_binance.py [--reuse ../allmonths]` | Binance public API + CDN | 1 min 36 s with `--reuse` (MD5 check + BTC-row extraction of 2.5 GB of zips); add the 2.5 GB download without it |
| 2 | `python3 fetch_chain.py [AUDIT ...]` | mempool.space, blastapi public, eth.drpc.org | ~27 min for the 77 BTC addresses at 1 req/s (bc1qm34l alone is 54 pages ≈ 6 min); ~45 min wall overall here because of restarts |
| 3 | `python3 count.py [OUTDIR]` | none (cache only) | 0.6 s |

To rerun from scratch, delete `data/` and run steps 1–3. Steps 1 and 2 skip anything already cached, so an interrupted
run resumes where it stopped. Step 3 reads the cache only and writes `out/rows.csv` and `out/summary.json`. On the same
cache, `summary.json` comes out byte-identical (it has no run timestamp).

## What each step does
- **fetch_binance.py** fetches the snapshot list (`auditProofSnapshotCondition`), the figures for every 2026 label
  (`userReserveAuditProofSnapshot`, body `{"time": "<full label string>"}`; a body with the date alone returns nulls),
  the wallet-file URL (`por/getDownloadUrl?auditId=`), a HEAD request to the CDN (Last-Modified, ETag, size) and the
  zip itself. Each raw response is saved under `data/binance/` with `retrieved_at`. With `--reuse DIR`, a local
  `<auditId>.zip` is hard-linked instead of downloaded, but only when its size and MD5 equal the CDN's ETag. Every zip
  is MD5-checked against the ETag either way. The BTC rows of each zip, from every CSV in it, go to
  `data/binance/rows/<auditId>.csv`; the sha256 and zip-member mtimes go to `rows/<auditId>.meta.json`.
- **fetch_chain.py** fetches the following for the 2026 files Jan–Oct plus PR31OCT26, PR04NOV26, PR12NOV26 and PR01DEC26 (Mar and Sep are the controls). The post-hack run of the four added files took 20 min:
  - the BTC blocks around every 2024–2026 label height, and the last block before 00:00 UTC on each label date;
  - the full confirmed tx summary of every BTC-network address, paged down to below the lowest height needed
    (`/api/address/<a>/txs/summary`, 5,000 rows a page). The address's chain_stats are re-read until stable;
  - BTCB (BSC) and BBTC (ETH) `balanceOf` at the file's BSC/ETH heights, with block timestamps;
  - the full tx objects of bc1p7x4a….
  It sends at most 4 requests/s in total. Nothing is sampled: every address in every month is fetched in full.
- **count.py** applies these definitions:
  - balance(H) = confirmed balance now − Σ net value of txs above H;
  - a row matches when |file − on-chain| ≤ 0.001 BTC;
  - BTC-network rows are checked at the last block before 00:00 UTC on the label date (the "label block"), and
    also at the file's own height;
  - the recomputed ratio is the on-chain sum of all BTC rows divided by Binance's customerLiability.

  It also runs the label-height check for every 2024–2026 label, compares each 2026 file's CDN Last-Modified with
  "by the 7th", and builds the bc1p7x4a timeline.

## Network note
On this network, urllib stalled about 76 s per request, the kernel connect timeout, on addresses that do not answer.
`common.py` therefore resolves IPv4 only, once per host.

mempool.space returned 429 errors at 2 req/s and then dropped connections for minutes, so `common.MIN_INTERVAL` is 1.0 s,
with a 60 s back-off after any 429. Several of mempool.space's IPv4 addresses do not accept connections from here.
`common.py` probes each address once, with a 5 s timeout, and uses only the ones that answer.

## Check
Run `python3 count.py` in a fresh directory that holds only the `*.py` files and `data/` (zips not needed). It must
reproduce `out/summary.json` and `out/rows.csv` byte for byte. On 21 Dec 2026 both were identical, with summary.json
sha256 57c126469f22a846a428014a898e28fcb849fed36ef7d45e98969ae94f2bc127 (14 snapshots: Jan–Oct plus the four post-hack files).

## Outputs
- `out/summary.json`:
  - `months.<auditId>`: rows, matches, mismatches (each classed as timing, small or misstated), on-chain
    exchange/Ceffu/total, the published figures, the recomputed ratio and margin (strict, timing-adjusted and at the
    file height), and the bc1p7x4a row;
  - `label_height_check`: every 2024–2026 label;
  - `cdn_last_modified`;
  - `months.<id>.round_number_overstatements`: rows where file − on-chain is within 0.001 BTC of a positive multiple of 100;
  - `round_number_rows_all_2026`: bc1p7x4a and bc1q9n7j in every 2026 file;
  - `bc1p7x4a.timeline`.
- `out/rows.csv` has one line per BTC row per checked month.
- `out/table.txt` is the printed table.
