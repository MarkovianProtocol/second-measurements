#!/usr/bin/env python3
"""SM-009: the 465 certificates tested exactly, from results.json (written by ../analyze.py from the inputs in data/)."""
import json, os, collections
R = [x for x in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/data/results.json')) if x.get('ts_source') == 'embedded']; miss = lambda L: sum(x['crlite_default'] != 'Revoked' for x in L)
day = [x for x in R if x['hours_issue_to_revoke'] <= 24]; print(len(R), dict(collections.Counter(x['crlite_default'] for x in R))); print('revoked within 24 h of issuance: missing', miss(day), 'of', len(day), '| later:', miss(R) - miss(day), 'of', len(R) - len(day))
