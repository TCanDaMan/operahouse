#!/bin/bash
# Takes the newest typed scenes and makes the act again: refresh.sh WORK_DIR VEROVIO_DIR
# VEROVIO_DIR holds ../../merged/engrave/engrave.cjs with Verovio installed beside it. Needs the singers' branch.
set -e; here=$(cd "$(dirname "$0")" && pwd); W=$1; V=$2; mkdir -p "$W/e"; cd "$here"; git fetch -q origin; rm -rf "$W/sm"; mkdir -p "$W/sm"
git -C "$(git rev-parse --show-toplevel)" archive origin/claude/project-thread-a82u3a prototypes/study-mode | tar -x -C "$W/sm" --strip-components=2
for s in $(python3 -c "import json;print(*[f for s in json.load(open('scenes.json'))['scenes'] for f in s['from'] if f.startswith('act')])"); do
 mkdir -p "$W/sm/musicxml" "$W/sm/midi/stretches"; [ -f "$W/sm/score/voices/$s.txt" ] && (cd "$W/sm" && python3 build_stretch.py "$s")
 x=$W/sm/musicxml/parsifal-$s.musicxml; [ -f "$x" ] || { echo "no notation yet: $s"; continue; }
 sum=$(md5sum < "$x"); if [ "$(cat "$W/e/$s/sum" 2>/dev/null)" != "$sum" ]; then rm -rf "$W/e/$s"; mkdir -p "$W/e/$s"; (cd "$V" && node engrave.cjs "$x" "$W/e/$s" 2> "$W/e/$s/log"); echo "$sum" > "$W/e/$s/sum"; fi
done
rm -rf "$W/out"; python3 build_act.py "$W/sm" "$W/e" "$W/out"
