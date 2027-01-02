#!/usr/bin/env python3
"""Turns the opening of Act I (the prelude and the scenes after it, as far as they are recorded) into one file the app reads.
  python3 ios/tools/make_data.py WEB ACT_DIR
WEB: a checkout of the web player's branch. ACT_DIR: what its surface/acts wrote for the act (act1.js, act1-0.json ..., reach.js).
Run again whenever the notes or the engraving change."""
import json, re, subprocess, sys
from pathlib import Path

web, act = Path(sys.argv[1]).resolve() / "prototypes/design", Path(sys.argv[2]).resolve()
out = Path(__file__).resolve().parents[1] / "OrchestraBuddy/Resources/music.json"
LAST = 741  # the end of "Gurnemanz’s story", the last scene recorded so far
CUT = 111   # the prelude's recording hands over to the scene's here: see tools/scene

D = json.loads(subprocess.check_output(["node", "-e", """
const fs = require('fs'), [web, act] = process.argv.slice(1), read = (f, v) => new Function(fs.readFileSync(f, 'utf8') + ';return ' + v)()
const A = read(act + '/act1.js', 'ACT1'), Sky = require(web + '/merged/sky.js'), src = fs.readFileSync(act + '/act1.js', 'utf8') + ';\\n' + fs.readFileSync(act + '/reach.js', 'utf8')
A.reach = new Function(src + ';return ACT1')().reach
for (const id in A.reach) { const o = Sky.open(A.reach[id], A.bars.length); A.reach[id] = [o.u0, o.u1, o.d0, o.d1].map(a => [...a]) }
console.log(JSON.stringify({ A, about: read(web + '/merged/about.js', 'ABOUT').prelude, where: read(web + '/surface/where.js', 'WHERE').act1, clock: read(web + '/surface/tape-data.js', 'PRELUDE_CLOCK') }))
""", str(web), str(act)], cwd="/"))
A, about, where, clock = D["A"], D["about"], D["where"], D["clock"]
scenes = [s for s in A["scenes"] if s["a"] <= LAST]; assert scenes[-1]["z"] == LAST
B = A["bars"][:LAST]
size = lambda b: b[0] * 4 / b[1]
T = B[-1][4] + size(B[-1])
pieces = [json.loads((act / f"act1-{i}.json").read_text()) for i, (a, z) in enumerate(A["pieces"]) if a <= LAST]
assert pieces[-1]["z"] == LAST

# the names printed in orchestral scores, for narrow screens
SHORT = dict(fl="Fl.", ob="Ob.", eh="E. H.", cl="Cl.", bcl="B. Cl.", bn="Bn.", cbn="C. Bn.", hn="Hn.", tp="Tpt.", tb="Tbn.", tu="Tuba", timp="Timp.", hp="Harp",
             gur="Gurn.", kun="Kun.", amf="Amf.", kn="Sq.", rit="Kn.", vn="Vln.", va="Vla.", vc="Vc.", cb="D. B.")
def short(i): return " ".join(re.fullmatch(r"([a-z]+)(\d*)", i).expand(r"\1 \2").split()).replace(re.sub(r"\d", "", i), SHORT[re.sub(r"\d", "", i)], 1)
KIND = {**dict.fromkeys(["fl", "ob", "eh", "cl", "bcl", "bn", "cbn"], "w"), **dict.fromkeys(["hn", "tp", "tb", "tu"], "b"),
        "timp": "t", **dict.fromkeys(["vn", "va", "vc", "cb", "hp"], "s"), **dict.fromkeys(["gur", "kun", "amf", "kn", "rit"], "v")}

# the lines in the order of the page: the singers stand above the strings
have = {id for P in pieces for id in P["lines"] if not id.startswith("piano")}
order = [l for l in A["lines"] if l["id"] in have]
sings = [l for l in order if KIND[re.sub(r"\d", "", l["id"])] == "v"]
order = [l for l in order if l not in sings]
at = next(i for i, l in enumerate(order) if l["id"] == "vn1")
order[at:at] = sings

def shifted(a, x, step=2):
    return [[v + x if i % step == 0 else v for i, v in enumerate(p)] for p in a]

