#!/bin/bash
# bash evaluate.sh <folder with Codex's trial.py and cross.py> <seed> <results folder>      Frozen procedure for one seed.
set -e
here=$(cd "$(dirname "$0")" && pwd); src=$1; seed=$2; res=$3; w=$(mktemp -d); mkdir -p "$res" "$w/data" "$w/sql"; cp "$src/trial.py" "$w/data"; cp "$src/cross.py" "$w/sql"
(cd "$w/data" && python3.12 trial.py generate "$seed" > /dev/null); sha256sum "$w/data/events.db" "$w/data/queries.json" | sed "s#$w/data/##" > "$res/$seed-inputs.sha256"; : > "$res/$seed-runs.jsonl"
chmod a-w "$w/data/events.db" "$w/data/queries.json"; mkdir "$w/in"; cp "$w/data/events.db" "$w/data/queries.json" "$w/in"   # candidates only ever see these two files
for round in 1 2 3; do for c in reduced scan-arrays scan-plain sqlite-build sqlite memory; do out="$w/$c"; [ $c = sqlite-build ] && out="$w/sqlite"; timeout 300 python3 "$here/run.py" $c "$w/in" "$out.json" >> "$res/$seed-runs.jsonl" || echo "{\"candidate\": \"$c\", \"failed\": true}" >> "$res/$seed-runs.jsonl"; [ $round = 1 ] && [ $c != sqlite-build ] && cp "$out.json" "$res/$seed-$c-answers.json"; done; done
cp "$res/$seed-reduced-answers.json" "$w/data/answers.json"; echo "selector:" > "$res/$seed-check.txt"; (cd "$w/data" && python3.12 trial.py check) >> "$res/$seed-check.txt" 2>&1 || true
cp "$w/in/events.db" "$w/in/queries.json" "$w/data/trial.py" "$w/sql"; echo "Codex's separate SQL:" >> "$res/$seed-check.txt"; (cd "$w/sql" && python3.12 cross.py && python3.12 trial.py check) >> "$res/$seed-check.txt" 2>&1 || true
python3 "$here/extras.py" "$w/in" "$res/$seed-extras.json" > /dev/null; cat "$res/$seed-check.txt"; rm -rf "$w"
