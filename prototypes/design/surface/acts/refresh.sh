#!/bin/bash
# Takes the newest typed scenes and makes the acts again: refresh.sh WORK_DIR VEROVIO_DIR
# VEROVIO_DIR holds ../../merged/engrave/engrave.cjs with Verovio installed beside it. Needs the singers' branch. Result: WORK_DIR/out/act1, act2, act3
READY="act1-p007 act1-p008 act1-p022 act1-p040 act1-p056 act1-p068 grail-nehmet-hin act1-p089 act2-p094 act2-p117 act2-p133 act2-p147 act2-p163 act2-p175 act2-p189 act3-p202 act3-p213 act3-p229 act3-p240 act3-p251"  # full orchestras that have had their second reading; the others stay on piano until they are added here
set -e; here=$(cd "$(dirname "$0")" && pwd); W=$1; V=$2; mkdir -p "$W/e"; cd "$here"; git fetch -q origin claude/project-thread-a82u3a; rm -rf "$W/sm"; mkdir -p "$W/sm"
git -C "$(git rev-parse --show-toplevel)" archive FETCH_HEAD prototypes/study-mode | tar -x -C "$W/sm" --strip-components=2
for f in "$W"/sm/score/orchestra/act*.txt; do t=${f##*/}; t=${t%.txt}; t=${t%-marks}; grep -q '^bell1@' "$W/sm/score/orchestra/$t.txt" || sed -i -E 's/\bbell\b/bell1/g' "$f"; sed -i -E 's/\bhp1\b/hp/g' "$f"; done  # bells on one staff are the first bells of the other scenes; where there are two harps, the first keeps the name it has elsewhere
for s in $(python3 -c "import json;print(*[f for a in (1,2,3) for s in json.load(open(f'act{a}.json'))['scenes'] for f in s['from'] if f.startswith('act')])"); do
 [ -f "$W/sm/score/voices/$s.txt" ] && [ -f "$W/sm/data/parsifal-$s.json" ] || { echo "not typed yet: $s"; continue; }
 mkdir -p "$W/sm/musicxml" "$W/sm/midi/stretches"; (cd "$W/sm" && python3 build_stretch.py "$s"); x=$W/sm/musicxml/parsifal-$s.musicxml
 o=; if [ -f "$W/sm/score/orchestra/$s.txt" ] && [[ " $READY " == *" $s "* ]]; then o=$W/o/$s; rm -rf "$o"; mkdir -p "$o"; python3 orchestra.py "$W/sm" "$s" "$o"; x=$o/joined.musicxml; fi  # the full orchestra, where it has been entered
 sum=$(md5sum < "$x"); if [ "$(cat "$W/e/$s/sum" 2>/dev/null)" != "$sum" ]; then rm -rf "$W/e/$s"; mkdir -p "$W/e/$s"; (cd "$V" && node engrave.cjs "$x" "$W/e/$s" 2> "$W/e/$s/log"); echo "$sum" > "$W/e/$s/sum"; fi
 rm -f "$W/e/$s/orch.json"; [ -z "$o" ] || cp "$o/orch.json" "$W/e/$s/"
done
# the Grail scene has files of its own (merged/build_grail.py)
g=$W/o/grail; rm -rf "$g"; mkdir -p "$g" "$W/e/grail"; rm -f "$W/e/grail/orch.json"
if [[ " $READY " == *" grail-nehmet-hin "* ]]; then
 python3 ../../merged/build_grail.py "$W/sm/data/parsifal-grail-voices.json" "$W/sm/musicxml/parsifal-grail-whole.musicxml" "$g" "$W/sm/score/voices/vowels.json" > "$g/log"; python3 orchestra.py "$W/sm" grail-nehmet-hin "$g"
 sum=$(md5sum < "$g/joined.musicxml"); if [ "$(cat "$W/e/grail/sum" 2>/dev/null)" != "$sum" ]; then (cd "$V" && node engrave.cjs "$g/joined.musicxml" "$W/e/grail" 2> "$W/e/grail/log"); rm -f "$W/e/grail/time-raw.json"; echo "$sum" > "$W/e/grail/sum"; fi
 cp "$g/orch.json" "$W/e/grail/"
fi
rm -rf "$W/out"; for a in act1 act2 act3; do echo "== $a"; python3 build_act.py $a "$W/sm" "$W/e" "$W/out/$a"; done
