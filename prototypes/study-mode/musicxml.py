"""score/*.txt -> musicxml/parsifal-prelude.musicxml, for Sibelius, Dorico, MuseScore.  python3 musicxml.py

Two files: the first keeps the print's triplets inside 6/4-against-4/4 bars; the
-musescore one writes those bars as 9 in the time of 4, since MuseScore cannot
read one tuplet inside another, and writes the E-crook horn and trumpet bars
for F instruments, since it ignores a change of transposition. They sound the same.

Written pitch with <transpose>, so transposing instruments look as printed.
Editorial, not from the print: beams, where a hairpin ends when no
dynamic follows it, and the tempo numbers used for playback.
"""
import os
from fractions import Fraction as F
from lxml import etree as E
import parse
from parse import HERE, DYN, STEP
import build
bars,cells,mk,NAMES,t0,tempo=build.bars,build.cells,build.mk,build.NAMES,build.t0,build.tempo
DIV=288
TYPE={'1':'whole','2':'half','4':'quarter','8':'eighth','16':'16th','32':'32nd'}
GROUPS=[('Woodwinds','fl1','cbn'),('Brass','hn1','tu'),('Strings','vn1','cb')]
SHORT=dict(fl='Fl.',ob='Ob.',eh='E.H.',cl='Cl.',bn='Bn.',cbn='Cbn.',hn='Hn.',tp='Tpt.',tb='Tbn.',tu='Tba.',timp='Timp.',vn='Vln.',va='Vla.',vc='Vc.',cb='Cb.')
def sub(p,tag,text=None,**a):
    e=E.SubElement(p,tag,{k.replace('_','-'):str(v) for k,v in a.items()})
    if text is not None: e.text=str(text)
    return e
has=lambda ev:any(e[0]=='n' for e in ev)
def voices(p,b):
    """[(halves whose marks belong here, cell)], top voice first"""
    c={h:cells[p,h,b] for h in('','a','b') if (p,h,b) in cells}; live=[h for h in c if has(c[h][0])]
    if not live: return []
    return [(h,c[h]) for h in live]
def clefs(p):
    """printed clef changes: (clef at the start of each bar, changes inside a bar)"""
    cur=build.CLEF.get(parse.fam(p),'bass'); at={}; mid={}
    ch=[c for c in build.MARKS['clefs'] if c['part']==p]
    for b in sorted(bars):
        for c in ch:
            if c['bar']==b and c['beat']==0: cur=c['clef']
        at[b]=cur
        for c in ch:
            if c['bar']==b and c['beat']>0: mid.setdefault(b,[]).append((c['beat'],c['clef'])); cur=c['clef']
    return at,mid
def slurs(p):
    """{(bar, div, beat): [(type, number)]}; a number is reused once its slur has ended"""
    ev=[]
    for i,s in enumerate(s for s in build.MARKS['slurs'] if s['part']==p):
        ev+=[(t0[s['toBar']]+s['toBeat'],0,i,(s['toBar'],s['toDiv'],s['toBeat'])),(t0[s['bar']]+s['beat'],1,i,(s['bar'],s['div'],s['beat']))]
    # the lower half of a divided line has its own numbers, as voices are written one after the other
    num={}; busy={}; out={}
    for t,start,i,k in sorted(ev):
        if start: num[i]=next(n for n in((4,5,6) if k[1]=='b' else (1,2,3)) if busy.get(n,-1)<t); busy[num[i]]=float('inf')
        else: busy[num[i]]=t
        out.setdefault(k,[]).append(('start' if start else 'stop',num[i]))
    return out
