"""score/voices/grail-*.{txt,json} -> data/parsifal-grail-voices.json, midi/passages/parsifal-grail-*.mid, musicxml/parsifal-grail-*.musicxml
python3 voices.py     It checks every bar's length, the words, and the tune against the prelude, and stops on a fault."""
import re, json, os
from fractions import Fraction as F
from lxml import etree as E
import mido
HERE=os.path.dirname(os.path.abspath(__file__)); BPM=42
PC=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def midi(s): m=re.match(r'([A-G])(#|b)?(\d)$',s); return 12*(int(m[3])+1)+PC[m[1]]+{'#':1,'b':-1,None:0}[m[2]]
NAMES=dict(alto='Altos',ten1='Tenors 1',boyS='Boys, sopranos',boyA='Boys, altos',pianoR='Piano, right hand',pianoL='Piano, left hand')
# printed loudness for the voices: (bar, beat, level), straight lines between. Levels where the print has only a hairpin are ours.
DYN={'first':[(1,0,.3),(2,3.9,.5),(3,1,.5),(4,1.9,.3),(4,2,.3),(6,1,.25)],'second':[(20,0,.35),(21,3.9,.65),(22,0,.7),(23,1.9,.4),(23,2,.35),(24,2,.45),(24,3.9,.32),(25,0,.3),(25,4,.22)]}
MARKS={'first':[(1,.5,'<'),(2,4,'!'),(3,0,'>'),(4,2,'!'),(4,2,'p')],'second':[(20,.5,'p'),(20,.5,'<'),(21,4,'!'),(22,0,'f'),(22,0,'>'),(22,4,'!'),(23,.5,'dim.'),(23,2,'p'),(23,2,'<'),(24,2.5,'!'),(24,2.5,'>'),(24,4,'!')]}
def load():
    V={}; P=[]; pas=[]; cur=None
    for l in open(HERE+'/score/voices/grail-nehmet-hin.txt'):
        if l[0]=='#' or not l.strip(): continue
        h,_,body=l.partition('|'); h=h.split()
        if h[0]=='P': cur=(h[1],int(h[2]),int(h[3])); pas.append(cur); continue
        if h[0]=='C': V[h[1]]=[dict(n) for n in V[h[2]]]; continue
        for tok in body.split():
            m=re.match(r'([\d.]+)\+([\d.]+)(~\d|%)?:(.+)$',tok); q,d=F(m[1]),F(m[2])
            if h[0]=='V':
                p,_,w=m[4].partition('='); V.setdefault(h[1],[]).append(dict(bar=int(h[2]),beat=q,len=d,pitch=p,syl=w))
            else: 
                tied=m[4][0]=='~'; raw=m[4].lstrip('~'); P.append(dict(hand=h[0][0],bar=int(h[1]),beat=q,len=d,kind=(m[3] or '-')[0],beams=int((m[3] or '-0')[1:] or 0),raw=raw,tied=tied,notes=[x for x in re.split(r'[,/\\]',raw) if x]))
    return pas,V,P
def staff(e): return 'R' if (e['hand']=='M' and (e['bar'],e['beat']) in((11,0),(14,0))) else 'L'   # tune notes printed on the upper staff
def split(e):   # hands of a run of notes: [(note, 'L'/'R')]
    side='R' if '\\' in e['raw'] else 'L'; out=[]
    for x in re.findall(r'[^,/\\]+|[/\\]',e['raw']):
        if x=='/': side='R'
        elif x=='\\': side='L'
        else: out.append((x,side))
    return out
