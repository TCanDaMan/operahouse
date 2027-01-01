"""Shaped playing for Logic -> midi/passages/*.mid and midi/parsifal-prelude-shaped.mid.  python3 perform.py
Same notes as build.py. What is added is only how they are played: phrases that rise and fall along the printed
slurs, swells inside long notes, connected notes under a slur and a breath after it, tempo that leans, and players
who are not exactly together, sitting left to right (CC10).
Tracks come out in the order of the Logic project "Parsifal Prelude Shaped v1". Two kinds of instrument:
  Studio Strings and Studio Horns: "Dynamics via Ctrl" on, so CC1 is loudness and tone; CC11 only trims.
  Jam Pack winds, horns, tuba, timpani: CC11 is loudness. There the mod wheel CHOOSES THE PLAYING STYLE
  (staccato from 64 up), so CC1 must stay at 0. Timpani rolls are written out stroke by stroke."""
import bisect, math, os, random, sys
import json, mido, build as B
HERE=os.path.dirname(os.path.abspath(__file__)); TEMPLATE=json.load(open(HERE+'/template/orchestra.json'))
PASSAGES={'opening':(1,5),'swell':(50,55),'whole':(1,116)}
PPQ=960; STEP=1/16
smooth=lambda x:x*x*(3-2*x)
TOUCH=TEMPLATE['touch']
def lean(name,b,x):
    """factor on the plain tempo at bar b, x of the way through"""
    if name=='whole':
        if b<=5: return lean('opening',b,x)
        if 20<=b<=24: return lean('opening',b-19,x)
        if 50<=b<=55: return lean('swell',b,x)
        i=bisect.bisect_right(SECTIONS,b)-1; a,z=SECTIONS[i],SECTIONS[i+1]; q=(b-a+x)/(z-a)
        f=1+.03*math.sin(2*math.pi*((b-a+x)%4)/4-.6)*(z-a>3)       # four-bar breathing
        return f*(1-.10*smooth(max(0,(q-(1-1/(z-a)))*(z-a))))      # and room before the next section
    if name=='opening':   # the tune gathers to bar 3, settles, and slows into its last note
        q=(b-1+x)/5; f=.93+.15*math.sin(math.pi*min(1,q/.95))**1.2
        return f*(1-.16*smooth(max(0,(q-.84)/.16)))
    q=(b-50+x)/6          # the swell presses on to bar 53 and broadens at the top
    f=.95+.11*smooth(min(1,q/.5))
    if q>.5: f=1.06-.20*smooth(min(1,(q-.5)/.33))
    return f
SECTIONS=[1,6,20,25,39,44,50,56,60,69,78,84,92,99,106,114,117]
class Clock:
    def __init__(s,name,a,z):
        s.t0=float(B.t0[a]); s.pts=[]; sec=0.0; s.tempo=[]
        for b in range(a,z+1):
            n=int(B.bars[b]['beats']*2)
            for i in range(n):
                q=float(B.t0[b])-s.t0+i/2; bpm=B.tempo(b,i/n)*lean(name,b,i/n)
                s.pts.append((q,sec)); s.tempo.append((q,bpm)); sec+=30/bpm
        s.tq=[t[0] for t in s.tempo]; s.end=s.pts[-1][0]+.5; s.pts.append((s.end,sec))
    def qpersec(s,q):
        return s.tempo[max(0,bisect.bisect_right(s.tq,q+1e-9)-1)][1]/60
