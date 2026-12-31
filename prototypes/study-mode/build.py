"""score/*.txt -> data/parsifal-prelude.json, midi/*.mid.  python3 build.py"""
import json, os, bisect, math
from fractions import Fraction as F
import mido, parse
from parse import DYN, HERE
bars,cells,ns,mk=parse.notes()
MARKS=parse.marks(bars,cells)
assert not parse.problems, parse.problems
NAMES=[('fl1','Flute 1',73),('fl2','Flute 2',73),('fl3','Flute 3',73),('ob1','Oboe 1',68),('ob2','Oboe 2',68),('ob3','Oboe 3',68),('eh','English horn',69),
('cl1','Clarinet 1',71),('cl2','Clarinet 2',71),('cl3','Clarinet 3',71),('bn1','Bassoon 1',70),('bn2','Bassoon 2',70),('bn3','Bassoon 3',70),('cbn','Contrabassoon',70),
('hn1','Horn 1',60),('hn2','Horn 2',60),('hn3','Horn 3',60),('hn4','Horn 4',60),('tp1','Trumpet 1',56),('tp2','Trumpet 2',56),('tp3','Trumpet 3',56),
('tb1','Trombone 1',57),('tb2','Trombone 2',57),('tb3','Trombone 3',57),('tu','Tuba',58),('timp','Timpani',47),
('vn1','Violins 1',48),('vn2','Violins 2',48),('va','Violas',48),('vc','Cellos',48),('cb','Basses',48)]
NAME={a:b for a,b,_ in NAMES}; GM={a:c for a,_,c in NAMES}
CLEF=dict(fl='treble',ob='treble',eh='treble',cl='treble',hn='treble',tp='treble',vn='treble',va='alto')
# bar map -------------------------------------------------------------
last=max(bars); t0={}; acc=F(0)
for b in range(1,last+1): t0[b]=acc; acc+=bars[b]['beats']
def tempo(b,x):  # quarter notes a minute at bar b, x of the way through
    if b<=5: base=41+4*math.sin(math.pi*min(1,(b-1+x)/5))
    elif b<=19: base=43
    elif b<=24: base=41+3*math.sin(math.pi*(b-20+x)/5)
    elif b<=38: base=43
    elif b<=43: base=42
    elif b<=54: base=66
    elif b<=59: base=42
    elif b<=77: base=64
    elif b<=98: base=43
    elif b<=105: base=39
    elif b<=114: base=42
    else: base=38
    if b in(19,38,55): base*=.62      # fermata bars
    if b in(43,75): base*=.92
    if b==116: base*=.5
    return base
for b in bars: bars[b]['tempo']=round(tempo(b,0),1)
absb=lambda n:t0[n['bar']]+n['beat']
# ids: b<bar>.<part><div>.<n>, in order through the bar
cnt={}
for n in sorted(ns,key=lambda n:(n['bar'],n['part'],n['div'],n['beat'],n['midi'])):
    k=(n['bar'],n['part'],n['div']); cnt[k]=cnt.get(k,0)+1; n['id']=f"b{n['bar']}.{n['part']}{n['div']}.{cnt[k]}"; n['t']=absb(n)
# sounding notes: join ties
start={}
for n in ns: start.setdefault((n['part'],n['midi'],n['t']),n)
joined=set()
for n in sorted(ns,key=lambda n:n['t']):
    if n['id'] in joined: continue
    e=n['t']+n['len']; m=n; n['ids']=[n['id']]
    while m['tie'] and (n['part'],n['midi'],e) in start:
        m=start[n['part'],n['midi'],e]; joined.add(m['id']); n['ids'].append(m['id']); e+=m['len']
    n['sus']=e-n['t']
snd=[n for n in ns if n['id'] not in joined]
# dynamics ------------------------------------------------------------
curves={}
for key in {(m['part'],m['div']) for m in mk}|{(n['part'],n['div']) for n in ns}:
    ms=sorted([(t0[m['bar']]+m['beat'],m['mark']) for m in mk if m['part']==key[0] and (m['div']==key[1] or not m['div'] or not key[1])],key=lambda x:x[0])
    pts=[(F(0),.36)]; lv=.36
    for i,(t,m) in enumerate(ms):
        if m in DYN: lv=DYN[m]; pts.append((t,lv)); continue
        nx=ms[i+1] if i+1<len(ms) else None; end=min(nx[0],t+12) if nx else t+4
        tgt=lv*1.35 if m=='<' else lv*.62
        if nx and nx[1] in DYN and (DYN[nx[1]]>lv)==(m=='<') and nx[0]<=t+12: tgt=DYN[nx[1]]
        tgt=max(.12,min(.95,tgt)); pts+= [(t,lv),(end,tgt)]; lv=tgt
    curves[key]=pts
