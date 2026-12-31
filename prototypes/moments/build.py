#!/usr/bin/env python3
"""python3 build.py OUT_DIR TINY_ORCHESTRA_PACKAGE: puts the folder to publish together.
The package is npm tiny-orchestra 0.2.0 (CC0), unpacked: `npm pack tiny-orchestra@0.2.0 && tar xf *.tgz`."""
import base64, json, pathlib, shutil, sys
here, out, pkg = pathlib.Path(__file__).parent, pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
(out / 'audio/samples').mkdir(parents=True, exist_ok=True)
for f in ('index.html', 'scenes.js', 'story.js', 'words.js', 'page.js', 'moments.json'): shutil.copy(here / f, out / f)
for f in (pkg / 'dist').glob('*.js'):
    if f.name not in ('node.js', 'midi.js', 'wav.js') or f.name in (pkg / 'dist/index.js').read_text(): shutil.copy(f, out / 'audio' / f.name)
used = {'timpaniRoll'}  # the timpani ask for it
for e in json.load(open(here / 'moments.json')):
    if 'tune' in e: used |= {e['tune']['by']} | {u['by'] for u in e['tune'].get('under', [])}
shutil.copy(pkg / 'samples/manifest.json', out / 'audio/samples/manifest.json')
# one file for each instrument, so the page stays far below the limit of 256 files; page.js unpacks them
for u in sorted(used): (out / f'audio/samples/{u}.json').write_text(json.dumps({f.name: base64.b64encode(f.read_bytes()).decode() for f in sorted((pkg / 'samples' / u).glob('*.mp3'))}))
print(len([f for f in out.rglob('*') if f.is_file()]), 'files')