PULSE={'fl1','fl2','fl3','cl1','cl2','cl3'}
SECTION={'vn1','vn2','va','vc','cb'}
# seconds each group speaks early (-) or late (+): basses and low winds speak slowly, so they start a hair sooner
SPEAK=dict(cb=-.018,vc=-.010,cbn=-.018,tu=-.015,bn1=-.004,bn2=-.004,bn3=-.004,timp=.004)
SHAPE=None                                            # set by scene.py; the prelude was recorded before phrase.py and gets the same shapes in the mix
DRUMS={'timp'}      # rolls written out stroke by stroke; scene.py adds the second timpani and the side drum
STUDIO={'tp1','tp2','tp3','tb1','tb2','tb3','vn1','vn2','va','vc','cb'}
SEAT={k:v['seat'] for k,v in TEMPLATE['families'].items()}   # 64 is the middle; the numbers live in template/orchestra.json
seat=lambda p:SEAT.get(p) or SEAT[p[:-1]]+dict(zip('1234',(0,3,6,9)))[p[-1]]
def split_chords():
    """single-line tracks can join their notes, so the lower notes of a chord move to the divided track"""
    low=set(); by={}
    for n in B.snd:
        if n['part'] in('vn1','vn2','va','vc') and n['div']!='b' and not {'trem','pizz'}&set(n['marks']): by.setdefault(n['part'],[]).append(n)
    for ns in by.values():
        ns.sort(key=lambda n:n['t'])
        for i,n in enumerate(ns):
            for m in ns[i+1:]:
                if m['t']>=n['t']+n['sus']-B.F(1,50): break
                low.add(min(n,m,key=lambda k:k['midi'])['id'])
    return low
LOW=split_chords()
def order():
    out=[]
    for p,label,gm in B.NAMES:
        if p=='timp': out.append((None,'(empty)',47,'','')); continue
        mine=[n for n in B.snd if n['part']==p]; out.append((p,label,gm,'',''))
        if any(n['div']=='b' for n in mine): out.append((p,label,gm,'b',''))
        for mark,how in(('trem','tremolo'),('pizz','pizzicato')):
            if any(mark in n['marks'] for n in mine): out.append((p,label,gm,'',how))
    return out+[('timp','Timpani',47,'','')]
