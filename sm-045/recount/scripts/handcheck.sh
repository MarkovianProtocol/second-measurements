#!/bin/bash
# independent look at each sampled row: live Hub tag, release commit, a second upstream source
cd "$(dirname "$0")/.."; UA=second-measurements/1.0
curl -s -A $UA https://builds.hex.pm/builds/elixir/builds.txt > raw/up/hexbuilds.txt
(jq -r '.[]|join(" ")' raw/sample15.json; printf '%s\n' "openjdk 25.0.1" "php 8.1.33" "php 8.2.29" "python 3.13.13" "elixir 1.18.3" "openjdk 8.0.514") | while read l v; do
echo "## $l $v | $(grep "^$l,$v," rows.csv | cut -d, -f3,5,7,8)"
t=$v; [ $l = elixir ] && t=$(jq -r .name raw/hub/elixir.jsonl | grep "^$v-erlang-[0-9.]*$" | head -1)
echo "  hub live: $(curl -s -A $UA "https://hub.docker.com/v2/namespaces/cimg/repositories/$l/tags/$t" | jq -r '[.name,.id,.tag_last_pushed]|join(" ")')"
echo "  commit: $(git -C repos/$l log --first-parent --reverse --format='%h %cI %s' -S"cimg/$l:$t " origin/main -- build-images.sh | head -1)"
echo "  PR: $(grep -F "$v" raw/git/$l.prs.tsv 2>/dev/null | head -4 | cut -f1-3 | tr '\t\n' '  ')"
case $l in
 node) echo "  up2: index.json $(curl -s -A $UA https://nodejs.org/dist/index.json | jq -r ".[]|select(.version==\"v$v\")|.date")";;
 go) echo "  up2: tag commit $(gh api repos/golang/go/commits/go$v --jq .commit.committer.date)";;
 php) echo "  up2: php.net $(curl -s -A $UA "https://www.php.net/releases/index.php?json&version=$v" | jq -r '.date')";;
 elixir) echo "  up2: hex builds $(grep "^v$v " raw/up/hexbuilds.txt)";;
 rust) echo "  up2: gh release $(grep "^$v	" raw/up/rust_rel.tsv)";;
 python) echo "  up2: python.org tarball $(curl -sI -A $UA https://www.python.org/ftp/python/$v/Python-$v.tgz | grep -i last-mod)";;
 openjdk) m=${v%%.*}; echo "  up2: $(curl -s -A $UA "https://api.adoptium.net/v3/assets/feature_releases/$m/ga?os=linux&image_type=jdk&page_size=20&vendor=eclipse&jvm_impl=hotspot" | jq -r --arg v "$v" '.[]|select(.release_name|contains($v) or contains("8u"+($v|sub("8.0.";""))))|.release_name+" "+(.binaries|map(select(.architecture=="x64" or .architecture=="aarch64")|.architecture+" "+.updated_at)|join("; "))')";;
esac; sleep 1; done
