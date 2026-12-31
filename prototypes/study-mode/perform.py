"""Short passages with shaped playing -> midi/passages/*.mid.  python3 perform.py
Same notes as build.py. What is added is only how they are played: phrases that rise and fall along the printed
slurs, swells inside long notes, connected notes under a slur and a breath after it, tempo that leans, and players
who are not exactly together. Loudness goes out on both CC1 (tone, where the instrument has layers) and CC11."""
import math, os, random, sys
import mido, build as B
PASSAGES={'opening':(1,5),'swell':(50,55)}
PPQ=960; STEP=1/16
smooth=lambda x:x*x*(3-2*x)
def lean(name,b,x):
    """factor on the plain tempo at bar b, x of the way through"""
    if name=='opening':   # the tune gathers to bar 3, settles, and slows into its last note
        q=(b-1+x)/5; f=.93+.15*math.sin(math.pi*min(1,q/.95))**1.2
        return f*(1-.16*smooth(max(0,(q-.84)/.16)))
    q=(b-50+x)/6          # the swell presses on to bar 53 and broadens at the top
    f=.95+.11*smooth(min(1,q/.5))
    if q>.5: f=1.06-.20*smooth(min(1,(q-.5)/.33))
    return f
class Clock:
    def __init__(s,name,a,z):
        s.t0=float(B.t0[a]); s.pts=[]; sec=0.0; s.tempo=[]
        for b in range(a,z+1):
            n=B.bars[b]['beats']*2
            for i in range(n):
                q=float(B.t0[b])-s.t0+i/2; bpm=B.tempo(b,i/n)*lean(name,b,i/n)
                s.pts.append((q,sec)); s.tempo.append((q,bpm)); sec+=30/bpm
        s.end=s.pts[-1][0]+.5; s.pts.append((s.end,sec))
    def qpersec(s,q):
        r=[t for t in s.tempo if t[0]<=q+1e-9]; return (r[-1] if r else s.tempo[0])[1]/60
