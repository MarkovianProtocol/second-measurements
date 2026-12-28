# SM-009: inputs

The 62 default and 62 compat CRLite files of 2 October 2026, the 465 certificates, and the sampled timestamps. recount.py tallies results.json. To rebuild the verdicts: unpack filters.tar.gz, certs.tar.gz and sample_scts.json.gz beside ../analyze.py with the two JSON files, and build rust-query-crlite from mozilla/crlite at src-crlite/ (we used commit 008299826177078097b2539a57564b7926916a2c). Certificates that have since expired show as Expired in the tool's x509 mode; the page's verdicts use the raw mode, which matched on all 1,067 on 28 December 2026.

Run: `python3 recount.py` (Python 3, standard library). Added 28 December 2026.
