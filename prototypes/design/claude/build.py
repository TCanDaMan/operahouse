"""Inline the room-audio module and three seats into index.html. Run from the repo root."""
import json,re
src=open('prototypes/parsifal-six-bars/index.html').read()
seats=re.search(r'const SEATS=(\[.*?\]);\n',src).group(1)
h=open('prototypes/design/claude/template.html').read().replace('/*ROOM*/',open('web/room-audio.js').read()).replace('/*SEATS*/',seats)
open('prototypes/design/claude/index.html','w').write(h);print(len(h))
