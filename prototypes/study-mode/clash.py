# clash.py: piano notes that no player has while the orchestra plays the note a half step beside them, in every stretch that has an orchestra file
import json,glob,re,os
N='C C# D Eb E F F# G Ab A Bb B'.split();tot=0
for f in sorted(glob.glob('data/orchestra-*.json')):
    s=f[15:-5];vf='data/parsifal-grail-voices.json' if 'grail' in s else f'data/parsifal-{s}.json'
    v=json.load(open(vf));O={}
    for a in json.load(open(f))['notes']:O.setdefault(a['bar'],[]).append((a['beat'],a['beat']+a['len'],a['midi']))
    P={}
    for l in v['lines']:
        if l.get('kind')=='voice':continue
        for a in l['notes']:P.setdefault(a['bar'],[]).append((a['beat'],a['beat']+a['len'],a['midi'],a['pitch'],l['id']))
    out=[]
    for b in sorted(P):
        if b not in O:continue
        for x in P[b]:
            if x[1]-x[0]<.24:continue
            o={y[2]%12 for y in O[b] if y[0]<x[1]-.02 and y[1]>x[0]+.02}
            # orchestra has to be sounding, note missing for the whole length
            if not o or x[2]%12 in o:continue
            p={y[2]%12 for y in P[b] if y[0]<x[1]-.02 and y[1]>x[0]+.02}
            c=[d for d in(-1,1) if (x[2]+d)%12 in o-p]
            if c:out.append(f"{b}:{x[0]:.2f} {x[4]} {x[3]}>{'/'.join(N[(x[2]+d)%12] for d in c)}")
    tot+=len(out);print(s,len(out),'; '.join(out))
print(tot)
