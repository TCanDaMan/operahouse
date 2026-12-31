"""Score, data and sound for one stretch of the opera, from the hand-typed files (format: METHOD.md).
python3 build_stretch.py act1-p089            checks nothing: run check_stretch.py first
    writes data/parsifal-<stretch>.json (for the viewer), musicxml/parsifal-<stretch>.musicxml, midi/stretches/parsifal-<stretch>.mid
python3 build_stretch.py act1-p089 --pdf OUT.html     the score with its words, as a page to print
python3 build_stretch.py act1-p089 --sound OUTDIR     stand-in voices with piano, piano only, voices only (mp3)
Speeds come from score/voices/tempo.json and are ours. Clefs of the piano staves are chosen by the program, not copied from the print."""
import sys,os,re,json,html,bisect
from fractions import Fraction as F
from lxml import etree as E
from stretch import load,midi
HERE=os.path.dirname(os.path.abspath(__file__)); DIV=10080
SHORT={'accent':'accent','^':'strong-accent','stacc':'staccato','wedge':'staccatissimo','tenuto':'tenuto'}
LEV={'ppp':.08,'pp':.18,'p':.32,'mp':.42,'mf':.55,'f':.74,'ff':.92,'fff':1.}
TITLES={'act1-p007':'Parsifal, Act I: the last bars of the prelude, as the curtain opens','act1-p008':'Parsifal, Act I: the opening, to the squires and Kundry','act1-p022':"Parsifal, Act I: Gurnemanz's story",'act1-p040':'Parsifal, Act I: the swan','act1-p056':'Parsifal, Act I: the walk to the Grail castle',
  'act1-p068':"Parsifal, Act I: Titurel's demand and Amfortas's lament",'act1-p089':'Parsifal, Act I: the end of the Grail scene','act2-p163':"Parsifal, Act II: Kundry tells of Parsifal's mother",'act3-p229':'Parsifal, Act III: Good Friday',
  'act3-p202':'Parsifal, Act III: prelude, Kundry found, Parsifal arrives','act3-p240':'Parsifal, Act III: the funeral procession',
  'act2-p175':'Parsifal, Act II: after the kiss','act2-p189':'Parsifal, Act II: the spear, to the end of the act','act3-p251':'Parsifal, Act III: the spear returns, to the end of the opera','act2-p133':'Parsifal, Act II: the Flowermaidens, second part','act2-p117':'Parsifal, Act II: the Flowermaidens, first part','act2-p147':'Parsifal, Act II: the Flowermaidens, third part, and Kundry\'s call','act2-p094':'Parsifal, Act II: Klingsor and Kundry','act3-p213':"Parsifal, Act III: Parsifal and Gurnemanz"}