def level(key,t):
    p=curves[key]; i=bisect.bisect_right([x[0] for x in p],t)-1
    if i+1>=len(p) or p[i+1][0]==p[i][0]: return p[i][1]
    a,b=p[i],p[i+1]
    # only ramps change between points; a step mark repeats its own time
    ramp=any(x[0]==a[0] and x[1]==a[1] for x in [a]) and (a,b) in ramps[key]
    return a[1]+(b[1]-a[1])*float((t-a[0])/(b[0]-a[0])) if ramp else a[1]
ramps={k:set() for k in curves}
for key in curves:
    ms=sorted([(t0[m['bar']]+m['beat'],m['mark']) for m in mk if m['part']==key[0] and (m['div']==key[1] or not m['div'] or not key[1])],key=lambda x:x[0])
    hp={t for t,m in ms if m in'<>'}; p=curves[key]
    for i in range(len(p)-1):
        if p[i][0] in hp and p[i+1][0]>p[i][0]: ramps[key].add((p[i],p[i+1]))
# JSON ----------------------------------------------------------------
f=lambda x:round(float(x),4)
A={-2:'bb',-1:'b',0:'',1:'#',2:'x'}
sp=lambda s:s[0].upper()+A[s[1]]+str(s[2])
def slurs(p):
    """slurs of a line, by the ids of the first and last note (the top one of a chord)"""
    top={}
    for n in ns:
        if n['part']==p:
            k=(n['div'],n['bar'],n['beat'])
            if k not in top or top[k]['midi']<n['midi']: top[k]=n
    out=[{'from':top[s['div'],s['bar'],s['beat']]['id'],'to':top[s['toDiv'],s['toBar'],s['toBeat']]['id']} for s in sorted((s for s in MARKS['slurs'] if s['part']==p),key=lambda s:(s['bar'],s['beat'],s['div']))]
    return [dict(t) for t in dict.fromkeys(tuple(o.items()) for o in out)]
def main():
    os.makedirs(HERE+'/data',exist_ok=True); os.makedirs(HERE+'/midi',exist_ok=True)
    lines=[]
    for p,name,_ in NAMES:
        fam=parse.fam(p); tr=parse.TR.get(fam,(0,0,0)); out=[]
        for n in sorted([n for n in ns if n['part']==p],key=lambda n:(n['t'],n['div'],n['midi'])):
            o=dict(id=n['id'],bar=n['bar'],beat=f(n['beat']),len=f(n['len']),midi=n['midi'],pitch=sp(n['sound']),written=sp(n['written']),value=n['value'],dyn=round(level((p,n['div']),n['t']),2))
            if n['div']: o['div']=n['div']
            if n['acc']: o['acc']=n['acc']
            if n['tie']: o['tie']=True
            if n['id'] in joined: o['tied']=True
            else:
                o['sounds']=f(n['sus']); z=round(level((p,n['div']),n['t']+n['sus']-F(1,64)),2)
                if z!=o['dyn']: o['dynEnd']=z
            if n['marks']: o['marks']=n['marks']
            if n['of']==6 and bars[n['bar']]['beats']==4: o['in64']=True
            out.append(o)
        rests=[dict(bar=b,beat=f(e[1]*c[1]),value=e[3],**({'div':h} if h else {})) for (q,h,b),c in sorted(cells.items()) if q==p for e in c[0] if e[0]=='r']
        lines.append(dict(id=p,name=name,clef=CLEF.get(fam,'bass'),transpose=dict(semitones=tr[0],steps=tr[1]),keyShift=tr[2],notes=out,rests=rests,
            slurs=slurs(p),words=[dict(bar=m['bar'],beat=f(m['beat']),text=m['text'],**({'div':m['div']} if m['div'] else {})) for m in MARKS['words'] if m['part']==p],
            fermatas=[dict(bar=m['bar'],beat=f(m['beat'])) for m in MARKS['fermatas'] if m['part']==p],
            clefs=[dict(bar=m['bar'],beat=f(m['beat']),clef=m['clef']) for m in MARKS['clefs'] if m['part']==p],
            dynamics=[dict(bar=m['bar'],beat=f(m['beat']),mark=m['mark'],**({'div':m['div']} if m['div'] else {})) for m in mk if m['part']==p]))
    json.dump(dict(title='Parsifal, Prelude to Act 1',source='Wiener Philharmonischer Verlag No. 70 (1923), archive.org/details/parsifalvorspiel00wagn',
        bars=[dict(bar=b,time=[v['beats'],4],keyFifths=v['fifths'],quarterBpm=v['tempo'],start=f(t0[b])) for b,v in sorted(bars.items())],
        tempoWords=[dict(bar=m['bar'],beat=f(m['beat']),text=m['text'],**({'equal':list(m['equal'])} if m['equal'] else {})) for m in MARKS['tempo']],lines=lines),open(HERE+'/data/parsifal-prelude.json','w'),separators=(',',':'))
    midi()
