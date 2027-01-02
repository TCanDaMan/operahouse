"""What we do to a line AFTER Logic has played it: softer starts, arpeggios that melt together.  Numbers: "polish" in template/orchestra.json.
Note starts come from the MIDI that was recorded (midi/recorded-v3.mid)."""
import bisect, numpy as np, mido, perform as P
SR=48000; T=P.TEMPLATE['polish']
def _load(fn):
    m=mido.MidiFile(fn); tem=[]; k=0
    for e in m.tracks[0]:
        k+=e.time
        if e.type=='set_tempo': tem.append((k,e.tempo))
    ks=[0]; ss=[0.]; T0=500000
    for q,u in tem: ss.append(ss[-1]+(q-ks[-1])*T0/1e6/m.ticks_per_beat); ks.append(q); T0=u
    sec=lambda k:float(np.interp(k,ks,ss)) if k<=ks[-1] else ss[-1]+(k-ks[-1])*T0/1e6/m.ticks_per_beat
    out=[]
    for t in m.tracks[1:]:
        k=0; on={}; ns=[]
        for e in t:
            k+=e.time
            if e.type=='note_on' and e.velocity: on[e.note]=(sec(k),e.velocity)
            elif e.type in('note_off','note_on') and e.note in on: s,v=on.pop(e.note); ns.append((s,sec(k),e.note,v))
        out.append(sorted(ns))
    return out
NOTES=_load(P.HERE+'/midi/recorded-v3.mid')
def onsets(i): return sorted({round(n[0],3) for n in NOTES[i]})
def runs(i,quick=.3,least=10):
    """stretches of fast notes: [(first start, last end, [starts])]"""
    o=onsets(i); out=[]; cur=[]
    for a,b in zip(o,o[1:]+[1e9]):
        cur.append(a)
        if b-a>quick:
            if len(cur)>=least: out.append((cur[0],a+min(b-a,.25),cur))
            cur=[]
    return out
def fast(n): return min(m*2**int(np.ceil(np.log2(n/m))) for m in(1,3,5,9,15))
def lowpass(y,fc,order=2):
    N=fast(len(y)+4096); f=np.fft.rfftfreq(N,1/SR); H=(1/np.sqrt(1+(f/fc)**(2*order))).astype(np.float32 if y.dtype==np.float32 else float); return np.stack([np.fft.irfft(np.fft.rfft(y[:,c],N)*H,N)[:len(y)] for c in(0,1)],1)
def smear(sec,seed):
    """a short cloud, no first hit: several desks that never change note at quite the same instant"""
    g=np.random.default_rng(seed); L=int(sec*3*SR); t=np.arange(L)/SR; e=(1-np.exp(-t/.02))*np.exp(-t/(sec/2.2)); ir=g.normal(size=(L,2))*e[:,None]; F=np.fft.rfftfreq(L,1/SR); ir=np.fft.irfft(np.fft.rfft(ir,axis=0)/(1+(F/3500)**2)[:,None],L,axis=0); return ir/np.sqrt((ir**2).sum(0))
def conv(y,ir): N=fast(len(y)+len(ir)); return np.stack([np.fft.irfft(np.fft.rfft(y[:,c],N)*np.fft.rfft(ir[:,c],N),N)[:len(y)] for c in(0,1)],1)
def arpeggios(y,i,A=T['arpeggios'],quick=.3,seed=0):
    y=y.copy(); IR=smear(A['melt'],seed+i)
    for s,e,on in runs(i,quick):
        a=max(0,int((s-.06)*SR)); z=min(len(y),int((e+A['melt'])*SR)); x=y[a:z].astype(float); t=np.arange(len(x))/SR+a/SR
        # 1 even out: each note is pulled part of the way to the level of its neighbours
        b=[int((q-t[0])*SR) for q in on]+[len(x)]; lv=np.array([20*np.log10(np.sqrt((x[p:max(p+1,q)]**2).mean())+1e-6) for p,q in zip(b,b[1:])]); W=np.hanning(11)[1:-1]
        ok=np.ones(len(lv)); trend=np.convolve(lv,W,'same')/np.convolve(ok,W,'same'); g=np.clip((trend-lv)*A['even'],-9,6)
        x*=10**(np.interp(t,[q+.03 for q in on],g)/20)[:,None]
        # 2 round the starts, 3 let the notes melt into each other, 4 softer and darker
        x*=start_curve(t,on,A['start'],A['bloom'])[:,None]; w=conv(x,IR); r=np.sqrt((x**2).mean()/((w**2).mean()+1e-12)); m=A['melt_share']
        o=lowpass(x*(1-m)**.5+w*r*m**.5,A['tone']); o*=np.sqrt((y[a:z]**2).mean()/((o**2).mean()+1e-12))*10**(A['level']/20)
        k=int(.06*SR); f=np.ones(len(x)); f[:k]=np.linspace(0,1,k); k=int(A['melt']*SR); f[-k:]=np.linspace(1,0,k); y[a:z]=(y[a:z]*(1-f)[:,None]**.5*(1 if k else 1)+o*f[:,None]**.5).astype(y.dtype)
    return y
