"""Strings joined into one long line.  Tyler, 2026-12-31, on the walk to the Grail castle: "some of the strings seem to start and stop ... the dotted
16ths sound too short ... not like tahhhhh ta tahhhhh, like a laaaaaa la laaaaaaa ... a building wall of sound without breaks in between".
Logic's players let the tone go and take 100 ms to come back at every new bow: the sound fell by 10 to 20 dB between notes that Wagner joins.
Here each note keeps sounding until the next one speaks.  The filling is the players' own held tone at that pitch, only as much as is missing.
A new bow stays audible as a small dip.  Rests, plucked and staccato notes stay as printed.  Numbers: "join" in template/orchestra.json."""
import numpy as np, perform as P
SR=48000; H=240; T=P.TEMPLATE['join']; HZ=SR//H
db=lambda x:10*np.log10(x+1e-10)
def env(y):
    n=len(y)//H; e=(y[:n*H].astype(np.float64)**2).mean(1).reshape(n,H).mean(1); k=np.hanning(9)[1:-1]; return np.convolve(e,k/k.sum(),'same')
def steady(y,ns,e):
    """where this line holds each pitch: midi -> [(start, end, level)]"""
    out={}
    for i,(a,z,k,*_) in enumerate(ns):
        a,z=a+.3,min(z,ns[i+1][0] if i+1<len(ns) else 9e9)-.06
        if z-a>.3: out.setdefault(k,[]).append((a,min(z,a+3),db(e[int(a*HZ):int(min(z,a+3)*HZ)].mean())))
    return out