SECTION={'vn1','vn2','va','vc','cb'}
# seconds each group speaks early (-) or late (+): basses and low winds speak slowly, so they start a hair sooner
SPEAK=dict(cb=-.018,vc=-.010,cbn=-.018,tu=-.015,bn1=-.004,bn2=-.004,bn3=-.004,timp=.004)
def run(name,a,z):
    ck=Clock(name,a,z); lo=ck.t0; hi=lo+ck.end; tracks=[]; stats=[]
    slurs={}
    for m in B.MARKS['slurs']: slurs.setdefault((m['part'],m['div']),[]).append((float(B.t0[m['bar']]+m['beat']),float(B.t0[m['toBar']]+m['toBeat'])))
    for v in slurs.values(): v.sort()
    for idx,(p,label,gm) in enumerate(B.NAMES):
        mine=[n for n in B.snd if n['part']==p and float(n['t'])<hi and float(n['t']+n['sus'])>lo+1e-6]
        groups={}
        for n in mine:
            how='tremolo' if 'trem' in n['marks'] else 'pizzicato' if 'pizz' in n['marks'] else ''
            groups.setdefault((n['div'] if n['div']=='b' else '',how),[]).append(n)
        for (div,how),ns in sorted(groups.items()):
            rnd=random.Random(f'{name}{p}{div}{how}'); ch=len(tracks)%15; ch+=ch>=9
            ns.sort(key=lambda n:(n['t'],n['midi'])); ev=[]
            key=(p,ns[0]['div']); onsets=sorted({float(n['t']) for n in ns})
            sl=[s for s in slurs.get(key,[])+(slurs.get((p,''),[]) if key[1] else []) if s[0]<hi and s[1]>=lo]
            inside=lambda t:next((s for s in sl if s[0]-1e-6<=t<=s[1]+1e-6),None)
            linked=lambda t,u:any(s[0]-1e-6<=t and u<=s[1]+1e-6 for s in sl)
            ends={}                                    # last sounding moment of each onset
            for n in ns: ends[float(n['t'])]=max(ends.get(float(n['t']),0),float(n['t']+n['sus']))
            drift=0; late={}
            for t in onsets:                           # a wandering lateness, shared by a chord
                drift=.72*drift+rnd.gauss(0,.007 if p in SECTION else .009)
                late[t]=max(-.028,min(.028,drift))+SPEAK.get(p,0)
            ph=rnd.uniform(0,6.28)
            def loud(q):
                """0..1 at score time q: the printed level, bent by the phrase and by the note"""
                L=B.level(key,B.F(q).limit_denominator(960)); s=inside(q); on=[t for t in onsets if t<=q+1e-6]
                g=0.
                if s and s[1]-s[0]>1: x=(q-s[0])/(s[1]-s[0]); g+=.13*math.sin(math.pi*min(1,max(0,x))**.85)-.04
                if on:
                    t=on[-1]; e=ends[t]; d=e-t
                    if d>=1.5 and q<e: x=(q-t)/d; g+=.10*math.sin(math.pi*min(1,x*.95+.02))-.03   # long notes bloom, then ease
                    if q>=e-1e-6: g-=.10
                g+=.012*math.sin(q*1.7+ph)
                v=L*(1+1.35*g)
                if v>.72: v=.72+.27*math.tanh((v-.72)/.36)                                # room above ff, so its peaks still move
                return max(.05,v)
            q=lo; prev=None
            while q<hi:
                v=loud(q); c11=round(26+101*v**.85); c1=round(8+119*v)
                if (c11,c1)!=prev:
                    x=max(0,q-lo); ev+=[(x,mido.Message('control_change',control=11,value=c11,channel=ch)),(x,mido.Message('control_change',control=1,value=c1,channel=ch))]; prev=(c11,c1)
                q+=STEP
            if p!='timp' and how!='pizzicato':          # each line sits a few cents off its neighbours, and moves
                base=rnd.uniform(-3,3)
                for i in range(int(ck.end)+1): ev.append((float(i),mido.Message('pitchwheel',pitch=round((base+2*math.sin(i*.9+ph))/200*8192),channel=ch)))
            for n in ns:
                t=float(n['t']); e=min(t+float(n['sus']),hi); x=max(t,lo)-lo; r=ck.qpersec(x); on=x+late[t]*r
                nxt=next((u for u in onsets if u>t+1e-6),None); follow=nxt is not None and abs(nxt-e)<1e-3
                again=follow and any(float(m['t'])==nxt and m['midi']==n['midi'] for m in ns)
                if 'tr' in n['marks']:
                    y=on; i=0
                    while y<e-lo-.03:
                        w=.0625*rnd.uniform(.94,1.06); v=max(18,min(127,round((22+70*loud(lo+y))*(1 if i%2 else .93)+rnd.gauss(0,2))))
                        ev+=[(max(0,y),mido.Message('note_on',note=n['midi'],velocity=v,channel=ch)),(max(0,y)+w*.95,mido.Message('note_off',note=n['midi'],channel=ch))]; y+=w; i+=1
                    continue
                if again: off=nxt-lo+late[nxt]*r-.035*r                       # same pitch: a short lift so it speaks again
                elif follow and linked(t,nxt): off=nxt-lo+late[nxt]*r+.075*r  # under a slur: overlap into the next note
                elif follow: off=e-lo+late[nxt]*r-min(.09*r,.18*(e-t))        # no slur: new bow or tongue
                else: off=e-lo+rnd.uniform(-.02,.03)*r                        # before a rest or the end
                s=inside(t); mid=s is not None and t>s[0]+1e-6
                v=34+82*loud(t)-(9 if mid else 0)+(12 if '^' in n['marks'] else 0)+rnd.gauss(0,2.5)
                on=max(0,on); off=max(off,on+.04)
                ev+=[(on,mido.Message('note_on',note=n['midi'],velocity=max(12,min(127,round(v))),channel=ch)),(off,mido.Message('note_off',note=n['midi'],channel=ch))]
            tracks.append((label+(' (divided)' if div else '')+(f' ({how})' if how else ''),[(0,mido.Message('program_change',program={'tremolo':44,'pizzicato':45}.get(how,gm),channel=ch))]+ev)); stats.append((label,len(ns)))
    mf=mido.MidiFile(ticks_per_beat=PPQ,type=1); head=[]; prev=None
    for b in range(a,z+1):
        if B.bars[b]['beats']!=prev: prev=B.bars[b]['beats']; head.append((float(B.t0[b])-lo,mido.MetaMessage('time_signature',numerator=prev,denominator=4)))
    head+=[(q,mido.MetaMessage('set_tempo',tempo=int(6e7/bpm))) for q,bpm in ck.tempo]
    rank=lambda m:0 if m.type=='note_off' else 2 if m.type=='note_on' else 1
    for nm,ev in [(f'Parsifal {name}',head)]+tracks:
        tr=mido.MidiTrack(); tr.append(mido.MetaMessage('track_name',name=nm)); now=0
        for x,m in sorted(ev,key=lambda e:(round(e[0]*PPQ),rank(e[1]))): k=round(x*PPQ); tr.append(m.copy(time=k-now)); now=k
        mf.tracks.append(tr)
    os.makedirs(B.HERE+'/midi/passages',exist_ok=True); fn=f'{B.HERE}/midi/passages/parsifal-{name}-shaped.mid'; mf.save(fn)
    print(name,f'bars {a}-{z}',f'{ck.pts[-1][1]:.1f}s',len(tracks),'tracks',sum(c for _,c in stats),'notes'); return fn
if __name__=='__main__':
    for k,(a,z) in PASSAGES.items(): run(k,a,z)