EQ={'3q':('half',1),'2q':('half',0),'h.':('half',1),'h':('half',0)}   # "3 quarters = 2 quarters" in the print
def clef(m,name): c=sub(m,'clef'); sub(c,'sign',CLEFS[name][0]); sub(c,'line',CLEFS[name][1])
def tempo_words(m,t):
    if t['text']: sub(sub(sub(m,'direction',placement='above'),'direction-type'),'words',t['text'],font_weight='bold')
    if t['equal']:
        q=sub(sub(sub(m,'direction',placement='above'),'direction-type'),'metronome',parentheses='yes')
        for e in t['equal']:
            sub(q,'beat-unit',EQ[e][0])
            if EQ[e][1]: sub(q,'beat-unit-dot')
CLEFS=dict(treble=('G',2),bass=('F',4),alto=('C',3),tenor=('C',4))
def hairpins(p,h):
    """marks of this half, with an end for every hairpin: [(time, kind)]"""
    ms=sorted([(t0[m['bar']]+m['beat'],m['mark']) for m in mk if m['part']==p and m['div']==h],key=lambda x:x[0]); out=[]
    total=t0[max(bars)]+bars[max(bars)]['beats']
    for i,(t,m) in enumerate(ms):
        out.append((t,m))
        if m in'<>':
            nx=next((x for x,_ in ms[i+1:] if x>t),total); b=max(b for b in bars if t0[b]<=t)
            out.append((min(nx,t0[b]+bars[b]['beats']) if nx>t0[b]+2*bars[b]['beats'] else nx,'stop'))
    return sorted(out,key=lambda x:(x[0],x[1]!='stop'))
def direction(m,kind,num,voice):
    d=sub(m,'direction',placement='below' if kind in DYN or kind in('<','>','stop') else 'above'); t=sub(d,'direction-type')
    if kind in DYN: sub(sub(t,'dynamics'),kind)
    elif kind in('<','>','stop'): sub(t,'wedge',type={'<':'crescendo','>':'diminuendo','stop':'stop'}[kind],number=num)
    else: sub(t,'words',kind)
    sub(d,'voice',voice)
def groups(ev,sc,L):
    """per event: (inner triplet start/stop, outer start/stop), plus beams"""
    n=len(ev); tup=[[None,None] for _ in ev]; beam=[[] for _ in ev]
    run=None
    for i,e in enumerate(ev):
        if e[3].endswith('t'):
            if run is None: run=i; at=e[1]; tup[i][0]='start'
            if (e[1]+e[2]-at)%F(1,2)==0:
                tup[i][0]='both' if run==i else 'stop'; run=None
        else: run=None
    if sc!=1:
        run=None
        for i,e in enumerate(ev):
            if run is None: run=i; tup[i][1]='start'
            if (e[1]+e[2])%3==0: tup[i][1]='both' if run==i else 'stop'; run=None
    lv=lambda e:{'8':1,'16':2,'32':3}.get(e[3].rstrip('t.'),0) if e[0]=='n' else 0
    i=0
    while i<n:
        j=i
        while j+1<n and lv(ev[i]) and lv(ev[j+1]) and ev[j+1][1]//1==ev[i][1]//1: j+=1
        if j>i:
            for k in range(i,j+1):
                for q in range(1,lv(ev[k])+1):
                    a=k>i and lv(ev[k-1])>=q; z=k<j and lv(ev[k+1])>=q
                    beam[k].append('continue' if a and z else 'begin' if z else 'end' if a else 'forward hook' if k==i else 'backward hook')
        i=j+1
    return tup,beam
FLAT={'8t':'8','4t':'4','16t':'16','8':'8.','4':'4.','2':'2.','16':'16.','32':'32.'}
def flatten(ev,sc):
    """nested triplets (6 in 4, with triplets inside) as one 9-in-4 group of eighths: same sound, no nesting"""
    val=[None]*len(ev); i=0
    if sc==1: return val
    while i<len(ev):
        j=i
        while (ev[j][1]+ev[j][2])%3: j+=1
        g=range(i,j+1)
        if any(ev[k][3].endswith('t') for k in g):
            for k in g: assert ev[k][3] in FLAT,(ev[k][3],'needs a tie'); val[k]=FLAT[ev[k][3]]
        i=j+1
    return val
