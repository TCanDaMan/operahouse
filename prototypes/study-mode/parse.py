"""Reads score/*.txt (written pitch, as printed) into notes. Used by build.py.

Every note keeps its written spelling, written duration, ties and marks (for
notation), and its sounding pitch and beat in the bar (for sound).
"""
import re, glob, os, itertools
from fractions import Fraction as F
HERE=os.path.dirname(os.path.abspath(__file__))
STEP='cdefgab'; SEMI=dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11)
FLATS='beadgcf'; SHARPS='fcgdaeb'
# (semitones, diatonic steps) from written to sounding, and key-signature shift in fifths
TR=dict(eh=(-7,-4,1),cl=(-2,-1,2),hn=(-7,-4,None),tp=(5,3,None),timp=(0,0,None),cb=(-12,-7,0),cbn=(0,0,0),bcl=(-2,-1,2),bell=(0,0,None),stp=(5,3,None),drum=(0,0,None),thunder=(0,0,None))
CROOK={('hn','E'):(-8,-5),('hn','Es'):(-9,-5),('hn','B'):(-14,-8),('hn','H'):(-13,-8),('hn','D'):(-10,-6),('hn','C'):(-12,-7),('tp','E'):(4,2),('tp','Es'):(3,2),('tp','C'):(0,0),('tp','D'):(2,1),('cl','A'):(-3,-2),('bcl','A'):(-3,-2)}; CROOKKEY={('cl','A'):-3,('bcl','A'):-3}
DYN=dict(ppp=.12,pp=.22,p=.36,mp=.48,mf=.6,f=.76,ff=.92,sf=.68)
problems=[]; choices=[]
def fam(p): return re.match(r'[a-z]+',p).group() if p[:2] not in('vn','va','vc') else p[:2]
def players(tok):
    if '.' in tok: return [tuple(tok.split('.'))]
    m=re.match(r'^([a-z]+)(\d*)([ab]?)$',tok); f,d,h=m.groups()
    if f=='vn': return [(f+d,h)]
    if not d: return [(f,h)]
    return [(f+x,'') for x in d]
DUR=r'(?:1|2|4|8|16|32)(?:t|\.)?'
def dur(s):
    b=F(4,int(re.match(r'\d+',s).group()))
    return b*F(7,4) if s.endswith('..') else b*F(3,2) if s.endswith('.') else b*F(2,3) if s.endswith('t') else b*F(4,5) if s.endswith('q') else b
NOTE=re.compile(r'^([a-g])(=|bb|b|##|#)?(\d+(?:t|\.\.?)?)?$')
def split(tok):
    """core, explicit duration, tie, marks"""
    part=[] # "<f3~,b3>": only f3 is tied
    if tok.startswith('<') and '~' in tok[:tok.index('>')]: part=['~'+x[0]+x.strip('~')[-1] for x in tok[1:tok.index('>')].split(',') if '~' in x]; a=tok.index('>'); tok=tok[:a].replace('~','')+tok[a:]
    tie='~' in tok; tok=tok.replace('~','')
    marks=re.findall(r':([a-z]+|\^)',tok); tok=re.sub(r':([a-z]+|\^)','',tok)+''; marks+=part
    ex=None
    if '/' in tok: tok,ex=tok.rsplit('/',1)
    return tok,ex,tie,marks
def alters(fifths):
    if fifths is None: return {}
    return {l:-1 for l in FLATS[:-fifths]} if fifths<0 else {l:1 for l in SHARPS[:fifths]}
def near(letter,prev):
    if prev is None: return 4
    if prev[0]==letter: return prev[1]
    i=STEP.index(prev[0])+7*prev[1]
    return min(range(1,8),key=lambda o:(abs(STEP.index(letter)+7*o-i)))
