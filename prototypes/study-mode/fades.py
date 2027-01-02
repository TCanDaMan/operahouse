"""Held notes that die away together, and no single brass note in the wrong tone.  Numbers: "fades" in template/orchestra.json.
Why (Tyler, 2026-12-31): "could be a more natural diminuendo ... sounds like instruments are accidentally falling off early".  Where the print goes from
loud to soft inside one held note, Logic drops the level AND switches to a dull sample at the barline, just before the note ends.  So the tone each player
really held is carried through to the end, and every player of the chord follows one curve and stops at one moment; the hall does the rest.
"brassy": Logic's trombones jump to a blaring sample past a certain loudness; one player crossing it alone sticks out (the low A flat in bar 41)."""
import numpy as np, mix as M, carry as K, polish as Z
from perform import TEMPLATE
T=TEMPLATE['fades']; SR=M.SR
def level(x,win):
    """dB, 100 times a second, smoothed over `win` seconds"""
    h=SR//100; n=len(x)//h; e=(x[:n*h]**2).reshape(n,h,-1).mean((1,2)); k=max(1,int(win*100))|1; w=np.hanning(k+2)[1:-1]; e=np.convolve(np.pad(e,k//2,'edge'),w/w.sum(),'valid'); return 10*np.log10(e+1e-12)
def edge(x):
    """share of the sound above 2 kHz, dB"""
    m=x.mean(1); S=abs(np.fft.rfft(m*np.hanning(len(m))))**2; f=np.fft.rfftfreq(len(m),1/SR); return 10*np.log10(S[f>2000].sum()/(S.sum()+1e-20)+1e-20)
def brassy(y,p):
    A=T['brassy']
    if M.fam(p) not in A['families']: return y
    ns=sorted(K.notes(p)); f=np.zeros(len(y),np.float32); r=int(.03*SR)
    for a,z,m,d,*_ in ns:
        x=y[int((a+.1)*SR):int(min(z,a+2)*SR)]
        if d<A['below'] and len(x)>.2*SR and edge(x)>A['edge']:
            i,j=int((a-.02)*SR),int((z+.02)*SR); print(f'{p} bar {bar(a)} note {m}: blaring sample made round'); f[i:j]=1; nxt=[q[0] for q in ns if q[0]>=z-.02]
            if not nxt or nxt[0]>z+.3: f[j:j+SR]=1        # its ring too
    if not f.any(): return y
    w=np.hanning(2*r+1); f=np.convolve(f,w/w.sum(),'same').astype(np.float32)[:,None]; return y*(1-f)+Z.lowpass(y,A['tone']).astype(np.float32)*f
def bar(t): return next(b for b in range(M.LAST,0,-1) if M.at(b)<=t+.05)
def step(p,a,z,d,e):
    """when the marking drops from loud to soft inside the note, in seconds; None where the print has a hairpin, which was already played as one"""
    k=next((k for k in((p,''),(p,'1')) if k in M.B.curves),None) or next(k for k in M.B.curves if k[0]==p); t=np.linspace(a,z-.02,400)
    L=np.array([M.B.level(k,float(np.interp(x,M._s,M._q))) for x in t]); hi=t[L>=d-.05*(d-e)][-1]; lo=t[L<=e+.05*(d-e)]
    return hi if len(lo) and lo[0]-hi<.3 and hi>a+.5*(z-a) else None
def falls(p):
    """every held note whose marking drops while it sounds: a step (a whole note tied to an eighth that is marked p) or a dim.  Yields start, end, both markings, marks, the seconds at which the
    print begins to fall, and the rest after the note.  Tyler, 2027-01-02: that p "is to signal decay, and to hold a bit longer, not suddenly go softer"."""
    ns=sorted(set(q[:5]+(tuple(q[5]),) for q in K.notes(p))); key=next((k for k in((p,''),(p,'a'),(p,'1')) if k in M.B.curves),None) or next(k for k in M.B.curves if k[0]==p)
    for a,z,m,d,e,k in ns:
        if d-e<T['drop'] or z-a<T['at_least'] or 'trem' in k: continue
        t=np.linspace(a,z-.02,400); L=np.array([M.B.level(key,float(np.interp(x,M._s,M._q))) for x in t]); hi=t[L>=d-.05*(d-e)]; hi=hi[-1] if len(hi) else (a+z)/2
        nx=min([q[0] for q in ns if q[0]>a+.05],default=1e9); rest=nx-z
        if rest<-.3: continue                                  # the same player already has another note: a chord that comes apart
        yield a,z,d,e,k,hi,rest
