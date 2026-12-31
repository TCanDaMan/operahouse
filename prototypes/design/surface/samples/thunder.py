"""The thunder machine: a rumble made from filtered noise, ours, with nothing recorded. python3 thunder.py writes thunder.json; the manifest entry is in manifest.json."""
import base64, json, pathlib, subprocess, numpy as np
R = 32000; r = np.random.default_rng(1882); n = 9 * R
def band(lo, hi, slope):
    f = np.fft.rfftfreq(n, 1 / R); s = np.fft.rfft(r.standard_normal(n)); g = np.where((f > lo) & (f < hi), (np.maximum(f, lo) / lo) ** -slope, 0); return np.fft.irfft(s * g, n)
def slow(rate, depth):  # rolls that come and go
    f = np.fft.rfftfreq(n, 1 / R); x = np.fft.irfft(np.where((f > 0) & (f < rate), 1, 0) * np.fft.rfft(r.standard_normal(n)), n); x /= x.std(); return np.exp(depth * np.clip(x, -2, 2))
unit = lambda x: x / x.std()
y = unit(unit(band(38, 420, 1.1)) * slow(1.6, .45) + .28 * unit(band(300, 2600, 1.5)) * slow(5, .7)); y = np.tanh(y * .8)
a, b, c = 1 * R, 7 * R, R // 2; t = np.linspace(0, np.pi / 2, c); y[b - c:b] = y[b - c:b] * np.cos(t) + y[a - c:a] * np.sin(t); y = y[:b + R // 2]  # the end of the loop flows into its beginning
y[b:] = y[a:a + R // 2]; y[:R // 4] *= np.linspace(0, 1, R // 4) ** 2; y *= .5 / abs(y).max()
mp3 = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(R), '-ac', '1', '-i', '-', '-b:a', '96k', '-f', 'mp3', '-'], input=y.astype('<f4').tobytes(), capture_output=True, check=True).stdout
(pathlib.Path(__file__).parent / 'thunder.json').write_text(json.dumps([base64.b64encode(mp3).decode()]))