def start_curve(t,on,low,bloom,tied=()):
    """gain that dips to `low` at each note's start and opens over `bloom` seconds"""
    on=np.asarray(on); i=np.searchsorted(on,t,'right')-1; d=np.where(i>=0,t-on[np.maximum(i,0)],9.); nx=np.where(i+1<len(on),on[np.minimum(i+1,len(on)-1)]-t,9.)
    u=np.clip(d/bloom,0,1); g=low+(1-low)*u*u*(3-2*u); p=np.clip(nx/.025,0,1); return np.where(nx<.025,np.minimum(g,low+(1-low)*p),g)
def gentle(y,i,A):
    """lighter tongue: a softer, darker start that opens into the note; the loudest notes brought in a little"""
    on=onsets(i); t=np.arange(len(y))/SR; n=NOTES[i]; ends={round(a,3):b for a,b,_,_ in n}
    joined=[k>0 and on[k]-ends[on[k-1]]<.0 for k in range(len(on))]
    c=np.ones(len(y),np.float32); dark=lowpass(y,A['start_tone'],1).astype(np.float32); d=np.zeros(len(y),np.float32)
    for k,s in enumerate(on):
        a=max(0,int((s-.03)*SR)); z=min(len(y),int((on[k+1]-.03 if k+1<len(on) else s+2)*SR)); z=min(z,a+int(1*SR)); q=t[a:z]; low=A['start'] if not joined[k] else 1-(1-A['start'])*.45
        was=float(c[a-1]) if a else 1.; wd=float(d[a-1]) if a else 0.      # in a very fast run the last note is still opening: go on from there, or the wave jumps (a click)
        g=start_curve(q,[s],low,A['bloom']); g[q<s]=np.interp(q[q<s],[s-.03,s],[was,low]) if (q<s).any() else 1; c[a:z]=g; k=np.clip((q-s+.03)/.03,0,1); d[a:z]=np.clip(1-(q-s)/(A['bloom']*2),0,1)*k+wd*(1-k)
    o=(y*(1-d)[:,None]+dark*d[:,None])*c[:,None]; o=lowpass(o,A['tone'],1).astype(np.float32)
    h=2400; m=len(o)//h; e=20*np.log10(np.sqrt((o[:m*h]**2).reshape(m,h,2).mean((1,2)))+1e-6); e=np.convolve(np.pad(e,4,'edge'),np.hanning(11)[1:-1]/np.hanning(11).sum(),'valid'); top=A['squeeze_above']; r=np.where(e>top,-(e-top)*A['squeeze'],0)
    return o*(10**(np.interp(np.arange(len(o)),np.arange(m)*h+h/2,r)/20)).astype(np.float32)[:,None]
def polish(y,i,p,how):
    if how: return y
    if p in P.SECTION: return arpeggios(y,i)
    if p[:2]=='tp': return gentle(y,i,T['trumpets'])
    if p[:2] in('fl','cl','ob','eh') or p[:2]=='bn': return arpeggios(gentle(y,i,T['soft_winds']) if p[:2] in('fl','cl') else y,i,T['wind_pulses'],.55)
    return y
if __name__=='__main__':
    for i,(p,d,h) in enumerate((x[0],x[3],x[4]) for x in P.order()):
        if p in P.SECTION and not h: print(i+1,p,d,[(round(a),round(b),len(o)) for a,b,o in runs(i)])