def held(p):
    """those that end in a rest"""
    for a,z,d,e,k,hi,rest in falls(p):
        if rest>=.3: yield a,z,d,e,k
def carried(x,c):
    """the held tone from before sample c, laid end to end with long crossfades, in place of what came after c"""
    n=len(x); src=x[max(int(.15*n),c-int(1.6*SR)):c].copy(); f=min(int(.5*SR),len(src)//3)
    if f<SR//50: return x
    while c<n:
        q=c-f; m=min(len(src),n-q); k=min(f,m); g=np.linspace(0,1,f)[:k,None]; new=src[:m].copy(); new[:k]=new[:k]*np.sqrt(g)+x[q:q+k]*np.sqrt(1-g); x[q:q+m]=new; c=q+m
    return x
def fades(y,p):
    y=brassy(y,p); tone=M.fam(p) in T['carry_tone']; seen=set()
    for a,z,d,e,k,hi,rest in falls(p):
        if (round(a,2),round(z,2)) in seen: continue
        seen.add((round(a,2),round(z,2))); roll='tr' in k; more=min(T['longer'],max(0,rest-.15)) if rest>=.3 and not roll else 0           # a little longer than written, where there is room
        i=int(a*SR); n=int(z*SR)-i; w=min(int((z+more)*SR)-i,len(y)-i); 
        if n<SR//2 or i+n>len(y): continue
        x=y[i:i+w].copy(); t=np.arange(w)/SR; H=min(T['hold'],.8*(hi-a)/(z-a)+.05); u=t/(z+more-a)
        if not roll and (tone or more): x=carried(x,int(max(.35*(z-a),min(T['cut']*(z-a),hi-a-.06))*SR))                                   # only the tone from before the drop
        L=level(x,T['even_over']); ref=np.median(L[int(.1*len(L)):max(int(.1*len(L))+5,int((H+.1)*len(L)))]); v=np.clip((u-H)/(1-H),0,1)
        want=-min(T['deepest'],T['per_mark']*(d-e))*v**1.3; now=np.clip(np.interp(t,(np.arange(len(L))+.5)/100,L)-ref,-14,9); g=np.clip((u-H*.4)/(H*.6+.01),0,1)*(want-now)
        g=10**(g/20)
        if rest>=.3 and not roll: g=g*np.sin(np.clip((z+more-a-t)/T['release'],0,1)*np.pi/2)**1.5                                            # one last taper, the same for all; the hall does the rest
        if tone: q=(v*T['darken'])[:,None]; x=x*(1-q)+Z.lowpass(x,T['soft_tone'],1)*q         # brass lose their edge as they get softer
        x=x*g[:,None]
        if rest<.3 and not roll: k=min(int(.03*SR),w//4); r=np.linspace(0,1,k)[:,None]; x[-k:]=x[-k:]*(1-r)+y[i+w-k:i+w]*r                       # back to the player without a jump: a jump in the wave is a pop (Tyler, 2027-01-02, "like when you connect headphones")
        y[i:i+w]=x.astype(y.dtype)
        if roll: y[i+w:i+w+int(2.5*SR)]*=np.linspace(g[-1],1,int(2.5*SR),dtype=np.float32)[:len(y)-i-w,None]; continue
        if rest>=.3:
            e=min(len(y),max(i+w,min(int((z+rest-.05)*SR),i+w+4*SR))); y[i+w:e]=0; k=min(int(.03*SR),e-i-w,len(y)-e)
            if e>i+w and k>0: y[e:e+k]*=np.linspace(0,1,k,dtype=np.float32)[:,None]
            elif e==i+w: k=min(int(.03*SR),len(y)-e); y[e:e+k]*=np.linspace(0,1,k,dtype=np.float32)[:,None]
    return y