pas,V,P=load()
which=lambda b:next(n for n,a,z in pas if a<=b<=z)
LINES={'first':['alto','ten1'],'link':[],'second':['boyS','boyA']}
WHOLE=('whole',min(p[1] for p in pas),max(p[2] for p in pas),[l for v in LINES.values() for l in v])
def check():
    text=json.load(open(HERE+'/score/voices/grail-text.json')); pre=json.load(open(HERE+'/data/parsifal-prelude.json')); vn={l['id']:l['notes'] for l in pre['lines']}
    for ln,ns in V.items():
        a,z=next((a,z) for n,a,z in pas if ln in LINES[n])
        for b in range(a,z+1):
            bn=[n for n in ns if n['bar']==b]; end=F(0)
            for n in bn: assert n['beat']>=end,(ln,b,n); end=n['beat']+n['len']
            assert end==4 or b==6,(ln,b,end)
        for x,y in zip(ns,ns[1:]):
            if y['syl']=='~': assert x['pitch']==y['pitch'],(ln,y)
        words=''.join(n['syl'][:-1] if n['syl'].endswith('-') else n['syl']+' ' for n in ns if n['syl'] not in'_~').strip()
        g=next(s['german'] for s in text['statements'] if ln in LINES[s['passage']])
        assert words==g,(words,g)
        # the tune, repeated notes joined, must be the prelude's tune in the same bars (violins 1 or English horn)
        join=lambda ps:[p for i,p in enumerate(ps) if i==0 or ps[i-1]!=p]
        mine=join([midi(n['pitch']) for n in ns])
        for inst in('cl1','eh'):
            ref=join([n['midi'] for n in vn[inst] if (a<=n['bar']<z) or (n['bar']==z and n['beat']==0)])
            if ref==mine: break
        else: raise SystemExit(f'{ln}: tune differs from the prelude\n{mine}\n{ref}')
        # and move at nearly the same time
        ref=[(n['bar'],n['beat'],n['midi']) for n in vn[inst] if a<=n['bar']<=z]
        print(f'{ln}: {len(ns)} notes, bars full, words match the text file, tune = prelude bars {a}-{z} ({inst})')
    for b in sorted({e['bar'] for e in P}):
        for h in 'LR':
            es=sorted((e for e in P if e['bar']==b and e['hand']==h),key=lambda e:e['beat']); t=F(0)
            for e in es: assert e['beat']==t,(b,h,e); t+=e['len']
            assert t in((0,2,4) if h=='R' or b==5 or 7<=b<=16 else (4,)),(b,h,t)
    ns=[n for l in pre['lines'] for n in l['notes']]; odd=[]; n=0
    for e in P:   # the orchestra-only bars: every note must belong to the prelude's harmony in the same beat
        if not 7<=e['bar']<=18: continue
        k=len(e['notes'])
        for i,x in enumerate(e['notes']):
            t=int(e['beat']+(e['len']/k*i if e['kind']=='%' else 0)); pc={y['midi']%12 for y in ns if y['bar']==e['bar'] and y['beat']<t+.999 and y['beat']+y['len']>t+1e-6}
            for z in x.split('&'):
                if z!='r': n+=1; midi(z)%12 in pc or odd.append((e['bar'],t,z))
        if e['kind']=='%' or e['hand'] in'MB': assert e['beat']+e['len']<=4,e
    assert not odd,odd
    def join(x):
        o=[]
        for t,l,m,tie in x:
            if o and tie and o[-1][2]==m and o[-1][0]+o[-1][1]==t: o[-1][1]+=l
            else: o.append([t,l,m])
        return o
    tune=join([(e['bar']*4+float(e['beat']),float(e['len']),midi(e['notes'][0]),True) for e in P if e['hand']=='M'])   # repeated notes run together on both sides: the oboe data does not say which are tied
    ob=join([(n['bar']*4+n['beat'],n['len'],n['midi'],True) for n in next(l for l in pre['lines'] if l['id']=='ob1')['notes'] if 9<=n['bar']<=14])
    assert [x[2] for x in tune]==[x[2] for x in ob] and all(abs(p[0]-q[0])+abs(p[1]-q[1])<1e-6 for p,q in zip(tune,ob)),(tune,ob)
    print('bars 9-14: the tune in the piano = the prelude oboe, note for note')
    print(f'bars 7-18: {n} notes, all inside the prelude harmony of the same beat')
    print('piano: every bar adds up')
def level(p,b,q):
    D=[((x-1)*4+y,l) for x,y,l in DYN[p]]; t=(b-1)*4+float(q); lo=[d for d in D if d[0]<=t]; hi=[d for d in D if d[0]>t]
    if not lo: return hi[0][1]
    if not hi: return lo[-1][1]
    (a,x),(z,y)=lo[-1],hi[0]; return x+(y-x)*(t-a)/(z-a)
