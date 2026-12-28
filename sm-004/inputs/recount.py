#!/usr/bin/env python3
"""SM-004, Table 2: checkpoints whisper.online's distributor sent our witness, per day, from the witness's own records."""
import csv, gzip, io, collections, datetime as dt, os
H = os.path.dirname(os.path.abspath(__file__)); D = collections.defaultdict(list)
for r in csv.DictReader(io.TextIOWrapper(gzip.open(H + '/data/g2_cosigned.csv.gz'))):
    D[dt.datetime.fromtimestamp(int(float(r['cosigned_at'])), dt.timezone.utc).date().isoformat()].append(int(r['size']))
for d in sorted(D): print(d, len(D[d]), len(set(D[d])), round(len(D[d]) / len(set(D[d])), 2))
