"""The folder to publish: python3 prototypes/design/surface/build.py OUT_DIR TAPE_DIR
This page plus the viewer, note data and samples of the combined design; TAPE_DIR holds the recording cut into pieces (see README.md)."""
import pathlib, shutil, subprocess, sys
here = pathlib.Path(__file__).resolve().parent; out = pathlib.Path(sys.argv[1]).resolve(); tape = pathlib.Path(sys.argv[2])
subprocess.run([sys.executable, here.parent / 'merged/build_site.py', out], check=True)
for n in ('index.html', 'surface.js', 'tape.js', 'tape-data.js'): shutil.copy(here / n, out)
(out / 'tape').mkdir()
for f in tape.glob('*.mp3'): shutil.copy(f, out / 'tape')