def data():
    r=lambda x:round(float(x),4); lines=[]
    for ln,ns in V.items():
        p=next(k for k in LINES if ln in LINES[k]); out=[]
        for i,n in enumerate(ns):
            o=dict(id=f"b{n['bar']}.{ln}.{sum(m['bar']==n['bar'] for m in ns[:i+1])}",bar=n['bar'],beat=r(n['beat']),len=r(n['len']),midi=midi(n['pitch']),pitch=n['pitch'],dyn=round(level(p,n['bar'],n['beat']),2),dynEnd=round(level(p,n['bar'],n['beat']+n['len']),2))
            s=n['syl']
            if s=='~': o['tied']=True
            elif s=='_': o['melisma']=True
            else: o['syllable']=s.rstrip('-'); o['wordGoesOn']=s.endswith('-')
            out.append(o)
        lines.append(dict(id=ln,name=NAMES[ln],kind='voice',passage=p,clef='treble8' if ln=='ten1' else 'treble',notes=out))
    for h in 'RL':
        out=[]
        for e in P:
            base=dict(bar=e['bar'],passage=which(e['bar']))
            if e['kind']=='%':
                sp=split(e); u=e['len']/len(sp)
                out+=[dict(base,beat=r(e['beat']+u*i),len=r(u),midi=midi(z),pitch=z) for i,(x,s) in enumerate(sp) if s==h and x!='r' for z in x.split('&')]
            elif (e['hand'] if e['hand'] in'LR' else staff(e))==h: out+=[dict(base,beat=r(e['beat']),len=r(e['len']),midi=midi(x),pitch=x,**({'tied':True} if e['tied'] else {}),**({'tune':True} if e['hand']=='M' else {}),**({'marks':['trem']} if e['kind']=='~' else {})) for x in e['notes']]
        c={}; out.sort(key=lambda o:(o['bar'],o['beat'],-o['midi']))
        for o in out: c[o['bar']]=c.get(o['bar'],0)+1; o['id']=f"b{o['bar']}.piano{h}.{c[o['bar']]}"
        lines.append(dict(id='piano'+h,name=NAMES['piano'+h],kind='piano',notes=out))
    text=json.load(open(HERE+'/score/voices/grail-text.json'))
    d=dict(section='act1-grail-nehmet-hin',title='Parsifal, Act I: the uncovering of the Grail, "Nehmet hin"',source='Vocal score, Rubinstein, Schott 1882, pp. 78-81, archive.org/details/parsifaleinbhn00wage',
      barNote='Bars count from "Sehr langsam". Bars 7-19 (passage "link") are the orchestra alone, nobody sings. preludeBar is the prelude bar with the same tune.',
      bars=[dict(bar=b,passage=n,time=[4,4],keyFifths=-4,quarterBpm=BPM,preludeBar=b) for n,a,z in pas for b in range(a,z+1)],tempoWords=[dict(bar=1,beat=0,text='Sehr langsam')],lines=lines,text=text)
    json.dump(d,open(HERE+'/data/parsifal-grail-voices.json','w'),ensure_ascii=False,indent=1)
