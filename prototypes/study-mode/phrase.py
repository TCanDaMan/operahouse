"""Lines shaped as phrases, not notes: they lean toward a peak and breathe out.  Numbers: "phrase" in template/orchestra.json.
Tyler, 2026-12-31: "more of a diminuendo and die off ... rather than loud sound made soft ... more of a breath exhaling".  The model is prelude bars
99-102, which Tyler loves: the sound sinks for twelve seconds there; in bars 83-84 it used to fall in one second and then sit still.
Three moves, all slow curves on top of what was played (dB per 1/50 s), and the tone gets rounder as the line gets softer:
  draw in   where the marking falls quickly, start sooner and arrive later, so the soft place is reached and not switched on
  lean      a little more toward the top of each slurred phrase
  exhale    the last sound before a rest dies away, more the longer it is"""
import bisect, numpy as np, build as B, mix as M, carry as K, fades as F
from perform import TEMPLATE
T=TEMPLATE['phrase']; HZ=K.HZ
def db(v): return np.interp(v,*np.array(T['marking_db'],float).T)       # how loud Logic's players really are at each marking
def ease(x): x=np.clip(x,0,1); return x*x*(3-2*x)
sec=lambda q:float(np.interp(float(q),M._q,M._s))
def key(p): return next((k for k in((p,''),(p,'a'),(p,'1')) if k in B.curves),None) or next(k for k in B.curves if k[0]==p)
def runs(ns,gap=.3):
    """stretches a player plays without a rest: lists of notes"""
    out=[]; end=-9
    for n in ns:
        if n[0]>end+gap: out.append([])
        out[-1].append(n); end=max(end,n[1])
    return out
def drums(p,ns):
    """only a breath out at the end of a long soft roll, so that it does not stop dead"""
    g=np.zeros(K.N); held={(a,z) for a,z,*_ in F.held(p)}
    for r in runs(ns):
        a,z=max((n[0] for n in r if 'tr' in n[5]),default=None),r[-1][1]
        if a is None or z-a<2 or r[-1][4]>.7 or (a,z) in held or abs(r[-1][4]-r[-1][3])>.02: continue       # a printed hairpin on the roll was already played
        i,j=int(a*HZ),min(K.N,int(z*HZ)); x=np.linspace(0,1,j-i); g[i:j]=-T['roll_out']*np.clip((x-.35)/.65,0,1)**1.3; k=min(K.N,j+3*HZ); g[j:k]=-T['roll_out']*np.linspace(1,0,k-j)
    return K.smooth(g,.16)
_bars=None
def onbeat(t):
    """a note that starts on a bar line: a long one there carries the weight of its phrase, even under a higher upbeat"""
    global _bars
    if _bars is None: _bars=np.array([M.at(b) for b in range(1,M.LAST+2)])
    return abs(_bars-t).min()<.07
_last=None
def together():
    """the very last chord sinks from the moment its last player joins, so that everybody breathes out at once"""
    global _last
    if _last is None:
        e=M.at(M.LAST+1); _last=min([z-a for l in K.D['lines'] for a,z,*_ in K.notes(l['id']) if z>e-1.5 and z-a>1],default=9)
    return _last
def guard(g,keep):
    """passages Tyler already loves stay exactly as they were; done last, so that no smoothing leaks into them"""
    x=np.arange(len(g))/HZ
    for (b0,q0),(b1,q1) in keep: a,z=M.at(b0,q0),M.at(b1,q1); g=g*(1-np.clip(np.minimum((x-a+.8)/.8,(z+.8-x)/.8),0,1))
    return g