lines = []
for l in order:
    raw, heads, E, sung = [], [], {k: [] for k in "glbspdt"}, []
    for P in pieces:
        q = P["lines"].get(l["id"])
        if not q:
            continue
        x, n0 = P["x"], len(raw)
        assert len(q["n"]) == len(q["h"]) and all(q["h"]), (l["id"], P["a"])
        for n, h in zip(q["n"], q["h"]):
            raw.append(dict(at=B[P["a"] + n[0] - 2][4] + n[1], midi=n[3], flags=n[5], sounds=n[6] or 0, loud=n[7] or 0))
            heads.append([h[0], h[1] + x, h[2]])
        E["g"] += [[g[0], g[1] + x, g[2]] for g in q.get("g", [])]
        E["t"] += [[t[0] + x, t[1], t[2]] for t in q.get("t", [])]
        E["d"] += [[d[0] + x, *d[1:]] for d in q.get("d", [])]
        for k in "lbsp":
            E[k] += shifted(q.get(k, []), x)
        sy = {int(i): s for i, s in q.get("sy", {}).items()}
        keys = sorted(sy)
        for i, z in zip(keys, keys[1:] + [10 ** 9]):
            over = [m for m in q.get("me", []) if i < m < z]  # the notes this syllable is held over
            sung.append([i + n0, sy[i][0], bool(sy[i][1]), max(over) + n0 if over else -1])
    for i, n in enumerate(raw):  # a note held over into CUT is written out again there
        c = B[CUT - 1][4]
        if n["at"] < c - 1e-6 < c < n["at"] + n["sounds"] and any(m["midi"] == n["midi"] and abs(m["at"] - c) < 1e-6 and not m["flags"] & 2 for m in raw):
            n["sounds"] = c - n["at"]
    # which note each one runs into: the one that starts as it ends, on the nearest pitch, in the same strand
    sounding, nxt = [i for i, n in enumerate(raw) if n["sounds"]], [-1] * len(raw)
    for a, i in enumerate(sounding):
        n, best = raw[i], None
        end = n["at"] + n["sounds"]
        for j in sounding[a + 1:]:
            m = raw[j]
            if m["at"] >= end + .03:
                break
            if abs(m["at"] - end) < .03:
                d = (50 if (m["flags"] ^ n["flags"]) & 384 else 0) + abs(m["midi"] - n["midi"])
                if best is None or d < best[0]:
                    best = (d, j)
        if best:
            nxt[i] = best[1]
    notes = [[round(n["at"], 4), n["sounds"], n["midi"], *h, j, round(n["loud"], 2)] for n, h, j in zip(raw, heads, nxt)]
    assert all(a[0] <= b[0] for a, b in zip(notes, notes[1:])), l["id"]
    beams = []
    for b in E["b"]:
        assert b[0] == b[6] and b[2] == b[4]
        beams.append([b[0], (b[1] + b[7]) / 2, b[2], (b[3] + b[5]) / 2, abs(b[7] - b[1])])
    # how the key signature is written, bar by bar: a horn or a bass clarinet may change its crook
    hands = [[h[0], h[2]] for h in l.get("hands") or [[1, 0, l["shift"]]] if h[0] <= LAST]
    lines.append(dict(id=l["id"], name=l["name"], short=short(l["id"]), kind=KIND[re.sub(r"\d", "", l["id"])], clef=l["clef"], clefs=[c[:3] for c in l["cl"] if c[0] <= LAST],
                      shifts=[h for i, h in enumerate(hands) if i == 0 or h[1] != hands[i - 1][1]], reach=[r[:LAST] for r in A["reach"][l["id"]]], notes=notes,
                      glyphs=sorted(E["g"], key=lambda g: g[1]), strokes=sorted(E["l"]), beams=beams, slurs=E["s"], hairpins=E["p"], dots=sorted(E["d"]),
                      words=[dict(x=t[0], y=t[1], s=t[2]) for t in sorted(E["t"])], sung=sung))

# only the shapes that are used
used = sorted({int(g[0]) for l in lines for g in l["glyphs"]} | {int(n[3]) for l in lines for n in l["notes"]}
              | {i for i, g in enumerate(A["glyphs"]) if g[0] in ("E050", "E052", "E05C", "E062", "E260", "E262")})
new = {g: i for i, g in enumerate(used)}
for l in lines:
    for g in l["glyphs"]: g[0] = new[int(g[0])]
    for n in l["notes"]: n[3] = new[int(n[3])]

# time to place on the page, and time to seconds: the recording's clock, then our speeds
x = A["x"][:LAST + 1]
at = [[t, v + P["x"]] for P in pieces for t, v in P["at"]]
at = [[t, v + 24] for t, v in [[0, at[0][1] - 154], *[v for v in at if v[0] > 0], [T, x[-1]]]]
assert all(a[0] < b[0] and a[1] < b[1] for a, b in zip(at, at[1:]))
cut = B[CUT - 1][4]
tape = lambda q: next(a[1] + (b[1] - a[1]) * (q - a[0]) / (b[0] - a[0]) for a, b in zip(clock, clock[1:]) if b[0] >= q)
sec = tape(cut)
scene = json.loads((Path(__file__).resolve().parent / "scene/clock.json").read_text())["clock"]  # the scenes' own recordings, from the cut on
assert abs(scene[-1][0] - (T - cut)) < 1e-6, (scene[-1], T - cut)
clock = [c for c in clock if c[0] < cut] + [[round(cut + q, 4), round(sec + s, 4)] for q, s in scene]