class Piece:
    def __init__(s,name):
        s.name=name; s.o=o=load(f'{HERE}/score/voices/{name}.txt'); s.text=json.load(open(f'{HERE}/score/voices/{name}.json')); s.text.setdefault('title',TITLES.get(name,name)); s.P=o['P']; s.size=o['size']; s.N=o['N']
        s.a=min(p.b for p in s.P); s.z=max(p.b for p in s.P); s.start={}; x=F(0)
        for b in range(s.a,s.z+2): s.start[b]=x; x+=s.size(b)
        s.end=s.start[s.z+1]; s.lines=[l for l in s.N if l in o['V']]
        s.V={l:[dict(bar=b,beat=q,len=d,pitch=p,syl=w) for b,q,d,p,w in sorted(o['V'][l],key=lambda n:n[:2]) if p!='r'] for l in s.lines}
        s.sig=o.get('sig',{}); s.sig.setdefault(s.a,'4/4'); s.marks={}
        for b,q,t,w in o['M']: s.marks.setdefault(t,[]).append((b,q,w))
        s.tempo(); s.loud()
    def key(s,b): k=[x for x in s.o['K'] if x<=b]; return s.o['K'][max(k)] if k else 0
    def meter(s,b): return s.sig[max(x for x in s.sig if x<=b)]
    def abs(s,b,q=0): return (s.start[b] if b in s.start else s.end)+F(q)
    def bar(s,x):
        if not hasattr(s,'st'): s.st=[s.start[k] for k in range(s.a,s.z+2)]
        b=bisect.bisect_right(s.st,x)-1+s.a; b=min(b,s.z); return b,x-s.start[b]
    # ---- speed
    def tempo(s):
        L=[(s.abs(r[0],F(str(r[1]))),r[2],len(r)>3) for r in json.load(open(HERE+'/score/voices/tempo.json')).get(s.name) or [[s.a,0,60]]]
        hold=[]                                   # a fermata: the note is held 1.8 times as long
        for t,L2 in s.marks.items():
            for b,q,w in L2:
                if 'fermata' in w:
                    ds=[p.d for p in s.P if p.b==b and p.q==q]+[n['len'] for l in s.V for n in s.V[l] if n['bar']==b and n['beat']==q]
                    if ds: hold.append((s.abs(b,q),s.abs(b,q)+min(ds)))
        cut=sorted({x for x,_,_ in L}|{x for h in hold for x in h}|{F(i,2) for i in range(int(s.end*2)+1)}|{s.end}); s.seg=[]; t=0.
        for x,y in zip(cut,cut[1:]):
            i=max((k for k,r in enumerate(L) if r[0]<=x),default=0); u,v,r=L[i]
            if r and i+1<len(L): v+=(L[i+1][1]-v)*float((x+y)/2-u)/float(L[i+1][0]-u)
            if any(h[0]<=x<h[1] for h in hold): v/=1.8
            s.seg.append((x,t,v)); t+=float(y-x)*60/v
        s.seg.append((s.end,t,s.seg[-1][2])); s.xs=[g[0] for g in s.seg]
    def at(s,x): u,t,v=s.seg[max(0,bisect.bisect_right(s.xs,x)-1)]; return t+float(x-u)*60/v
    def bpm(s,x): return s.seg[max(0,bisect.bisect_right(s.xs,x)-1)][2]
    # ---- loudness, 0 to 1, from the printed marks
    def curve(s,ms):
        pts=[]; cur=.32; ramp=None      # ramp: (start, level there, direction, limit)
        def close(x,to=None):
            nonlocal cur,ramp
            if ramp: x0,l0,d,lim=ramp; e=min(x,lim); cur=to if to is not None and (to-l0)*d>0 and x-lim<=2 else max(.06,min(1,l0+d*min(.22,.05*float(e-x0)+.04))); pts.append((e,cur)); ramp=None
            elif to is not None: pts.append((x-F(1,100),cur))
        for x,w in sorted(ms,key=lambda m:m[0]):
            t=w.replace(',',' ').split(); d=re.search(r'(?<![\w.])(fff|ff|f|ppp|pp|p|mf|mp|sfp|sf|fp)(?![\w.])',w)
            if '!' in t: close(x)
            if d:
                k=d[1]; piu='più' in w; poco='poco f' in w
                l=.62 if poco else cur-.09 if piu and k=='p' else cur+.12 if piu else .32 if k in('fp','sfp') else min(1,cur+.12) if k=='sf' else LEV[k]
                close(x,l)
                if k in('fp','sfp'): pts.append((x,.7)); pts.append((x+F(1,2),l))
                elif k=='sf': pts.append((x,l)); pts.append((x+F(1,2),cur)); l=cur
                cur=max(.05,l); pts.append((x+(F(1,2) if k in('fp','sfp','sf') else 0),cur))
            up='<' in t or 'cresc' in w; dn='>' in t or 'dim' in w
            if up or dn: close(x); pts.append((x,cur)); ramp=(x,cur,1 if up else -1,x+(8 if '<' in t or '>' in t else 16))
        close(s.end); return sorted(pts,key=lambda p:p[0]) or [(F(0),.32)]
    def loud(s):
        g=lambda k:[(s.abs(b,q),w) for b,q,w in s.marks.get(k,[])]
        own=lambda w:bool(re.search(r'(?<!\w)(ff?f?|pp?p?|m[fp]|sf|fp|cresc|dim)|[<>!]',w))
        U,L=[m for m in g('U') if own(m[1])],[m for m in g('L') if own(m[1])]; bu,bl={s.bar(x)[0] for x,_ in U},{s.bar(x)[0] for x,_ in L}
        s.dyn={'U':s.curve(U+[m for m in L if s.bar(m[0])[0] not in bu]),'L':s.curve(L+[m for m in U if s.bar(m[0])[0] not in bl])}
        for l in s.lines+['G1','G2']:
            m=[x for x in g(l) if own(x[1])]; s.dyn[l]=s.curve(m) if m else None
    def level(s,k,x):
        D=s.dyn.get(k)
        if D is None: return .34+.5*max(s.level('U',x),s.level('L',x))      # a singer without marks of their own goes with the piano, a little louder
        i=bisect.bisect_right([p[0] for p in D],x)
        if i==0: return D[0][1]
        if i==len(D): return D[-1][1]
        (u,a),(v,b)=D[i-1],D[i]; return a+(b-a)*float((x-u)/(v-u)) if v>u else b
    # ---- piano as sounding notes: [start, end, midi, voice, staff, tied]
    def struck(s,trem=F(1,8)):
        out=[]
        for p in sorted(s.P,key=lambda p:(s.abs(p.b,p.q))):
            x=s.abs(p.b,p.q)
            if not any(p.ch): continue
            if p.mode[:1]=='~':
                n=max(2,round(p.d/trem)); u=p.d/n
                its=[(x+u*i,u,p.ch[i%len(p.ch)],p.st[i%len(p.st)],False) for i in range(n)]
            elif p.mode[:1]=='@': n=int(p.mode[1:]); u=p.d/n; its=[(x+u*i,u,p.ch[0],p.st[0],p.tied and i==0) for i in range(n)]
            elif p.seq: u=p.d/len(p.ch); its=[(x+u*i,u,c,t,p.tied and i==0) for i,(c,t) in enumerate(zip(p.ch,p.st))]
            else: its=[(x,p.d,p.ch[0],p.st[0],p.tied)]
            for t,l,c,sf,tie in its:
                for i,(n,f) in enumerate(zip(c,sf)): out.append(dict(x=t,l=l,n=n.strip("^'()"),st=f,k=p.k,tie=tie or n[0]=='^',roll=i if p.roll else 0))
        for b,q,k,ns in s.o['grace']:
            if k in s.N: continue
            for i,n in enumerate(ns): out.append(dict(x=s.abs(b,q)-F(len(ns)-i,8),l=F(1,8),n=n.strip("^'()"),st=1 if k[0] in 'RUMDI' else 2,k=k,tie=False,roll=0))
        return sorted(out,key=lambda n:n['x'])

# ---- words
def wordmap(pc,ln):     # number of the note -> (statement, entry in its words)
    cl=lambda w:re.sub(r"[^\wäöüß']",'',w).lower(); want=[]
    for si,st in enumerate(pc.text['statements']):
        if ln not in st['lines']: continue
        slots=[(cl(w),k) for k,(g,_) in enumerate(st['words']) for w in g.replace('…',' ').split() if cl(w)]; used=set()
        for w in st['german'].split():
            if not cl(w): continue
            j=next((x for x,(t,_) in enumerate(slots) if t==cl(w) and x not in used),None); used.add(j); want.append((si,slots[j][1] if j is not None else None))
    out={}; k=0
    for i,n in enumerate(pc.V[ln]):
        if n['syl'] in('_','~'): continue
        if k<len(want): out[i]=want[k]
        k+=not n['syl'].endswith('-')
    return out
