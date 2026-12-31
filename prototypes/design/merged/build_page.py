"""One self-contained page for sharing: python3 prototypes/design/merged/build_page.py OUT.html"""
import pathlib, sys
d = pathlib.Path(__file__).parent; h = (d / 'index.html').read_text()
for n in ('score-data.js', 'full.js'):
    t = f'<script src="{n}"></script>'; assert h.count(t) == 1
    h = h.replace(t, '<script>' + (d / n).read_text() + '</script>')
pathlib.Path(sys.argv[1]).write_text(h)