def bar_events(text,length,st,where):
    toks=text.split(); items=[]; amb=[]
    for t in toks:
        if t.startswith('!'): items.append(('dyn',t[1:])); continue
        if t.startswith('^'):
            a=t[1:].split(';'); up=a[0].split(','); items.append(('arp',up+(a[1].split(',') if len(a)>1 else up[::-1]))); continue
        core,ex,tie,marks=split(t)
        if core.startswith('r'): items.append(('rest',core[1:] or None)); continue
        if core.startswith('.'): items.append(('rep',core[1:] or ex,tie,marks)); continue
        if core.startswith('<'): items.append(('note',core.strip('<>').split(','),ex,tie,marks,None)); continue
        m=NOTE.match(core)
        if not m: problems.append(f'{where}: cannot read {t}'); continue
        l,acc,d=m.groups(); acc=acc or ''; kind=None
        if d:
            if ex or d in('3','5','6','7'): kind='oct'
            elif d in('1','2','4'): kind='?'; amb.append(len(items))
            else: kind='dur'
        items.append(('note1',(l,acc,d),ex,tie,marks,kind))
    best=[]
    for combo in itertools.product('do',repeat=len(amb)):
        pick=dict(zip(amb,combo)); pos=F(0); d=st['dur']; prev=st['prev']; last=st['last']; cost=0; out=[]; ptie=st['tie']; ok=True
        for i,it in enumerate(items):
            if it[0]=='dyn': out.append(('dyn',pos,it[1])); continue
            if it[0]=='arp':
                for n in it[1]:
                    m=NOTE.match(n); out.append(('n',pos,F(1,8),'32',[(m[1],m[2] or '',int(m[3]))],False,[])); pos+=F(1,8)
                d='32'; ptie=False; prev=None; continue
            if it[0]=='rest':
                d=it[1] or d; out.append(('r',pos,dur(d),d)); pos+=dur(d); ptie=False; continue
            if it[0]=='rep':
                d=it[1] or d; out.append(('n',pos,dur(d),d,last,it[2],it[3])); pos+=dur(d); ptie=it[2]; continue
            if it[0]=='note':
                d=it[2] or d; last=[]
                for n in it[1]:
                    m=NOTE.match(n); last.append((m[1],m[2] or '',int(m[3])))
                prev=(last[0][0],last[0][2])
            else:
                l,acc,x=it[1]; k=it[5]
                if k=='?': k={'d':'dur','o':'oct'}[pick[i]]
                same=prev and prev[0]==l
                if k=='dur':
                    d=x; o=near(l,prev)
                    if it[5]=='?' and not same: cost+=4
                elif k=='oct':
                    o=int(x); d=it[2] or d
                    if it[5]=='?' and same: cost+=6 if ptie else 3
                else: o=near(l,prev)
                if it[5]=='?' and k=='oct' and prev: cost+=abs(STEP.index(l)+7*o-STEP.index(prev[0])-7*prev[1])*.5
                if ptie and prev and (l,o)!=prev: cost+=50
                prev=(l,o); last=[(l,acc,o)]
            out.append(('n',pos,dur(d),d,last,it[3],it[4])); pos+=dur(d); ptie=it[3]
        best.append((pos!=length,cost,out,dict(dur=d,prev=prev,last=last,tie=ptie),pos))
    best.sort(key=lambda b:(b[0],b[1])); b=best[0]
    if b[0]: problems.append(f'{where}: adds to {" or ".join(str(float(x)) for x in sorted({q[4] for q in best})[:4])}, not {length}: {text}')
    good=[q for q in best if not q[0]]
    if len(good)>1 and good[1][2]!=b[2] and good[1][1]-b[1]<2: choices.append((where,text,b[2]))
    return b[2],b[3]
