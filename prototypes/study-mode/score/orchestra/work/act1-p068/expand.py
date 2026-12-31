"""Reads notes*.src in shorthand and writes notes*.txt. "n D" = dotted eighth + sixteenth on the same note(s)."""
import re,glob
for f in glob.glob('notes*.src'):
    t=open(f).read()
    t=re.sub(r'(<[^>]+>|[a-g][b#=]*\d) D(?![a-z])',lambda m:f'{m[1]}/8. {m[1]}/16',t)
    open(f[:-3]+'txt','w').write(t)