def tone(y,held,k,level,n):
    """n samples of this line's own held sound at pitch k, taken from a place about as loud, at power 1"""
    best=min(((abs(q-k)*4+abs(l-level)/3+max(0,1-(z-a))*4,q,a,z) for q in held if abs(q-k)<=4 for a,z,l in held[q]),default=None)
    if best is None: return None
    _,q,a,z=best; c=y[int(a*SR):int(z*SR)].astype(np.float32); f=min(len(c)//3,int(.15*SR)); u=np.sin(np.linspace(0,np.pi/2,f,dtype=np.float32))[:,None]; r=2**((k-q)/12); need=int(n*r)+4; loop=c
    while len(loop)<need: loop=np.vstack([loop[:-f],loop[-f:]*u[::-1]+c[:f]*u,c[f:]])
    if q!=k: x=np.arange(n)*r; i=x.astype(int); h=(x-i).astype(np.float32)[:,None]; loop=loop[i]*(1-h)+loop[i+1]*h
    s=loop[:n]; g=np.sqrt(np.maximum(env(np.vstack([s,s[:H]]))[:n//H+1],1e-9)); g=np.interp(np.arange(n),np.arange(len(g))*H,g).astype(np.float32); return s/g[:,None]
def join(y,ns,skip=()):
    """ns: the line's notes (start, end, midi, touch); skip: (start, end) stretches to leave alone.  Sections only: a second tone
    beats against a single wind player, and those are recorded joined under their slurs anyway"""
    ns=sorted(ns,key=lambda n:n[:3]); e=env(y); N=len(e); held=steady(y,ns,e)
    if len(ns)<2 or not held: return y,0
    # chords in one line are filled by their top note only
    top=[]
    for n in ns:
        if top and n[0]-top[-1][0]<.04: top[-1]=max(top[-1],n,key=lambda m:m[2]); continue
        top.append(n)
    body=[]
    for i,n in enumerate(top):
        z=top[i+1][0] if i+1<len(top) else n[1]; w=e[int(n[0]*HZ):max(int(n[0]*HZ)+4,min(N,int(min(z,n[1]+.05)*HZ)))]; body.append(db(np.percentile(w,80)) if len(w) else -90)
    tied=[i+1<len(top) and top[i+1][0]-n[1]<T['gap'] for i,n in enumerate(top)]
    out=y.copy(); done=0
    for i,n in enumerate(top):                       # short notes sing as loudly as the long ones they lead between
        near=[body[j] for j in(i-1,i+1) if 0<=j<len(top) and tied[min(i,j)] and top[j][1]-top[j][0]>.4]
        if near and n[1]-n[0]<T['short']: body[i]=max(body[i],min(body[i]+T['short_lift'],np.mean(near)-T['short_under']))
    for i,n in enumerate(top):
        if any(a-.05<=n[0]<z for a,z in skip): continue
        before=i>0 and tied[i-1]; after=tied[i]
        if not(before or after): continue
        a=n[0]; z=top[i+1][0] if after else n[1]; F0,F1=.05,.06          # the filling comes and goes over the neighbours
        s=a-(F0 if before else 0); t=z+(F1 if after else -.12)
        if t-s<.06: continue
        i0,i1=max(0,int(s*HZ)),min(N,int(t*HZ)); m=i1-i0
        if m<8: continue
        x=(np.arange(i0,i1))/HZ; mid=(a+min(z,a+.5))/2 if z-a<1 else None
        # the level the line should keep: its own body, gliding to the neighbours' at each join
        px,pv=[a+min(.12,(z-a)/3),z-min(.12,(z-a)/3)],[body[i],body[i]]
        if before: px.insert(0,a); pv.insert(0,(body[i-1]+body[i])/2)
        if after: px.append(z); pv.append((body[i]+body[i+1])/2)
        want=np.interp(x,px,pv)
        for j,on in((i-1,before),(i,after)):                            # a new bow on the same pitch stays audible, a change of note hardly dips
            if on: d=T['dip_same'] if top[j][2]==top[j+1][2] else T['dip_other']; want-=d*np.exp(-((x-top[j+1][0])/.04)**2)
        if not before: want=np.where(x<a+.15,-90,want)                   # the first note keeps its own beginning
        if not after: want=np.where(x>z-.15,-90,want)                    # and the last its own end
        gap=np.maximum(10**(want/10)-e[i0:i1],0); gap[db(e[i0:i1])>want-.7]=0
        g=np.sqrt(gap); g=np.convolve(np.pad(g,4,'edge'),np.hanning(11)[1:-1]/np.hanning(11).sum(),'valid')
        # hand over between the two pitches
        w=np.ones(m)
        if before: w*=np.sin(np.clip((x-(a-F0))/(F0+F1),0,1)*np.pi/2)
        if after: w*=np.cos(np.clip((x-(z-F0))/(F0+F1),0,1)*np.pi/2)
        g*=w
        if g.max()<10**(-75/20): continue
        c=tone(y,held,n[2],body[i],m*H)
        if c is None: continue
        G=np.interp(np.arange(m*H),np.arange(m)*H+H/2,g).astype(np.float32); G[:H]*=np.linspace(0,1,H); G[-H:]*=np.linspace(1,0,H); out[i0*H:i0*H+m*H]+=c*G[:,None]; done+=1
    return out.astype(np.float32),done
def ease(y,ns,dark=0.):
    """Softer front ends (Tyler on version 3 of the walk: "a bit too heavy on the front end articulation, if we can tune that down a little").
    No note may start louder than it goes on; dark: share of the start that loses its bow noise.  Leaves notes alone that already speak gently."""
    E=T['ease']; ns=sorted(ns,key=lambda n:n[:3]); e=env(y); N=len(e); on=[]
    for n in ns:
        if not on or n[0]-on[-1][0]>=.04: on.append(n)
    body=[]
    for i,n in enumerate(on):
        z=min(n[1],on[i+1][0] if i+1<len(on) else 9e9); w=e[int((n[0]+.15)*HZ):int(min(z-.03,n[0]+.8)*HZ)]; body.append(db(np.median(w)) if len(w)>=10 else None)
    g=np.zeros(N); d=np.zeros(N)
    for i,n in enumerate(on):
        b=body[i]
        if b is None:                                                   # a short note: measured against its neighbours
            near=[body[j] for j in(i-1,i+1) if 0<=j<len(on) and body[j] is not None and abs(on[j][0]-n[0])<1.5]
            if not near: continue
            b=np.mean(near)
        i0,i1=max(0,int((n[0]-.03)*HZ)),min(N,int((n[0]+E['over'])*HZ)); x=(np.arange(i0,i1)/HZ-n[0]); fade=np.clip((E['over']-x)/.06,0,1)
        g[i0:i1]=np.minimum(g[i0:i1],np.clip(b+E['cap']-db(e[i0:i1]),-E['most'],0)*fade); d[i0:i1]=np.maximum(d[i0:i1],np.clip((x+.03)/.03,0,1)*np.clip((E['over']-x)/(E['over']*.7),0,1))
    k=np.hanning(9)[1:-1]; k/=k.sum(); g=np.convolve(g,k,'same'); t=np.arange(len(y)); q=np.arange(N)*H+H/2
    if dark:
        import polish; s=(np.interp(t,q,d)*dark).astype(np.float32)[:,None]; y=y*(1-s)+polish.lowpass(y,E['tone'],1).astype(np.float32)*s
    return (y*(10**(np.interp(t,q,g)/20)).astype(np.float32)[:,None]).astype(np.float32)
def printed(p,t):
    """the marking (0 to 1) of a player's line at the seconds t"""
    global _Q
    import build as B, phrase
    if '_Q' not in globals(): q=np.arange(float(min(B.t0.values() if isinstance(B.t0,dict) else B.t0)),float(max(B.t0.values() if isinstance(B.t0,dict) else B.t0)),.25); _Q=(q,np.array([phrase.sec(B.F(float(x)).limit_denominator(960)) for x in q]))
    q,s=_Q; k=phrase.key(p); return np.interp(t,s,[B.level(k,B.F(float(x)).limit_denominator(960)) for x in q])
def hold(y,ns,mark):
    """Long line, level tone.  Logic's strings often swell after the start of a note and then sink by 10 dB while Wagner writes nothing, or a crescendo
    (walk, bar 140, cellos: "aggressively starting then getting softer after the first articulation").  Inside a line the level is drawn towards its own slow course.
    Printed changes stay: where the marking itself moves quickly (fp, sf, a short swell) nothing is evened."""
    E=T['hold']; e=env(y); N=len(e); on=np.zeros(N,bool)
    for a,z,*_ in ns: on[int(a*HZ):int(z*HZ)+1]=True
    gapf=int(T['gap']*HZ); i=np.flatnonzero(on)
    if len(i)<HZ: return y
    d=np.flatnonzero(np.diff(i)>1)
    for j in d:
        if i[j+1]-i[j]<=gapf: on[i[j]:i[j+1]]=True
    W=int(E['course']*HZ)|1; k=np.hanning(W+2)[1:-1]; conv=lambda x,k:np.convolve(np.pad(x,len(k)//2,'edge'),k,'valid')
    f=on.astype(float); c=db(np.maximum(conv(e*f,k),0)/np.maximum(conv(f,k),1e-6)); s=np.hanning(25)[1:-1]; s/=s.sum(); m=mark(np.arange(N)/HZ); r=int(.6*HZ); still=np.ones(N)
    for sh in(-r,-r//2,r//2,r): still=np.minimum(still,np.clip(1.5-abs(np.roll(m,sh)-m)/E['moves'],0,1))
    g=np.clip((c-db(conv(e,s)))*E['share'],-E['down'],E['up'])*still*f; edge=np.hanning(33)[1:-1]; w=np.clip((conv(f,edge/edge.sum())-.5)*2,0,1); g=conv(g*w,s)
    return (y*(10**(np.interp(np.arange(len(y)),np.arange(N)*H+H/2,g)/20)).astype(np.float32)[:,None]).astype(np.float32)
def untouched(o,y,skip):
    """the stretches in skip exactly as they were"""
    if not skip: return o
    t=np.arange(len(y))/SR; w=np.zeros(len(y),np.float32)
    for a,z in skip: w=np.maximum(w,np.clip(np.minimum((t-a+.1)/.1,(z+.1-t)/.1),0,1))
    return (o*(1-w)[:,None]+y*w[:,None]).astype(np.float32)
def sing(y,ns,p,skip=()):
    """strings, all three steps"""
    return untouched(ease(hold(join(y,ns,skip)[0],ns,lambda t:printed(p,t)),ns,T['ease']['strings']),y,skip)
