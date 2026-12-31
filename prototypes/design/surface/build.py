"""The folder to publish: python3 prototypes/design/surface/build.py OUT_DIR TAPE_DIR ACT_DIR
This page plus the viewer, note data and samples of the combined design; TAPE_DIR holds the recording cut into pieces (see README.md), ACT_DIR what acts/refresh.sh wrote (out)."""
import pathlib, shutil, subprocess, sys
here = pathlib.Path(__file__).resolve().parent; out = pathlib.Path(sys.argv[1]).resolve(); tape = pathlib.Path(sys.argv[2])
subprocess.run([sys.executable, here.parent / 'merged/build_site.py', out, tape], check=True)
for n in ('index.html', 'surface.js', 'act.js', 'tape.js', 'tape-data.js'): shutil.copy(here / n, out)
for f in tape.glob('*.mp3'): shutil.copy(f, out / 'tape')
for a in pathlib.Path(sys.argv[3]).iterdir(): shutil.copytree(a, out / a.name)