def passages(pc):       # every bar belongs to the passage last sung in; before the first voice: "opening"
    first={}; W={l:wordmap(pc,l) for l in pc.lines}
    for l in pc.lines:
        for i,(si,_) in W[l].items(): b=pc.V[l][i]['bar']; first[si]=min(first.get(si,b),b)
    out={}; cur='opening'
    for b in range(pc.a,pc.z+1):
        for si in sorted(k for k in first if first[k]==b): cur=pc.text['statements'][si]['passage']
        out[b]=cur
    return out,W
def data(pc):
    ps,W=passages(pc); r=lambda x:round(float(x),5); lines=[]
    for l in pc.lines:
        lo,hi,cl,nm=pc.N[l]; ns=[]; cur=None; cnt={}
        for i,n in enumerate(pc.V[l]):
            b=n['bar']; cnt[b]=cnt.get(b,0)+1; x=pc.abs(b,n['beat']); d=dict(id=f'b{b}.{l}.{cnt[b]}',bar=b,beat=r(n['beat']),len=r(n['len']),midi=midi(n['pitch']),pitch=n['pitch'],dyn=round(pc.level(l,x),2),dynEnd=round(pc.level(l,x+n['len']),2))
            if i in W[l]: cur=W[l][i]
            if n['syl']=='~': d['tied']=True
            elif n['syl']=='_': d['melisma']=True
            else: d['syllable']=n['syl'].rstrip('-'); d['wordGoesOn']=n['syl'].endswith('-')
            if cur: d['statement'],d['word']=cur
            ns.append(d)
        lines.append(dict(id=l,name=nm,kind='voice',clef=clefname(cl),notes=ns))
    piano,bells,cnt=[],[],{}
    for n in pc.struck():
        b,q=pc.bar(n['x']); k=(b,n['k']); cnt[k]=cnt.get(k,0)+1; bell=n['k'][0]=='G'
        d=dict(id=f"b{b}.{'bells' if bell else 'piano'}{n['k']}.{cnt[k]}",bar=b,staff=1 if bell else n['st'],voice=n['k'],beat=r(q),len=r(n['l']),midi=midi(n['n']),pitch=n['n'],dyn=round(pc.level(('G1' if pc.dyn['G1'] else 'L') if bell else 'U' if n['st']==1 else 'L',n['x']),2))
        if n['tie']: d['tied']=True
        (bells if bell else piano).append(d)
    lines.append(dict(id='piano',name='Piano (Rubinstein)',kind='piano',notes=piano))
    if bells: lines.append(dict(id='bells',name='Stage bells',kind='bells',clef='bass',notes=bells))
    bars=[dict(bar=b,passage=ps[b],time=list(map(int,pc.meter(b).split('/'))),keyFifths=pc.key(b),quarterBpm=round(pc.bpm(pc.start[b]),1),seconds=round(pc.at(pc.start[b]),3)) for b in range(pc.a,pc.z+1)]
    pp=[s[0] for s in pc.o['S']]; T=pc.text
    out=dict(section=pc.name,title=T.get('title',''),source=f"Vocal score, Rubinstein, Schott 1882, pp. {min(pp)}-{max(pp)}, archive.org/details/parsifaleinbhn00wage",
      barNote='Bars count from 1 at the start of this stretch. beat and len are in quarter notes, beat from 0. staff is 1 upper, 2 lower. seconds is when the bar starts in our recording; the speeds are ours. Tremolos are written out as they sound. statement and word are numbers (from 0) into text.statements and its words.',
      bars=bars,systems=[dict(page=p,system=s,first=a,last=z) for p,s,a,z in pc.o['S']],tempoWords=[dict(bar=b,beat=r(q),text=w) for b,q,w in pc.o['W']],marks=[dict(bar=b,beat=r(q),on=t,text=w) for b,q,t,w in pc.o['M']],stage=T['stage'],lines=lines,text=T)
    json.dump(out,open(f'{HERE}/data/parsifal-{pc.name}.json','w'),ensure_ascii=False,separators=(',',':'))

