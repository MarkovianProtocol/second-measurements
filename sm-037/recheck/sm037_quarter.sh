#!/bin/bash
# SM-037 quarterly recount (10 Jan/Apr/Jul/Oct): rerun the Schedule 13D count, add a row to the recount table on the live page, stamp it.
P=/home/mkv/websync/site/measurements/sm-037.html
grep -q "<!--recount-->" "$P" || { echo "$(date -u +%FT%TZ) sm-037 recount table not on the live page"; exit 0; }
before=$(sha256sum "$P")
python3 -I /home/mkv/rechecks/sm037/recheck.py /home/mkv/rechecks/sm037 "$P" --apply || { python3 /home/mkv/rechecks/alert_failed.py sm037 1; exit 1; }
[ "$before" = "$(sha256sum "$P")" ] && exit 0
chown mkv:mkv "$P"
want=$(sed -e "s/<!--email_off-->//g" -e "s/<!--\/email_off-->//g" "$P" | sha256sum | cut -c1-64)
for i in $(seq 1 30); do
  got=$(curl -s "https://markovianprotocol.com/measurements/sm-037.html?v=$RANDOM$RANDOM" | sha256sum | cut -c1-64)
  [ "$got" = "$want" ] && break; sleep 20
done
[ "$got" = "$want" ] || { echo "$(date -u +%FT%TZ) sm-037: public bytes differ, not stamped"; exit 1; }
leaf=$(curl -s -X POST -d "sha256:$want" https://log.markovianprotocol.com/submit | python3 -c "import sys,json; print(json.load(sys.stdin).get(\"leaf_index\",\"\"))")
echo "$want" >> /home/mkv/.public_note_ours
echo "{\"time\": \"$(date -u +%FT%TZ)\", \"paper\": \"SM-037\", \"sha256\": \"$want\", \"leaf\": \"$leaf\"}" >> /home/mkv/rechecks/history/stamps.jsonl
echo "$(date -u +%FT%TZ) sm-037 quarterly recount row added, stamped leaf $leaf"
