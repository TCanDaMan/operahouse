"""The folder to publish: python3 prototypes/design/surface/build.py OUT_DIR TAPE_DIR ACT_DIR
This page plus the viewer, note data and samples of the combined design; TAPE_DIR holds the recording cut into pieces (see README.md), ACT_DIR what acts/refresh.sh wrote (out)."""
import base64, json, pathlib, shutil, subprocess, sys
here = pathlib.Path(__file__).resolve().parent; out = pathlib.Path(sys.argv[1]).resolve(); tape = pathlib.Path(sys.argv[2])
subprocess.run([sys.executable, here.parent / 'merged/build_site.py', out, tape], check=True)
for n in ('index.html', 'surface.js', 'front.js', 'act.js', 'tape.js', 'tape-data.js', 'where.js', 'glossary.js', 'gloss.js', 'chords-data.js', 'chords.js'): shutil.copy(here / n, out)
for f in tape.glob('*.mp3'): shutil.copy(f, out / 'tape')
for a in pathlib.Path(sys.argv[3]).iterdir(): shutil.copytree(a, out / a.name); subprocess.run(['node', here / 'acts/reach.cjs', out / a.name], check=True)
# Ten piano notes, five seconds each, so that the first tap is not kept waiting for the whole piano (7 MB). act.js uses them until it has come.
S = out / 'sound/samples'; m = json.loads((S / 'manifest.json').read_text()); full = m['instruments']['piano']; notes = json.loads((S / 'piano.json').read_text()); pack = []; keep = []
for i in (1, 4, 7, 10, 12, 14, 16, 18, 21, 25):
    mp3 = subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-t', '5', '-af', 'afade=t=out:st=3.6:d=1.4', '-b:a', '96k', '-f', 'mp3', '-'], input=base64.b64decode(notes[i]), capture_output=True, check=True).stdout
    keep.append({**full['samples'][i], 'file': f'pianoFirst.json#{len(pack)}'}); pack.append(base64.b64encode(mp3).decode())
m['instruments'].update(json.loads((here / 'samples/manifest.json').read_text())); [shutil.copy(here / f'samples/{n}.json', S) for n in ('harp', 'snareRoll', 'thunder')]  # the harp and the side drum, from the same free collection (tiny-orchestra 0.2.0, CC0); the thunder machine is by Astra (samples/thunder_astra.py)
m['instruments']['pianoFirst'] = {**full, 'samples': keep}; (S / 'pianoFirst.json').write_text(json.dumps(pack)); (S / 'manifest.json').write_text(json.dumps(m))
o = out / 'sound/vendor/orchestra.js'; t = o.read_text(); a = 'async function get(url, signal) { '; assert t.count(a) == 1
o.write_text(t.replace(a, a + "const e = globalThis.EARLY?.get(new URL(url, document.baseURI).href); if (e) { EARLY.delete(new URL(url, document.baseURI).href); const r = await e.catch(() => null); if (r?.ok) return r; } "))
