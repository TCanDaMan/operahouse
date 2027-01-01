#!/usr/bin/env python3
"""The app's files for bars 111 to 393, from the Logic recordings and the sampled singers.
  python3 join.py SCENES VOICES OUT
SCENES: study-mode/scenes of the project files (act1-p007 and act1-p008: mix.flac and one file for each player). VOICES: what render.cjs wrote.
Writes OUT/lossless/scene/orchestra.flac (the recording with the singers on top), OUT/lossless/scene/piano.flac and OUT/scene/lines/. tools/encode.sh makes the 320 kbps files on a Mac."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
scenes, voices, out = map(Path, sys.argv[1:4]); RATE = 48000
clock = json.loads((Path(__file__).parent / "clock.json").read_text())
second = next(s for q, s in clock if q == 12)  # act1-p008 begins three bars in
parts = [(scenes / "act1-p007", 0.0), (scenes / "act1-p008", second)]
SING = 10 ** (-3 / 20)  # the singers then stand 1 to 4 dB above the orchestra in most places

def read(f): return np.frombuffer(bytearray(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout), np.float32).reshape(-1, 2)
def write(x, f, *how):
    f.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "2", "-i", "-", *how, str(f)], input=x.astype(np.float32).tobytes(), check=True)
def joined(name):
    """the two recordings one after the other, the first ringing on into the second"""
    have = [(read(d / name), round(t * RATE)) for d, t in parts if (d / name).exists()]
    o = np.zeros((long, 2), np.float32)
    for x, a in have: o[a:a + len(x)] += x[:long - a]
    return o
AAC = ["-c:a", "aac", "-b:a", "256k", "-aac_pns", "0", "-aac_tns", "0", "-aac_is", "0", "-movflags", "+faststart"]  # Apple's decoder drops packets of files that use them

long = round(second * RATE) + len(read(parts[1][0] / "mix.flac"))
mix, sung = joined("mix.flac"), sorted((voices / "lines").glob("*.flac"))
for f in sung:
    x = read(f)[:long] * SING; mix[:len(x)] += x; write(x, out / "scene/lines" / (f.stem + ".m4a"), *AAC)
peak = np.abs(mix).max(); print("peak", round(20 * np.log10(peak), 2), "dB")
if peak > 10 ** (-.3 / 20): sys.exit("too loud: bring the singers down")
write(mix, out / "lossless/scene/orchestra.flac", "-c:a", "flac", "-sample_fmt", "s32", "-bits_per_raw_sample", "24")
ids = {f.stem for d, _ in parts for f in d.glob("*.m4a")}; assert not ids & {f.stem for f in sung}, ids
for i in sorted(ids): write(joined(i + ".m4a"), out / "scene/lines" / (i + ".m4a"), *AAC)
# the sampled piano is louder than the prelude's, most of all where it is very soft, as at bar 111: so it comes in 16 dB down and rises to 6.5 dB down over 26 seconds
p = read(voices / "piano.flac")[:long]; p *= (10 ** ((-16 + 9.5 * np.clip(np.arange(len(p)) / RATE / 26, 0, 1)) / 20))[:, None].astype(np.float32)
write(p, out / "lossless/scene/piano.flac", "-c:a", "flac", "-sample_fmt", "s16")
print(len(ids), "players,", len(sung), "singers,", round(long / RATE, 2), "s")