def gain(p,keep=(),say=False,heard=None,playing=False):
    """heard: the line's real loudness, dB per 1/50 s; the drawn-in falls then follow what was played and not only what was marked.
    playing: the curve is for the players themselves (MIDI, before Logic), so held notes get it too"""
    N=K.N; drawn=[]; g=np.zeros(N); fam=M.fam(p)
    if fam in T['drums']: return guard(drums(p,sorted(K.notes(p),key=lambda n:n[:3])),keep) if not playing else None
    ns=sorted(K.notes(p),key=lambda n:n[:3])
    if not ns: return None
    k=key(p); slurs=sorted({(sec(B.t0[m['bar']]+m['beat']),sec(B.t0[m['toBar']]+m['toBeat'])) for m in B.MARKS['slurs'] if m['part']==p}); marks=B.curves[k]
    held={(a,z) for a,z,*_ in F.held(p)}
    for r in runs(ns):
        a,z=r[0][0],max(n[1] for n in r); i,j=int(a*HZ),min(N,int(z*HZ)); t=np.arange(i,j)/HZ
        if j-i<HZ*.6: continue
        q=np.interp(t,M._s,M._q); L=np.array([db(B.level(k,float(x))) for x in q]); L[:3]=L[3]; D=L.copy()
        # draw in: every quick fall
        c=0; sunk=False
        while c<len(L)-1:
            if L[c+1]>=L[c]-1e-6: c+=1; continue
            e=c+1
            while e<len(L)-1 and L[e+1]<=L[e]+1e-6 and (L[e+1]<L[e]-1e-6 or L[min(len(L)-1,e+int(.4*HZ))]<L[e]-1e-6): e+=1
            drop=L[c]-L[e]; long=(e-c)/HZ
            if drop>=T['step'] and drop/max(long,.05)>T['steep']:
                up=c
                while up>0 and L[up-1]>=L[up]-1e-6: up-=1                              # how long it has been loud
                rising=up>0 and c-up<.3*HZ; want=T['draw_in']*min(1.4,drop/8)
                before=min(want*(.35 if rising else 1),.75*(c-up)/HZ if not rising else .6*want,(t[c]-a)*.75); new=any(abs(s-t[e])<.15 for s,_ in slurs)
                after=min(want*(.25 if new else .7),(z-t[e])*.8); up2=e
                while up2<len(L)-1 and L[up2+1]<=L[up2]+1e-6: up2+=1
                after=max(0,min(after,(up2-e)/HZ*.8));
                on=[n for n in r if n[0]<=t[e]+.1 and n[1]>=z-.05]; final=bool(on) and up2>=len(L)-3 and 1<z-t[e]<9
                sunk|=final
                if final: after=(z-t[e])*.95                                     # the soft place is the last note: sink all through it
                s0,s1=max(0,c-int(before*HZ)),min(len(L)-1,e+int(after*HZ))
                D[s0:s1+1]=np.minimum(L[s0],L[s0]+(L[s1]-L[s0])*ease(np.linspace(0,1,s1-s0+1)))
                drawn.append((i+s0,i+s1,12 if final else T['late'] if new else T['late']+6)) if s1>s0+HZ*.5 else None
                if say: print(f'  {p} bar {F.bar(t[c])}: fall of {drop:.0f} dB, {long:.1f} s -> {(s1-s0)/HZ:.1f} s')
                c=max(s1,e)
            else: c=e
        h=np.minimum(D-L,T['late'])                                                     # the soft place may still be settling when it starts, but never loud
        if heard is not None:
            for u0,u1,most in drawn:
                E=heard[u0:u1]; c3=HZ//3; lo=heard[u1:min(j,u1+HZ)]; lo=np.median(lo) if len(lo)>c3 else np.median(E[-c3:]); hi=np.median(E[:c3]); u1=u0+len(E)
                if hi-lo<2: continue
                fix=np.clip(hi+(lo-hi)*(.4*ease(np.linspace(0,1,len(E)))+.6*np.linspace(0,1,len(E)))-E,-7,most); w=np.clip(np.minimum(np.arange(len(E)),np.arange(len(E))[::-1])/(.25*HZ),0,1); h[u0-i:u1-i]=h[u0-i:u1-i]*(1-w)+fix*w
        drawn=[]
        # lean toward the top of each slur
        if fam not in T['no_lean']:
            for s,u in slurs:
                x=[n for n in r if s-.05<=n[0]<=u+.05]
                if len({n[2] for n in x})<3 or len({round(n[0],2) for n in x})<len(x) or u-s<2: continue
                w=[(db(n[3])/6+(n[2]-min(m[2] for m in x))/5+min(1,(n[1]-n[0])/2)*.6+(T['downbeat'] if onbeat(n[0]) and n[1]-n[0]>.9 else 0),n[0]) for n in x]; top=max(w)[1]; v=np.array([s,max(s+.1,top),max(top+.2,x[-1][1])]); m=(t>=s)&(t<=x[-1][1]); h[m]+=np.interp(t[m],v,[-T['lean'],T['lean']*.6,-T['lean']])
        # exhale before a rest
        n=max(r,key=lambda n:(round(n[1],1),n[1]-n[0])); d=n[1]-n[0]; w=max(d*.75,min(1.3,(z-a)*.4)); fell=db(n[3])-db(n[4]); drop=db(max(m[3] for m in r))-db(n[4])
        if d>=T['short'] and ('^' not in n[5] or d>=T['accent_breath']) and (playing or (n[0],n[1]) not in held) and n[4]<=n[3]+.02:
            end=z>M.at(M.LAST+1)-1.5; w=min(d*.9,together()) if end else w; depth=T['last_chord'][0] if end else min(T['exhale_most'],T['exhale']*(1.2+.9*w)); depth*=1 if n[4]<.7 else .6; depth-=min(depth*.6,fell*.4); depth*=.5 if sunk and not end else 1; h+=-depth*np.clip((t-(z-w))/w,0,1)**1.4
            # (a last note that already sinks from its first moment gets only half of this)
            h+=20*np.log10(np.maximum(.12,np.sin(np.clip((z+.02-t)/(T['last_chord'][1] if end else T['last_taper']),0,1)*np.pi/2)))
        g[i:j]=h; g[j:min(N,j+int(.25*HZ))]=h[-1]
    for a,z in () if playing else held:
        g[int((a-.02)*HZ):int((z+.1)*HZ)]=0
    return guard(K.smooth(g,.16),keep)
