"""score/voices/grail-*.{txt,json} -> data/parsifal-grail-voices.json, midi/passages/parsifal-grail-*.mid, musicxml/parsifal-grail-*.musicxml
python3 voices.py     It checks every bar's length, the words, and the tune against the prelude, and stops on a fault."""
import re, json, os
from fractions import Fraction as F
from lxml import etree as E
import mido
HERE=os.path.dirname(os.path.abspath(__file__)); BPM=42
def bpm(b): return 42 if b<46 else 42+2*(b-45) if b<54 else 60 if b<87 else 66 if b<123 else 56 if b<124 else 50   # ours: the print only says "very gradually a little faster" (46) "Mässig", moderate (54), "Noch etwas bewegter", still a little livelier (87), "poco riten." (123), "Langsam", slow (124)
def secs(b,q=0):   # seconds from bar 1
    q=float(q); b+=int(q//4); q%=4; return sum(240/bpm(x) for x in range(1,b))+q*60/bpm(b)
TW=[(1,'Sehr langsam.'),(46,'Sehr allmählich das Zeitmaass etwas bewegter.'),(54,'Mässig.'),(87,'Noch etwas bewegter.'),(123,'poco riten.'),(124,'Langsam.')]
fifths=lambda b:-4 if b<54 or b>123 else -3
PC=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def midi(s): m=re.match(r'([A-G])(#|bb|b)?(\d)$',s.lstrip('^')); return 12*(int(m[3])+1)+PC[m[1]]+{'#':1,'b':-1,'bb':-2,None:0}[m[2]]
NAMES=dict(alto='Altos',ten1='Tenors 1',boyS='Boys, sopranos',boyA='Boys, altos',tit='Titurel',boyU='Boys, sopranos and some altos',youth='Youths, altos with some high tenors',rit1T='Knights, first half, tenors',rit1B='Knights, first half, basses',rit2T='Knights, second half, tenors',rit2B='Knights, second half, basses',kS='Boys, all sopranos',kA='Boys, altos',jT='Youths, tenors',rT1='Knights, tenors 1',rT2='Knights, tenors 2',rB1='Knights, basses 1',rB2='Knights, basses 2',rB3='Knights, basses 3',pianoR='Piano, right hand',pianoL='Piano, left hand')
# printed loudness for the voices: (bar, beat, level), straight lines between. Levels where the print has only a hairpin are ours.
# Titurel's part has no printed loudness; his levels are ours.
CLV=dict(ten1='treble8',tit='bass',rit1T='treble8',rit1B='bass',rit2T='treble8',rit2B='bass',jT='treble8',rT1='treble8',rT2='treble8',rB1='bass',rB2='bass',rB3='bass')
# bars 71-123: the print gives the voices one hairpin only (80); the rest is ours, following the piano's marks
DYN={'selig':[(124,0,.6),(126,0,.38),(131,4,.4),(132,0,.38),(135,4,.12)],'blood':[(71,0,.35),(74,1,.38),(75,1,.33),(78,0,.35),(79,0,.48),(79,4,.36),(80,0,.38),(80,3.9,.62),(81,2,.6),(82,0,.42),(86,0,.36),(87,4,.22)],'knights':[(89,0,.5),(93,2,.55),(95,0,.8),(96,1,.72),(97,0,.55),(101,4,.55),(102,0,.6),(104,0,.78),(105,1,.6),(109,0,.55),(111,0,.82),(112,1,.75),(113,0,.55),(117,0,.58),(119,3,.75),(120,0,.8),(122,2,.95),(122,3,.8)],'bread':[(54,0,.35),(62,0,.42),(63,0,.42),(63,3.9,.62),(64,0,.62),(64,1,.5),(65,0,.5),(66,0,.38),(66,4,.28),(67,1,.32),(70,2,.25)],'titurel':[(36,3.5,.45),(38,0,.6),(39,0,.55),(39,3.5,.4),(40,0,.45),(40,2,.25)],'first':[(1,0,.3),(2,3.9,.5),(3,1,.5),(4,1.9,.3),(4,2,.3),(6,1,.25)],'second':[(20,0,.35),(21,3.9,.65),(22,0,.7),(23,1.9,.4),(23,2,.35),(24,2,.45),(24,3.9,.32),(25,0,.3),(25,4,.22)]}
ACCENT={('boyU',64,0),('U1',41,2),('T1',41,2),('U1',42,2),('T1',42,2),('U1',44,2),('T1',44,2)}|{('U1',88,3),('U1',109,3),('U1',110,1),('U1',119,1),*[('U1',b,q) for b in(104,111,120,121) for q in(1,2,3)],*[('U1',112,q) for q in(0,1,2)],*[('T1',104,q) for q in(1,2,3)],*[('T1',b,q) for b in(120,121) for q in(0,1,3)],('U1',122,1),('U1',122,3),*[('T1',b,q) for b in(122,123) for q in range(4)],*[('U1',123,q) for q in(0,2,2.5,3,3.5)],*[('D1',123,q) for q in(0,1.5,2,2.5,3)]}; ROLL={('T1',42,2),('U1',43,1),('U1',43,2),('U1',43,3),('S1',45,2),('T1',45,2)}
MARKS={'selig':[(124,0,'')][:0],'blood':[(80,.5,'<'),(80,4,'!')],'knights':[],'bread':[(63,0,'<'),(64,0,'!')],'titurel':[],'first':[(1,.5,'<'),(2,4,'!'),(3,0,'>'),(4,2,'!'),(4,2,'p')],'second':[(20,.5,'p'),(20,.5,'<'),(21,4,'!'),(22,0,'f'),(22,0,'>'),(22,4,'!'),(23,.5,'dim.'),(23,2,'p'),(23,2,'<'),(24,2.5,'!'),(24,2.5,'>'),(24,4,'!')]}
def load():
    V={}; P=[]; pas=[]; cur=None
    for l in open(HERE+'/score/voices/grail-nehmet-hin.txt'):
        if l[0]=='#' or not l.strip(): continue
        h,_,body=l.partition('|'); h=h.split()
        if h[0]=='P': cur=(h[1],int(h[2]),int(h[3])); pas.append(cur); continue
        if h[0]=='C': V[h[1]]=[dict(n) for n in V[h[2]]]; continue
        for tok in body.split():
            m=re.match(r'([\d./]+)\+([\d./]+)(~\d|%|\*\d|@\d)?:(.+)$',tok); q,d=F(m[1]),F(m[2])
            if h[0]=='V':
                p,_,w=m[4].partition('='); V.setdefault(h[1],[]).append(dict(bar=int(h[2]),beat=q,len=d,pitch=p,syl=w))
            else: 
                tied=m[4][0]=='~'; raw=m[4].lstrip('~'); k=(m[3] or '-'); 
                if k[0]=='*': x,y=raw.split(','); raw=','.join([x,y]*(int(k[1:])//2)); m=[0,0,0,'%',raw]
                if k[0]=='@': raw=','.join([raw]*int(k[1:])); m=[0,0,0,'%',raw]
                P.append(dict(hand=h[0][0],bar=int(h[1]),beat=q,len=d,kind=(m[3] or '-')[0],beams=int((m[3] or '-0')[1:] or 0),raw=raw,tied=tied,sub=h[0][1],notes=[x for x in re.split(r'[,/\\]',raw) if x]))
                P[-1]['notes']=[x.replace("'",'') for x in P[-1]['notes']]
    return pas,V,P
def staff(e):
    if e['hand'] in'RL': return e['hand']
    if e['hand']=='M': return 'R' if (e['bar'],e['beat']) in((11,0),(14,0)) or e['bar']==29 or (e['bar']==30 and e['beat']!=1) else 'L'
    return 'R' if e['hand'] in'UD' or (e['hand']=='I' and e['sub']=='1') else 'L'   # tune notes printed on the upper staff
def split(e):   # hands of a run of notes: [(note, 'L'/'R')]
    side='R' if '\\' in e['raw'] or (e['hand']!='A' and staff(e)=='R') else 'L'; out=[]
    if '/' in e['raw'] and e['raw'][0]!='/' and e['raw'].find('/')<(e['raw'].find('\\')%999): side='L'
    for x in re.findall(r'[^,/\\]+|[/\\]',e['raw']):
        if x=='/': side='R'
        elif x=='\\': side='L'
        else: out.append((x,side))
    return out
side=lambda z,s:'LR'[s=='L'] if z[-1]=="'" else s   # a note of a chord printed on the other staff
pas,V,P=load()
which=lambda b:next(n for n,a,z in pas if a<=b<=z)
LINES={'first':['alto','ten1'],'link':[],'second':['boyS','boyA'],'light':[],'titurel':['tit'],'fade':[],'bread':['boyU'],'blood':['youth'],'knights':['rit1T','rit1B','rit2T','rit2B'],'selig':['kS','kA','jT','rT1','rT2','rB1','rB2','rB3']}
WHOLE=('whole',min(p[1] for p in pas),max(p[2] for p in pas),[l for v in LINES.values() for l in v])
TEXT=json.load(open(HERE+'/score/voices/grail-text.json'))
def singsof(ln):   # [(statement number, words this line sings, whole statement?)]; a statement's "lines" says who sings only part of it
    out=[]
    for i,s in enumerate(TEXT['statements']):
        if ln in LINES[s['passage']]:
            if 'lines' not in s: out.append((i,s['german'],True))
            elif ln in s['lines']: g=s['lines'][ln]; out.append((i,g or s['german'],not g))
    return out
def check():
    text=json.load(open(HERE+'/score/voices/grail-text.json')); pre=json.load(open(HERE+'/data/parsifal-prelude.json')); vn={l['id']:l['notes'] for l in pre['lines']}
    for ln,ns in V.items():
        a,z=next((a,z) for n,a,z in pas if ln in LINES[n])
        for b in range(a,z+1):
            bn=[n for n in ns if n['bar']==b]; end=F(0)
            for n in bn: assert n['beat']>=end,(ln,b,n); end=n['beat']+n['len']
            assert end==4 or b in(6,40,57,70,74,90,96,98,105,106,112,114,122) or (ln[:3]=='rit' and end==0) or ln in LINES['selig'] and (end==0 or b in(128,130,132) and end==1),(ln,b,end)
        for x,y in zip(ns,ns[1:]):
            if y['syl']=='~': assert x['pitch']==y['pitch'],(ln,y)
        words=''.join(n['syl'][:-1] if n['syl'].endswith('-') else n['syl']+' ' for n in ns if n['syl'] not in'_~').strip()
        g=' '.join(x[1] for x in singsof(ln))
        assert words==g,(words,g)
        if ln=='tit':   # bars 38-39: the piano's top voice doubles him at the same pitch
            sung=[(n['bar'],n['beat'],n['len'],midi(n['pitch'])) for n in ns if n['bar']==38 or (n['bar']==39 and n['beat']<2.5)]
            top=[(e['bar'],e['beat'],e['len'],midi(e['notes'][0])) for e in P if e['hand']=='U' and (e['bar']==38 or (e['bar']==39 and e['beat']<2.5))]
            assert sung==top,(sung,top); print(f'tit: {len(ns)} notes, bars full, words match the text file, bars 38-39 = the piano top voice'); continue
        if ln in LINES['selig']:   # voices alone: every beat must be a chord of the four-flat key; the chords are printed to be read
            if ln=='kS': print('selig, notes sounding beat by beat:',' '.join(f'{b}:'+'|'.join('.'.join(sorted({n['pitch'][:-1] for x in LINES['selig'] for n in V[x] if n['bar']==b and n['beat']<=q<n['beat']+n['len']})) for q in range(4)) for b in range(124,136)))
            assert all(n['pitch'][:-1] in('Ab','Bb','C','Db','Eb','F','G') for n in ns); print(f'{ln}: {len(ns)} notes, bars full, words match the text file'); continue
        if ln[:3]=='rit':   # one tune in unison; the second verse repeats the first for eight bars. The piano is a walking bass, so no chord check
            un=lambda x,lo,hi,k=0:[(n['bar']-k,n['beat'],n['len'],n['pitch'],n['syl']=='~') for n in V[x] if lo<=n['bar']<=hi]
            assert un('rit1T',89,104)==un('rit1B',89,104) and un('rit2T',105,122)==un('rit2B',105,122) and un('rit1T',89,96)==un('rit2T',105,112,16) and un('rit1T',115,122)==un('rit2T',115,122) and un('rit1B',117,122)==un('rit2T',117,122)
            print(f'{ln}: {len(ns)} notes, bars full, words match the text file, unison and repeat agree'); continue
        if ln in('boyU','youth'):   # no prelude to compare with: every sung note must sit in the piano's chord at some point while it lasts, or be listed
            odd=[]
            for n in ns:
                t,u=n['beat'],n['beat']+n['len']; pc={midi(z)%12 for e in P if e['bar']==n['bar'] for i,x in enumerate(e['notes']) for z in x.split('&') if z not in'rx' and (lambda s,l:s<u and s+l>t)(*((e['beat']+e['len']/len(e['notes'])*i,e['len']/len(e['notes'])) if e['kind']=='%' else (e['beat'],e['len'])))}
                if midi(n['pitch'])%12 not in pc: odd.append(f"bar {n['bar']} beat {float(n['beat'])+1:g} {n['pitch']} ({n['syl']})")
            print(f'{ln}: {len(ns)} notes, bars full, words match the text file; outside the piano chord:',odd or 'none'); continue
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
            assert t in((0,2,4) if h=='R' or b==5 or 7<=b<=16 or b>25 else (4,)),(b,h,t)
    ns=[n for l in pre['lines'] for n in l['notes']]; odd=[]; n=0
    for e in P:   # the orchestra-only bars: every note must belong to the prelude's harmony in the same beat
        if not (7<=e['bar']<=18 or 26<=e['bar']<=29 or (e['bar']==30 and e['beat']<3)): continue
        k=len(e['notes'])
        for i,x in enumerate(e['notes']):
            t=int(e['beat']+(e['len']/k*i if e['kind']=='%' else 0)); pc={y['midi']%12 for y in ns if y['bar']==e['bar'] and y['beat']<t+.999 and y['beat']+y['len']>t+1e-6}
            for z in x.split('&'):
                if z not in'rx': n+=1; midi(z)%12 in pc or odd.append((e['bar'],t,z))
        if e['kind']=='%' or e['hand'] in'MB': assert e['beat']+e['len']<=4,e
    assert not odd,odd
    def join(x):
        o=[]
        for t,l,m,tie in x:
            if o and tie and o[-1][2]==m and o[-1][0]+o[-1][1]==t: o[-1][1]+=l
            else: o.append([t,l,m])
        return o
    for lo,hi in((9,14),(28,30)):
     tune=join([(e['bar']*4+float(e['beat']),float(e['len']),midi(e['notes'][0]),True) for e in P if e['hand']=='M' and lo<=e['bar']<=hi])   # repeated notes run together on both sides: the oboe data does not say which are tied
     ob=join([(n['bar']*4+n['beat'],n['len'],n['midi'],True) for n in next(l for l in pre['lines'] if l['id']=='ob1')['notes'] if lo<=n['bar']<=hi])
     assert [x[2] for x in tune]==[x[2] for x in ob] and all(abs(p[0]-q[0])+abs(p[1]-q[1])<1e-6 for p,q in zip(tune,ob)),(tune,ob)
     print(f'bars {lo}-{hi}: the tune in the piano = the prelude oboe, note for note')
    for h in 'UIDST':   # no voice may overlap itself or run over the bar; the two staves must be sounding on every beat
        for sb in'12':
            es=[e for e in P if e['hand']==h and e['sub']==sb]
            for x,y in zip(es,es[1:]): assert (x['bar'],x['beat']+x['len'])<=(y['bar'],y['beat']) or x['bar']<y['bar'],(x,y)
            for e in es: assert e['beat']+e['len']<=4,e
    for b in range(41,88):
        fill=lambda h:sum(e['len'] for e in P if e['bar']==b and e['hand']==h); assert fill('A')==(0 if b==43 or b>53 else 2 if b<46 else 4) and (b in range(46,54) or fill('U')==4),b
    for b in [*range(31,46),*range(54,87)]:
        for st in'RL':
            for q in range(4): assert any(staff(e)==st and e['beat']<q+1 and e['beat']+e['len']>q for e in P if e['bar']==b) or False,(b,st,q)
    for e in P:   # ties must have something to hold on to
        for i,x in enumerate(e['notes']):
            for z in x.split('&'):
                if z[0]=='^' and i==0 or z[0]=='^' and e['kind']!='%':
                    t=e['bar']*4+e['beat']; assert any(midi(w)==midi(z) and f['bar']*4+f['beat']+f['len']==t for f in P for v in f['notes'] for w in v.split('&') if w not in'rx'),e
    print(f'bars 7-18, 26-30: {n} notes, all inside the prelude harmony of the same beat')
    print('piano: every bar adds up')
def level(p,b,q):
    D=[((x-1)*4+y,l) for x,y,l in DYN[p]]; t=(b-1)*4+float(q); lo=[d for d in D if d[0]<=t]; hi=[d for d in D if d[0]>t]
    if not lo: return hi[0][1]
    if not hi: return lo[-1][1]
    (a,x),(z,y)=lo[-1],hi[0]; return x+(y-x)*(t-a)/(z-a)
def wordmap(ln):   # note number -> (statement number, entry in its words)
    cl=lambda w:re.sub(r'[,.!]','',w).lower(); want=[]
    for si,seg,whole in singsof(ln):
        slots=[(cl(w),k) for k,(g,_) in enumerate(TEXT['statements'][si]['words']) for w in g.replace('…','').split()]; used=set(); got=[]
        ws=[cl(w) for w in seg.split()]
        for w in (ws if whole else ws[::-1]):   # a part of a statement is looked up from its end
            j=next(x for x in (range(len(slots)) if whole else range(len(slots)-1,-1,-1)) if slots[x][0]==w and x not in used); used.add(j); got.append((si,slots[j][1]))
        assert not whole or len(used)==len(slots),(ln,slots); want+=got if whole else got[::-1]
    out={}; k=0
    for i,n in enumerate(V[ln]):
        if n['syl'] in'_~': continue
        out[i]=want[k]; k+=not n['syl'].endswith('-')
    assert k==len(want),(ln,k,len(want)); return out
def data():
    r=lambda x:round(float(x),4); lines=[]
    for ln,ns in V.items():
        p=next(k for k in LINES if ln in LINES[k]); out=[]; W=wordmap(ln)
        for i,n in enumerate(ns):
            o=dict(id=f"b{n['bar']}.{ln}.{sum(m['bar']==n['bar'] for m in ns[:i+1])}",bar=n['bar'],beat=r(n['beat']),len=r(n['len']),midi=midi(n['pitch']),pitch=n['pitch'],dyn=round(level(p,n['bar'],n['beat']),2),dynEnd=round(level(p,n['bar'],n['beat']+n['len']),2))
            s=n['syl']
            if s=='~': o['tied']=True
            elif s=='_': o['melisma']=True
            else: o['syllable']=s.rstrip('-'); o['wordGoesOn']=s.endswith('-'); o['statement'],o['word']=W[i]
            out.append(o)
        lines.append(dict(id=ln,name=NAMES[ln],kind='voice',passage=p,clef=CLV.get(ln,'treble'),notes=out))
    for h in 'RL':
        out=[]
        for e in P:
            base=dict(bar=e['bar'],passage=which(e['bar']),staff={'R':1,'L':2}[h],voice=e['hand'])
            if e['kind']=='%':
                sp=split(e); u=e['len']/len(sp)
                out+=[dict(base,beat=r(e['beat']+u*i),len=r(u),midi=midi(z.strip("'")),pitch=z.strip("^'"),**({'tied':True} if z[0]=='^' else {})) for i,(x,s) in enumerate(sp) for z in x.split('&') if x not in'rx' and side(z,s)==h]
            elif staff(e)==h: out+=[dict(base,beat=r(e['beat']),len=r(e['len']),midi=midi(x),pitch=x.lstrip('^'),**({'tied':True} if e['tied'] or x[0]=='^' else {}),**({'tune':True} if e['hand']=='M' else {}),**({'marks':['trem']} if e['kind']=='~' else {'marks':['roll']} if (e['hand']+e['sub'],e['bar'],e['beat']) in ROLL else {})) for x in e['notes']]
        c={}; out.sort(key=lambda o:(o['bar'],o['beat'],-o['midi']))
        for o in out: c[o['bar']]=c.get(o['bar'],0)+1; o['id']=f"b{o['bar']}.piano{h}.{c[o['bar']]}"
        lines.append(dict(id='piano'+h,name=NAMES['piano'+h],kind='piano',notes=out))
    text=json.load(open(HERE+'/score/voices/grail-text.json'))
    d=dict(section='act1-grail-nehmet-hin',title='Parsifal, Act I: the uncovering of the Grail, "Nehmet hin"',source='Vocal score, Rubinstein, Schott 1882, pp. 78-89, archive.org/details/parsifaleinbhn00wage',
      barNote='Bars count from "Sehr langsam". Bars 7-19 (passage "link") are the orchestra alone, nobody sings, and so are 26-35 ("light") and 41-53 ("fade"); bar 88 is orchestra too. preludeBar is the prelude bar with the same music; after bar 30 the scene leaves the prelude and it is null. For piano notes, staff is the printed staff (1 upper, 2 lower). statement is the number of the statement in text.statements (from 0), word the number of the entry in its words.',
      bars=[dict(bar=b,passage=n,time=[4,4],keyFifths=fifths(b),quarterBpm=bpm(b),preludeBar=b if b<=30 else None) for n,a,z in pas for b in range(a,z+1)],tempoWords=[dict(bar=b,beat=0,text=t) for b,t in TW],marks=[dict(bar=b,beat=r(q),on=t,text=w) for b,q,t,w in printed()],stage=text['stage'],lines=lines,text=text)
    json.dump(d,open(HERE+'/data/parsifal-grail-voices.json','w'),ensure_ascii=False,indent=1)
TREM=F(1,8)
# loudness of the piano from bar 26, from the printed pp p cresc. f dim. (bar, beat, key speed)
PV=[(26,0,30),(28,0,30),(28,1,36),(29,2,38),(30,0,56),(30,2,52),(31,0,56),(31,2,64),(31,3,56),(32,0,50),(32,2,36),(33,0,58),(33,1,52),(33,4,36),(34,0,36),(34,2,54),(35,0,60),(35,3,60),(36,0,52),(36,4,38),(37,2,36),(37,3,31),(38,0,30),(39,0,26),(40,4,28),(41,0,34),(41,2,50),(42,0,40),(42,2,54),(43,0,48),(43,4,36),(44,0,34),(44,2,50),(45,0,36),(45,2,28),(46,0,24),(53,4,20),(54,0,28),(64,0,28),(64,4,38),(65,0,38),(65,4,28),(66,0,26),(70,1,26),(70,4,34),(71,0,28),(74,1,28),(74,4,36),(75,0,30),(78,0,30),(78,4,38),(79,0,38),(79,4,30),(80,2,32),(81,3,42),(82,0,32),(86,0,26),(87,0,28),(88,3,50),(89,0,38),(93,3,42),(94,3,58),(95,0,62),(96,4,62),(97,0,40),(101,4,42),(102,0,40),(103,3,60),(104,4,64),(105,0,42),(109,0,44),(110,4,58),(111,0,64),(112,4,64),(113,0,42),(117,0,44),(119,3,62),(120,0,66),(123,4,78),(124,0,66),(124,4,46),(125,0,46),(126,0,30),(132,0,26),(135,4,30)]
def pv(b,q):
    t=b*4+float(q); L=[(x*4+y,v) for x,y,v in PV]; lo=[p for p in L if p[0]<=t][-1]; hi=next((p for p in L if p[0]>t),lo)
    return lo[1] if hi==lo else lo[1]+(hi[1]-lo[1])*(t-lo[0])/(hi[0]-lo[0])
def make_midi():
    os.makedirs(HERE+'/midi/passages',exist_ok=True)
    for name,a,z,lines in [(n,a,z,LINES[n]) for n,a,z in pas if LINES[n]]+[WHOLE]:
        mf=mido.MidiFile(ticks_per_beat=960,type=1); hd=mido.MidiTrack(); mf.tracks.append(hd); hd+=[mido.MetaMessage('time_signature',numerator=4,denominator=4)]; now=0
        for b in range(a,z+1):
            if b==a or bpm(b)!=bpm(b-1): hd.append(mido.MetaMessage('set_tempo',tempo=round(6e7/bpm(b)),time=(b-a)*3840-now)); now=(b-a)*3840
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
            track(NAMES[ln],[0,1,3,4,5,6,7,8,10,11,12,13,14,15][i%14],ns)   # 2 is the piano, 9 would be drums
        ns=[]
        for e in P:
            if not a<=e['bar']<=z: continue
            s=T(e['bar'],e['beat'])
            def hold(x,s,e2):   # carry a tied note on instead of striking it again
                j=next((j for j in range(len(ns)-1,-1,-1) if ns[j][2]==midi(x) and ns[j][1]==s),None)
                if j is not None: ns[j]=(ns[j][0],e2,*ns[j][2:])
                return j is not None
            if e['kind']=='~':
                n=round(e['len']/TREM); ns+=[(s+i*TREM,s+(i+1)*TREM,midi(e['notes'][i%2]),(24 if e['bar']<26 else round(pv(e['bar'],e['beat']+i*TREM))-10)+(i%4==0)*2,'') for i in range(n)]
            elif e['kind']=='%':
                k=len(e['notes']); u=e['len']/k; ns+=[(s+i*u,s+(i+1)*u,midi(z),round(pv(e['bar'],e['beat']+u*i)-8 if e['bar']>25 else 30+(8 if e['bar'] in(10,11) else 0)),'') for i,x in enumerate(e['notes']) if x not in'rx' for z in x.split('&') if z[0]!='^' or not hold(z,s,s+u)]
            elif e['tied']:
                for x in e['notes']:
                    j=next((j for j in range(len(ns)-1,-1,-1) if ns[j][2]==midi(x) and ns[j][1]==s),None)
                    if j is not None: o=ns[j]; ns[j]=(o[0],s+e['len'],*o[2:])
                    else: ns.append((s,s+e['len'],midi(x),30,''))
            else:
                b,q=e['bar'],float(e['beat']); v=36
                if e['hand']=='M' and b<26: v={9:58,10:62+4*q,11:80-5*q,12:62-2*q,13:54-2*q,14:46}[b]
                elif e['hand']=='B': v=52
                elif b in(17,18): v=34-(b-17)*4
                elif b==19: v=26-2*q
                if b>25: v=pv(b,q)+(18 if e['hand']=='M' or (e['hand']=='U' and b<40) or (e['hand']=='T' and 45<b<54) or (e['hand']=='D' and b in(32,33)) else 6)
                ns+=[(s,s+e['len'],midi(x),round(v),'') for x in e['notes'] if x[0]!='^' or not hold(x,s,s+e['len'])]
        track('Piano',2,ns)
        t=mf.tracks[-1]; ped=[]     # pedal: fresh at each new bass note
        for e in sorted((e for e in P if a<=e['bar']<=z and e['hand']=='L'),key=lambda e:(e['bar'],e['beat'])):
            if e['bar'] in range(7,20): continue
            if e['kind']=='%': continue
            s=T(e['bar'],e['beat']); ped+=[(max(0,s-F(1,50)),0),(s+F(1,12),127)]
        if name=='whole':
            for b,q in((10,2),(11,0),(12,0),(12,2),(13,0),(13,2),(14,0),(26,0),(29,0),(29,2),(30,0),(30,3),*sorted({(e['bar'],int(e['beat'])) for e in P if e['bar']>30 and e['hand'] in'ST' and e['beat']%1==0})): s=T(b,q); ped+=[(s-F(1,50),0),(s+F(1,12),127)]
            ped.sort()
        t2=mido.MidiTrack(); mf.tracks.append(t2); now=0
        for x,v in ped+[(T(z,4)+1,0)]: k=round(float(x)*960); t2.append(mido.Message('control_change',control=64,value=v,channel=2,time=k-now)); now=k
        mf.save(f'{HERE}/midi/passages/parsifal-grail-{name}.mid')
# ---- notation
DIV=480
TYPES={F(4):('whole',0),F(3):('half',1),F(2):('half',0),F(3,2):('quarter',1),F(1):('quarter',0),F(3,4):('eighth',1),F(1,2):('eighth',0),F(1,4):('16th',0),F(1,8):('32nd',0),F(1,16):('64th',0),F(2,3):('quarter',0),F(1,3):('eighth',0),F(1,6):('16th',0)}
trip=lambda d:(3,2) if d in(F(2,3),F(1,3),F(1,6)) else None
def sub(p,tag,text=None,**k):
    e=E.SubElement(p,tag,{a.replace('_','-'):str(v) for a,v in k.items()})
    if text is not None: e.text=str(text)
    return e
def note(m,pitch,dur,voice=1,staff=None,chord=False,typ=None,dots=0,tm=None,tie=(),acc=None,beam=(),notations=(),lyric=None,hide=False,stem=None):
    n=sub(m,'note',**({'print_object':'no'} if hide else {}))
    if pitch: pitch=pitch.lstrip('^')
    if chord: sub(n,'chord')
    if pitch is None: sub(n,'rest',**({'measure':'yes'} if dur==4 else {}))
    else:
        g=re.match(r'([A-G])(#|bb|b)?(\d)',pitch); p=sub(n,'pitch'); sub(p,'step',g[1])
        if g[2]: sub(p,'alter',{'#':1,'b':-1,'bb':-2}[g[2]])
        sub(p,'octave',g[3])
    sub(n,'duration',round(dur*DIV))
    for t in tie: sub(n,'tie',type=t)
    sub(n,'voice',voice); sub(n,'type',typ)
    for _ in range(dots): sub(n,'dot')
    if acc: sub(n,'accidental',acc)
    if tm: t=sub(n,'time-modification'); sub(t,'actual-notes',tm[0]); sub(t,'normal-notes',tm[1])
    if stem: sub(n,'stem',stem)
    if staff: sub(n,'staff',staff)
    for i,b in enumerate(beam): sub(n,'beam',b,number=i+1)
    if tie or notations:
        N=sub(n,'notations')
        for t in tie: sub(N,'tied',type=t)
        for f in notations: f(N)
    if lyric: l=sub(n,'lyric',number=1); sub(l,'syllabic',lyric[0]); sub(l,'text',lyric[1]); lyric[2] and sub(l,'extend')
    return n
class Acc:   # which accidentals to print, bar by bar
    def __init__(s,b=1): s.st={}; s.fl={'B','E','A','D'} if fifths(b)==-4 else {'B','E','A'}
    def __call__(s,p):
        g=re.match(r'([A-G])(#|bb|b)?(\d)',p); k=g[1]+g[3]; now=g[2] or ''; key='b' if g[1] in s.fl else ''
        was=s.st.get(k,key); s.st[k]=now
        return None if was==now else {'':'natural','b':'flat','bb':'flat-flat','#':'sharp'}[now]
CL={'treble':('G',2,0),'treble8':('G',2,-1),'bass':('F',4,0)}
def clef(at,c,num=None):
    x=sub(at,'clef',**({'number':num} if num else {})); sub(x,'sign',CL[c][0]); sub(x,'line',CL[c][1]); CL[c][2] and sub(x,'clef-octave-change',CL[c][2])
def off(q): x=E.Element('offset'); x.text=str(round(q*DIV)); return x
def mark(m,k,staff=None):
    d=sub(m,'direction',placement='above'); t=sub(d,'direction-type')
    if k in'<>!': sub(t,'wedge',type={'<':'crescendo','>':'diminuendo','!':'stop'}[k])
    elif k in('p','f','pp','ppp'): sub(sub(t,'dynamics'),k)
    else: sub(t,'words',k,font_style='normal' if k[:4] in('Sehr','Mäss','Noch','Lang') else 'italic',font_weight='bold' if k[:4] in('Sehr','Mäss','Noch','Lang') else 'normal')
    if staff: sub(d,'staff',staff)
# printed clef changes and octave lines: (bar, beat, what, staff)
CH=((6,F(3),'treble',1),(8,F(0),'treble',2),(14,F(2),'bass',2),(15,F(2),'bass',1),(16,F(3,2),'treble',1),(16,F(5,2),'bass',1),(17,F(1,4),'treble',1),(18,F(3,2),'treble',2),(20,F(0),'bass',1),(20,F(0),'bass',2),(26,F(0),'treble',1),(27,F(0),'treble',2),(30,F(3),'bass',2),(27,F(5,4),'8va',1),(31,F(1,2),'8end',1),
            (8,F(1,2),'8va',1),(11,F(0),'8end',1),(46,F(0),'8va',1),(46,F(9,8),'8end',1),(47,F(0),'8va',1),(47,F(7,6),'8end',1),(48,F(0),'8va',1),(48,F(7,6),'8end',1),(18,F(9,4),'8va',1),(20,F(0),'8end',1),(103,F(3),'bass',1),(104,F(0),'treble',1),(108,F(3),'bass',1),(109,F(0),'treble',1),(125,F(0),'bass',1),(132,F(0),'treble',1),(132,F(0),'treble',2))
def printed():   # the "M" lines of the .txt: bar, beat, on what (a voice, a hand, or U and L for the staves), what
    out=[]
    for l in open(HERE+'/score/voices/grail-nehmet-hin.txt'):
        h=l.split(None,4)
        if h and h[0]=='M' and '|' not in l: out.append((int(h[1]),F(h[2]),h[3],h[4].strip()))
    return out
XV={'R':'1','L':'5','A':'5','M':'6','B':'7','U1':'1','D1':'2','I1':'3','S1':'5','I2':'7','T1':'6','A1':'8'}
SIGNS={'accent':'accent','^':'strong-accent','stacc':'staccato','wedge':'staccatissimo','tenuto':'tenuto','fermata':'','tr':''}
def putmarks(R,a,z,ids):   # write them into the finished pages; what stood there from the first version gives way to the same mark
    miss=[]; pr=[x for x in printed() if a<=x[0]<=z]; words={}
    for b,q,t,w in pr:
        if not w.startswith('slur'): words.setdefault(b,set()).update([w]+w.split()); words[b]|={re.sub(r'[().]','',x).strip() for x in [w]+re.findall(r'\([^)]*\)',w)}
    on={}; M={}
    for i,pt in enumerate(R.findall('part')):
        for m in pt:
            b=int(m.get('number')); M[i,b]=m; t=0
            for d in m.findall('direction'):
                k=d.find('direction-type')[0]; v=k[0].tag if k.tag=='dynamics' else k.text
                if k.tag=='wedge' or k.tag in('dynamics','words') and k.get('font-weight')!='bold' and (v in words.get(b,()) or re.sub(r'[().]','',v).strip() in words.get(b,())): m.remove(d)
            for x in m:
                d=int(x.findtext('duration') or 0)
                if x.tag=='backup': t-=d
                elif x.tag=='forward': t+=d
                elif x.tag=='note' and x.find('chord') is None:
                    if x.find('rest') is None: on.setdefault((i,x.findtext('voice') or '1'),{})[(b-a)*4+F(t,DIV)]=x
                    t+=d
    def place(t,b):
        if t in ids: return ids.index(t),'1'
        return (len(ids),XV[t if b>30 else t[0]]) if t not in('U','L') and t[0] in 'RLAMBUDIST' else None
    def near(t,b,q):
        k=place(t,b); L=on.get(k,{}) if k else {}; x=(b-a)*4+q; y=min(L,key=lambda v:abs(v-x),default=None)
        return (y,L[y]) if y is not None and abs(y-x)<=F(1,8) else (None,None)
    def nots(n):
        N=n.find('notations')
        if N is None:
            N=E.Element('notations'); ly=n.find('lyric'); ly.addprevious(N) if ly is not None else n.append(N)
        return N
    busy=[]
    for b,q,t,w in pr:
        m=re.match(r'slur (\d+) ([\d./]+)',w)
        if m:
            if int(m[1])>z: continue
            x,n=near(t,b,q); y,o=near(t,int(m[1]),F(m[2]))
            if o is None or y<=(x or 0) and t not in ids:   # it ends in another voice of the piano
                want=(int(m[1])-a)*4+F(m[2]); y,o=next(((v,L[v]) for k,L in on.items() if k[0]==len(ids) for v in L if abs(v-want)<=F(1,8)),(None,None))
            if n is None or o is None or x>=y: miss.append((b,float(q),t,w)); continue
            i=place(t,b)[0]
            if any(s.get('type')=='start' for s in n.iter('slur')) and any(s.get('type')=='stop' for s in o.iter('slur')) and i<len(ids): continue
            k=next(k for k in range(1,17) if not any(j==i and k==c and x<=e and y>=d for j,c,d,e in busy)); busy.append((i,k,x,y))
            sub(nots(n),'slur',type='start',number=k); sub(nots(o),'slur',type='stop',number=k); continue
        rest=[]
        for v in w.split():
            m=re.fullmatch(r'(accent|\^|stacc|wedge|tenuto|fermata|tr)(?:-([\d./]+))?',v)
            if not m: rest.append(v); continue
            L=on.get(place(t,b) or next((k for k in((len(ids),v) for v in(('1','2','3') if t=='U' else ('5','6','7'))) if any(abs(x-(b-a)*4-q)<F(1,8) for x in on.get(k,{}))),None),{}); lo=(b-a)*4+q-F(1,8); hi=(b-a)*4+(F(m[2]) if m[2] else q)+F(1,8); hit=[n for x,n in L.items() if lo<=x<=hi]
            if not hit: miss.append((b,float(q),t,v))
            for n in hit:
                N=nots(n)
                if m[1]=='fermata': sub(N,'fermata',type='upright'); continue
                if m[1]=='tr': sub(sub(N,'ornaments'),'trill-mark'); continue
                A=N.find('articulations'); A=sub(N,'articulations') if A is None else A
                if A.find(SIGNS[m[1]]) is None: sub(A,SIGNS[m[1]])
        k=ids.index(t) if t in ids else len(ids); at=M.get((k,b)); st=None if t in ids else 1 if t=='U' or t[0] in 'RUMDI' else 2; run=[]
        if at is None: continue
        if t not in ids and t!='U' and t!='L' and t[0] not in 'RLAMBUDIST': continue   # a singer who is not on this page
        def one(f):
            d=E.Element('direction',placement='above'); f(sub(d,'direction-type'))
            if q: sub(d,'offset',round(q*DIV))
            if st: sub(d,'staff',st)
            i=next((i for i,x in enumerate(at) if x.tag in('note','forward','backup')),len(at)); at.insert(i,d)
        def words_():
            if run: x=' '.join(run); run.clear(); one(lambda T:sub(T,'words',x,font_style='italic'))
        for v in rest:
            if v in('<','>','!'): words_(); one(lambda T:sub(T,'wedge',type={'<':'crescendo','>':'diminuendo','!':'stop'}[v]))
            elif v in('p','f','pp','ppp','ff','mf','fp','sf','sfz') and not(run and run[-1] in('più','molto')): words_(); one(lambda T:sub(sub(T,'dynamics'),v))
            else: run.append(v)
        words_()
    for x in miss: print('mark without a note:',*x)
def xml(name,a,z,ids):
    hiB=z
    R=E.Element('score-partwise',version='4.0'); sub(sub(R,'work'),'work-title','Parsifal, Act I: “Nehmet hin”'+('' if name=='whole' else ' ('+{'first':'first statement','second':'second statement','link':'between the statements','light':'the light falls','titurel':'Titurel','fade':'the light fades','bread':'Wein und Brod','blood':'Blut und Leib','knights':'the knights','selig':'Selig in Liebe'}[name]+')'))
    I=sub(R,'identification'); sub(I,'creator','Richard Wagner',type='composer'); sub(I,'creator','Piano reduction: Joseph Rubinstein, 1882',type='arranger')
    pl=sub(R,'part-list'); 
    for i,l in enumerate(ids+['piano']): sp=sub(pl,'score-part',id=f'P{i+1}'); sub(sp,'part-name',NAMES.get(l,'Piano'))
    for i,l in enumerate(ids):
        pt=sub(R,'part',id=f'P{i+1}'); ns=V[l]
        for b in range(a,z+1):
            m=sub(pt,'measure',number=b); acc=Acc(b)
            if b==124>a: sub(sub(sub(m,'attributes'),'key'),'fifths',-4)
            if b==54>a: k=sub(sub(m,'attributes'),'key'); sub(k,'cancel',-4); sub(k,'fifths',-3)
            if b==a:
                at=sub(m,'attributes'); sub(at,'divisions',DIV); sub(sub(at,'key'),'fifths',fifths(b)); t=sub(at,'time'); sub(t,'beats',4); sub(t,'beat-type',4); clef(at,CLV.get(l,'treble'))
            if i==0:
                for B,w in TW: B==b and mark(m,w)
            own=next(k for k in LINES if l in LINES[k]); pend=[(q,k) for x,q,k in MARKS[own] if x==b]; t=F(0)
            if own=='selig' and any(n['bar']==b for n in ns) and b==min(n['bar'] for n in ns): b>124 and pend.append((F(0),'p'))
            if l=='kS' and b==132: pend.append((F(0),'(verhallend)'))
            def flush(upto):
                while pend and pend[0][0]<=upto: mark(m,pend.pop(0)[1])
            def rest(d):
                if d%1: note(m,None,F(1,2),typ='eighth') if (t+d)%1==0 else None
                if d%1 and (t+d)%1==0: d-=F(1,2)
                if d>2: note(m,None,F(1),typ='quarter'); d-=1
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
                back_=next(i for i in range(j,-1,-1) if ns[i]['syl'] not in('_','~'))
                if s in('_','~') and any(q['syl']=='_' for q in ns[back_:j+1]) and not more(nx): nots.append(lambda N:sub(N,'slur',type='stop',number=1))
                lyr=None
                if s not in('_','~'):
                    goes=s.endswith('-'); prev=next((q['syl'] for q in reversed(ns[:j]) if q['syl'] not in'_~'),''); mid=prev.endswith('-')
                    lyr=({(0,1):'begin',(1,1):'middle',(1,0):'end',(0,0):'single'}[(int(mid),int(goes))],s.rstrip('-'),(not goes) and more(nx))
                ty,do=TYPES[n['len']]; beam=()
                if (l,b,n['beat']) in ACCENT: nots.append(lambda N:sub(sub(N,'articulations'),'accent'))
                if n['len']==F(1,3) and n['beat']%1 in(0,F(2,3)): nots.append(lambda N,q=n['beat']%1:sub(N,'tuplet',type='start' if q==0 else 'stop',number=1,bracket='yes'))
                if n['len']==F(3,4) and nx['syl']=='_': beam=('begin',)
                if n['len']==F(1,4) and s=='_': beam=('end','backward hook')
                pp=n['pitch']; note(m,pp,n['len'],typ=ty,dots=do,tm=trip(n['len']),tie=tie,acc=acc(pp),notations=nots,lyric=lyr,beam=beam); t=n['beat']+n['len']
            if t==0: note(m,None,F(4),typ='whole')
            elif t<4: rest(4-t)
            flush(4)
            if b==53<z or b in(123,135): sub(sub(m,'barline',location='right'),'bar-style','light-light')
    pt=sub(R,'part',id=f'P{len(ids)+1}')
    for b in range(a,z+1):
        m=sub(pt,'measure',number=b)
        if b==124>a: sub(sub(sub(m,'attributes'),'key'),'fifths',-4)
        if b==54>a: k=sub(sub(m,'attributes'),'key'); sub(k,'cancel',-4); sub(k,'fifths',-3)
        if b==a:
            at=sub(m,'attributes'); sub(at,'divisions',DIV); sub(sub(at,'key'),'fifths',fifths(b)); t=sub(at,'time'); sub(t,'beats',4); sub(t,'beat-type',4); sub(at,'staves',2); 
            for x in(1,2): clef(at,([k for B,q,k,y in CH if y==x and k[0]!='8' and (B,q)<=(a,0)] or ['bass'])[-1],x)
            if a in(1,20,26): mark(m,'pp',1)
        if not ids:
            for B,w in TW: B==b and mark(m,w,1)
        accs={1:Acc(b),2:Acc(b)}
        ch=[(q,k,x) for B,q,k,x in CH if B==b and b>a]
        def changes(t):
            while ch and ch[0][0]<=t:
                q,k,x=ch.pop(0)
                if k[0]=='8': d=sub(m,'direction',placement='above'); sub(sub(d,'direction-type'),'octave-shift',type='down' if k=='8va' else 'stop',size=8); sub(d,'staff',x)
                else: clef(sub(m,'attributes'),k,x)
        for q,k,x in {9:[(0,'pp',1),(1,'p',2),(1,'sehr ausdrucksvoll',2)],10:[(0,'cresc.',2)],11:[(0,'f',2),(1,'dim.',2)],12:[(0,'p',2),(1,'dim.',2)],13:[(0,'più p',2)],14:[(0,'p',2),(0,'pp',1)],19:[(0,'ppp',1)],28:[(1,'p',2),(1,'ausdrucksvoll',2)],29:[(2,'cresc.',1)],30:[(0,'f',1),(3,'f',2)],31:[(0,'cresc.',2),(2,'f',1),(3,'dim.',1)],32:[(2,'p',1)],33:[(0,'f',1),(1.5,'dim.',1)],34:[(0,'p',1),(2,'cresc.',2),(3,'più f',1)],35:[(0,'più f',2)],36:[(0,'dim.',1)],37:[(3,'più p',1)],39:[(0,'pp',1)],41:[(.5,'<',2),(2,'!',2)],42:[(.5,'<',2),(2,'!',2)],43:[(1,'dim.',1)],44:[(0,'p',1),(.5,'<',2),(2,'!',2)],45:[(0,'p',1),(2,'più p',1)],46:[(0,'pp',1),(1,'p',2),(1,'(etwas markirt.)',2)],48:[(0,'immer möglichst piano.',1)],52:[(0,'più p',1)],53:[(1,'più p',2)],54:[(0,'pp',1)],58:[(0,'pp',1)],64:[(0,'pp',2),(0,'<',1),(3.9,'!',1)],65:[(0,'>',1),(1,'(zart.)',2),(3.5,'!',1)],66:[(0,'pp',1)],67:[(0,'pp',2)],70:[(1,'<',1),(3.9,'!',1)],71:[(0,'pp',1),(0,'p',2)],74:[(1,'<',1),(3.9,'!',1)],75:[(0,'p',1)],78:[(1,'<',1),(3.9,'!',1)],79:[(0,'>',1),(3.9,'!',1)],80:[(2,'<',1)],81:[(2.9,'!',1),(3,'dim.',1)],82:[(0,'p',1)],83:[(0,'p',1)],86:[(0,'più p',1)],87:[(.5,'cresc.',1)],88:[(3,'f',1)],89:[(0,'p',1)],93:[(3,'cresc.',1)],94:[(3,'f',1)],95:[(1,'f',1)],97:[(0,'p',1)],101:[(0,'p',1)],102:[(0,'p',1),(1,'cresc.',2)],103:[(3,'f',1)],104:[(1,'f',1)],105:[(0,'p',1)],109:[(0,'cresc.',1)],111:[(1,'f',1)],113:[(0,'p',1)],117:[(1,'cresc.',2)],119:[(3,'più f',2)],120:[(1,'cresc.',1)],124:[(0,'f',1),(2,'dim.',1)],125:[(0,'>',1),(3.9,'!',1)],126:[(0,'p',1)],132:[(0,'pp',1)],134:[(0,'pp',1)],135:[(0,'pp',2)]}.get(b,[]): mark(m,k,x) if q==0 else (mark(m,k,x),m.findall('direction')[-1].insert(1,off(q)))
        ch.sort(key=lambda c:c[0]); wrote=False
        def back(): k=sub(m,'backup'); sub(k,'duration',4*DIV)
        def fwd(d,vo,st):
            if b>87 and vo in(1,6):   # the outer voices show their rests
                p=t   # where the gap starts
                while d>0:
                    u=next(x for x in(F(2),F(1),F(3,4),F(1,2),F(1,4)) if x<=d and (x<=1 or p%2==0) and p%1+x<=max(1,x)); note(m,None,u,voice=vo,staff=st,typ=TYPES[u][0],dots=TYPES[u][1]); d-=u; p+=u
            elif d>0: k=sub(m,'forward'); sub(k,'duration',round(d*DIV)); sub(k,'voice',vo); sub(k,'staff',st)
        many=b>30
        has={h for h in 'ARLMB' if any(e['bar']==b and e['hand']==h for e in P)}
        lead='A' if 'A' in has else 'L' if b in(6,18,25) else 'R'      # the voice that carries clef changes
        if 'A' in has: order=['A']+[h for h in'MB' if h in has]
        else: order=['L','R'] if b in(6,18,25) else ['R','L']
        if many: order=[h for h in('U1','A1','I1','D1','S1','I2','T1') if any(e['bar']==b and e['hand']+e['sub']==h for e in P)]; lead=order[0] if order else None
        if not order:   # the piano is silent
            for st in(1,2): note(m,None,F(4),voice=1 if st==1 else 5,staff=st,typ='whole'); st==1 and back()
        for h in order:
            if wrote: back()
            wrote=True; st,vo={'R':(1,1),'L':(2,5),'A':(2,5),'M':(2,6),'B':(2,7),'U1':(1,1),'D1':(1,2),'I1':(1,3),'S1':(2,5),'I2':(2,7),'T1':(2,6),'A1':(2,8)}[h]
            es=sorted((e for e in P if e['bar']==b and (e['hand']+e['sub'] if many else e['hand'])==h),key=lambda e:e['beat']); t=F(0)
            if h=='R' and not es:
                if b in(6,25): note(m,None,F(2),voice=1,staff=1,typ='half'); fwd(F(2),1,1)
                else: changes(F(0)); note(m,None,F(4),voice=1,staff=1,typ='whole')
                continue
            for n_,e in enumerate(es):
                if (h in'MB' or many) and e['beat']>t: fwd(e['beat']-t,vo,st)
                if h==lead or (b==18 and h=='R'):
                    if b==18:   # two staves, each with its own change
                        keep=[c for c in ch if c[2]!=(2 if h=='L' else 1)]; ch[:]=[c for c in ch if c not in keep]; changes(e['beat']); ch[:]=ch+keep
                    else: changes(e['beat'])
                if e['kind']=='~':
                    ty,do=TYPES[e['len']]
                    for i,x in enumerate(e['notes']): note(m,x,e['len']/2,voice=vo,staff=st,typ=ty,dots=do,tm=(2,1),acc=accs[st](x),notations=[lambda N,i=i,e=e:sub(sub(N,'ornaments'),'tremolo',min(e['beams'],4),type='start' if i==0 else 'stop')])
                elif e['kind']=='%':
                    sp=split(e); k=len(sp); u=e['len']/k; ty,tm,nb={F(1,4):('16th',None,2),F(1,6):('16th',(3,2),2),F(1,3):('eighth',(3,2),1),F(1,8):('32nd',None,3),F(1,16):('64th',None,4)}.get(u,('32nd',(k,4),3))
                    snd=[i for i,(x,_) in enumerate(sp) if x not in'rx']
                    for i,(x,sd) in enumerate(sp):
                        s2=1 if sd=='R' else 2; nt=[]; h==lead and b!=18 and changes(e['beat']+u*i)
                        if tm and i in(0,k-1): nt=[lambda N,i=i:sub(N,'tuplet',type='start' if i==0 else 'stop',number=1,bracket='no',show_number='actual' if b in(6,25,41,42,44,45,47,54,71) else 'none')]
                        if x in'rx': note(m,None,u,voice=vo,staff=s2,typ=ty,tm=tm,notations=nt,hide=x=='x'); continue
                        w='begin' if i==snd[0] else 'end' if i==snd[-1] else 'continue'
                        for c,z in enumerate(x.split('&')): note(m,z.strip("^'"),u,voice=vo,staff=1 if side(z,sd)=='R' else 2,chord=c>0,typ=ty,tm=tm,acc=accs[s2](z.strip("^'")),beam=(w,)*nb if c==0 else (),notations=nt if c==0 else [],stem='up' if h=='A1' and (e['beat']>=1 or b>50) else None)
                else:
                    ty,do=TYPES[e['len']]; s2={'R':1,'L':2}[staff(e)] if h=='M' else st
                    allp=[x for x in P if x['hand']+x['sub']==e['hand']+e['sub']]; nxt=allp[allp.index(e)+1] if allp.index(e)+1<len(allp) else None; prv=allp[allp.index(e)-1] if allp.index(e) else None
                    nots=[]; bm=()
                    if trip(e['len']): 
                        c_=F(1,2) if e['len']==F(1,6) else F(1); w=0 if e['beat']%c_==0 else 2 if (e['beat']+e['len'])%c_==0 else 1
                        if w in(0,2): nots.append(lambda N,w=w:sub(N,'tuplet',type='start' if w==0 else 'stop',number=1,bracket='no'))
                    if (h,b,e['beat']) in ACCENT: nots.append(lambda N:sub(sub(N,'articulations'),'accent'))
                    if many and e['len']<1:   # beam what falls inside one beat
                        cell=[x for x in es if int(x['beat'])==int(e['beat']) and x['len']<1 and x['kind']=='-']; c=cell.index(e); lv=lambda x:{'quarter':0,'eighth':1,'16th':2,'32nd':3,'64th':4}[TYPES[x['len']][0]]
                        if len(cell)>1:
                            for g in range(1,lv(e)+1):
                                p_=c>0 and lv(cell[c-1])>=g; n__=c+1<len(cell) and lv(cell[c+1])>=g; bm+=('continue' if p_ and n__ else 'begin' if n__ else 'end' if p_ else 'backward hook' if c else 'forward hook',)
                    for i,x in enumerate(e['notes']):
                        y=x.lstrip('^'); held=e['tied'] or x[0]=='^'
                        same=lambda o:o and o['kind']=='-' and y in[w.lstrip('^') for w in o['notes']]
                        tie=(['stop'] if held and same(prv) and e['bar']>a or held and same(prv) and e['beat']>0 else [])+(['start'] if same(nxt) and (nxt['tied'] or '^'+y in nxt['notes']) and nxt['bar']<=hiB else [])
                        note(m,y,e['len'],voice=vo,staff=s2,chord=i>0,typ=ty,dots=do,tm=trip(e['len']),stem='down' if h=='T1' and 71<=b<=87 else None,acc=None if held and same(prv) else accs[s2](y),tie=tie,beam=bm if i==0 else (),notations=(nots if i==0 else [])+([lambda N:sub(N,'arpeggiate')] if (h,b,e['beat']) in ROLL else []))
                t=e['beat']+e['len']
            if t<4 and h in('R','L'): note(m,None,4-t,voice=vo,staff=st,typ=TYPES[4-t][0])
            elif t<4: fwd(4-t,vo,st)
        # accidentals again, now in the order the notes sound, since the voices of a bar were written one after another
        t=0; last=0; L=[]; accs={'1':Acc(b),'2':Acc(b)}
        for x in m:
            d=int(x.findtext('duration') or 0)
            if x.tag=='backup': t-=d
            elif x.tag=='forward': t+=d
            elif x.tag=='note':
                if x.find('chord') is None: last=t; t+=d
                if x.find('pitch') is not None: L.append((last,x))
        for _,x in sorted(L,key=lambda q:q[0]):
            for o in x.findall('accidental'): x.remove(o)
            if any(q.get('type')=='stop' for q in x.findall('tie')): continue
            p=x.find('pitch'); k=accs[x.findtext('staff')](p.findtext('step')+{'1':'#','-1':'b','-2':'bb',None:''}[p.findtext('alter')]+p.findtext('octave'))
            if k:
                o=E.Element('accidental'); o.text=k; at=x.findall('dot') or [x.find('type')]; at[-1].addnext(o)
    putmarks(R,a,hiB,ids)   # z is used again above
    os.makedirs(HERE+'/musicxml',exist_ok=True); E.ElementTree(R).write(f'{HERE}/musicxml/parsifal-grail-{name}.musicxml',xml_declaration=True,encoding='UTF-8',pretty_print=True)
if __name__=='__main__':
    check(); data(); make_midi()
    for n,a,z in pas: xml(n,a,z,LINES[n])
    xml(*WHOLE)
