"""Checks one stretch of the opera, written by hand from the printed vocal score. Changes nothing.
python3 check_stretch.py score/voices/<stretch>.txt            format and rules: METHOD.md
    --loose          older files that have no written rests and no text file of the same name
    --draw           draws one bar in ten for the second reading, and says where each is printed
    --same-letter    also lists notes of the same letter with different accidentals that sound together (G and Gb)
    --fill           writes the missing rests into the file: piano bars or staves with nothing in them. Lists each one; look at the scan that they really are empty
    --against FILE   compares with a second reader's file (only the bars that file holds)
Faults (exit 1): a note outside its bar, overlapping notes, a bar not filled, a bad tie, sung words that differ from the text file.
Looks (listed, not faults): sung notes outside the piano's chord or the line's range, ties with nothing to tie to, bars where a singer has no line."""
import sys,os,json,random,re
from stretch import load,midi,UPPER,LOWER,F
def spans(bs):
    out=[]
    for b in bs:
        if out and out[-1][1]==b-1: out[-1][1]=b
        else: out.append([b,b])
    return ', '.join(f'{a}-{z}' if z>a else str(a) for a,z in out)
def main(path,loose):
    o=load(path); V,N,S,P,size=o['V'],o['N'],o['S'],o['P'],o['size']; bad,look=list(o['bad']),[]
    bars=sorted({p.b for p in P}) or [1]
    if bars!=list(range(bars[0],bars[-1]+1)): bad.append(f'piano bars missing: {spans(sorted(set(range(bars[0],bars[-1]+1))-set(bars)))}')
    snd={}; start={}; x=F(0)
    for b in range(bars[0],bars[-1]+2): start[b]=x; x+=size(b)
    ends=set()
    for p in P:
        if p.q+p.d>size(p.b): bad.append(f'bar {p.b} {p.k}: runs past the bar line')
        for t,l,c in p.notes():
            for n,_ in c: snd.setdefault(p.b,[]).append((t,t+l,midi(n)%12)); ends.add((start[p.b]+t+l,midi(n)))
    for p in P:
        for t,l,c in p.notes():
            for n,tie in c:
                if tie and (start[p.b]+t,midi(n)) not in ends and p.b>bars[0]: look.append(f'bar {p.b} {p.k} beat {float(t)+1:g}: {n} is marked tied, but no {n} ends there')
    for b in bars:
        here=[p for p in P if p.b==b]; both={p.k for p in here if p.cross}      # a voice that changes staff counts for both staves
        for name,ks in(('upper',UPPER),('lower',LOWER)):
            t=F(0)
            for a,z in sorted((p.q,p.q+p.d) for p in here if p.k[0] in ks or p.k in both):
                if a>t: break
                t=max(t,z)
            if t<size(b) and not loose: bad.append(f'bar {b}: {name} staff filled only to beat {float(t)+1:g}; write the rest as r')
        for k in sorted({p.k for p in here}):
            iv=sorted((p.q,p.q+p.d) for p in here if p.k==k)
            for x,y in zip(iv,iv[1:]):
                if y[0]<x[1]: bad.append(f'bar {b} {k}: overlap at beat {float(y[0])+1:g}')
    words={}
    for ln,ns in V.items():
        ns.sort(key=lambda n:n[:2]); last=None; w=''; empty=[]
        for b in range(ns[0][0],ns[-1][0]+1):
            t=F(0); mine=[n for n in ns if n[0]==b]
            if not mine: empty.append(b); continue               # no line for this singer here: silent
            for n in mine:
                if n[1]<t: bad.append(f'{ln} bar {b}: overlap at beat {float(n[1])+1:g}')
                if n[1]>t and not loose: bad.append(f'{ln} bar {b}: gap at beat {float(t)+1:g}; write the rest as r')
                t=n[1]+n[2]
            if t>size(b) or (t<size(b) and not loose): bad.append(f'{ln} bar {b}: {float(t):g} beats, should be {float(size(b)):g}')
        if empty and not loose: look.append(f'{ln}: no line in bars {spans(empty)}, taken as rests')
        prev=None
        for b,q,d,p,s in ns:
            if prev is not None and b>prev+1: last=None
            prev=b
            if p=='r': last=None; continue
            if s=='~' and last!=p: bad.append(f'{ln} bar {b}: tie joins {last} and {p}')
            if not s: bad.append(f'{ln} bar {b}: {p} has no syllable (use _ or ~)')
            last=p; m=midi(p)
            if ln in N and not N[ln][0]<=m<=N[ln][1]: look.append(f'{ln} bar {b} beat {float(q)+1:g}: {p} is outside the range given')
            if any(x<q+d and y>q for x,y,c in snd.get(b,[])) and not any(x<q+d and y>q and c==m%12 for x,y,c in snd[b]): look.append(f'{ln} bar {b} beat {float(q)+1:g}: {p} ({s}) is not in the piano chord')
            if s not in'_~': w+=s[:-1] if s.endswith('-') else s+' '
        words[ln]=w.strip()
        ps=sorted(midi(n[3]) for n in ns if n[3]!='r'); kind=' '.join(map(str,N[ln][2:])).lower() if ln in N else ''; mid=ps[len(ps)//2] if ps else 0
        kind=next((k for w,k in(('tenor','tenor'),('treble8','tenor'),('barit','bass'),('bass','bass'),('mezzo','mezzo'),('alt','alto'),('sopr','soprano')) if w in kind),'')
        lo,hi=dict(bass=(45,60),tenor=(50,65),alto=(55,72),mezzo=(57,76),soprano=(60,79)).get(kind,(0,127))
        if len(ps)>7 and not lo<=mid<=hi and f'# octave checked: {ln}' not in open(path).read(): bad.append(f'{ln}: middle note {mid} (MIDI) is unusual for a {kind}; is the line typed an octave off?')
    ev=[(start[p.b]+t,start[p.b]+t+l,n.strip("^'()"),p.k) for p in P for t,l,c in p.notes() for n,_ in c]+[(start[b]+q,start[b]+q+d,p,ln) for ln in V for b,q,d,p,_ in V[ln] if p!='r' and b in start]; seen=set()
    if '--same-letter' in sys.argv:      # G and G flat at once: sometimes meant, often a missed or a wrong accidental
        ev.sort(key=lambda e:e[0])
        for i,(x,y,n,k) in enumerate(ev):
            for x2,y2,n2,k2 in ev[i+1:]:
                if x2>=y: break
                if n[0]==n2[0] and n.rstrip('0123456789')!=n2.rstrip('0123456789'):
                    b=max(c for c in start if start[c]<=x2); key=(b,*sorted((n,n2)))
                    if key not in seen: seen.add(key); look.append(f'bar {b} beat {float(x2-start[b])+1:g}: {n} ({k}) and {n2} ({k2}) sound together'+(' and start together' if x==x2 else ''))
    on={}                                  # signs on single notes and ends of slurs must fall on a note
    for x,y,n,k in ev:
        for t in {k,'U' if k[0] in UPPER else '','L' if k[0] in LOWER else ''} if k not in V else {k}: on.setdefault(t,set()).add(x)
    for b,q,t,w in o['M']:
        z=[(b,q)] if re.search(r'(?<!\S)(accent|\^|stacc|wedge|tenuto|tr)(?![\w])',w) else []
        g=re.search(r'slur (\d+) ([\d./]+)',w)
        if g: z+=[(b,q),(int(g[1]),F(g[2]))]
        hand=on.get(t,set()) if t in V or not t else on.get(t,set())|on.get('U' if t[0] in UPPER else 'L',set())      # a slur may end in another voice of the same hand
        for b1,q1 in z:
            if b1 in start and start[b1]+q1 not in hand: look.append(f'bar {b1} beat {float(q1)+1:g}: no note starts here for "{w}" on {t}')
    tx=path[:-4]+'.json'
    if not loose:
        if not os.path.exists(tx): bad.append('no text file '+os.path.basename(tx))
        else:
            said={}
            for s in json.load(open(tx))['statements']:
                for ln in s['lines']: said[ln]=(said.get(ln,'')+' '+s['german']).strip()
            for ln in words:
                if words[ln]!=said.get(ln): bad.append(f'{ln}: words differ\n   score: {words[ln]}\n   text:  {said.get(ln)}')
    if S:
        if S[0][2]!=bars[0] or S[-1][3]!=bars[-1] or any(y[2]!=x[3]+1 for x,y in zip(S,S[1:])): bad.append('the S lines do not cover the bars without a break')
        count={int(a):int(b) for a,b in (l.split()[:2] for l in open(os.path.join(os.path.dirname(path) or '.','lines-per-page.txt')) if l.strip() and l[0]!='#')}
        for pg in sorted({x[0] for x in S}):          # a whole line of music is easily skipped: compare with the count made on the scan
            sy=sorted(x[1] for x in S if x[0]==pg)
            if sy!=list(range(sy[0],sy[-1]+1)): bad.append(f'page {pg}: lines of music {sy}, one is missing')
            if pg not in count: look.append(f'page {pg}: count its lines of music on the scan and add it to lines-per-page.txt')
            elif sy[-1]!=count[pg] and pg!=S[-1][0] or sy[0]!=1 and pg!=S[0][0] or sy[-1]>count[pg]: bad.append(f'page {pg}: typed lines {sy[0]}-{sy[-1]}, the page has {count[pg]}')
    elif not loose: bad.append('no S lines (page, system, first bar, last bar)')
    print(f'{os.path.basename(path)}: bars {bars[0]}-{bars[-1]}, {len(P)} piano entries, '+', '.join(f'{k} {sum(n[3]!="r" for n in v)} notes' for k,v in V.items()))
    if '--ties' in sys.argv: look+=ties(o,start)
    for x in look: print('  look:',x)
    for x in bad: print('  FAULT:',x)
    print('faults:',len(bad),' to look at again on the scan:',len(look)); return bool(bad)
def ties(o,start):
    """notes struck again at the very moment the same note ends, over a bar line or on a beat, with nothing in the file that says so: often a tie was missed.
    Left out: runs, repeated chords, notes with a dot, wedge, dash or accent, chords where the typist already marked single notes, and places where the same note is repeated evenly."""
    end={}; out=[]
    sign={(b,q) for b,q,t,w in o['M'] if re.search(r'(?<!\S)(accent|\^|stacc|wedge|tenuto|sf|sfz|fp|sfp)',w)}
    L=sorted((p for p in o['P'] if not p.seq and p.mode[:1]!='~'),key=lambda p:(p.b,p.q))
    for p in L: end.setdefault((start[p.b]+p.q+p.d,o_side(p)),[]).append(p)
    for p in L:
        ns=p.ch[0]
        if p.mode or p.tied or not ns or p.q.denominator>2 or any(x[0]=='^' for x in ns) or (p.b,p.q) in sign: continue
        for z in end.get((start[p.b]+p.q,o_side(p)),[]):
            if z.mode or z.k!=p.k: continue
            same=[x.strip("^'()") for x in ns if midi(x) in {midi(y) for y in z.ch[0]}]
            if not same or z.d==p.d and p.d<=1 and z.b==p.b: continue
            if len(same)<len(ns) and len(same)<len(z.ch[0]) and z.b==p.b: continue
            out.append(f'bar {p.b} beat {float(p.q)+1:g} {p.k}: {",".join(same)} struck again as the same note ends ({z.k}, {"over the bar line" if z.b!=p.b else "in the bar"}); is there a tie?'); break
    return out
def o_side(p): return p.k[0] in UPPER
def draw(path):
    o=load(path); bars=sorted({p.b for p in o['P']}); pick=sorted(random.sample(bars,-(-len(bars)//10)))
    for b in pick:
        pg,sy,a,z=next(s for s in o['S'] if s[2]<=b<=s[3]); print(f'bar {b}: page {pg}, system {sy}, bar {b-a+1} of {z-a+1}')
def heard(o,b):
    """what sounds in a bar: singers with words, and per staff every (onset, length, pitch); voice letters are ignored"""
    out={('sung',ln):sorted((q,d,midi(p),s) for bb,q,d,p,s in ns if bb==b and p!='r') for ln,ns in o['V'].items()}
    pi=set()
    for p in o['P']:
        if p.b==b:
            for t,l,c in p.notes(): pi|={(t,l,midi(n),p.mode[:1] if p.mode[:1] in '~@' else '') for n,_ in c}
    out['piano']=sorted(pi); out['small notes']=sorted((q,*map(midi,ns)) for bb,q,_,ns in o['grace'] if bb==b)
    return {k:v for k,v in out.items() if v}
def fill(path):
    o=load(path); L=open(path).read().split('\n'); last=max([z for *_,z in o['S']]+[p.b for p in o['P']]); at={}; done=[]
    for i,l in enumerate(L):
        h=l.partition('|')[0].split()
        if '|' in l and h and h[0]!='N' and not l.startswith('#'): at[int(h[-1])]=i
        elif h and h[0]=='S': at.setdefault(int(h[3])-1,i)
    for b in range(last,0,-1):
        here=[p for p in o['P'] if p.b==b]; z=o['size'](b)
        new=[f'{k} {b} | 0+{z}:r' for k,ks in(('R1',UPPER),('L1',LOWER)) if not any(p.k[0] in ks or p.cross for p in here)]
        if new: i=at.get(b,at.get(max([x for x in at if x<b],default=0),len(L)-1)); L[i+1:i+1]=new; done+=new
    open(path,'w').write('\n'.join(L)); print('\n'.join(done[::-1]) or 'nothing to fill'); print(f'{len(done)} rests written. Check each on the scan.')
def against(a,b):
    A,B=load(a),load(b); bars=sorted({p.b for p in B['P']}|{n[0] for v in B['V'].values() for n in v}); differ=0
    for x in B['bad']: print('  FAULT in the second file:',x)
    for x in bars:
        h,g=heard(A,x),heard(B,x); d=[(k,[i for i in h.get(k,[]) if i not in g.get(k,[])],[i for i in g.get(k,[]) if i not in h.get(k,[])]) for k in sorted(set(h)|set(g),key=str)]
        d=[y for y in d if y[1] or y[2]]; differ+=bool(d); f=lambda L:'; '.join(' '.join(str(z) if not isinstance(z,F) else f'{float(z):g}' for z in i) for i in L) or '-'
        print(f'bar {x}:','same' if not d else '')
        for k,p,q in d: print(f'   {k}\n      first reader only:  {f(p)}\n      second reader only: {f(q)}')
    print(f'{len(bars)} bars compared, {differ} differ (beat from 0, length, MIDI pitch). Look at each difference on the scan: either reader may be wrong.')
if __name__=='__main__':
    a=sys.argv
    if '--draw' in a: draw(a[1])
    elif '--fill' in a: fill(a[1])
    elif '--against' in a: against(a[1],a[a.index('--against')+1])
    else: sys.exit(main(a[1],'--loose' in a))
