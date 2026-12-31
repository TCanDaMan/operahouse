"""Reads one stretch file (format: METHOD.md). Used by the checker and by the score and sound builders."""
import re
from fractions import Fraction as F
PC=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11); ACC={'##':2,'#':1,'b':-1,'bb':-2,None:0}
PIANO='RLAMBUSIDTG'; UPPER='RUAMDI'; LOWER='LTASBI'
def midi(s):
    m=re.fullmatch(r"([A-G])(##|#|bb|b)?(-?\d)",s.strip("^'()"))
    if not m: raise ValueError('bad note '+s)
    return 12*(int(m[3])+1)+PC[m[1]]+ACC[m[2]]
class Tok:   # one piano entry: bar, beat, length, voice, chords in order (lists of names), mode, tied, rolled, cross (changes staff), st: the staff of every note, 1 upper, 2 lower
    def __init__(s,**k): s.__dict__.update(k)
    def notes(s):   # (onset, length, [(name, tied)])
        n=len(s.ch)
        for i,c in enumerate(s.ch): yield s.q+(s.d/n*i if s.seq else 0),(s.d/n if s.seq else s.d),[(x.strip("^'()"),s.tied and i==0 or x[0]=='^') for x in c]
def load(path):
    at={}; o=dict(T={1:F(4)},K={},W=[],M=[],N={},S=[],V={},P=[],grace=[],bad=[]); bad=o['bad']; same=[]
    for no,l in enumerate(open(path),1):
        l=l.rstrip('\n')
        if not l.strip() or l[0]=='#': continue
        head,_,body=l.partition('|'); h=head.split(); k=h[0]
        if k=='T': a,b=h[2].split('/'); o['T'][int(h[1])]=F(4*int(a),int(b)); o.setdefault('sig',{})[int(h[1])]=h[2]; continue
        if k=='N': o['N'][h[1]]=(midi(h[3]),midi(h[4]),h[2],body.strip()); continue
        if k=='S': o['S'].append(tuple(map(int,h[1:5]))); continue
        if k=='C': same.append(h[1:3]); continue
        if k=='K': o['K'][int(h[1])]=int(h[2]); continue
        if k in 'WM': o[k].append((int(h[1]),F(h[2]),*l.split(None,3 if k=='W' else 4)[3:])); continue
        if k in 'PX': continue
        if k!='V' and not re.fullmatch(f'[{PIANO}]\\d',k): bad.append(f'line {no}: unknown kind {k}'); continue
        for t in body.split():
            g=re.fullmatch(r'([\d./]+)\+g:(.+)',t); m=re.fullmatch(r'([\d./]+)\+([\d./]+)(~\d|%|\*\d+|@\d+)?(!)?:(.+)',t)
            try:
                if g: ns=re.split('[,&]',g[2]); [midi(x) for x in ns]; o['grace'].append((int(h[1] if k!='V' else h[2]),F(g[1]),k if k!='V' else h[1],ns)); continue
                if not m: bad.append(f'line {no}: cannot read {t}'); continue
                q,d=F(m[1]),F(m[2])
                if k=='V':
                    p,_,w=m[5].partition('=')
                    if p!='r': midi(p)
                    o['V'].setdefault(h[1],[]).append((int(h[2]),q,d,p,w)); continue
                mode,b=m[3] or '',m[5]; tied=b.lstrip('/\\')[:1]=='~'; cross=bool(re.search(r'[/\\]',b))
                it=[]; st=[]; w=(k,int(h[1])); at.setdefault(w,1 if k[0] in 'RUMDI' else 2)
                for sep,x in re.findall(r'([,/\\]*)([^,/\\]+)',b.replace('~','')):
                    at[w]=1 if '/' in sep else 2 if '\\' in sep else at[w]      # which staff the voice is on now
                    c=[y for y in x.split('&') if y not in('r','x')]; it.append(c); st.append([1 if y.endswith("'") else at[w] for y in c])   # a rest inside a run keeps its place
                [midi(x) for c in it for x in c]; seq=mode[:1] in('%','*') and bool(mode)
                if mode[:1]=='*': z=int(mode[1:]); it=[it[i%len(it)] for i in range(z)]; st=[st[i%len(st)] for i in range(z)]
                o['P'].append(Tok(b=int(h[1]),q=q,d=d,k=k,mode=mode,seq=seq,ch=it if seq or mode[:1]=='~' else [sum(it,[])],st=st if seq or mode[:1]=='~' else [sum(st,[])],tied=tied,roll=bool(m[4]),cross=cross))
            except ValueError as e: bad.append(f'line {no}: {e}')
    for a,b in same: o['V'][a]=list(o['V'][b])
    o['size']=lambda b:o['T'][max(x for x in o['T'] if x<=b)]
    snap(o); return o
def snap(o):   # a mark typed at 1.33 or 3.8 belongs to the note at 4/3 or 23/6: move it to the nearest note of its voice (or hand) within a tenth of a beat
    on={}
    for p in o['P']:
        for q,d,n in p.notes(): on.setdefault((p.k,p.b),set()).add(q); on.setdefault(('U' if p.k[0] in UPPER else 'L',p.b),set()).add(q)
    for v,ns in o['V'].items():
        for n in ns: on.setdefault((v,n[0]),set()).add(n[1])
    def near(t,b,q):
        for k in [(t,b)]+([('U' if t[0] in UPPER else 'L',b)] if t and t not in o['V'] else []):
            z=on.get(k,())
            if q in z: return q
            c=min(z,key=lambda x:abs(x-q),default=None)
            if c is not None and abs(c-q)<F(1,10): return c
        return q
    for i,(b,q,t,w) in enumerate(o['M']):
        if re.search(r'(?<!\S)(accent|\^|stacc|wedge|tenuto|tr|slur)(?![\w])',w):
            w=re.sub(r'slur (\d+) ([\d./]+)',lambda g:f'slur {g[1]} {near(t,int(g[1]),F(g[2]))}',w); o['M'][i]=(b,near(t,b,q),t,w)