PPQ=960
def meta():
    tr=mido.MidiTrack(); ev=[]
    prev=None
    for b,v in sorted(bars.items()):
        if v['beats']!=prev: ev.append((t0[b],mido.MetaMessage('time_signature',numerator=v['beats'],denominator=4))); prev=v['beats']
        for i in range(v['beats']): ev.append((t0[b]+i,mido.MetaMessage('set_tempo',tempo=int(6e7/tempo(b,i/v['beats'])))))
    return ev
def write(fn,tracks):
    mf=mido.MidiFile(ticks_per_beat=PPQ,type=1)
    for name,ev in [('Parsifal Prelude',meta())]+tracks:
        t=mido.MidiTrack(); t.append(mido.MetaMessage('track_name',name=name)); now=0
        for x,m in sorted(ev,key=lambda e:(e[0],0 if e[1].type=='note_off' else 1 if e[1].type!='note_on' else 2)):
            k=round(float(x)*PPQ); t.append(m.copy(time=k-now)); now=k
        mf.tracks.append(t)
    mf.save(fn)
def track(sel,key,prog,ch,roll=False):
    ev=[(F(0),mido.Message('program_change',program=prog,channel=ch))]
    sel=sorted(sel,key=lambda n:n['t']); 
    if not sel: return ev
    q=sel[0]['t']; end=max(n['t']+n['sus'] for n in sel); prev=None
    while q<=end:
        c=round(28+99*level(key,q)**.8); 
        if c!=prev: ev.append((q,mido.Message('control_change',control=11,value=c,channel=ch))); prev=c
        q+=F(1,4)
    for n in sel:
        L=level((n['part'],n['div']),n['t']); v=round(30+90*L+(8 if '^' in n['marks'] else 0)); v=min(127,v); e=n['t']+n['sus']
        if 'tr' in n['marks']:
            x=n['t']
            i=0
            while x<e: ev+= [(x,mido.Message('note_on',note=n['midi'],velocity=max(20,round(v*.7)-(i%2)*5),channel=ch)),(x+F(1,17),mido.Message('note_off',note=n['midi'],channel=ch))]; x+=F(1,16); i+=1
        else:
            again=(n['part'],n['midi'],e) in start
            off=e-F(1,48) if again else e+F(1,40)
            ev+=[(n['t'],mido.Message('note_on',note=n['midi'],velocity=v,channel=ch)),(off,mido.Message('note_off',note=n['midi'],channel=ch))]
    return ev
def midi():
    tr=[]; 
    for p,name,g in NAMES:
        ch=len(tr)%16; ch=10 if ch==9 else ch
        mine=[n for n in snd if n['part']==p]
        special=lambda n:'trem' in n['marks'] or 'pizz' in n['marks']
        tr.append((name,track([n for n in mine if n['div']!='b' and not special(n)],(p,'a') if (p,'a') in curves and p[:2]=='vn' else (p,''),g,ch)))
        b=[n for n in mine if n['div']=='b']
        if b: tr.append((name+' (divided)',track(b,(p,'b'),g,ch)))
        for mark,label,gm in(('trem','tremolo',44),('pizz','pizzicato',45)):
            s=[n for n in mine if mark in n['marks']]
            if s: tr.append((f'{name} ({label})',track(s,(p,''),gm,ch)))
    write(HERE+'/midi/parsifal-prelude-orchestra.mid',tr)
    best={}
    for n in snd:
        if n['part']=='timp': continue
        k=(n['midi'],n['t']); 
        if k not in best or best[k]['sus']<n['sus']: best[k]=n
    write(HERE+'/midi/parsifal-prelude-piano.mid',[('Grand piano',piano(best.values()))])
    print(len(tr),'tracks')
def piano(sel):
    ev=[(F(0),mido.Message('program_change',program=0))]; by={}
    for n in sel: by.setdefault(n['midi'],[]).append(n)
    for m,l in by.items():
        l.sort(key=lambda n:n['t'])
        for i,n in enumerate(l):
            e=n['t']+n['sus']
            if i+1<len(l): e=min(e,l[i+1]['t']-F(1,48))
            v=round(24+80*level((n['part'],n['div']),n['t'])); ev+=[(n['t'],mido.Message('note_on',note=m,velocity=v)),(max(e,n['t']+F(1,24)),mido.Message('note_off',note=m))]
    return ev
if __name__=='__main__': main()