FILES=None; MARKFILE=None   # set these to read another passage than the prelude (see orchestra.py)
def load():
    bars={}; cells={}; sections=[]
    for fn in FILES or sorted(glob.glob(HERE+'/score/[0-9]*.txt')):
        sec=None
        for raw in open(fn):
            s='' if raw.startswith('#') else raw.strip()
            if not s: continue
            if s.startswith('@bars'):
                p=s.split(); a,z=(p[1].split('-')*2)[:2]; m=[x for x in p[2:] if re.match(r'\d/4|9/8',x)]
                k=[x for x in p if x.startswith('key=')]
                sec=(int(a),int(z),(F(9,2) if m[0]=='9/8' else int(m[0][0])) if m else 4,int(k[0][4:]) if k else -4)
                for b in range(sec[0],sec[1]+1): bars[b]=dict(beats=sec[2],fifths=sec[3])
                continue
            c=s.split('|'); head=c[0].strip(); start=sec[0]
            m=re.search(r'@(\d+)',head)
            if m: start=int(m[1]); head=head.replace(m[0],'')
            six='[6/4]' in head; three='[3/4]' in head; four='[4/4]' in head; head=head.replace('[6/4]','').replace('[3/4]','').replace('[4/4]','') # another metre than the bar's: 6/4 in 4/4, 3/4 in 9/8, 4/4 in 6/4
            cr=re.search(r'in ([A-Z]s?)\b',head); crook=cr[1] if cr else None; head=re.sub(r'in [A-Z]s?\b','',head)
            ids=head.split()
            if crook and any((fam(i),crook) not in CROOK and (fam(i),crook) not in (('hn','F'),('tp','F'),('cl','B'),('bcl','B')) for i in ids): problems.append(f'{os.path.basename(fn)} {head} in {crook}: this transposition is not in CROOK, so it would sound wrong')
            if start+len(c)-2>sec[1]: problems.append(f'{os.path.basename(fn)} {head}: runs past bar {sec[1]}')
            st=dict(dur='4',prev=None,last=None,tie=False); heldn={}
            for i,txt in enumerate(c[1:]):
                b=start+i
                if b not in bars: continue
                L=6 if six and bars[b]['beats']==4 else 3 if three and bars[b]['beats']==F(9,2) else 4 if four and bars[b]['beats']==6 else bars[b]['beats']
                ev,st=bar_events(txt.strip(),L,st,f'bar {b} {head.strip()}')
                if len({TR.get(fam(i),(0,0,0)) for i in ids})>1: problems.append(f'bar {b} {head.strip()}: mixes transpositions')
                f=fam(ids[0]); t=TR.get(f,(0,0,0)); semis,steps=CROOK.get((f,crook),t[:2])
                fif=None if t[2] is None else bars[b]['fifths']+CROOKKEY.get((f,crook),t[2])
                key=alters(fif); acc={}; held=heldn
                res=[]; first=True; lastn=None
                for e in ev:
                    if e[0]!='n':
                        if e[0]=='r': first=False
                        res.append(e); continue
                    ns=[]
                    for l,a,o in e[4]:
                        if a: acc[l,o]={'=':0,'b':-1,'#':1,'bb':-2,'##':2}[a]
                        al=acc.get((l,o),held[l,o] if (l,o) in held and first else key.get(l,0))
                        other=[v for (ll,oo),v in acc.items() if ll==l and oo!=o]
                        if (l,o) not in acc and any(v!=al for v in other): choices.append((f'bar {b} {head.strip()}','accidental in another octave',f'{l}{o}'))
                        ns.append((l,al,o,a))
                    res.append(e[:4]+(ns,)+e[5:])
                    lastn=(ns,e[5] or any(x[0]=='~' for x in e[6])); first=first and lastn[1]
                if lastn and lastn[1]: heldn={(l,o):al for l,al,o,a in lastn[0]} # a partly tied chord keeps all its signs
                else: heldn={}

                for pid in ids:
                    pl=players(pid)
                    for j,(p,h) in enumerate(pl):
                        mine=[]
                        for e in res:
                            if e[0]=='n' and len(pl)>1 and len(e[4])>1:
                                srt=sorted(e[4],key=lambda n:-(12*n[2]+SEMI[n[0]]+n[1])); idx=min(j,len(srt)-1)
                                if len(pl)==3 and len(srt)==2: idx=0 if j==0 else 1
                                e=e[:4]+([srt[idx]],)+e[5:]
                            mine.append(e)
                        k=(p,h,b)
                        if k in cells and any(x[0]=='n' for x in cells[k][0]) and any(x[0]=='n' for x in mine): problems.append(f'bar {b} {p}{h}: entered twice')
                        if k not in cells or any(x[0]=='n' for x in mine): cells[k]=(mine,F(bars[b]['beats'],L),semis,steps,L,fif,crook)
    return bars,cells