# ---- midi
def make_midi(pc,only=None):
    import mido
    k=lambda x:round(float(x)*960); mf=mido.MidiFile(ticks_per_beat=960,type=1,charset='utf-8'); hd=mido.MidiTrack(); mf.tracks.append(hd); ev=[]; last=None
    for b in range(pc.a,pc.z+1):
        if b==pc.a or pc.meter(b)!=pc.meter(b-1): u,v=map(int,pc.meter(b).split('/')); ev.append((pc.start[b],0,mido.MetaMessage('time_signature',numerator=u,denominator=v)))
    for x,_,v in pc.seg:
        if last is None or abs(v-last)>.2: ev.append((x,1,mido.MetaMessage('set_tempo',tempo=round(6e7/v)))); last=v
    def put(t,ev):
        now=0
        for x,_,m in sorted(ev,key=lambda e:e[:2]): t.append(m.copy(time=max(0,k(x)-now))); now=max(now,k(x))
    put(hd,ev)
    def track(nm,ch,ns,more=()):
        t=mido.MidiTrack(); mf.tracks.append(t); t.append(mido.MetaMessage('track_name',name=nm)); ev=list(more)
        for s,e,m,v,w in ns:
            if w: ev.append((s,1,mido.MetaMessage('lyrics',text=w)))
            ev+=[(s,2,mido.Message('note_on',note=m,velocity=max(8,min(122,round(v))),channel=ch)),(e,0,mido.Message('note_off',note=m,channel=ch))]
        put(t,ev)
    if only!='piano':
        for i,l in enumerate(pc.lines):
            ns=[]
            for n in pc.V[l]:
                x=pc.abs(n['bar'],n['beat'])
                if n['syl']=='~' and ns: ns[-1][1]=x+n['len']; continue
                ns.append([x,x+n['len'],midi(n['pitch']),35+75*pc.level(l,x),n['syl'].replace('_','')])
            track(pc.N[l][3],[0,1,3,4,5,6,7,8,10,11,12,13,14,15][i%14],ns)
    S=pc.struck(); short={}
    for t in ('U','L',*{p.k for p in pc.P}):
        for b,q,w in pc.marks.get(t,[]):
            for a in w.split():
                m=re.fullmatch(r'(accent|\^|stacc|wedge|tenuto)(?:-([\d./]+))?',a)
                if m: short.setdefault((t,b),[]).append((q,F(m[2]) if m[2] else q,m[1]))
    out={}; ends={}; top={}
    for n in S:
        if n['st']==1: top[n['x']]=max(top.get(n['x'],0),midi(n['n']))
    for n in S:
        if n['k'][0]=='G' : continue
        m=midi(n['n']); x=n['x']; e=x+n['l']
        if n['tie'] and (x,m) in ends: j=ends[(x,m)]; out[j][1]=e; ends[(e,m)]=j; continue
        b,q=pc.bar(x); sf='U' if n['st']==1 else 'L'; v=30+62*pc.level(sf,x)+(7 if top.get(x)==m else 0); e2=e
        for t in(sf,n['k']):
            for u,w,a in short.get((t,b),[]):
                if u<=q<=w: v+={'accent':9,'^':13}.get(a,0); e2={'stacc':x+n['l']/2,'wedge':x+n['l']/2}.get(a,e2)
        j=(x+F(n['roll'],14),m)
        if j in out: out[j][1]=max(out[j][1],e2); out[j][3]=max(out[j][3],v)
        else: out[j]=[j[0],e2,m,v,'']
        ends[(e,m)]=j
    ped=[]; held=set(); x=F(0)              # pedal: fresh whenever the harmony of a beat brings a new note; off where neighbours a semitone apart run
    while x<pc.end:
        pcs={midi(n['n'])%12 for n in S if x<=n['x']<x+1 and n['k'][0]!='G'}; dirty=sum((p+1)%12 in pcs for p in pcs)>1
        if dirty: ped.append((x,0,mido.Message('control_change',control=64,value=0,channel=2))); held=set()
        elif pcs-held: ped+=[(max(F(0),x-F(1,50)),0,mido.Message('control_change',control=64,value=0,channel=2)),(x+F(1,12),3,mido.Message('control_change',control=64,value=127,channel=2))]; held=pcs
        x+=1
    ped.append((pc.end+1,4,mido.Message('control_change',control=64,value=0,channel=2)))
    track('Piano',2,out.values(),ped)
    B=[[n['x'],n['x']+n['l'],midi(n['n']),40+70*pc.level('G1' if pc.dyn['G1'] else 'L',n['x']),''] for n in S if n['k'][0]=='G']
    if B and only!='piano': track('Stage bells',9 if False else 15,B)
    pc.bells=B; fn=f'/tmp/{pc.name}-piano.mid' if only else f'{HERE}/midi/stretches/parsifal-{pc.name}.mid'; os.makedirs(os.path.dirname(fn),exist_ok=True); mf.save(fn); return fn

# ---- notation
TY={F(8):'breve',F(4):'whole',F(2):'half',F(1):'quarter',F(1,2):'eighth',F(1,4):'16th',F(1,8):'32nd',F(1,16):'64th',F(1,32):'128th'}
def plain(d):
    for n,f in((0,F(1)),(1,F(3,2)),(2,F(7,4))):
        if d/f in TY: return TY[d/f],n
RAT=((3,2),(5,4),(7,4),(9,8),(5,3),(7,6),(2,3),(4,3),(11,8),(13,8),(15,8))
def ratio(d):
    for a,n in RAT:
        if plain(d*a/n): return a,n
def runratio(d,k):      # k equal notes in the time d
    u=d/k
    if plain(u): return None
    for t in sorted(TY):
        if t>u and (d/t).denominator==1: return k,int(d/t)
    return ratio(u)
def pieces(q,d,unit):   # a length that no single note can show, cut into tied notes, on the beat where possible
    if plain(d) or ratio(d): return [(q,d)]
    out=[]
    while d>0:
        room=unit-q%unit if q%unit else d
        if q%unit and room<d and not plain(room) and ratio(room): out.append((q,room)); q+=room; d-=room; continue     # first finish the triplet
        if d<=unit and ratio(d) and not plain(d): out.append((q,d)); break
        for c in sorted((t*f for t in TY for f in(F(1),F(3,2))),reverse=True):
            if c<=d and (c<=room or room==d): break
        else: raise ValueError(f'length {d}')
        out.append((q,c)); q+=c; d-=c
    return out
def sub(p,tag,text=None,**k):
    e=E.SubElement(p,tag,{a.replace('_','-'):str(v) for a,v in k.items()})
    if text is not None: e.text=str(text)
    return e
def clefname(c): return {'soprano':'treble','mezzo':'treble','alto':'treble','tenor':'treble8','baritone':'bass'}.get(c,c)
CL={'treble':('G',2,0),'treble8':('G',2,-1),'bass':('F',4,0)}
def clef(at,c,num=None):
    x=sub(at,'clef',**({'number':num} if num else {})); sub(x,'sign',CL[c][0]); sub(x,'line',CL[c][1]); CL[c][2] and sub(x,'clef-octave-change',CL[c][2])
def mark(m,k,q=0,staff=None,tempo=False):
    def one(f):
        d=sub(m,'direction',placement='above' if tempo or staff is None or True else 'below'); f(sub(d,'direction-type'))
        if q: sub(d,'offset',round(q*DIV))
        if staff: sub(d,'staff',staff)
    if tempo: one(lambda t:sub(t,'words',k,font_style='normal',font_weight='bold')); return
    w=[]
    def flush():
        if w: x=' '.join(w); w.clear(); one(lambda t:sub(t,'words',x,font_style='italic'))
    for t in k.split():
        if t in('<','>','!'): flush(); one(lambda T:sub(T,'wedge',type={'<':'crescendo','>':'diminuendo','!':'stop'}[t]))
        elif t in LEV or t in('fp','sf','sfp'):
            if w and w[-1] in('più','poco'): w.append(t); continue
            flush(); one(lambda T:sub(sub(T,'dynamics'),t))
        elif re.fullmatch(r'(accent|\^|stacc|wedge|tenuto|fermata|tr|slur)(-[\d./]+)?',t): break
        else: w.append(t)
    flush()