told = [(", and the violins finish the earlier climbing shape high up.", "."),
        ("This version ends with a concert ending, whereas in the theatre the music runs on into Act I.", "The music runs on into Act I.")]
def runs_on(s):  # the prelude's texts tell of its concert ending; here the music goes on instead
    for a, b in told: s = s.replace(a, b)
    return re.sub(r" In 111 and 112 .*closes it\.$", " The music runs on into Act I.", s)
told_, marks = [], []  # the scenes after the prelude: what happens, and where; who is there is not said
for s in scenes[1:]:
    w, names, a = where[s["name"]], dict(s["moments"]), s["a"]
    here = {int(b) + a - 1: v[1] for b, v in w["m"].items()}
    assert set(names) <= set(here) | {a}, set(names) - set(here)
    if a not in here or a not in names: told_.append((a, s["name"], w["t"]))
    told_ += [(b, names[b], t) for b, t in sorted(here.items()) if b in names]
    marks += [(a, s["name"])] + [(b, n) for b, n in names.items() if b > a + 6]

share = B[113][4] / T
wash = [(0, "f9e8c4"), (.17, "f6dcaf"), (.2, "ccd2d0"), (.32, "c3ccd0"), (.36, "f8ebc6"), (.62, "fbe6b4"), (.7, "e7d3c4"), (1, "d9d8d2")]
data = dict(
    title="Act I", work="Parsifal", composer="Richard Wagner", total=T, seconds=clock[-1][1],
    about=f"Parsifal, Act I. The prelude and the first two scenes after it, without a break. Orchestra and singers' lines, {round(clock[-1][1] / 60)} minutes",
    seam=dict(cut=round(sec, 4), fade=[round(sec - .4, 4), round(sec - .02, 4)]),
    bars=[dict(num=b[0], den=b[1], key=b[2], bpm=b[3], start=b[4], x=v) for b, v in zip(B, x)],
    end=x[-1] + 20, map=at, clock=clock,
    tempo=[dict(bar=b, text=t.split(" (")[0], equal=e) for b, t, e in A["tempo"] if b <= LAST],
    glyphs=[dict(name=A["glyphs"][g][0], path=A["glyphs"][g][1]) for g in used], lines=lines,
    scenes=[dict(bar=s["a"], name=s["name"], lines=[l["id"] for l in lines if l["id"] in s["who"]]) for s in scenes],
    places=[dict(bar=b, name=n) for b, n in [(1, "Prelude"), (20, "In C minor"), (39, "Grail"), (44, "Faith"), (78, "Tune in pieces"), *marks]],
    passages=[dict(bar=p[0], name=p[1], text=[runs_on(t) for t in p[2:5]]) for p in about] + [dict(bar=b, name=n, text=[t] * 3) for b, n, t in told_],
    wash=[[round(p * share, 4), c] for p, c in wash] + [[round(share + .01, 4), "e3ead2"], [1, "f6e7bd"]],
    seats=[[dict(name=n, lines=i.split()) for n, i in row] for row in [
        [("Gurnemanz", "gur"), ("Kundry", "kun"), ("Amfortas", "amf"), ("Squires", "kn1 kn2 kn3 kn4"), ("Knights", "rit1 rit2")],
        [("Timpani", "timp"), ("Trumpets", "tp1 tp2 tp3"), ("Trombones", "tb1 tb2 tb3 tb4"), ("Tuba", "tu")],
        [("Horns", "hn1 hn2 hn3 hn4"), ("Clarinets", "cl1 cl2 cl3 bcl"), ("Bassoons", "bn1 bn2 bn3"), ("Contra", "cbn")],
        [("Harp", "hp"), ("Flutes", "fl1 fl2 fl3"), ("Oboes", "ob1 ob2 ob3"), ("Eng. horn", "eh")],
        [("Violins 1", "vn1"), ("Violins 2", "vn2"), ("Violas", "va"), ("Cellos", "vc"), ("Basses", "cb")]]])
ids = {l["id"] for l in lines}
seated = {i for r in data["seats"] for s in r for i in s["lines"]}
assert ids == seated, ids ^ seated
for s, z in zip(data["scenes"], [s["bar"] for s in data["scenes"][1:]] + [10 ** 9]):  # nobody plays unseen
    a, z = B[s["bar"] - 1][4], B[z - 1][4] if z < LAST else T
    s["lines"] = [l["id"] for l in lines if any(a <= n[0] < z for n in l["notes"])]
assert all(len(p["text"]) == 3 for p in data["passages"])
out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
print(out, out.stat().st_size // 1024, "KB,", len(lines), "lines,", len(B), "bars, T =", T, "clock ends", clock[-1], data["seam"], [len(s["lines"]) for s in data["scenes"]])