def marks(bars,cells,problems=problems):
    """score/marks.txt -> slurs, tempo words, playing words, fermatas, clefs. Every place is snapped to a real note."""
    parts=sorted({k[0] for k in cells}); out=dict(slurs=[],tempo=[],words=[],fermatas=[],clefs=[])
    def spot(p,h,b,x,which='n'):
        """nearest note (or rest) of the line in bar b to beat x (0 = first beat): (div, beat)"""
        c=[(hh,e[1]*cells[p,hh,b][1]) for hh in('','a','b','c','d') if (p,hh,b) in cells and (not h or hh in(h,'')) for e in cells[p,hh,b][0] if e[0] in which]
        if not c: return None
        if x in('first','last'): t=(min if x=='first' else max)(c,key=lambda q:q[1])[1]; return next(q for q in c if q[1]==t)
        q=min(c,key=lambda q:abs(q[1]-x)); return q if abs(q[1]-x)<=F(1,3) else None
    def at(s): b,_,x=s.partition(':'); return int(b),(F(x).limit_denominator(16)-1 if x else None)
    for ln,raw in enumerate(open(MARKFILE or HERE+'/score/marks.txt'),1):
        raw=raw.split('#')[0].strip() if raw.startswith('#') else raw.strip()
        if not raw: continue
        kind,rest=raw.split(None,1); bad=lambda m:problems.append(f'marks.txt {ln}: {m}: {raw}')
        if kind=='tempo':
            where,text=rest.split(None,1); b,x=at(where); m=re.search(r'(\S+)=(\S+)$',text)
            out['tempo'].append(dict(bar=b,beat=x or F(0),text=text[:m.start()].strip() if m else text,equal=(m[1],m[2]) if m else None)); continue
        head,_,body=rest.partition('|'); ids=[q for i in head.split() for q in ([(p,'') for p in parts] if i=='all' else players(i))]
        for p,h in ids:
            if p not in parts: bad('no line '+p); continue
            if kind=='slur':
                for t in body.split():
                    a,_,z=t.partition('-'); (b1,x1),(b2,x2)=at(a),at(z or a)
                    s,e=spot(p,h,b1,'first' if x1 is None else x1),spot(p,h,b2,'last' if x2 is None else x2)
                    if not s or not e: bad(f'{p}{h} {t} has no note there'); continue
                    if (b2,e[1])<=(b1,s[1]): bad(f'{p}{h} {t} is empty'); continue
                    if z and s[0]!=e[0] and (p,s[0],b2) in cells: e=spot(p,s[0],b2,e[1]) or e
                    out['slurs'].append(dict(part=p,bar=b1,div=s[0],beat=s[1],toBar=b2,toDiv=e[0],toBeat=e[1]))
            elif kind=='words':
                w,text=body.strip().split(None,1); b,x=at(w); s=spot(p,h,b,x if x is not None else 'first','nr')
                if not s and x is not None and has_bar(cells,p,b) and not (re.match(r'(poco |molto )?(cresc|dim)',text) and spot(p,h,b,'first')): bad(f'{p} has nothing there') # cresc. and dim. may stand inside a held note
                for one in text.split(';'): out['words'].append(dict(part=p,div=h,bar=b,beat=s[1] if s else x or F(0),text=one.strip()))
            elif kind=='fermata':
                b,x=at(body.strip()); s=spot(p,h,b,x or 0,'nr')
                if x is None and any(q['part']==p and q['bar']==b for q in out['fermatas']): continue
                if x is not None and not s: bad(f'{p} has nothing there')
                out['fermatas'].append(dict(part=p,bar=b,beat=s[1] if s else F(0)))
            elif kind=='clef':
                t=body.split()
                for w,c in zip(t[::2],t[1::2]): b,x=at(w); out['clefs'].append(dict(part=p,bar=b,beat=x or F(0),clef=c))
            else: bad('unknown kind'); break
    # the running figures: eight 32nds on a beat, one slur up and one down
    own=list(out['slurs'])
    for (p,h,b),(ev,sc,*_) in cells.items():
        n=[e for e in ev if e[0]=='n']
        for i in range(len(n)-7):
            g=n[i:i+8]
            if sc==1 and all(e[3]=='32' and e[1]==g[0][1]+F(k,8) for k,e in enumerate(g)) and g[0][1].denominator==1:
                if all(g[k][4]==g[k+2][4] for k in range(6)): continue        # a tremolo between two notes, not a run
                if any(q['part']==p and q['div']==h and (q['bar'],q['beat'])<=(b,g[7][1]) and (q['toBar'],q['toBeat'])>=(b,g[0][1]) for q in own): continue
                for a in(0,4): out['slurs'].append(dict(part=p,bar=b,div=h,beat=g[a][1],toBar=b,toDiv=h,toBeat=g[a+3][1]))
    # a line's slurs should not overlap except by sharing a note
    for p in parts:
        for h in('','a','b'):
            l=sorted((s['bar'],s['beat'],s['toBar'],s['toBeat']) for s in out['slurs'] if s['part']==p and s['div']==h)
            for q,r in zip(l,l[1:]):
                if r[:2]<q[2:]: problems.append(f'marks.txt {p}{h}: slurs overlap, {q[0]}:{float(q[1])+1:g}-{q[2]}:{float(q[3])+1:g} and {r[0]}:{float(r[1])+1:g}')
    out['clefs'].sort(key=lambda c:(c['part'],c['bar'],c['beat']))
    return out