def staffclefs(pc,st):      # treble or bass for every bar, with the fewest ledger lines and few changes
    pos=lambda n:'CDEFGAB'.index(n[0])+7*int(n[-1]); B={}
    for n in pc.S:
        if n['st']==st and n['k'][0]!='G': B.setdefault(pc.bar(n['x'])[0],set()).add((n['x'],pos(n['n'])))
    rng={'treble':(30,38),'bass':(18,26)}; cost={}; back=[]
    for b in range(pc.a,pc.z+1):
        now={}
        for c,(lo,hi) in rng.items():
            own=sum(max(0,lo-1-p,p-hi-1) for _,p in B.get(b,()))
            prev=[(cost.get(d,0 if d==('treble' if st==1 else 'bass') else 3)+(0 if d==c else 9),d) for d in rng]; v,d=min(prev); now[c]=(v+own,d)
        back.append({c:d for c,(v,d) in now.items()}); cost={c:v for c,(v,_) in now.items()}
    c=min(cost,key=cost.get); out={}
    for b in range(pc.z,pc.a-1,-1): out[b]=c; c=back[b-pc.a][c]
    return out
class Voice:    # writes the events of one voice in one bar
    def __init__(s,pc,m,b,voice,staff=None,stem=None):
        s.pc,s.m,s.b,s.v,s.staff,s.stem=pc,m,b,voice,staff,stem; s.unit=F(3,2) if pc.meter(b).endswith('/8') and int(pc.meter(b).split('/')[0])%3==0 else F(1); s.grp=None; s.sz=pc.size(b)
    def d(s,q,l): return round((q+l)*DIV)-round(q*DIV)
    def fwd(s,q,l):
        if l>0: f=sub(s.m,'forward'); sub(f,'duration',s.d(q,l)); sub(f,'voice',s.v); s.staff and sub(f,'staff',s.staff)
    def note(s,q,l,ps,typ,dots,staves=None,ties=(),tm=None,beams=(),nots=(),lyric=None,grace=False,dur=None):
        for i,p in enumerate(ps or [None]):
            n=sub(s.m,'note')
            if grace: sub(n,'grace')
            if i: sub(n,'chord')
            if p is None: sub(n,'rest',**({'measure':'yes'} if l==s.sz and q==0 else {}))
            else:
                g=re.match(r'([A-G])(##|#|bb|b)?(\d)',p); e=sub(n,'pitch'); sub(e,'step',g[1])
                if g[2]: sub(e,'alter',{'##':2,'#':1,'b':-1,'bb':-2}[g[2]])
                sub(e,'octave',g[3])
            if not grace: sub(n,'duration',s.d(q,l) if dur is None else dur)
            t=ties[i] if ties else ()
            for x in t: sub(n,'tie',type=x)
            sub(n,'voice',s.v)
            if not(p is None and l==s.sz and q==0): sub(n,'type',typ); [sub(n,'dot') for _ in range(dots)]
            if tm: x=sub(n,'time-modification'); sub(x,'actual-notes',tm[0]); sub(x,'normal-notes',tm[1])
            if s.stem and p and not grace: sub(n,'stem',s.stem)
            if s.staff: sub(n,'staff',staves[i] if staves else s.staff)
            if i==0:
                for k,w in enumerate(beams): sub(n,'beam',w,number=k+1)
            if t or (nots and i==0):
                N=sub(n,'notations')
                for x in t: sub(N,'tied',type=x)
                if i==0: [f(N) for f in nots]
            if lyric and i==0: x=sub(n,'lyric',number=1); sub(x,'syllabic',lyric[0]); sub(x,'text',lyric[1]); lyric[2] and sub(x,'extend')
    def write(s,evs):   # evs: dict(q,l,ps,staves,ties[[in,out]..],nots,lyric,run,trem,grace)
        L=[]; t=F(0)
        for e in evs:
            if e['q']>t: L.append(dict(gap=1,q=t,l=e['q']-t))
            k=e.get('run'); 
            if k or e.get('trem'): L.append(dict(e,tm=e.get('tm')))
            else:
                ps=pieces(e['q'],e['l'],s.unit)
                for i,(q,l) in enumerate(ps):
                    tm=None if plain(l) else ratio(l); x=dict(e,q=q,l=l,tm=tm)
                    if len(ps)>1 and e['ps']:
                        x['ties']=[(a and i==0 or i>0,b if i==len(ps)-1 else True) for a,b in e['ties']]
                        if i: x['lyric']=None; x['nots']=[]; x['grace']=None
                    L.append(x)
            t=e['q']+e['l']
        if t<s.sz: L.append(dict(gap=1,q=t,l=s.sz-t))
        # brackets of tuplets
        i=0
        while i<len(L):
            x=L[i]
            if x.get('gap') or not x.get('tm') or x.get('run'): i+=1; continue
            j=i; tot=F(0)
            while j<len(L) and not L[j].get('gap') and L[j].get('tm')==x['tm'] and not L[j].get('run'):
                tot+=L[j]['l']; j+=1
                if tot.denominator&(tot.denominator-1)==0: break
            if j-i>1: L[i]['tup']='start'; L[j-1]['tup']='stop'; [y.__setitem__('grp',i) for y in L[i:j]]
            i=j
        # beams
        lv=lambda y:{'eighth':1,'16th':2,'32nd':3,'64th':4,'128th':5}.get(s.typ(y)[0],0) if y.get('ps') and not y.get('trem') else 0
        cell=lambda y:('r',y['run'][0]) if y.get('run') and y.get('tm') else y['q']//s.unit
        for i,y in enumerate(L):
            if y.get('gap') or not lv(y): continue
            p=L[i-1] if i and lv(L[i-1]) and cell(L[i-1])==cell(y) else None; n=L[i+1] if i+1<len(L) and lv(L[i+1]) and cell(L[i+1])==cell(y) else None; bm=[]
            for g in range(1,lv(y)+1):
                a=p is not None and lv(p)>=g; z=n is not None and lv(n)>=g
                bm.append('continue' if a and z else 'begin' if z else 'end' if a else 'backward hook' if p else 'forward hook')
            y['beams']=bm if p or n else []
        for y in L:
            if y.get('gap'): s.fwd(y['q'],y['l']); continue
            for g in y.get('grace') or []: s.note(0,0,[g],'16th',0,[y['staves'][0]] if y.get('staves') else None,grace=True)
            nots=list(y.get('nots') or [])
            if y.get('tup'): nots.append(lambda N,w=y['tup']:sub(N,'tuplet',type=w,number=1,bracket='yes' if not s.staff else 'no'))
            if y.get('trem'):
                a,b=y['trem'] if len(y['trem'])==2 else (y['trem'][0],None); ty,do=plain(y['l']) or ('half',0); n=y['beamsn']
                if b is None: s.note(y['q'],y['l'],a[0],ty,do,a[1],nots=nots+[lambda N:sub(sub(N,'ornaments'),'tremolo',n,type='single')])
                else:
                    h=y['l']/2
                    for i,(c,sv) in enumerate((a,b)): s.note(y['q']+h*i,h,c,ty,do,sv,tm=(2,1),nots=(nots if i==0 else [])+[lambda N,i=i:sub(sub(N,'ornaments'),'tremolo',n,type='start' if i==0 else 'stop')])
                continue
            ty,do=s.typ(y); ties=[(['stop'] if a else [])+(['start'] if b else []) for a,b in y['ties']] if y.get('ties') else ()
            s.note(y['q'],y['l'],y['ps'],ty,do,y.get('staves'),ties,y.get('tm'),y.get('beams',()),nots,y.get('lyric'))
    def typ(s,y):
        l=y['l']; tm=y.get('tm')
        if tm: l=l*tm[0]/tm[1]
        r=plain(l)
        if not r: raise ValueError(f"bar {s.b} beat {y['q']}: cannot write a length of {y['l']}")
        return r
