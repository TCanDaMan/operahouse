#!/usr/bin/env python3
"""The app's files for the scenes after the prelude, from bar 111 on, from the Logic recordings and the sampled singers.
  python3 join.py SCENES OUT VOICES[=SCENE] ...          or, to see how loud the singers stand in each scene:  python3 join.py --measure SCENES OUT VOICES[=SCENE] ...
SCENES: study-mode/scenes of the project files (the ones named in clock.json: mix.flac and one file for each player). VOICES: what render.cjs wrote, one folder for each stretch, with the scene it begins with (none: the first).
Writes OUT/lossless/scene/orchestra.flac (the recording with the singers on top), OUT/lossless/scene/piano.flac and OUT/scene/lines/. tools/encode.sh makes the 320 kbps files on a Mac.
An act is two hours long: everything is done scene by scene, and the two long tracks lie on disk (OUT/work, 5 GB, can go afterwards)."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
args = sys.argv[1:]; measure = args[0] == "--measure"; args = args[measure:]
only = args.pop(0)[7:].split(",") if args[0].startswith("--only=") else None  # --only=tit,amf: after a change of level, these singers and the mix again, and nothing else
scenes, out = map(Path, args[:2]); RATE = 48000
starts = json.loads((Path(__file__).parent / "clock.json").read_text())["starts"]
parts = [(scenes / name, round(second * RATE)) for name, second in starts.items()]
stretches = [(Path(p), round(starts[n or next(iter(starts))] * RATE)) for p, _, n in (a.partition("=") for a in args[2:])]
# dB for the singers in each recording, by measurement (--measure): they then stand 1 to 4 dB above the orchestra in most places
SING = {"act1-p007": -3, "act1-p008": -3, "act1-p022": 3, "act1-p040": 1, "act1-p056": -3, "act1-p068": 5, "grail-nehmet-hin": 2, "act1-p089": -3}
ALONE = {("act1-p068", "tit"): -2}  # who sings there without the orchestra, and would stand out at the level the others need: Titurel, from the vault
TOP = 10 ** (-.4 / 20); N = RATE // 100
AAC = ["-c:a", "aac", "-b:a", "256k", "-aac_pns", "0", "-aac_tns", "0", "-aac_is", "0", "-movflags", "+faststart"]  # Apple's decoder drops packets of files that use them

def read(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def write(blocks, f, *how):
    f.parent.mkdir(parents=True, exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "-", *how, str(f)], stdin=subprocess.PIPE)
    for b in blocks: p.stdin.write(b.astype(np.float32).tobytes())
    p.stdin.close(); assert p.wait() == 0, f
def joined(files):
    """the recordings one after the other, each ringing on into the next: [(file, first sample)], in blocks"""
    at, tail = 0, np.zeros((0, 2), np.float32)
    for i, (f, a) in enumerate([*files, (None, long)]):
        while at < a:  # what rings on, then silence
            n = min(a - at, RATE * 30); b = np.zeros((n, 2), np.float32); k = min(n, len(tail)); b[:k] = tail[:k]; tail = tail[k:]; at += n; yield b
        if f is None: return
        x = read(f)[:long - a]
        if len(tail): m = max(len(x), len(tail)); b = np.zeros((m, 2), np.float32); b[:len(x)] = x; b[:len(tail)] += tail; x = b
        tail = x
def spans(size=RATE * 30): return [(a, min(long, a + size)) for a in range(0, long, size)]
def track(name):
    (out / "work").mkdir(parents=True, exist_ok=True); return np.memmap(out / "work" / name, np.float32, "w+", shape=(long, 2))

long = parts[-1][1] + len(read(parts[-1][0] / "mix.flac"))
ends = [a for _, a in parts[1:]] + [long]
mix = track("mix"); at = 0
for b in joined([(d / "mix.flac", a) for d, a in parts]): mix[at:at + len(b)] = b; at += len(b)
assert at == long
sung = sorted({f.stem for d, _ in stretches for f in (d / "lines").glob("*.flac")})
ids = sorted({f.stem for d, _ in parts for f in d.glob("*.m4a")}); assert not set(ids) & set(sung), set(ids) & set(sung)
def voiced(i): return joined([(d / "lines" / (i + ".flac"), a) for d, a in stretches if (d / "lines" / (i + ".flac")).exists()])

if measure:
    voice = track("voice")
    for i in sung:
        at = 0
        for b in voiced(i):
            if b.any(): voice[at:at + len(b)] += b
            at += len(b)
    w = RATE // 5
    for (d, a), z in zip(parts, ends):
        k = (z - a) // w; rms = lambda x: np.array([np.sqrt(np.mean(np.square(x[a + j * w:a + j * w + w], dtype=np.float64))) for j in range(k)]) + 1e-9
        m, v = rms(mix), rms(voice); on = v > 10 ** (-50 / 20); r = 20 * np.log10(v / m)[on]
        if on.sum() > 9: print(f"{d.name:20} singers sound {on.sum() * .2:6.0f} s, against the orchestra: a quarter below {np.percentile(r, 25):5.1f}, middle {np.median(r):5.1f}, a quarter above {np.percentile(r, 75):5.1f} dB")
        else: print(d.name, "nobody sings")
    sys.exit()

x = np.ravel(np.c_[np.array(ends[:-1]) - RATE // 2, ends[:-1]])
def gained(i):
    at, d = 0, np.array([ALONE.get((p.name, i), SING[p.name]) for p, _ in parts], float); y = np.ravel(np.c_[d[:-1], d[1:]])
    for b in voiced(i):
        yield b * (10 ** (np.interp(np.arange(at, at + len(b)), x, y) / 20)).astype(np.float32)[:, None] if b.any() else b
        at += len(b)
voice = track("voice")
# a Mac takes riT1 (a tenor of the knights' choir) and rit1 (a knight) for one file name: make_data.py renames him too
NAMES = {"riT1": "ritT1", "riT2": "ritT2"}
def sing(i):
    write(gained(i), out / "scene/lines" / (NAMES.get(i, i) + ".m4a"), *AAC)
with ThreadPoolExecutor(2) as pool: list(pool.map(sing, only or sung))
for i in sung:
    at = 0
    for b in gained(i):
        if b.any(): voice[at:at + len(b)] += b
        at += len(b)
# where the orchestra and the singers together would be too loud, the singers give way for a moment; the recording itself is never touched
k = -(-long // N); need = np.ones(k, np.float32)
for a, z in spans():
    m, v = np.array(mix[a:z]), np.array(voice[a:z])
    if np.abs(m).max() > TOP: sys.exit(f"the recording alone is too loud after {a / RATE} s")
    if np.abs(m + v).max() <= TOP: continue
    for i in range(0, z - a, N):
        p, q = m[i:i + N], v[i:i + N]
        if np.abs(p + q).max() > TOP: need[(a + i) // N] = min(1, ((TOP - np.sign(q) * p) / np.maximum(np.abs(q), 1e-9)).min())
low = np.array([need[max(0, i - 10):i + 11].min() for i in range(k)]); low = np.convolve(np.pad(low, 10, "edge"), np.hanning(23)[1:-1] / np.hanning(23).sum(), "valid")
for (d_, a), z in zip(parts, ends):
    n = need[a // N:z // N]; print(d_.name, "the singers give way in", (n < 1).sum() / 100, "s, by", round(-20 * np.log10(n.min()), 1), "dB at most")
peak = 0
def whole():
    global peak
    for a, z in spans():
        b = mix[a:z] + voice[a:z] * np.interp(np.arange(a, z), np.arange(k) * N + N / 2, low).astype(np.float32)[:, None]; peak = max(peak, np.abs(b).max()); yield b
write(whole(), out / "lossless/scene/orchestra.flac", "-c:a", "flac", "-sample_fmt", "s32", "-bits_per_raw_sample", "24"); print("peak", round(20 * np.log10(peak), 2), "dB")
if only: sys.exit()
# the sampled piano is louder than the prelude's, most of all where it is very soft, as at bar 111: so it comes in 16 dB down and rises to 6.5 dB down over 26 seconds
def piano():
    at = 0
    for b in joined([(d / "piano.flac", a) for d, a in stretches]):
        yield b * (10 ** ((-16 + 9.5 * np.clip(np.arange(at, at + len(b)) / RATE / 26, 0, 1)) / 20))[:, None].astype(np.float32); at += len(b)
write(piano(), out / "lossless/scene/piano.flac", "-c:a", "flac", "-sample_fmt", "s16")
with ThreadPoolExecutor(2) as pool: list(pool.map(lambda i: write(joined([(d / (i + ".m4a"), a) for d, a in parts if (d / (i + ".m4a")).exists()]), out / "scene/lines" / (i + ".m4a"), *AAC), ids))
print(len(ids), "players,", len(sung), "singers,", round(long / RATE, 2), "s")
