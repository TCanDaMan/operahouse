"""The website's page, without recordings: python3 site/build.py PAGE_DIR OUT (PAGE_DIR is what surface/build.py wrote). Recordings are asked for at /media/."""
import pathlib, re, shutil, sys
from recordings import R, folder
src, out = map(pathlib.Path, sys.argv[1:3]); shutil.rmtree(out, ignore_errors=True); shutil.copytree(src, out, ignore=shutil.ignore_patterns('tape'))
for n in ('tape-data.js', 'surface.js'):
    t = (out / n).read_text()
    if n == 'tape-data.js': t += (pathlib.Path(__file__).parent / 'tapes.js').read_text()
    for k in R: t = t.replace(f"'tape/{k}-'", f"'media/{folder(k)}mix-320/'")
    if n == 'tape-data.js': t = re.sub(r"(clock:ACT1_START_CLOCK,)", r"\1size:80,", t)
    assert "'tape/" not in t, n; (out / n).write_text(t)
print(sum(1 for f in out.rglob('*') if f.is_file()), 'files', sum(f.stat().st_size for f in out.rglob('*') if f.is_file()) // 10**6, 'MB')