def in_f(hd,f,semis,steps):
    """a note written for an E crook, rewritten for the F instrument"""
    l,al,o,a=hd; s,d=parse.TR[f][:2]; i=STEP.index(l)+7*o+steps-d
    m=12*(o+1)+parse.SEMI[l]+al+semis-s; L,O=STEP[i%7],i//7; A=m-12*(O+1)-parse.SEMI[L]
    return (L,A,O,{0:'=' if a else '',1:'#',-1:'b',2:'x',-2:'bb'}[A])
def dur(x):
    x*=DIV; assert x.denominator==1,x; return int(x)
def part(root,p,flat):
    P=sub(root,'part',id=p); f=parse.fam(p); cl,midclef=clefs(p); SL=slurs(p); marks={h:hairpins(p,h) for h in('','a','b')}
    lastkey=lastclef=lasttime=lasttr=lastbpm=None; pizz=False
    stops=set()          # (time, written pitch) where a tie arrives
    for h in('','a','b'):
        for (q,hh,b),c in cells.items():
            if q==p and hh==h:
                for e in c[0]:
                    if e[0]=='n' and e[5]:
                        for l,al,o,a in e[4]: stops.add((t0[b]+(e[1]+e[2])*c[1],l,al,o))
    onset={(t0[b]+e[1]*c[1],l,al,o) for (q,hh,b),c in cells.items() if q==p for e in c[0] if e[0]=='n' for l,al,o,a in e[4]}
    for b in sorted(bars):
        M=sub(P,'measure',number=b); vs=voices(p,b); beats=bars[b]['beats']
        shift=parse.TR.get(f,(0,0,0)); key=0 if shift[2] is None else bars[b]['fifths']+shift[2]
        crook=vs[0][1][6] if vs else None
        flatc=flat and vs and (f,crook) in parse.CROOK
        tr=parse.CROOK.get((f,crook),shift[:2]) if vs and not flatc else (lasttr or shift[:2])
        if b==1 or key!=lastkey or beats!=lasttime or cl[b]!=lastclef or tr!=lasttr:
            A=sub(M,'attributes')
            if b==1: sub(A,'divisions',DIV)
            if key!=lastkey: sub(sub(A,'key'),'fifths',key)
            if beats!=lasttime: t=sub(A,'time'); sub(t,'beats',beats); sub(t,'beat-type',4)
            if cl[b]!=lastclef: clef(A,cl[b])
            if tr!=lasttr and (tr!=(0,0) or lasttr):
                t=sub(A,'transpose'); s,d=tr
                if s==-12: sub(t,'diatonic',0); sub(t,'chromatic',0); sub(t,'octave-change',-1)
                else: sub(t,'diatonic',d); sub(t,'chromatic',s)
                if crook or lasttr:
                    if f in('hn','tp') and lasttr and lasttr!=tr: direction(M,'in '+(crook or 'F'),1,1)
            lastkey,lasttime,lastclef,lasttr=key,beats,cl[b],tr
        if p in('fl1','vn1'):
            for t in build.MARKS['tempo']:
                if t['bar']==b: tempo_words(M,t)
        if p=='fl1' and (lastbpm is None or abs(bars[b]['tempo']-lastbpm)>=3):
            lastbpm=round(bars[b]['tempo']); sub(M,'sound',tempo=lastbpm)
        for vi,(h,(ev,sc,semis,steps,L,fif,crook)) in enumerate(vs or [('',([],F(1),0,0,beats,0,None))]):
            v=vi+1
            if vi: sub(sub(M,'backup'),'duration',dur(F(beats)))
            notes=[e for e in ev if e[0]!='dyn']
            # marks for this voice, plus those written for the undivided line
            here=[]; live=[x for x,_ in vs]
            for hh in ('','a','b'):
                if hh==h or (vi==0 and hh not in live):
                    here+=[(t-t0[b],k,'_ab'.index(hh or '_')+1) for t,k in marks[hh] if t0[b]<=t<t0[b]+beats or (b==max(bars) and t==t0[b]+beats)]
            here+=[(w['beat'],w['text'],0) for w in build.MARKS['words'] if w['part']==p and w['bar']==b and (w['div']==h or (vi==0 and w['div'] not in live))]
            if vi==0: here+=[(x,('clef',c),0) for x,c in midclef.get(b,[])]
            ferm={x['beat'] for x in build.MARKS['fermatas'] if x['part']==p and x['bar']==b}
            here.sort(key=lambda x:(x[0],x[1]!='stop',isinstance(x[1],tuple)))
            def flush(upto):
                while here and here[0][0]<=upto:
                    x=here.pop(0)
                    if isinstance(x[1],tuple): clef(sub(M,'attributes'),x[1][1])
                    else: direction(M,x[1],x[2],v)
            if midclef.get(b): lastclef=midclef[b][-1][1]
            if not notes:
                flush(F(beats)); n=sub(M,'note'); sub(n,'rest',measure='yes'); sub(n,'duration',dur(F(beats))); sub(n,'voice',v)
                if ferm: sub(sub(n,'notations'),'fermata',type='upright')
                continue
            tup,beam=groups(notes,sc,L); nine=flatten(notes,sc) if flat else [None]*len(notes)
            for i,e in enumerate(notes):
                flush(e[1]*sc)
                if e[0]=='n' and h!='b':
                    now='pizz' in e[6]
                    if now!=pizz: direction(M,'pizz.' if now else 'arco',1,v); pizz=now
                heads=e[4] if e[0]=='n' else [None]
                for k,hd in enumerate(sorted(heads,key=lambda x:7*x[2]+STEP.index(x[0])) if hd_ok(heads) else heads):
                    n=sub(M,'note')
                    if k: sub(n,'chord')
                    if hd:
                        l,al,o,a=hd; W=in_f(hd,f,semis,steps) if flatc else hd
                        q=sub(n,'pitch'); sub(q,'step',W[0].upper())
                        if W[1]: sub(q,'alter',W[1])
                        sub(q,'octave',W[2])
                        at=t0[b]+e[1]*sc; stop=(at,l,al,o) in stops; go=e[5] and (at+e[2]*sc,l,al,o) in onset
                    else:
                        full=e[2]*sc==beats; sub(n,'rest',**({'measure':'yes'} if full else {})); stop=go=False
                    sub(n,'duration',dur(e[2]*sc))
                    if stop: sub(n,'tie',type='stop')
                    if go: sub(n,'tie',type='start')
                    sub(n,'voice',v)
                    if not hd and full:
                        if ferm: sub(sub(n,'notations'),'fermata',type='upright')
                        continue
                    val=nine[i] or e[3]; core=val.rstrip('t.'); sub(n,'type',TYPE[core])
                    for _ in range(val.count('.')): sub(n,'dot')
                    if hd and W[3]: sub(n,'accidental',{'x':'double-sharp','=':'natural','b':'flat','#':'sharp','bb':'flat-flat'}[W[3]])
                    x,y=(3 if val.endswith('t') else 1),(2 if val.endswith('t') else 1)
                    if nine[i]: x,y=9,4
                    elif sc!=1: x,y=x*3,y*2
                    if x>1: t=sub(n,'time-modification'); sub(t,'actual-notes',x); sub(t,'normal-notes',y)
                    if len(vs)>1: sub(n,'stem','up' if v==1 else 'down')
                    if k==0:
                        for q,bm in enumerate(beam[i]): sub(n,'beam',bm,number=q+1)
                    N=E.Element('notations')
                    if stop: sub(N,'tied',type='stop')
                    if go: sub(N,'tied',type='start')
                    if k==0 and hd:
                        for w,z in SL.get((b,h,e[1]*sc),[]): sub(N,'slur',type=w,number=z)
                    if k==0:
                        inner,outer=tup[i]
                        if nine[i]: inner=None
                        for num,z in((1,outer),(2 if sc!=1 else 1,inner)):
                            for w in('start','stop'):
                                if z in(w,'both'):
                                    t=sub(N,'tuplet',type=w,number=num)
                                    if w=='start':
                                        t.set('bracket','no')
                                        if num==1 and sc!=1 and not nine[i]: t.set('show-number','none')
                                        for tag in('tuplet-actual','tuplet-normal'):
                                            T=sub(t,tag); sub(T,'tuplet-number',(9 if nine[i] else 3) if tag.endswith('actual') else (4 if nine[i] else 2))
                                            sub(T,'tuplet-type','eighth' if nine[i] else 'quarter' if num==1 and sc!=1 else TYPE[core])
                        if e[0]=='n':
                            if 'tr' in e[6]: sub(sub(N,'ornaments'),'trill-mark')
                            if 'trem' in e[6]: sub(sub(N,'ornaments'),'tremolo',3,type='single')
                            if '^' in e[6]: sub(sub(N,'articulations'),'accent')
                    if k==0 and e[1]*sc in ferm: sub(N,'fermata',type='upright')
                    if len(N): n.append(N)
            flush(F(beats))
