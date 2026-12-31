"""Full orchestra of one stretch: python3 orchestra.py act3-p229 [--diff]
Reads score/orchestra/<stretch>.txt (prelude format, see parse.py), checks sums and ties, and compares
every moment with the voice and piano version, score/voices/<stretch>.txt.
--diff lists each difference; --json writes data/orchestra-<stretch>.json."""
import sys, json, os, re
from fractions import Fraction as F
import parse, stretch
HERE=parse.HERE; name=sys.argv[1]
parse.FILES=[f'{HERE}/score/orchestra/{name}.txt']; parse.MARKFILE=f'{HERE}/score/orchestra/{name}-marks.txt'
bars,cells,ns,mk=parse.notes()
M=parse.marks(bars,cells) if os.path.exists(parse.MARKFILE) else {}
at={}
for n in ns: at.setdefault((n['part'],n['bar'],n['beat'],n['midi']),n)
for n in ns:
    if n['tie']:
        b,e=n['bar'],n['beat']+n['len']
        if e>=bars[b]['beats']: b,e=b+1,F(0)
        if b in bars and (n['part'],b,e,n['midi']) not in at: parse.problems.append(f"bar {n['bar']} {n['part']}{n['div']}: tie from {n['written']} goes nowhere")
PLAYER=re.compile(r'(fl|ob|cl|bn|tp|tb)[1-3]|hn[1-4]|tb4|vn[12]|(stb|bell|timp|hp)[12]?|eh|bcl|cbn|tu|stp|drum|thunder|va|vc|cb')
for p in sorted({n['part'] for n in ns}): # a name the viewer does not know stays silent there
    if not PLAYER.fullmatch(p): parse.problems.append(f'{p} is not one of our player names (two players: "vn1 vn2"; a really new player: add it to PLAYER in orchestra.py and tell the viewer thread)')
print(len(ns),'notes',len(bars),'bars',len({n['part'] for n in ns}),'parts',{k:len(v) for k,v in M.items()})
print('PROBLEMS',len(parse.problems)); print('\n'.join(parse.problems))
print('CHOICES',len(parse.choices))
for c in parse.choices: print(' ',c[0],c[1],c[2] if isinstance(c[2],str) else '')
if '--json' in sys.argv:
    f=lambda o:float(o)
    json.dump(dict(stretch=name,notes=ns,marks=mk,slurs=M),open(f'{HERE}/data/orchestra-{name}.json','w'),default=f,separators=(',',':'))
def diff():
    """the bar cut into 12ths of a beat: pitch classes only one of the two has, and piano notes the orchestra has only in another octave"""
    o=stretch.load(f'{HERE}/score/voices/{name}.txt'); NM='C C# D Eb E F F# G G# A Bb B'.split(); rows=[]; same=tot=0
    for b in sorted(bars):
        k=int(bars[b]['beats']*12); P=[set() for _ in range(k)]; O=[set() for _ in range(k)]; who=[{} for _ in range(k)]
        for t in o['P']:
            if t.b!=b: continue
            if t.mode[:1]=='~': ev=[(t.q,t.d,[(x.strip("^'()"),0) for c in t.ch for x in c])]
            else: ev=t.notes()
            for q,d,c in ev:
                for i in range(round(q*12),min(k,round((q+d)*12))): P[i]|={stretch.midi(x) for x,_ in c}
        for n in ns:
            if n['bar']==b:
                for i in range(round(n['beat']*12),min(k,round((n['beat']+n['len'])*12))): O[i].add(n['midi']); who[i].setdefault(n['midi']%12,set()).add(n['part']+n['div'])
        out={}
        for i in range(k):
            p,q={x%12 for x in P[i]},{x%12 for x in O[i]}; tot+=1; same+=p==q
            for x in p-q: out.setdefault(('piano only',NM[x],''),[]).append(i)
            for x in q-p: out.setdefault(('orchestra only',NM[x],' '.join(sorted(who[i][x]))),[]).append(i)
        for (w,x,z),l in sorted(out.items()):
            if len(l)>=4: rows.append(f'bar {b} {w} {x} {z} beats '+','.join(f'{l[j]/12+1:.4g}' for j in range(len(l)) if j==0 or l[j]!=l[j-1]+1)+f' ({len(l)/12:.3g})')
    print(f'same pitch classes in {same} of {tot} moments ({100*same//tot}%)'); print('\n'.join(rows))
if '--diff' in sys.argv: diff()
