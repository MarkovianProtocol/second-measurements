off=0
while :; do
  f=$(printf "notices_%05d.json" $off)
  curl -s -A "sm-recount/1.0" --retry 3 -o $f "https://ubuntu.com/security/notices.json?limit=20&offset=$off&order=newest" || exit 1
  last=$(python3 -I -c "import json,sys;d=json.load(open('$f'));n=d['notices'];print(n[-1]['published'] if n else '0000')")
  echo $off $last
  [[ "$last" < "2024-12-01" ]] && break
  off=$((off+20))
done
