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
def held(p):
    """notes that go from loud to soft without a hairpin and are followed by a rest"""
    ns=sorted(set(q[:5]+(tuple(q[5]),) for q in K.notes(p)))
    for a,z,m,d,e,k in ns:
        if d-e>=T['drop'] and z-a>=T['at_least'] and 'trem' not in k and not any(z-.05<=q[0]<z+.3 for q in ns) and step(p,a,z,d,e) is not None: yield a,z,d,e,k
def carried(x,c):
    """the held tone from before sample c, laid end to end with long crossfades, in place of what came after c"""
    n=len(x); f=int(.5*SR); src=x[max(int(.3*n),c-int(1.6*SR)):c].copy()
    while c<n:
        q=c-f; m=min(len(src),n-q); k=min(f,m); g=np.linspace(0,1,f)[:k,None]; new=src[:m].copy(); new[:k]=new[:k]*np.sqrt(g)+x[q:q+k]*np.sqrt(1-g); x[q:q+m]=new; c=q+m
    return x
def fades(y,p):
    y=brassy(y,p); ns=list(K.notes(p)); tone=M.fam(p) in T['carry_tone']
    for a,z,d,e,k in dict.fromkeys(held(p)):
        i=int(a*SR); n=int(z*SR)-i; x=y[i:i+n].copy(); roll='tr' in k; t=np.arange(n)/SR; u=t/(z-a); H=T['hold']
        if tone and not roll: x=carried(x,int(min(T['cut']*(z-a),step(p,a,z,d,e)-a-.06)*SR))   # copy only what was played before the drop
        L=level(x,T['even_over']); ref=np.median(L[int(.12*len(L)):int((H+.15)*len(L))]); v=np.clip((u-H)/(1-H),0,1)
        want=-T['per_mark']*(d-e)*v**1.25                                                    # an even dying away, a little slower to begin
        now=np.clip(np.interp(t,(np.arange(len(L))+.5)/100,L)-ref,-14,9); g=np.clip((u-H*.4)/(H*.6),0,1)*(want-now)
        g=10**(g/20)*(1 if roll else np.sin(np.clip((z-a-t)/T['release'],0,1)*np.pi/2)**1.5)                    # one last taper, the same for all; the hall does the rest
        if tone: q=(v*T['darken'])[:,None]; x=x*(1-q)+Z.lowpass(x,T['soft_tone'],1)*q         # brass lose their edge as they get softer
        y[i:i+n]=(x*g[:,None]).astype(y.dtype)
        if roll: y[i+n:i+n+int(2.5*SR)]*=np.linspace(g[-1],1,int(2.5*SR),dtype=np.float32)[:len(y)-i-n,None]; continue
        nx=min([q[0] for q in ns if q[0]>z],default=len(y)/SR); y[i+n:min(int((nx-.05)*SR),i+n+4*SR)]=0
    return y