def artic(pc):      # (what, bar) -> [(from, to, sign)]
    A={}; slurs={}
    for t,L in pc.marks.items():
        for b,q,w in L:
            for a in w.split():
                m=re.fullmatch(r'(accent|\^|stacc|wedge|tenuto|fermata|tr)(?:-([\d./]+))?',a)
                if m: A.setdefault((t,b),[]).append((q,F(m[2]) if m[2] else q,m[1]))
            m=re.search(r'slur (\d+) ([\d./]+)',w)
            if m: slurs.setdefault(t,[]).append((pc.abs(b,q),pc.abs(int(m[1]),F(m[2]))))
    return A,slurs
def signs(L):
    out=[]
    for a in dict.fromkeys(L):
        if a in SHORT: out.append(lambda N,a=a:sub(N.find('articulations') if N.find('articulations') is not None else sub(N,'articulations'),SHORT[a]))
        elif a=='fermata': out.append(lambda N:sub(N,'fermata',type='upright'))
        elif a=='tr': out.append(lambda N:sub(sub(N,'ornaments'),'trill-mark'))
    return out
class Acc:
    def __init__(s,k): s.k={**{x:'#' for x in 'FCGDAEB'[:max(k,0)]},**{x:'b' for x in 'BEADGCF'[:max(-k,0)]}}; s.st={}
    def __call__(s,step,o,now):
        was=s.st.get((step,o),s.k.get(step,'')); s.st[(step,o)]=now
        return None if was==now else {'':'natural','b':'flat','bb':'flat-flat','#':'sharp','##':'double-sharp'}[now]
def accidentals(pc,part):
    for m in part:
        b=int(m.get('number')); t=last=0; L=[]; ac={}
        for x in m:
            d=int(x.findtext('duration') or 0)
            if x.tag=='backup': t-=d
            elif x.tag=='forward': t+=d
            elif x.tag=='note':
                if x.find('chord') is None: last=t; t+=d
                if x.find('pitch') is not None: L.append((last,x.find('grace') is None,x))
        for _,_,x in sorted(L,key=lambda q:q[:2]):
            if any(q.get('type')=='stop' for q in x.findall('tie')): continue
            p=x.find('pitch'); f=x.findtext('staff') or '1'; k=ac.setdefault(f,Acc(pc.key(b)))(p.findtext('step'),p.findtext('octave'),{'1':'#','2':'##','-1':'b','-2':'bb',None:''}[p.findtext('alter')])
            if k: a=E.Element('accidental'); a.text=k; at=x.findall('dot') or [x.find('type')]; at[-1].addnext(a)