def run(name,a,z,only=None,STUDIO=STUDIO,out=None):
    """only: just these parts, to try them on other instruments; STUDIO: the parts whose instrument swells with CC1"""
    ck=Clock(name,a,z); lo=ck.t0; hi=lo+ck.end; tracks=[]; stats=[]
    slurs={}
    for m in B.MARKS['slurs']: slurs.setdefault((m['part'],m['div']),[]).append((float(B.t0[m['bar']]+m['beat']),float(B.t0[m['toBar']]+m['toBeat'])))
    for v in slurs.values(): v.sort()
    groups={}
    for n in B.snd:
        if not(float(n['t'])<hi and float(n['t']+n['sus'])>lo+1e-6): continue
        how='tremolo' if 'trem' in n['marks'] else 'pizzicato' if 'pizz' in n['marks'] else ''
        groups.setdefault((n['part'],'' if how else 'b' if n['div']=='b' or n['id'] in LOW else '',how),[]).append(n)
    placed=0
    for p,label,gm,div,how in order():
        if only and p not in only: groups.pop((p,div,how),0); continue
        if p is None: tracks.append((label,[(0,mido.Message('note_on',note=1,velocity=1,channel=0)),(1,mido.Message('note_off',note=1,channel=0))])); continue
        if True:
            ns=groups.pop((p,div,how),[]); placed+=len(ns); studio=p in STUDIO
            same={}                                                     # two desks on one pitch: keep the longer
            for n in ns:
                k=(n['t'],n['midi']); same[k]=max(same.get(k,n),n,key=lambda m:m['sus'])
            ns=list(same.values())
            rnd=random.Random(f'{name}{p}{div}{how}'); ch=len(tracks)%15; ch+=ch>=9
            ns.sort(key=lambda n:(n['t'],n['midi'])); ev=[(0,mido.Message('control_change',control=10,value=seat(p),channel=ch))]
            key=(p,ns[0]['div'] if ns else ''); key=key if key in B.curves else (p,''); onsets=sorted({float(n['t']) for n in ns})
            sl=[s for s in slurs.get(key,[])+(slurs.get((p,''),[]) if key[1] else []) if s[0]<hi and s[1]>=lo]
            starts=[s[0] for s in sl]
            def inside(t):
                i=bisect.bisect_right(starts,t+1e-6); return next((s for s in reversed(sl[max(0,i-6):i]) if t<=s[1]+1e-6),None)
            def linked(t,u):
                i=bisect.bisect_right(starts,t+1e-6); return any(u<=s[1]+1e-6 for s in sl[max(0,i-6):i])
            ends={}                                    # last sounding moment of each onset
            for n in ns: ends[float(n['t'])]=max(ends.get(float(n['t']),0),float(n['t']+n['sus']))
            drift=0; late={}
            for t in onsets:                           # a wandering lateness, shared by a chord
                drift=.72*drift+rnd.gauss(0,.007 if p in SECTION else .009)
                late[t]=max(-.028,min(.028,drift))+SPEAK.get(p,0)
            sl.sort()
            ph=rnd.uniform(0,6.28)
            def loud(q):
                """0..1 at score time q: the printed level, bent by the phrase and by the note"""
                L=B.level(key,B.F(q).limit_denominator(960)); s=inside(q); on=bisect.bisect_right(onsets,q+1e-6)
                g=0.
                if s and s[1]-s[0]>1: x=(q-s[0])/(s[1]-s[0]); g+=.13*math.sin(math.pi*min(1,max(0,x))**.85)-.04
                if on:
                    t=onsets[on-1]; e=ends[t]; d=e-t
                    if d>=1.5 and q<e: x=(q-t)/d; g+=.10*math.sin(math.pi*min(1,x*.95+.02))-.03   # long notes bloom, then ease
                    if q>=e-1e-6: g-=.10
                g+=.012*math.sin(q*1.7+ph)
                v=L*(1+1.35*g)
                if v>.72: v=.72+.27*math.tanh((v-.72)/.36)                                # room above ff, so its peaks still move
                return max(.05,v)
            q=lo; prev=None; phrased=SHAPE(p) if SHAPE else None
            while q<hi:
                v=loud(q)
                if phrased: v=phrased(q,v)                                            # phrase.py: falls drawn in, a breath out at the end
                if p[:2]=='tp':                                                       # trumpets speak from soft, as they do from the back of a hall
                    i=bisect.bisect_right(onsets,q+1e-6); d=(q-onsets[i-1])/ck.qpersec(max(0,q-lo)) if i else 9
                    v*=1-(1-TOUCH['trumpet_start'])*(1 if not(i>1 and linked(onsets[i-2],onsets[i-1])) else .4)*(1-smooth(min(1,d/TOUCH['trumpet_bloom'])))
                if studio: c1=round(8+119*v); c11=round(74+53*v)
                else:
                    c11=round(26+101*v**.85); c1=0
                    if p in DRUMS: c11=110                                                 # a drum's loudness is in the strokes
                if (c11,c1)!=prev:
                    x=max(0,q-lo); ev+=[(x,mido.Message('control_change',control=11,value=c11,channel=ch)),(x,mido.Message('control_change',control=1,value=c1,channel=ch))]; prev=(c11,c1)
                q+=STEP/4 if p[:2]=='tp' else STEP
            if p not in DRUMS and how!='pizzicato':          # each line sits a few cents off its neighbours, and moves
                base=rnd.uniform(-3,3)
                for i in range(int(ck.end)+1): ev.append((float(i),mido.Message('pitchwheel',pitch=round((base+2*math.sin(i*.9+ph))/200*8192),channel=ch)))
            pitches={(float(m['t']),m['midi']) for m in ns}
            for n in ns:
                t=float(n['t']); e=min(t+float(n['sus']),hi); x=max(t,lo)-lo; r=ck.qpersec(x); on=x+late[t]*r
                k=bisect.bisect_right(onsets,t+1e-6); nxt=onsets[k] if k<len(onsets) else None; follow=nxt is not None and abs(nxt-e)<1e-3
                again=follow and (nxt,n['midi']) in pitches
                bowed=p in SECTION and how==''; short=e-t<.3*r
                lone=bowed and short and (k<2 or t-onsets[k-2]>.35*r) and (k+1>=len(onsets) or onsets[k+1]-onsets[k]>.35*r)   # one short note between long ones (dotted rhythms): sung out, not a run
                running=bowed and follow and not again and short      # arpeggios: played on the string, one note melting into the next
                quick=e-t<.3*r                                                  # a third of a second: too fast for a joined note
                if running: off=nxt-lo+late[nxt]*r+TOUCH['run_overlap']*r
                elif again: off=nxt-lo+late[nxt]*r-(TOUCH['string_lift'] if bowed else .035)*r   # same pitch: a short lift so it speaks again
                elif bowed and follow: off=nxt-lo+late[nxt]*r+TOUCH['string_overlap']*r   # strings: one long line, slurred or not (join.py has Tyler's words)
                elif follow and linked(t,nxt): off=nxt-lo+late[nxt]*r+(.075*r if not quick else -.004*r)  # under a slur: overlap into the next note
                elif follow: off=e-lo+late[nxt]*r-min(.09*r,.18*(e-t))        # no slur: new bow or tongue
                else: off=e-lo+rnd.uniform(-.02,.03)*r                        # before a rest or the end
                s=inside(t); mid=s is not None and t>s[0]+1e-6
                v=34+82*loud(t)-(9 if mid else 0)+(12 if '^' in n['marks'] else 0)+rnd.gauss(0,2.5)
                if p in SECTION and not studio: L=loud(t); v=(92+26*min(1,max(0,(L-.35)/.3)) if e-t>r else 112)+rnd.gauss(0,2)   # orchestral strings: touch picks the tone layer and the bite, CC11 the loudness
                if bowed and short and not lone: v=TOUCH['run_studio' if studio else 'run_section']+14*(loud(t)-.35)+3*math.sin(math.pi*((t%1)))+rnd.gauss(0,3)
                if p in PULSE and again: v=v*TOUCH['pulse']
                if p[:2]=='tp': v=12+(v-12)*TOUCH['trumpet']
                on=max(0,on); off=max(off,on+.04)
                if p in DRUMS and 'tr' in n['marks']:                          # a roll is two sticks, about 13 strokes a second
                    x,i=on,0
                    while x<off-.03*r:
                        g=30+88*loud(min(lo+x,e-.01))**.9-(5 if i%2 else 0)+(5 if i==0 else 0)+rnd.gauss(0,2.5)
                        ev+=[(x,mido.Message('note_on',note=n['midi'],velocity=max(14,min(122,round(g))),channel=ch)),(x+.045*r,mido.Message('note_off',note=n['midi'],channel=ch))]; x+=r/13*(1+rnd.gauss(0,.06)); i+=1
                    continue
                ev+=[(on,mido.Message('note_on',note=n['midi'],velocity=max(12,min(127,round(v))),channel=ch)),(off,mido.Message('note_off',note=n['midi'],channel=ch))]
            tracks.append((label+(' (divided)' if div else '')+(f' ({how})' if how else ''),[(0,mido.Message('program_change',program={'tremolo':44,'pizzicato':45}.get(how,gm),channel=ch))]+ev)); stats.append((label,len(ns)))
    assert not groups,groups.keys()
    mf=mido.MidiFile(ticks_per_beat=PPQ,type=1); head=[]; prev=None
    for b in range(a,z+1):
        if B.bars[b]['beats']!=prev: prev=B.bars[b]['beats']; head.append((float(B.t0[b])-lo,mido.MetaMessage('time_signature',**(dict(numerator=int(prev),denominator=4) if prev==int(prev) else dict(numerator=int(prev*2),denominator=8)))))
    head+=[(q,mido.MetaMessage('set_tempo',tempo=int(6e7/bpm))) for q,bpm in ck.tempo]
    rank=lambda m:0 if m.type=='note_off' else 2 if m.type=='note_on' else 1
    for nm,ev in [(f'Parsifal {name}',head)]+tracks:
        tr=mido.MidiTrack(); tr.append(mido.MetaMessage('track_name',name=nm)); now=0
        for x,m in sorted(ev,key=lambda e:(round(e[0]*PPQ),rank(e[1]))): k=round(x*PPQ); tr.append(m.copy(time=k-now)); now=k
        mf.tracks.append(tr)
    os.makedirs(B.HERE+'/midi/passages',exist_ok=True); fn=out or B.HERE+('/midi/parsifal-prelude-shaped.mid' if name=='whole' else f'/midi/passages/parsifal-{name}-shaped.mid'); mf.save(fn)
    print(name,f'bars {a}-{z}',f'{ck.pts[-1][1]:.1f}s',len(tracks),'tracks',sum(c for _,c in stats),'notes'); return fn
if __name__=='__main__':
    for k,(a,z) in PASSAGES.items(): run(k,a,z)
