"""Join late entries with the Register's rectification annotation. Usage: python3 -I flags_join.py late_ReceivedDate.json data/flags.jsonl data/items.json"""
import json, sys, collections
late, F = json.load(open(sys.argv[1])), {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[2])}
items = {x["id"]: x for x in json.load(open(sys.argv[3]))}
lid = {x["id"] for x in late}; rect = {i for i, f in F.items() if f.get("rectified")}
out = {}
for name, sel in (("over 28 days", late), ("more than 7 days past the deadline", [x for x in late if x["days_over"] > 7])):
    c = collections.Counter(x["member"] for x in sel); fl = collections.Counter(x["member"] for x in sel if x["id"] in rect)
    out[name] = dict(late=len(sel), mps=len(c), annotated=sum(x["id"] in rect for x in sel),
                     mps_3plus=sum(n >= 3 for n in c.values()), mps_3plus_none_annotated=sum(n >= 3 and not fl[m] for m, n in c.items()),
                     table=[(m, n, fl[m], max(x["days_over"] for x in sel if x["member"] == m)) for m, n in c.most_common() if n >= 3])
out["annotated_in_window"] = len(rect)
out["annotated_not_in_late_set"] = [(i, items[i]["member"]["nameDisplayAs"], items[i]["category"]["number"], items[i]["summary"][:50],
                                     next((g["value"] for g in items[i]["fields"] if g["name"] == "ReceivedDate"), None)) for i in sorted(rect - lid)]
print(json.dumps(out, indent=1))