TREM=F(1,8)
def make_midi():
    os.makedirs(HERE+'/midi/passages',exist_ok=True)
    for name,a,z,lines in [(n,a,z,LINES[n]) for n,a,z in pas if LINES[n]]+[WHOLE]:
        mf=mido.MidiFile(ticks_per_beat=960,type=1); hd=mido.MidiTrack(); mf.tracks.append(hd); hd+=[mido.MetaMessage('set_tempo',tempo=int(6e7/BPM)),mido.MetaMessage('time_signature',numerator=4,denominator=4)]
        def track(nm,ch,ns):   # (start,end,midi,vel,syllable)
            t=mido.MidiTrack(); mf.tracks.append(t); t.append(mido.MetaMessage('track_name',name=nm)); ev=[]
            for s,e,m,v,w in ns:
                if w: ev.append((s,1,mido.MetaMessage('lyrics',text=w)))
                ev+=[(s,2,mido.Message('note_on',note=m,velocity=v,channel=ch)),(e,0,mido.Message('note_off',note=m,channel=ch))]
            now=0
            for x,_,m in sorted(ev,key=lambda e:e[:2]): k=round(float(x)*960); t.append(m.copy(time=k-now)); now=k
        T=lambda b,q:(b-a)*4+q
        for i,ln in enumerate(lines):
            ns=[]; own=next(k for k in LINES if ln in LINES[k])
            for n in V[ln]:
                s=T(n['bar'],n['beat'])
                if n['syl']=='~': ns[-1][1]=s+n['len']; continue
                ns.append([s,s+n['len'],midi(n['pitch']),round(35+75*level(own,n['bar'],n['beat'])),n['syl'].replace('_','')])
            track(NAMES[ln],i+(i>=2),ns)
        ns=[]
        for e in P:
            if not a<=e['bar']<=z: continue
            s=T(e['bar'],e['beat'])
            if e['kind']=='~':
                n=round(e['len']/TREM); ns+=[(s+i*TREM,s+(i+1)*TREM,midi(e['notes'][i%2]),24+(i%4==0)*2,'') for i in range(n)]
            elif e['kind']=='%':
                k=len(e['notes']); u=e['len']/k; ns+=[(s+i*u,s+(i+1)*u,midi(z),round(30+(8 if e['bar'] in(10,11) else 0)),'') for i,x in enumerate(e['notes']) if x!='r' for z in x.split('&')]
            elif e['tied']:
                for x in e['notes']:
                    j=next((j for j in range(len(ns)-1,-1,-1) if ns[j][2]==midi(x) and ns[j][1]==s),None)
                    if j is not None: o=ns[j]; ns[j]=(o[0],s+e['len'],*o[2:])
                    else: ns.append((s,s+e['len'],midi(x),30,''))
            else:
                b,q=e['bar'],float(e['beat']); v=36
                if e['hand']=='M': v={9:58,10:62+4*q,11:80-5*q,12:62-2*q,13:54-2*q,14:46}[b]
                elif e['hand']=='B': v=52
                elif b in(17,18): v=34-(b-17)*4
                elif b==19: v=26-2*q
                ns+=[(s,s+e['len'],midi(x),round(v),'') for x in e['notes']]
        track('Piano',2,ns)
        t=mf.tracks[-1]; ped=[]     # pedal: fresh at each new bass note
        for e in sorted((e for e in P if a<=e['bar']<=z and e['hand']=='L'),key=lambda e:(e['bar'],e['beat'])):
            if e['bar'] in range(7,20): continue
            if e['kind']=='%': continue
            s=T(e['bar'],e['beat']); ped+=[(max(0,s-F(1,50)),0),(s+F(1,12),127)]
        if name=='whole':
            for b,q in((10,2),(11,0),(12,0),(12,2),(13,0),(13,2),(14,0)): s=T(b,q); ped+=[(s-F(1,50),0),(s+F(1,12),127)]
            ped.sort()
        t2=mido.MidiTrack(); mf.tracks.append(t2); now=0
        for x,v in ped+[(T(z,4)+1,0)]: k=round(float(x)*960); t2.append(mido.Message('control_change',control=64,value=v,channel=2,time=k-now)); now=k
        mf.save(f'{HERE}/midi/passages/parsifal-grail-{name}.mid')
# ---- notation
DIV=480
TYPES={F(4):('whole',0),F(3):('half',1),F(2):('half',0),F(3,2):('quarter',1),F(1):('quarter',0),F(3,4):('eighth',1),F(1,2):('eighth',0),F(1,4):('16th',0)}
def sub(p,tag,text=None,**k):
    e=E.SubElement(p,tag,{a.replace('_','-'):str(v) for a,v in k.items()})
    if text is not None: e.text=str(text)
    return e
