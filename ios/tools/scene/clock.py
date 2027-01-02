#!/usr/bin/env python3
"""The clock of the scenes after the prelude: [quarter notes, seconds] from bar 111, one recording after the other.
  python3 clock.py SCENES NAME...        for example act1-p007 act1-p008 act1-p022
SCENES: study-mode/scenes of the project files: NAME-orchestra.mid has the tempo the recording was played in, NAME/bar-times.json the second each bar starts.
Writes clock.json: {"starts": {NAME: second}, "clock": [...]}. Needs mido."""
import json, sys
from pathlib import Path
import mido
scenes, names = Path(sys.argv[1]), sys.argv[2:]
starts, clock, q0, s0 = {}, [[0, 0]], 0.0, 0.0
for name in names:
    mid = mido.MidiFile(scenes / f"{name}-orchestra.mid"); tempo = {}
    for tr in mid.tracks:
        t = 0
        for m in tr:
            t += m.time
            if m.type == "set_tempo": tempo[t] = m.tempo
    bars = json.loads((scenes / name / "bar-times.json").read_text()); info = json.loads((scenes / f"{name}.json").read_text())
    seconds, at = info["seconds"], sorted(tempo); assert at[0] == 0
    s, pts = 0.0, []
    for a, b in zip(at, at[1:]): s += (b - a) / mid.ticks_per_beat * tempo[a] / 1e6; pts.append((b / mid.ticks_per_beat, s))
    q = round(2 * (pts[-1][0] + (seconds - s) * 1e6 / tempo[at[-1]])) / 2  # the file rounds its length to a hundredth: whole eighths are exact
    exact = s + (q - pts[-1][0]) * tempo[at[-1]] / 1e6; assert abs(exact - seconds) < .006, (name, exact, seconds)
    pts.append((q, exact)); starts[name] = round(s0, 4); clock += [[round(q0 + a, 4), round(s0 + b, 4)] for a, b in pts]; seconds = exact
    print(name, len(bars), "bars,", q, "quarter notes,", seconds, "s"); q0 += q; s0 += seconds
Path(__file__).with_name("clock.json").write_text(json.dumps(dict(starts=starts, clock=clock), separators=(",", ":")))
