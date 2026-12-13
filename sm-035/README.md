# SM-035: CERT/CC vulnerability notes against the 45-day disclosure default

Paper: https://markovianprotocol.com/measurements/sm-035.html

    python3 -I analyze.py                       # every number on the page, offline, from data/raw/ -> summary.json (Python 3.9+, standard library)
    REFRESH=1 python3 -I census.py 2026 2027    # fetch new notes (the monthly recheck)

- `data/raw/` every API response as read on 12 Dec 2026: kb.cert.org/vuls/api yearly summaries (2023-2026), each note, each note's vendors; CVE records from cveawg.mitre.org/api/cve. A file with {"_http": 404} means the API returned 404.
- `data/listing/` CERT/CC's published-notes pages (kb.cert.org/vuls/bypublished/desc/, pages 1-13) and the note IDs they link, used to check the API's yearly lists are complete.
- `src/` CERT/CC's Vulnerability Disclosure Policy page and the CERT Guide to Coordinated Vulnerability Disclosure (print page), as read.
- `cve_not_found.txt` the 17 CVE IDs on notes that the CVE API doesn't return.
- `summary.json` per-year counts and one row per note (days from earliest vendor contact to first publication, vendors, CVEs).
- `sm-035-data.zip` data/ as one file (for the Zenodo deposit).

Method in brief: days = datefirstpublished minus the earliest vendor contact_date on the note. Retraction notices and notes with no vendor contact date are left out.