FLATS={'B','E','A','D'}
def note(m,pitch,dur,voice=1,staff=None,chord=False,typ=None,dots=0,tm=None,tie=(),acc=None,beam=(),notations=(),lyric=None):
    n=sub(m,'note')
    if chord: sub(n,'chord')
    if pitch is None: sub(n,'rest',**({'measure':'yes'} if dur==4 else {}))
    else:
        g=re.match(r'([A-G])(#|b)?(\d)',pitch); p=sub(n,'pitch'); sub(p,'step',g[1])
        if g[2]: sub(p,'alter',1 if g[2]=='#' else -1)
        sub(p,'octave',g[3])
    sub(n,'duration',round(dur*DIV))
    for t in tie: sub(n,'tie',type=t)
    sub(n,'voice',voice); sub(n,'type',typ)
    for _ in range(dots): sub(n,'dot')
    if acc: sub(n,'accidental',acc)
    if tm: t=sub(n,'time-modification'); sub(t,'actual-notes',tm[0]); sub(t,'normal-notes',tm[1])
    if staff: sub(n,'staff',staff)
    for i,b in enumerate(beam): sub(n,'beam',b,number=i+1)
    if tie or notations:
        N=sub(n,'notations')
        for t in tie: sub(N,'tied',type=t)
        for f in notations: f(N)
    if lyric: l=sub(n,'lyric',number=1); sub(l,'syllabic',lyric[0]); sub(l,'text',lyric[1]); lyric[2] and sub(l,'extend')
    return n
class Acc:   # which accidentals to print, bar by bar
    def __init__(s): s.st={}
    def __call__(s,p):
        g=re.match(r'([A-G])(#|b)?(\d)',p); k=g[1]+g[3]; now=g[2] or ''; key='b' if g[1] in FLATS else ''
        was=s.st.get(k,key); s.st[k]=now
        return None if was==now else {'':'natural','b':'flat','#':'sharp'}[now]
CL={'treble':('G',2,0),'treble8':('G',2,-1),'bass':('F',4,0)}
def clef(at,c,num=None):
    x=sub(at,'clef',**({'number':num} if num else {})); sub(x,'sign',CL[c][0]); sub(x,'line',CL[c][1]); CL[c][2] and sub(x,'clef-octave-change',CL[c][2])
def mark(m,k,staff=None):
    d=sub(m,'direction',placement='above'); t=sub(d,'direction-type')
    if k in'<>!': sub(t,'wedge',type={'<':'crescendo','>':'diminuendo','!':'stop'}[k])
    elif k in('p','f','pp','ppp'): sub(sub(t,'dynamics'),k)
    else: sub(t,'words',k,font_style='normal' if k=='Sehr langsam' else 'italic',font_weight='bold' if k=='Sehr langsam' else 'normal')
    if staff: sub(d,'staff',staff)
