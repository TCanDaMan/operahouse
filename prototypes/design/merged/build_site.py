"""The folder to publish: python3 prototypes/design/merged/build_site.py OUT_DIR TAPE_DIR
Page files from here; note data, sound module and samples from the Study thread's commit below."""
import io, pathlib, shutil, subprocess, sys, tarfile, tempfile
STUDY = '69e3225'
here = pathlib.Path(__file__).resolve().parent; out = pathlib.Path(sys.argv[1]).resolve()
shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
for n in ('index.html', 'art.js', 'score-data.js', 'about.js', 'full.js', 'stage.js', 'sky.js', 'engraving.json', 'choir.js', 'grail-data.js', 'engraving-grail.json', 'garden-data.js', 'garden.js', 'engraving-garden.json'): shutil.copy(here / n, out)
for n in ('tape.js', 'tape-data.js'): shutil.copy(here.parent / 'surface' / n, out)
(out / 'tape').mkdir()
for f in pathlib.Path(sys.argv[2]).glob('piano-*.mp3'): shutil.copy(f, out / 'tape')
with tempfile.TemporaryDirectory() as t:
    tar = subprocess.run(['git', 'archive', STUDY, 'prototypes/study-mode'], cwd=here.parents[2], check=True, capture_output=True).stdout
    tarfile.open(fileobj=io.BytesIO(tar)).extractall(t, filter='data')
    p = pathlib.Path(t) / 'prototypes/study-mode/player'
    subprocess.run([sys.executable, p / 'pack.py'], check=True)
    s = out / 'sound'; s.mkdir()
    shutil.copy(p / 'dist/sound.js', s)
    for d in ('vendor', 'samples'): shutil.copytree(p / 'dist' / d, s / d)