has_bar=lambda cells,p,b:any((p,h,b) in cells and cells[p,h,b][0] for h in('','a','b'))
def notes():
    bars,cells=load(); out=[]; marks=[]
    for (p,h,b),(ev,sc,semis,steps,L,fif,crook) in sorted(cells.items(),key=lambda x:(x[0][0],x[0][1],x[0][2])):
        for e in ev:
            if e[0]=='dyn': marks.append(dict(part=p,div=h,bar=b,beat=e[1]*sc,mark=e[2]))
            elif e[0]=='n':
                for l,al,o,a in e[4]:
                    m=12*(o+1)+SEMI[l]+al+semis
                    si=STEP.index(l)+7*o+steps; sl,so=STEP[si%7],si//7; sal=m-12*(so+1)-SEMI[sl]
                    out.append(dict(part=p,div=h,bar=b,beat=e[1]*sc,len=e[2]*sc,midi=m,sound=(sl,sal,so),written=(l,al,o),acc=a,value=e[3],tie=e[5] or f'~{l}{o}' in e[6],marks=[x for x in e[6] if x[0]!='~'],of=L))
    return bars,cells,out,marks
if __name__=='__main__':
    bars,cells,ns,mk=notes()
    M=marks(bars,cells); print({k:len(v) for k,v in M.items()})
    # ties
    idx={}
    for n in ns: idx.setdefault((n['part'],n['midi'],n['bar'],n['beat']),[]).append(n)
    for n in ns:
        if n['tie']:
            e=n['beat']+n['len']; b=n['bar']
            if e>=bars[b]['beats']: b+=1; e=F(0)
            if b in bars and (n['part'],n['midi'],b,e) not in idx: problems.append(f"bar {n['bar']} {n['part']}{n['div']}: tie from {''.join(map(str,n['written']))} goes nowhere")
    print(len(ns),'notes',len(bars),'bars',len({n['part'] for n in ns}),'parts')
    print('\nPROBLEMS',len(problems)); print('\n'.join(problems))
    print('\nCHOICES',len(choices))
    for w,t,c in choices:
        print(w,'|',t,'->',c if isinstance(c,str) else ' '.join(''.join(q[0]+q[1]+str(q[2]) for q in e[4])+'/'+e[3] for e in c if e[0]=='n'))