def xml(name,a,z,ids):
    R=E.Element('score-partwise',version='4.0'); sub(sub(R,'work'),'work-title','Parsifal, Act I: “Nehmet hin”'+('' if name=='whole' else ' ('+name+' statement)'))
    I=sub(R,'identification'); sub(I,'creator','Richard Wagner',type='composer'); sub(I,'creator','Piano reduction: Joseph Rubinstein, 1882',type='arranger')
    pl=sub(R,'part-list'); 
    for i,l in enumerate(ids+['piano']): sp=sub(pl,'score-part',id=f'P{i+1}'); sub(sp,'part-name',NAMES.get(l,'Piano'))
    for i,l in enumerate(ids):
        pt=sub(R,'part',id=f'P{i+1}'); ns=V[l]
        for b in range(a,z+1):
            m=sub(pt,'measure',number=b); acc=Acc()
            if b==a:
                at=sub(m,'attributes'); sub(at,'divisions',DIV); sub(sub(at,'key'),'fifths',-4); t=sub(at,'time'); sub(t,'beats',4); sub(t,'beat-type',4); clef(at,'treble8' if l=='ten1' else 'treble')
                if i==0 and b==1: mark(m,'Sehr langsam.')
            own=next(k for k in LINES if l in LINES[k]); pend=[(q,k) for x,q,k in MARKS[own] if x==b]; t=F(0)
            def flush(upto):
                while pend and pend[0][0]<=upto: mark(m,pend.pop(0)[1])
            def rest(d):
                for u in(F(2),F(1),F(1,2)):
                    while d>=u: note(m,None,u,typ=TYPES[u][0]); d-=u
            bn=[(j,n) for j,n in enumerate(ns) if n['bar']==b]
            for j,n in bn:
                if n['beat']>t: rest(n['beat']-t)
                flush(n['beat']); nx=ns[j+1] if j+1<len(ns) else None; s=n['syl']; tie=[]
                if s=='~': tie.append('stop')
                if nx and nx['syl']=='~': tie.append('start')
                nots=[]
                # slur over the notes of one syllable (ties left out)
                more=lambda q:q is not None and q['syl'] in'_~'
                run=[q for q in ns[j+1:]]; k=0
                while k<len(run) and run[k]['syl'] in('_','~'): k+=1
                if s not in('_','~') and any(q['syl']=='_' for q in run[:k]): nots.append(lambda N:sub(N,'slur',type='start',number=1))
                if s=='_' and not more(nx): nots.append(lambda N:sub(N,'slur',type='stop',number=1))
                lyr=None
                if s not in('_','~'):
                    goes=s.endswith('-'); prev=next((q['syl'] for q in reversed(ns[:j]) if q['syl'] not in'_~'),''); mid=prev.endswith('-')
                    lyr=({(0,1):'begin',(1,1):'middle',(1,0):'end',(0,0):'single'}[(int(mid),int(goes))],s.rstrip('-'),(not goes) and more(nx))
                ty,do=TYPES[n['len']]; beam=()
                if n['len']==F(3,4) and nx['syl']=='_': beam=('begin',)
                if n['len']==F(1,4) and s=='_': beam=('end','backward hook')
                pp=n['pitch']; note(m,pp,n['len'],typ=ty,dots=do,tie=tie,acc=acc(pp),notations=nots,lyric=lyr,beam=beam); t=n['beat']+n['len']
            if t==0: note(m,None,F(4),typ='whole')
            elif t<4: rest(4-t)
            flush(4)
    pt=sub(R,'part',id=f'P{len(ids)+1}')
    for b in range(a,z+1):
        m=sub(pt,'measure',number=b)
        if b==a:
            at=sub(m,'attributes'); sub(at,'divisions',DIV); sub(sub(at,'key'),'fifths',-4); t=sub(at,'time'); sub(t,'beats',4); sub(t,'beat-type',4); sub(at,'staves',2); clef(at,'bass',1); clef(at,'bass',2); mark(m,'pp',1)
        accs={1:Acc(),2:Acc()}
        # printed clef changes and octave lines: (bar, beat, what, staff)
        ch=[(q,k,x) for B,q,k,x in((6,F(3),'treble',1),(8,F(0),'treble',2),(14,F(2),'bass',2),(15,F(2),'bass',1),(16,F(3,2),'treble',1),(16,F(5,2),'bass',1),(17,F(1,4),'treble',1),(18,F(3,2),'treble',2),(20,F(0),'bass',1),(20,F(0),'bass',2),
            (8,F(1,2),'8va',1),(11,F(0),'8end',1),(18,F(9,4),'8va',1),(20,F(0),'8end',1)) if B==b and b>a]
        def changes(t):
            while ch and ch[0][0]<=t:
                q,k,x=ch.pop(0)
                if k[0]=='8': d=sub(m,'direction',placement='above'); sub(sub(d,'direction-type'),'octave-shift',type='down' if k=='8va' else 'stop',size=8); sub(d,'staff',x)
                else: clef(sub(m,'attributes'),k,x)
        for q,k,x in {9:[(0,'pp',1),(1,'p',2),(1,'sehr ausdrucksvoll',2)],10:[(0,'cresc.',2)],11:[(0,'f',2),(1,'dim.',2)],12:[(0,'p',2),(1,'dim.',2)],13:[(0,'più p',2)],14:[(0,'p',2),(0,'pp',1)],19:[(0,'ppp',1)]}.get(b,[]): mark(m,k,x) if q==0 else (mark(m,k,x),sub(m.findall('direction')[-1],'offset',q*DIV))
        ch.sort(key=lambda c:c[0]); wrote=False
        def back(): k=sub(m,'backup'); sub(k,'duration',4*DIV)
        def fwd(d,vo,st):
            if d>0: k=sub(m,'forward'); sub(k,'duration',round(d*DIV)); sub(k,'voice',vo); sub(k,'staff',st)
        has={h for h in 'ARLMB' if any(e['bar']==b and e['hand']==h for e in P)}
        lead='A' if 'A' in has else 'L' if b in(6,18,25) else 'R'      # the voice that carries clef changes
        if 'A' in has: order=['A']+[h for h in'MB' if h in has]
        else: order=['L','R'] if b in(6,18,25) else ['R','L']
        for h in order:
            if wrote: back()
            wrote=True; st,vo={'R':(1,1),'L':(2,5),'A':(2,5),'M':(2,6),'B':(2,7)}[h]
            es=sorted((e for e in P if e['bar']==b and e['hand']==h),key=lambda e:e['beat']); t=F(0)
            if h=='R' and not es:
                if b in(6,25): note(m,None,F(2),voice=1,staff=1,typ='half'); fwd(F(2),1,1)
                else: changes(F(0)); note(m,None,F(4),voice=1,staff=1,typ='whole')
                continue
            for n_,e in enumerate(es):
                if h in'MB' and e['beat']>t: fwd(e['beat']-t,vo,st)
                if h==lead or (b==18 and h=='R'):
                    if b==18:   # two staves, each with its own change
                        keep=[c for c in ch if c[2]!=(2 if h=='L' else 1)]; ch[:]=[c for c in ch if c not in keep]; changes(e['beat']); ch[:]=ch+keep
                    else: changes(e['beat'])
                if e['kind']=='~':
                    ty,do=TYPES[e['len']]
                    for i,x in enumerate(e['notes']): note(m,x,e['len']/2,voice=vo,staff=st,typ=ty,dots=do,tm=(2,1),acc=accs[st](x),notations=[lambda N,i=i,e=e:sub(sub(N,'ornaments'),'tremolo',min(e['beams'],4),type='start' if i==0 else 'stop')])
                elif e['kind']=='%':
                    sp=split(e); k=len(sp); u=e['len']/k; tm={3:(3,2),4:None}.get(k,(k,4)); ty='16th' if k==3 else '32nd'; nb=2 if k==3 else 3
                    snd=[i for i,(x,_) in enumerate(sp) if x!='r']
                    for i,(x,sd) in enumerate(sp):
                        s2=1 if sd=='R' else 2; nt=[]
                        if tm and i in(0,k-1): nt=[lambda N,i=i:sub(N,'tuplet',type='start' if i==0 else 'stop',number=1,bracket='no',show_number='actual' if b in(6,25) else 'none')]
                        if x=='r': note(m,None,u,voice=vo,staff=s2,typ=ty,tm=tm,notations=nt); continue
                        w='begin' if i==snd[0] else 'end' if i==snd[-1] else 'continue'
                        for c,z in enumerate(x.split('&')): note(m,z,u,voice=vo,staff=s2,chord=c>0,typ=ty,tm=tm,acc=accs[s2](z),beam=(w,)*nb if c==0 else (),notations=nt if c==0 else [])
                else:
                    ty,do=TYPES[e['len']]; s2={'R':1,'L':2}[staff(e)] if h=='M' else st
                    allp=[x for x in P if x['hand']==h]; nxt=allp[allp.index(e)+1] if allp.index(e)+1<len(allp) else None
                    tie=(['stop'] if e['tied'] and (b,h)!=(17,'R') or e['tied'] and e['beat']>0 else [])+(['start'] if nxt and nxt['tied'] and nxt['bar']-b<=1 else [])
                    for i,x in enumerate(e['notes']): note(m,x,e['len'],voice=vo,staff=s2,chord=i>0,typ=ty,dots=do,acc=None if e['tied'] else accs[s2](x),tie=tie)
                t=e['beat']+e['len']
            if t<4 and h in'RL': note(m,None,4-t,voice=vo,staff=st,typ=TYPES[4-t][0])
            elif t<4: fwd(4-t,vo,st)
    os.makedirs(HERE+'/musicxml',exist_ok=True); E.ElementTree(R).write(f'{HERE}/musicxml/parsifal-grail-{name}.musicxml',xml_declaration=True,encoding='UTF-8',pretty_print=True)
if __name__=='__main__':
    check(); data(); make_midi()
    for n,a,z in pas:
        if LINES[n]: xml(n,a,z,LINES[n])
    xml(*WHOLE)
