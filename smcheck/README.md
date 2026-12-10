# smcheck

Rerun our checks yourself. Each one reads an organisation's own public data and prints one JSON line.

    pip install "git+https://github.com/MarkovianProtocol/second-measurements"
    smcheck list
    smcheck run SM-015

The scripts are the files in `rechecks/` that we run on schedule; `smcheck` copies one into `~/.smcheck/<paper>/` and runs it there. Results also append to `history/<paper>.jsonl` in that folder. Python 3.9+, standard library (SM-013 needs `dig`; SM-014 needs `asn1crypto`).

Papers, data and method: https://markovianprotocol.com/measurements/
