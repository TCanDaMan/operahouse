"""A stand-in choir for the Grail voices, plus piano -> mp3.   python3 choir.py outdir
Made from nothing but sine waves shaped to the vowels of the words, one small group of simulated singers per line.
It is a learning aid, not a recording of singers: consonants are only dips, so the words are not intelligible."""
import sys, json, subprocess, numpy as np, voices as W, render_piano as RP
SR=44100
FM={'e':(430,2250,3000),'@':(540,1600,2700),'I':(440,2100,2900),'a':(820,1250,2800),'u':(340,760,2600),'U':(450,950,2650),'i':(310,2500,3200),'E':(600,1950,2850),'o':(420,800,2600),'O':(570,950,2600),'y':(320,1700,2300)}
VOW={'Oh,':'o','hei':'aI','li':'I','Won':'O','ne,':'@','wie':'i','hell':'E','grüsst':'y','uns':'U','heu':'OI','te':'@','der':'e','Herr!':'E','Neh':'e','neh':'e','met':'E','hin':'I','mei':'aI','nen':'@','Leib,':'aI','Leib':'aI','mein':'aI','mein\'':'aI','Blut':'u','Blut,':'u','um':'U','uns\'':'U','rer':'@','Lie':'i','be':'@','Wil':'I','len!':'@','auf':'aU','dass':'a','ihr':'i','ge':'@','denkt!':'E','Wein':'aI','und':'U','Brod':'o','des':'E','letz':'E','ten':'@','Mah':'a','les':'@','les,':'@','wan':'a',"delt'":'@','einst':'aI','Herr':'E','Gra':'a','durch':'U','Mit':'I',"leid's":'aI','bes':'@','macht,':'a','in':'I','das':'a','er':'e','ver':'E','goss,':'O','den':'e','dar':'a',"bracht'.":'a'}
VOW.update(json.load(open(W.HERE+'/score/voices/vowels.json')))
def track(name,ln,seed,down,singers):
    a,z=next((a,z) for n,a,z in W.pas if n==name); rnd=np.random.default_rng(seed); N=int((W.secs(z+1)-W.secs(a)+3)*SR)
    T=lambda b,q:W.secs(b,q)-W.secs(a)
    # phrases: runs of notes with no rest between
    ns=[]
    for n in W.V[ln]:
        if n['syl']=='~': ns[-1]['e']=T(n['bar'],n['beat']+n['len']); continue
        ns.append(dict(s=T(n['bar'],n['beat']),e=T(n['bar'],n['beat']+n['len']),m=W.midi(n['pitch']),syl=n['syl'].rstrip('-')))
    R=441; K=N//R+1; tk=np.arange(K)*R/SR       # control points, 100 a second
    g=np.arange(0,(z-a+3)*4+.1,.25); at=np.interp(tk,[T(a,x) for x in g],g); lev=np.array([W.level(name,a+int(x//4),x%4) for x in at]); out=np.zeros(N)
    for s in range(singers):
        late=rnd.normal(0,.022); f=np.full(K,np.nan); amp=np.zeros(K); fo=np.zeros((K,3)); last='e'; cents=rnd.normal(0,7); vr=rnd.uniform(4.9,5.8); vd=rnd.uniform(9,20); ph=rnd.uniform(0,6.3)
        for i,n in enumerate(ns):
            st=n['s']+late+rnd.normal(0,.012); en=n['e']+late; sung=n['syl']!='_'; nxt=ns[i+1] if i+1<len(ns) else None; joined=nxt is not None and nxt['s']-n['e']<.01
            i0,i1=max(0,int(st*100)),int(en*100)+(0 if joined else 12); i1=min(i1,K); f[i0:i1]=n['m']+cents/100
            x=np.arange(i1-i0)/100; L=max(.05,en-st); g=np.ones(len(x))
            if sung: g*=np.clip(x/.11,.12 if i and ns[i-1]['e']>n['s']-.01 else 0,1)**.8
            if not joined: g*=np.clip((L+.12-x)/.30,0,1)
            elif nxt['syl']!='_': g*=np.clip((L-x)/.07,.25,1)
            g*=.86+.14*np.sin(np.pi*np.clip(x/L,0,1)); amp[i0:i1]=g
            v=VOW[n['syl']] if sung else last; last=v
            A=np.array(FM[v[0]],float); 
            fo[i0:i1]=A
            closing=len(v)>1 and not(nxt and nxt['syl']=='_')
            if closing: w=np.clip((x-(L-.32))/.28,0,1)[:,None]; fo[i0:i1]=A*(1-w)+np.array(FM[v[1]])*w
        ok=~np.isnan(f); f=np.interp(tk,tk[ok],f[ok]); k=np.hanning(9); k/=k.sum()   # glide between notes
        f=np.convolve(np.pad(f,4,'edge'),k,'valid'); first=fo[np.nonzero(fo[:,0])[0][0]]
        for c in range(3): col=fo[:,c]; nz=col>0; fo[:,c]=np.convolve(np.pad(np.interp(tk,tk[nz],col[nz]),4,'edge'),k,'valid')
        wob=np.convolve(rnd.normal(0,1,K+40),np.hanning(41)/20,'valid')*6
        f+=(vd*np.sin(2*np.pi*vr*tk+ph)+wob)/100; hz=440*2**((f-69)/12)
        amp=amp*(.25+.75*lev)*(1+.06*np.convolve(rnd.normal(0,1,K+40),np.hanning(41)/20,'valid')); t=np.arange(N)/SR
        hzs=np.interp(t,tk,hz); phase=2*np.pi*np.cumsum(hzs)/SR; shift={0:1,1:.88,2:.8}[int(down)]   # men: longer throats
        y=np.zeros(N)
        for h in range(1,int(5600/hz.min())+1):
            fr=h*hz; env=np.zeros(K)
            for (c,g0,bw) in zip(range(3),(1,.5,.32),(95,130,190)): fc=fo[:,c]*shift; env+=g0/(1+((fr-fc)/bw)**2)
            env=(env+.05*np.exp(-fr/1500))*h**(-1.05+.25*lev.mean())*(fr<6000)*np.exp(-np.maximum(fr-3200,0)/1500)
            y+=np.interp(t,tk,env*amp)*np.sin(h*phase+rnd.uniform(0,6.28))
        br=rnd.normal(0,1,N); B=np.fft.rfft(br); q=np.fft.rfftfreq(N,1/SR); br=np.fft.irfft(B*np.exp(-((q-2600)/1500)**2),N); y+=br*np.interp(t,tk,amp)*.012*np.abs(y).max()
        out+=y
    return out/np.sqrt((out**2).mean())
def cached(*job):   # a line that has not changed is not sung again
    import hashlib, os
    name,ln,*_=job; a,z=next((a,z) for n,a,z in W.pas if n==name)
    k=hashlib.md5(repr((job,W.V[ln],W.DYN[name],[W.bpm(b) for b in range(a,z+2)],[VOW.get(n['syl'].rstrip('-')) for n in W.V[ln]],open(__file__).read().split('def cached')[0])).encode()).hexdigest(); f=f'/tmp/choir-cache/{k}.npy'
    if os.path.exists(f): return np.load(f)
    y=track(*job); os.makedirs('/tmp/choir-cache',exist_ok=True); np.save(f,y); return y
def hall(y,t60,wet,pre=.04,dark=2600):
    g=np.random.default_rng(7); L=int(t60*1.1*SR); tt=np.arange(L)/SR; ir=g.normal(size=(L,2))*np.exp(-6.9*tt/t60)[:,None]; ir[:int(pre*SR)]=0
    q=np.fft.rfftfreq(L,1/SR); ir=np.fft.irfft(np.fft.rfft(ir,axis=0)/(1+(q/dark)**2)[:,None],L,axis=0); ir/=np.sqrt((ir**2).sum(0)); M=RP.fast(len(y)+L)
    w=np.fft.irfft(np.fft.rfft(y,M,axis=0)*np.fft.rfft(ir,M,axis=0),M,axis=0)[:len(y)+L]; d=np.vstack([y,np.zeros((L,2))]); return d*(1-wet)+w*wet
def write(y,fn,title):
    y=y/np.abs(y).max()*.84; e=np.nonzero(np.abs(y).max(1)>2e-3)[0][-1]; y=y[:e]; f=int(1.0*SR); y[-f:]*=np.linspace(1,0,f)[:,None]
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-b:a','192k','-metadata','title='+title,'-metadata','comment=Synthetic voices. Piano samples: Salamander Grand Piano by Alexander Holm, CC BY 3.0',fn],input=y.astype(np.float32).tobytes(),check=True)
    print(fn,round(len(y)/SR,1),'s; loudness per 4 s',[round(20*np.log10(np.sqrt((y[i:i+4*SR]**2).mean())+1e-9)) for i in range(0,len(y)-SR,4*SR)])
if __name__=='__main__':
    import mido, multiprocessing as mp
    out=sys.argv[1]; _,a,z,ids=W.WHOLE; N=int((W.secs(z+1)-W.secs(a)+3)*SR); v=np.zeros((N,2)); jobs=[]
    for name,ls in W.LINES.items():
        for k,ln in enumerate(ls): jobs.append((name,ln,k+1,2 if ln in('tit','rit1B','rit2B','rB1','rB2','rB3') else ln in('ten1','rit1T','rit2T','jT','rT1','rT2'),1 if ln=='tit' else 7))   # Titurel is one voice
    pool=mp.Pool(); tr=pool.starmap_async(cached,jobs)
    mf=mido.MidiFile(f'{W.HERE}/midi/passages/parsifal-grail-whole.mid'); mf.tracks=[mf.tracks[0]]+mf.tracks[1+len(ids):]; mf.save('/tmp/pianoonly.mid'); pp=pool.apply_async(RP.render,('/tmp/pianoonly.mid',)); tr=tr.get()
    for (name,ln,k,_,_),y in zip(jobs,tr):
        s=int((W.secs(next(p[1] for p in W.pas if p[0]==name))-W.secs(a))*SR); y=y[:N-s]; v[s:s+len(y)]+=y[:,None]*np.array((.5,.5) if ln in('tit','boyU','youth') else (.75,.45) if ln in('alto','boyS','rit1T','rit1B','kS','rT1','rB1') else (.45,.75))*dict(knights=.62,selig=.5).get(name,1)
    v=hall(v,4.2,.62)
    p=pp.get()
    n=max(len(v),len(p)); f=lambda x:np.vstack([x,np.zeros((n-len(x),2))]); v,p=f(v),f(p); q=int(20*SR); v/=np.sqrt((v[:q]**2).mean()); p/=np.sqrt((p[:q]**2).mean())
    keep=int((W.secs(z+1)-W.secs(a)+2.6)*SR); k=int(1.6*SR); v,p=v[:keep],p[:keep]
    for x in(v,p): x[-k:]*=np.linspace(1,0,k)[:,None]
    from concurrent.futures import ThreadPoolExecutor as TP
    with TP() as ex: list(ex.map(lambda a:write(a[0],f'{out}/Nehmet hin - {a[1]}.mp3','Parsifal, Nehmet hin, '+a[1]),((v+.42*p,'stand-in voices with piano'),(p,'piano only'),(v,'stand-in voices only'))))