def undb(x): return np.interp(x,*np.array(T['marking_db'],float).T[::-1])
def player(p):
    """for perform.py: loudness 0..1 at a score time -> the same, bent by the phrase"""
    g=gain(p,playing=True)
    if g is None: return lambda q,v:v
    g=np.clip(g,-10,5); return lambda q,v:float(undb(db(v)+g[min(len(g)-1,int(sec(q)*HZ))])) if v<=.92 or g[min(len(g)-1,int(sec(q)*HZ))]<-.5 else v
def shape(y,p,keep=()):
    m=len(y)//(M.SR//HZ); e=10*np.log10(np.convolve((y[:m*(M.SR//HZ)]**2).reshape(m,-1).mean(1),np.hanning(29)[1:-1]/np.hanning(29).sum(),'same')+1e-9); g=gain(p,keep,heard=np.pad(e,(0,max(0,K.N-m)),'edge'))
    if g is None or not g.any(): return y
    import polish as Z
    c=np.interp(np.arange(len(y))/M.SR,np.arange(len(g))/HZ,g); fc=T['soft_tone'].get(M.fam(p),T['soft_tone']['other']); q=(np.clip(-c/12,0,1)*T['round']).astype(np.float32)[:,None]
    return (y*(1-q)+Z.lowpass(y,fc,1).astype(np.float32)*q)*(10**(c/20)).astype(np.float32)[:,None]
if __name__=='__main__':
    import sys
    for p in sys.argv[1:] or [l['id'] for l in K.D['lines']]:
        g=gain(p,say=True)
        if g is not None: print(p,'lowest %.1f highest %.1f'%(g.min(),g.max()),'per bar',' '.join(f'{b}:{g[int(M.at(b)*HZ):int(M.at(b+1)*HZ)].min():.0f}' for b in range(78,106)))