def xml(pc):
    pc.S=pc.struck(); A,slurs=artic(pc); R=E.Element('score-partwise',version='3.1'); T=pc.text
    sub(sub(R,'work'),'work-title',T.get('title') or 'Parsifal, '+pc.name); c=sub(R,'identification'); sub(c,'creator','Richard Wagner',type='composer'); sub(c,'rights','Typed by eye from the vocal score by Joseph Rubinstein, Schott 1882. Draft.')
    bells=sorted({p.k for p in pc.P if p.k[0]=='G'}); ids=pc.lines+(['bells'] if bells else [])+['piano']; pl=sub(R,'part-list')
    for i,l in enumerate(ids): sub(sub(pl,'score-part',id=f'P{i+1}'),'part-name',{'bells':'Bells on stage','piano':'Piano'}.get(l) or pc.N[l][3].split(' (')[0])
    def head(m,b,clefs):
        sg=b==pc.a or pc.meter(b)!=pc.meter(b-1); kc=b==pc.a or pc.key(b)!=pc.key(b-1)
        if not(sg or kc): return
        at=sub(m,'attributes')
        if b==pc.a: sub(at,'divisions',DIV)
        if kc: k=sub(at,'key'); sub(k,'fifths',pc.key(b))
        if sg: t=sub(at,'time'); u,v=pc.meter(b).split('/'); sub(t,'beats',u); sub(t,'beat-type',v)
        if b==pc.a:
            if len(clefs)>1: sub(at,'staves',2)
            for i,c in enumerate(clefs): clef(at,c,i+1 if len(clefs)>1 else None)
    PL={}; ons={}                          # slurs of the piano: which voice carries each end, and a number that no overlapping slur has
    for p in pc.P:
        for t,_,c in p.notes():
            if c: ons.setdefault(p.k,set()).add(pc.abs(p.b,t))
    side=lambda k:k[0] in 'RUMDIA'
    def carrier(t,x):                      # a slur may begin or end in another voice, or in the other hand
        c=[k for k in ons if x in ons[k]]
        return min(c,key=lambda k:(k!=t,side(k)!=side(t),k)) if c else None
    busy=[]
    for t,L in slurs.items():
        if t in pc.V: PL.setdefault(t,[]).extend((x,w,i%6+1) for i,(a,z) in enumerate(L) for x,w in((a,'start'),(z,'stop'))); continue
        for a,z in L:
            ka,kz=carrier(t,a),carrier(t,z)
            if not ka or not kz or a>=z: continue
            n=next((n for n in range(1,17) if not any(m==n and a<=z2 and z>=a2 for a2,z2,m in busy)),1); busy.append((a,z,n))
            PL.setdefault(ka,[]).append((a,'start',n)); PL.setdefault(kz,[]).append((z,'stop',n))
    def slurmarks(k,xs):    # onsets -> notations
        out={}
        for x,w,n in PL.get(k,[]): out.setdefault(x,[]).append(lambda N,w=w,n=n:sub(N,'slur',type=w,number=n))
        return out
    first=True
    for pi,l in enumerate(ids[:len(pc.lines)]):
        pt=sub(R,'part',id=f'P{pi+1}'); ns=pc.V[l]; by={}; SL=slurmarks(l,None); gr={(b,q):[x.strip("^'()") for x in p] for b,q,k,p in pc.o['grace'] if k==l}
        for i,n in enumerate(ns): by.setdefault(n['bar'],[]).append(i)
        rs={}
        for b,q,d,p,w in pc.o['V'][l]: 
            if p=='r': rs.setdefault(b,[]).append((q,d))
        for b in range(pc.a,pc.z+1):
            m=sub(pt,'measure',number=b); head(m,b,[clefname(pc.N[l][2])])
            if pi==0:
                for B,q,w in pc.o['W']:
                    if B==b: mark(m,w,q,tempo=not w.startswith('('))
            for B,q,w in pc.marks.get(l,[]):
                if B==b: mark(m,w,q)
            v=Voice(pc,m,b,1); ev=[]
            for i in by.get(b,[]):
                n=ns[i]; s=n['syl']; nx=ns[i+1] if i+1<len(ns) else None; held=nx is not None and nx['syl']=='~'; nots=signs([a for u,z,a in A.get((l,b),[]) if u<=n['beat']<=z])+SL.get(pc.abs(b,n['beat']),[])
                j=i
                while j+1<len(ns) and ns[j+1]['syl'] in('_','~'): j+=1
                k=i
                while ns[k]['syl'] in('_','~') and k: k-=1
                mel=any(q['syl']=='_' for q in ns[k:j+1])
                if mel and i==k: nots.append(lambda N:sub(N,'slur',type='start',number=1))
                if mel and i==j and i>k: nots.append(lambda N:sub(N,'slur',type='stop',number=1))
                ly=None
                if s not in('_','~'):
                    pr=next((q['syl'] for q in reversed(ns[:i]) if q['syl'] not in('_','~')),''); g=s.endswith('-'); ly=({(0,1):'begin',(1,1):'middle',(1,0):'end',(0,0):'single'}[(int(pr.endswith('-')),int(g))],s.rstrip('-'),(not g) and j>i)
                ev.append(dict(q=n['beat'],l=n['len'],ps=[n['pitch']],ties=[(s=='~',held)],nots=nots,lyric=ly,grace=gr.get((b,n['beat']))))
            ev+=[dict(q=q,l=d,ps=None) for q,d in rs.get(b,[])]; ev.sort(key=lambda e:e['q'])
            if not by.get(b): ev=[]; v.note(F(0),v.sz,None,'whole',0)
            else: v.write(ev)
        accidentals(pc,pt)
    # ties of the piano: who starts them
    onset={}
    for n in pc.S: onset.setdefault((n['x'],midi(n['n'])),[]).append(n)
    goes={(n['x'],midi(n['n'])) for n in pc.S if n['tie']}; ended={(n['x']+n['l'],midi(n['n'])) for n in pc.S}
    def tie(x,l,p,f): m=midi(p); return (f and (x,m) in ended, (x+l,m) in goes)
    def events(b,k):
        ev=[]; gr={q:[x.strip("^'()") for x in p] for B,q,K,p in pc.o['grace'] if K==k and B==b}; SL=slurmarks(k,None); sf='U' if k[0] in 'RUMDIA' else 'L'
        prime={'U':['R1','U1','M1','D1'],'L':['L1','T1','S1']}[sf]; here={p.k for p in pc.P if p.b==b and any(p.ch)}; lead=next((v for v in prime if v in here),None)==k
        for p in sorted((p for p in pc.P if p.b==b and p.k==k),key=lambda p:p.q):
            x0=pc.abs(b,p.q); cl=lambda c:[n.strip("^'()") for n in c]
            def N(q): return signs([a for t in((k,sf) if lead else (k,)) for u,z,a in A.get((t,b),[]) if u<=q<=z])+SL.get(pc.abs(b,q),[])
            if not any(p.ch): ev.append(dict(q=p.q,l=p.d,ps=None)); continue
            if p.mode[:1]=='~':
                if plain(p.d): ev.append(dict(q=p.q,l=p.d,ps=1,trem=[(cl(c),s) for c,s in zip(p.ch,p.st)],beamsn=int(p.mode[1:]),nots=N(p.q),grace=gr.get(p.q)))
                else:       # no single note shows this length: two tremolos after each other
                    for q,d in pieces(p.q,p.d,F(1)): ev.append(dict(q=q,l=d,ps=1,trem=[(cl(c),s) for c,s in zip(p.ch,p.st)],beamsn=int(p.mode[1:]),nots=[]))
                continue
            its=[(p.ch[0],p.st[0])]*int(p.mode[1:]) if p.mode[:1]=='@' else list(zip(p.ch,p.st)); n=len(its); u=p.d/n; tm=runratio(p.d,n) if n>1 else None
            for i,(c,s) in enumerate(its):
                q=p.q+u*i; f=p.tied and i==0; nots=N(q)
                if p.roll: nots.append(lambda N:sub(N,'arpeggiate'))
                e=dict(q=q,l=u,ps=cl(c) or None,staves=s or None,ties=[tie(x0+u*i,u,y,f or z[0]=='^') for y,z in zip(cl(c),c)],nots=nots,grace=gr.get(q) if q in gr else None)
                if n>1: e['run']=(p.q,n); e['tm']=tm
                if n>1 and tm and i in(0,n-1): e['tup']='start' if i==0 else 'stop'
                ev.append(e)
        return ev
    if bells:
        pt=sub(R,'part',id=f'P{len(pc.lines)+1}')
        for b in range(pc.a,pc.z+1):
            m=sub(pt,'measure',number=b); head(m,b,['bass']); wrote=0
            for i,k in enumerate(bells):
                ev=events(b,k)
                if not any(e['ps'] for e in ev): continue
                if wrote: x=sub(m,'backup'); sub(x,'duration',round(pc.size(b)*DIV))
                Voice(pc,m,b,i+1).write([dict(e,staves=None) for e in ev]); wrote+=1
            if not wrote: v=Voice(pc,m,b,1); v.note(F(0),v.sz,None,'whole',0)
        accidentals(pc,pt)
    pt=sub(R,'part',id=f'P{len(ids)}'); C={1:staffclefs(pc,1),2:staffclefs(pc,2)}; vs=sorted({p.k for p in pc.P if p.k[0]!='G'})
    high={}; onstaff=set()                 # per voice and bar: the notes; per staff and bar: is there anything
    for n in pc.S:
        b=pc.bar(n['x'])[0]; high.setdefault((n['k'],b),[]).append(midi(n['n']))
        if n['k'][0]!='G': onstaff.add((n['st'],b))
    for b in range(pc.a,pc.z+1):
        m=sub(pt,'measure',number=b); head(m,b,[C[1][b],C[2][b]])
        if not pc.lines:
            for B,q,w in pc.o['W']:
                if B==b: mark(m,w,q,1,tempo=not w.startswith('('))
        for t in ('U','L',*vs):
            for B,q,w in pc.marks.get(t,[]):
                if B==b and not w.startswith('slur'): mark(m,w,q,1 if t=='U' or t[0] in 'RUMDIA' else 2)
        wrote=False
        for st in(1,2):
            ks=[k for k in vs if (k[0] in 'RUMDI')==(st==1) and any(p.b==b and p.k==k for p in pc.P)]; EV={k:events(b,k) for k in ks}; sung=[k for k in ks if any(e['ps'] for e in EV[k])]
            hi=lambda k:-sum(high.get((k,b),[]))/max(1,len(high.get((k,b),[])))
            sung.sort(key=hi)
            if not sung and (st,b) not in onstaff: sung=[None]
            for i,k in enumerate(sung):
                if wrote: x=sub(m,'backup'); sub(x,'duration',round(pc.size(b)*DIV))
                wrote=True; v=Voice(pc,m,b,(st-1)*4+min(i,3)+1,st,None if len(sung)<2 or k and k[0]=='A' else 'up' if i==0 else 'down')
                if k is None: v.note(F(0),v.sz,None,'whole',0)
                else: v.write([e for e in EV[k] if e['ps'] or i==0 or len(sung)<3])
        if b<pc.z and (C[1][b+1]!=C[1][b] or C[2][b+1]!=C[2][b]):
            at=sub(m,'attributes'); [clef(at,C[s][b+1],s) for s in(1,2) if C[s][b+1]!=C[s][b]]
    accidentals(pc,pt); os.makedirs(HERE+'/musicxml',exist_ok=True); fn=f'{HERE}/musicxml/parsifal-{pc.name}.musicxml'
    E.ElementTree(R).write(fn,xml_declaration=True,encoding='UTF-8',pretty_print=True); return fn
if __name__=='__main__':
    pc=Piece(sys.argv[1]); data(pc); make_midi(pc); fn=xml(pc); print(pc.name,pc.z-pc.a+1,'bars,',len(pc.lines),'singers, about',f'{pc.at(pc.end)/60:.1f} minutes at our speeds')
    if '--pdf' in sys.argv: import stretch_page; stretch_page.page(pc,fn,sys.argv[sys.argv.index('--pdf')+1])
    if '--sound' in sys.argv: import stretch_sound; stretch_sound.sound(pc,sys.argv[sys.argv.index('--sound')+1])