hd_ok=lambda hs:hs[0] is not None
def main(flat=False):
    root=E.Element('score-partwise',version='4.0')
    sub(sub(root,'work'),'work-title','Parsifal: Prelude to Act 1')
    I=sub(root,'identification'); sub(I,'creator','Richard Wagner',type='composer')
    sub(sub(I,'encoding'),'software','Opera Buddy study notes'); sub(I,'source','Wiener Philharmonischer Verlag No. 70 (1923), with the concert ending')
    D=sub(root,'defaults'); s=sub(D,'scaling'); sub(s,'millimeters',2.85); sub(s,'tenths',40)   # A4 with tiny staves (MuseScore keeps its own page size); print on A3
    L=sub(D,'page-layout'); sub(L,'page-height',4168); sub(L,'page-width',2947); g=sub(L,'page-margins',type='both')
    for k in('left','right','top','bottom'): sub(g,k+'-margin',120)
    sub(sub(D,'staff-layout'),'staff-distance',70)
    PL=sub(root,'part-list'); order=[p for p,_,_ in NAMES]
    for p,name,gm in NAMES:
        for i,(g,a,z) in enumerate(GROUPS):
            if p==a: G=sub(PL,'part-group',type='start',number=1); sub(G,'group-symbol','bracket'); sub(G,'group-barline','yes')
        s=sub(PL,'score-part',id=p); label=name+{'cl':' in B♭','hn':' in F','tp':' in F'}.get(parse.fam(p),'')
        sub(s,'part-name',label); f=parse.fam(p); num=p[len(f):] if f!='timp' else ''
        sub(s,'part-abbreviation',(SHORT[f]+' '+num).strip()); q=sub(s,'score-instrument',id=p+'-i'); sub(q,'instrument-name',name)
        ch=order.index(p)%15+1; ch+=ch>=10
        w=sub(s,'midi-instrument',id=p+'-i'); sub(w,'midi-channel',ch); sub(w,'midi-program',gm+1)
        for g,a,z in GROUPS:
            if p==z: sub(PL,'part-group',type='stop',number=1)
    for p in order: part(root,p,flat)
    os.makedirs(HERE+'/musicxml',exist_ok=True); fn=HERE+'/musicxml/parsifal-prelude'+('-musescore' if flat else '')+'.musicxml'
    E.ElementTree(root).write(fn,xml_declaration=True,encoding='UTF-8',pretty_print=True,
        doctype='<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 4.0 Partwise//EN" "http://www.musicxml.org/dtds/partwise.dtd">')
    print(fn,os.path.getsize(fn))
if __name__=='__main__': main(); main(True)
