#!/usr/bin/env python3
"""The app's files for the scenes after the prelude, from bar 111 on, from the Logic recordings and the sampled singers.
  python3 join.py SCENES VOICES OUT
SCENES: study-mode/scenes of the project files (the ones named in clock.json: mix.flac and one file for each player). VOICES: what render.cjs wrote.
Writes OUT/lossless/scene/orchestra.flac (the recording with the singers on top), OUT/lossless/scene/piano.flac and OUT/scene/lines/. tools/encode.sh makes the 320 kbps files on a Mac."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
scenes, voices, out = map(Path, sys.argv[1:4]); RATE = 48000
starts = json.loads((Path(__file__).parent / "clock.json").read_text())["starts"]
parts = [(scenes / name, second) for name, second in starts.items()]
SING = {"act1-p007": -3, "act1-p008": -3, "act1-p022": 3}  # dB for the singers in each recording, by measurement: they then stand 1 to 4 dB above the orchestra in most places
TOP = 10 ** (-.4 / 20)

def read(f): return np.frombuffer(bytearray(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout), np.float32).reshape(-1, 2)
def write(x, f, *how):
    f.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "-", *how, str(f)], input=x.astype(np.float32).tobytes(), check=True)
def joined(name):
    """the recordings one after the other, each ringing on into the next"""
    have = [(read(d / name), round(t * RATE)) for d, t in parts if (d / name).exists()]
    o = np.zeros((long, 2), np.float32)
    for x, a in have: o[a:a + len(x)] += x[:long - a]
    return o
AAC = ["-c:a", "aac", "-b:a", "256k", "-aac_pns", "0", "-aac_tns", "0", "-aac_is", "0", "-movflags", "+faststart"]  # Apple's decoder drops packets of files that use them

long = round(parts[-1][1] * RATE) + len(read(parts[-1][0] / "mix.flac"))
mix, sung = joined("mix.flac"), sorted((voices / "lines").glob("*.flac"))
a = np.array([t for _, t in parts]); d = np.array([SING[p.name] for p, _ in parts], float)
loud = (10 ** (np.interp(np.arange(long) / RATE, np.ravel(np.c_[a[1:] - .5, a[1:]]), np.ravel(np.c_[d[:-1], d[1:]])) / 20)).astype(np.float32)[:, None]
voice = np.zeros_like(mix)
for f in sung:
    x = read(f)[:long]; x = x * loud[:len(x)]; voice[:len(x)] += x; write(x, out / "scene/lines" / (f.stem + ".m4a"), *AAC)
# where the orchestra and the singers together would be too loud, the singers give way for a moment; the recording itself is never touched
n = RATE // 100; k = -(-long // n); need = np.ones(k, np.float32)
if np.abs(mix).max() > TOP: sys.exit("the recordings alone are too loud")
for i in range(k):
    m, v = mix[i * n:(i + 1) * n], voice[i * n:(i + 1) * n]
    if np.abs(m + v).max() > TOP: room = (TOP - np.sign(v) * m) / np.maximum(np.abs(v), 1e-9); need[i] = min(1, room.min())
low = np.array([need[max(0, i - 10):i + 11].min() for i in range(k)]); low = np.convolve(np.pad(low, 10, "edge"), np.hanning(23)[1:-1] / np.hanning(23).sum(), "valid")
print("the singers give way in", (need < 1).sum() / 100, "s, by", round(-20 * np.log10(need.min()), 1), "dB at most")
mix += voice * np.interp(np.arange(long), np.arange(k) * n + n / 2, low).astype(np.float32)[:, None]
print("peak", round(20 * np.log10(np.abs(mix).max()), 2), "dB")
write(mix, out / "lossless/scene/orchestra.flac", "-c:a", "flac", "-sample_fmt", "s32", "-bits_per_raw_sample", "24")
ids = {f.stem for d, _ in parts for f in d.glob("*.m4a")}; assert not ids & {f.stem for f in sung}, ids
for i in sorted(ids): write(joined(i + ".m4a"), out / "scene/lines" / (i + ".m4a"), *AAC)
# the sampled piano is louder than the prelude's, most of all where it is very soft, as at bar 111: so it comes in 16 dB down and rises to 6.5 dB down over 26 seconds
p = read(voices / "piano.flac")[:long]; p *= (10 ** ((-16 + 9.5 * np.clip(np.arange(len(p)) / RATE / 26, 0, 1)) / 20))[:, None].astype(np.float32)
write(p, out / "lossless/scene/piano.flac", "-c:a", "flac", "-sample_fmt", "s16")
print(len(ids), "players,", len(sung), "singers,", round(long / RATE, 2), "s")
