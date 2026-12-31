#!/usr/bin/env python3
"""Turns the web player's prelude (notes, engraving, clock, texts) into one file the app reads.
Run again whenever the notes or the engraving change:  python3 ios/tools/make_data.py"""
import json, re, subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[2]
web = root / "prototypes/design"
out = root / "ios/OrchestraBuddy/Resources/prelude.json"

def first_json(path):
    s = path.read_text()
    return json.JSONDecoder().raw_decode(s, min(i for i in (s.find("{"), s.find("[")) if i >= 0))[0]

score = first_json(web / "merged/score-data.js")
eng = json.loads((web / "merged/engraving.json").read_text())
clock_js = (web / "surface/tape-data.js").read_text()
clock = json.JSONDecoder().raw_decode(clock_js, clock_js.index("PRELUDE_CLOCK=") + len("PRELUDE_CLOCK="))[0]
about = json.loads(subprocess.check_output(
    ["node", "-e", f"const s=require('fs').readFileSync({json.dumps(str(web / 'merged/about.js'))},'utf8');"
     "console.log(JSON.stringify(new Function(s+';return ABOUT')().prelude))"]))

BOT = dict(treble8=23, treble=30, alto=24, tenor=22, bass=18)
TOP = dict(treble=77, treble8=65, alto=67, tenor=64, bass=57)
KIND = {**dict.fromkeys(["fl", "ob", "eh", "cl", "bn", "cbn"], "w"), **dict.fromkeys(["hn", "tp", "tb", "tu"], "b"),
        "timp": "t", **dict.fromkeys(["vn", "va", "vc", "cb"], "s")}
B = score["bars"]
T = B[-1][4] + B[-1][0] * 4 / B[-1][1]

def clef_at(l, bar, beat):
    c = l["clef"]
    for b, q, name in l["cl"]:
        if b < bar or (b == bar and q <= beat + .002):
            c = name
    return c

def room(l, S):
    m = sorted(n[3] for n in S)
    fit = lambda x: max(1.2, min(5, x / 3.4 + 1.4))
    q = lambda f: m[int(f * (len(m) - 1))]
    top = TOP[l["clef"]]
    return [fit(q(.98) - top), fit(top - 13 - q(.02))]

lines = []
for l, E in zip(score["lines"], eng["lines"]):
    assert len(l["n"]) == len(E["h"]), l["id"]
    notes, sounding = [], []
    for n, h in zip(l["n"], E["h"]):
        at = B[n[0] - 1][4] + n[1]
        notes.append([round(at, 4), n[8] or 0, n[3], h[0], h[1], h[2]])
        if n[8]:
            sounding.append((len(notes) - 1, n, at))
    # which note each one runs into: the one that starts as it ends, on the nearest pitch, in the same strand
    nxt = [-1] * len(notes)
    for a, (i, n, at) in enumerate(sounding):
        end, best = at + n[8], None
        for j, m, mt in sounding[a + 1:]:
            if mt >= end + .03:
                break
            if abs(mt - end) < .03:
                d = (50 if (m[7] ^ n[7]) & 384 else 0) + abs(m[3] - n[3])
                if best is None or d < best[0]:
                    best = (d, j)
        if best:
            nxt[i] = best[1]
    for i, n in enumerate(notes):
        n.append(nxt[i])
        n.append(round(l["n"][i][9] or 0, 2))
    kind = KIND[re.sub(r"\d", "", l["id"])]
    beams = []
    for b in E["b"]:
        assert b[0] == b[6] and b[2] == b[4]
        beams.append([b[0], (b[1] + b[7]) / 2, b[2], (b[3] + b[5]) / 2, abs(b[7] - b[1])])
    lines.append(dict(id=l["id"], name=l["name"], kind=kind, clef=l["clef"], clefs=[[c[0], c[1], c[2]] for c in l["cl"]],
                      shift=l["shift"], room=room(l, [n for _, n, _ in sounding]), notes=notes,
                      glyphs=E["g"], strokes=E["l"], beams=beams, slurs=E["s"], hairpins=E["p"], dots=E["d"],
                      words=[dict(x=t[0], y=t[1], s=t[2]) for t in E["t"]]))

bars = list(eng["bars"]); bars[0] = 965
first = min(eng["at"][0][1] - 154, 1127) if eng["at"][0][0] else eng["at"][0][1]
at = [[t, x + 24] for t, x in [[0, first], *[v for v in eng["at"] if v[0] > 0], [T, bars[-1]]]]
data = dict(
    title="Prelude", work="Parsifal", composer="Richard Wagner", total=T,
    bars=[dict(num=b[0], den=b[1], key=b[2], bpm=b[3], start=b[4], x=x) for b, x in zip(B, bars)],
    end=bars[-1] + 20, map=at, clock=clock,
    tempo=[dict(bar=b, text=t, equal=e) for b, t, e in score["tempo"]],
    glyphs=[dict(name=g[0], path=g[1]) for g in eng["glyphs"]], lines=lines,
    places=[dict(bar=b, name=n) for b, n in [(1, "Opening tune"), (20, "In C minor"), (39, "Grail"), (44, "Faith"), (78, "Tune in pieces")]],
    passages=[dict(bar=p[0], name=p[1], text=p[2:5]) for p in about],
    seats=[[dict(name=n, lines=i.split()) for n, i in row] for row in [
        [("Timpani", "timp"), ("Trumpets", "tp1 tp2 tp3"), ("Trombones", "tb1 tb2 tb3"), ("Tuba", "tu")],
        [("Horns", "hn1 hn2 hn3 hn4"), ("Clarinets", "cl1 cl2 cl3"), ("Bassoons", "bn1 bn2 bn3"), ("Contra", "cbn")],
        [("Flutes", "fl1 fl2 fl3"), ("Oboes", "ob1 ob2 ob3"), ("Eng. horn", "eh")],
        [("Violins 1", "vn1"), ("Violins 2", "vn2"), ("Violas", "va"), ("Cellos", "vc"), ("Basses", "cb")]]])
ids = {l["id"] for l in lines}
seated = {i for r in data["seats"] for s in r for i in s["lines"]}
assert ids == seated, ids ^ seated
assert all(len(p["text"]) == 3 for p in data["passages"])
out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
print(out, out.stat().st_size // 1024, "KB,", len(lines), "lines,", len(bars) - 1, "bars, T =", T, "clock ends", clock[-1])
