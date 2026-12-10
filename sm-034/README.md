# SM-034: OSHA Form 300A summaries submitted after the 2 March deadline

Paper: https://markovianprotocol.com/measurements/sm-034.html

    python3 -I analyze.py     # reads data/*.csv.gz, writes summary.json (Python 3.9+, standard library)

- `data/` OSHA Injury Tracking Application 300A summary data as downloaded: 2025 data through 31 Aug 2026, 2024 through 31 Dec 2025 (v2), 2023 through 31 Dec 2024 (v2). Source: osha.gov/Establishment-Specific-Injury-and-Illness-Data. Gzipped, otherwise unchanged.
- `src/` 29 CFR 1904 from eCFR (ecfr_1904_20260301.xml), the two industry lists extracted from it (appendixA_prefixes.txt = Appendix A to Subpart E; appendixA_subpartB_exempt.txt = Non-Mandatory Appendix A to Subpart B), OSHA's 300A data dictionary (dd.pdf), ITA users guide, OSHA's 2023 and 2024 summaries, OSHA's data page as read.
- `summary.json` every number on the page, per year, by the rule's date and the next business day.

Method in brief (full text in analyze.py and on the page): required = rule's size and industry tests, government establishments left out, duplicate rows merged; late = dated after the deadline AND record number above those dated by it (per number series), through 31 August of the following year.
