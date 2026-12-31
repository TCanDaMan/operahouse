"""Reads notes*.src in shorthand and writes notes*.txt. "n D" = dotted eighth + sixteenth on the same note(s); "n*6" = six eighths, "n*4/16" = four sixteenths; "a4%c5*6" = the two notes in turn, 32nds, six times (printed as a two-note tremolo)."""
import re,glob
for f in glob.glob('notes*.src'):
    t=open(f).read()
    t=re.sub(r'(\S+)%(\S+?)\*(\d+)',lambda m:' '.join([m[1]+'/32 '+m[2]+'/32']*int(m[3])),t)
    t=re.sub(r'(<[^>]+>|[a-g][b#=]*\d)\*(\d+)(/\w+)?',lambda m:' '.join([m[1]+(m[3] or '/8')]*int(m[2])),t)
    t=re.sub(r'(<[^>]+>|[a-g][b#=]*\d) D(?![a-z])',lambda m:f'{m[1]}/8. {m[1]}/16',t)
    open(f[:-3]+'txt','w').write(t)
