"""The singers' lines for solo instruments, to be recorded in Logic.  python3 solo.py act1-p056 VOICES.txt out.mid LASTBAR gur pars ...
One track a character, on the scene's own clock (the tempo track of midi/scenes/NAME-orchestra.mid), so the export lies exactly over the scene's recording.
Played like a soloist, not like the orchestra: every sentence is one breath that leans to its top note, syllables are joined, a repeated pitch is only touched again,
long notes bloom, the last note of a sentence dies away.  CC11 is loudness, CC1 stays at 0, except for "gur:swell" (Studio Strings with Dynamics via Ctrl, where CC1 is the bow)."""
import sys, re, math, random
from fractions import Fraction as F
import mido
NAME,VO,OUT,LASTBAR,*WHO=sys.argv[1:]; LASTBAR=int(LASTBAR); PPQ=960; STEP={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
src=mido.MidiFile(f'midi/scenes/{NAME}-orchestra.mid'); assert src.ticks_per_beat==PPQ
beats={}; cur=4
T={int(m[1]):int(m[2])*4/int(m[3]) for m in re.finditer(r'^T (\d+) (\d+)/(\d+)',open(VO).read(),re.M)}
def bar0(n):
    q=0; c=4
    for b in range(1,n): c=T.get(b,c); q+=c
    return q
def sing(w):
    """[start, end, pitch] in quarters; a tie is one note"""
    out=[]
    for m in re.finditer(rf'^V {w} (\d+) \| (.*)$',open(VO).read(),re.M):
        for tok in (m[2].split() if int(m[1])<=LASTBAR else []):
            if '+g:' in tok: continue                     # a grace note: left to the ear
            x=re.match(r'([\d./]+)\+([\d./]+):(r|([A-G])(##|bb|#|b|x)?(\d))(?:=(.*))?$',tok); assert x,tok
            if x[3]=='r': continue
            a=bar0(int(m[1]))+F(x[1]); z=a+F(x[2]); p=12*(int(x[6])+1)+STEP[x[4]]+{'#':1,'b':-1,'##':2,'x':2,'bb':-2}.get(x[5],0)
            if x[7]=='~' and out and out[-1][1]==a and out[-1][2]==p: out[-1][1]=z
            else: out.append([a,z,p])
    return out
def track(w,ch):
    w,_,swell=w.partition(":"); breath=swell=='breath'; swell=swell=='swell'; ns=sing(w); rnd=random.Random(w); ph=[]
    for n in ns:
        if not ph or n[0]-ph[-1][-1][1]>=1: ph.append([])
        ph[-1].append(n)
    ev=[(0,0,mido.Message('control_change',control=1,value=0,channel=ch)),(0,0,mido.Message('control_change',control=11,value=80,channel=ch))]
    for p in ph:
        lean=[]
        if breath:                                                       # one breath: a repeated pitch stays down and is only leaned on again
            k=[list(p[0])]
            for n in p[1:]:
                if n[2]==k[-1][2] and n[0]==k[-1][1]: lean.append(float(n[0])); k[-1][1]=n[1]
                else: k.append(list(n))
            p[:]=k
        a,z=p[0][0],p[-1][1]; lo,hi=min(n[2] for n in p),max(n[2] for n in p)
        top=max(p,key=lambda n:(n[2]-lo)/(hi-lo+4)+.25*min(2,float(n[1]-n[0]))-(.3 if n is p[-1] and len(p)>2 else 0)); c=float(top[0]+top[1])/2
        def loud(q):
            x=(q-float(a))/max(.5,c-float(a)) if q<c else 1-.55*((q-c)/max(.5,float(z)-c))**1.2
            x=.35+.65*math.sin(min(1,max(0,x))*math.pi/2) if q<c else x
            n=next((m for m in p if m[0]<=q<m[1]),p[-1]); d=float(n[1]-n[0])
            if d>=1: x+=.07*math.sin(math.pi*min(1,(q-float(n[0]))/d))
            return x+.10*(n[2]-lo)/(hi-lo+4)
        q=float(a)-.05
        while breath and q<float(z)+.02:                                 # loudness from the breath alone
            x=max(q,float(a)); g=loud(x)*(.55+.45*min(1,(x-float(a))/.35))*min([1.]+[1-.34*math.exp(-((q-j)/.07)**2) for j in lean])*(1-.5*max(0,1-(float(z)-x)/.5)); ev.append((q,1,mido.Message('control_change',control=11,value=max(22,min(122,round(34+80*g))),channel=ch))); q+=1/32
        while not breath and q<float(z)+.02: ev.append((q,1,mido.Message('control_change',control=11,value=max(30,min(125,round(56+62*loud(max(q,float(a)))))),channel=ch))); swell and ev.append((q,1,mido.Message('control_change',control=1,value=max(20,min(120,round(28+80*loud(max(q,float(a)))))),channel=ch))); q+=1/16
        for i,n in enumerate(p):
            nx=p[i+1] if i+1<len(p) else None; d=float(n[1]-n[0]); on=float(n[0])+(rnd.uniform(0,.025) if i else .0)
            n.append(on)
        for i,n in enumerate(p):
            nx=p[i+1] if i+1<len(p) else None; d=float(n[1]-n[0])
            if nx and nx[0]==n[1]: off=nx[3]-.045 if nx[2]==n[2] else nx[3]+(.09 if d>=.4 else .05)
            elif nx: off=float(n[1])-.03
            else: off=float(n[1])+.05
            v=58+34*loud(float(n[0])+.05)-(10 if i and p[i-1][1]==n[0] else 0)+(4 if float(n[0])%2==0 else 0)+rnd.gauss(0,2)
            if breath: v=66                                              # one gentle touch: velocity also picks the recording (Logic's Trombones: soft up to 88, blaring from 89)
            if breath and nx and nx[0]==n[1]: off=nx[3]+.12
            ev+=[(n[3],3,mido.Message('note_on',note=n[2],velocity=max(30,min(110,round(v))),channel=ch)),(off,2,mido.Message('note_off',note=n[2],channel=ch))]
    t=mido.MidiTrack(); t.append(mido.MetaMessage('track_name',name=w)); t.append(mido.Message('program_change',program=40,channel=ch)); now=0
    for q,_,m in sorted(ev,key=lambda e:(round(max(0,e[0])*PPQ),e[1])): k=round(max(0,q)*PPQ); t.append(m.copy(time=k-now)); now=k
    print(w,len(ns),'notes',len(ph),'sentences',min(n[2] for n in ns),max(n[2] for n in ns)); return t
out=mido.MidiFile(ticks_per_beat=PPQ,type=1); end=bar0(LASTBAR+1)*PPQ; head=mido.MidiTrack(); now=0
for m in src.tracks[0]:
    now+=m.time
    if now<=end: head.append(m)
out.tracks.append(head)
for i,w in enumerate(WHO): out.tracks.append(track(w,i))
out.save(OUT); print(round(out.length,1),'s')
