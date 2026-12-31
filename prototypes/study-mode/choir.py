"""A stand-in choir for the Grail voices, plus piano -> mp3.   python3 choir.py outdir
Made from nothing but sine waves shaped to the vowels of the words, one small group of simulated singers per line.
It is a learning aid, not a recording of singers: consonants are only dips, so the words are not intelligible."""
import sys, subprocess, numpy as np, voices as W, render_piano as RP
SR=44100; SPB=60/W.BPM
FM={'e':(430,2250,3000),'@':(540,1600,2700),'I':(440,2100,2900),'a':(820,1250,2800),'u':(340,760,2600),'U':(450,950,2650),'i':(310,2500,3200),'E':(600,1950,2850)}
VOW={'Neh':'e','neh':'e','met':'E','hin':'I','mei':'aI','nen':'@','Leib,':'aI','Leib':'aI','mein':'aI','mein\'':'aI','Blut':'u','Blut,':'u','um':'U','uns\'':'U','rer':'@','Lie':'i','be':'@','Wil':'I','len!':'@','auf':'aU','dass':'a','ihr':'i','ge':'@','denkt!':'E'}
def track(name,ln,seed,down,singers):
    a,z=next((a,z) for n,a,z in W.pas if n==name); rnd=np.random.default_rng(seed); N=int(((z-a+1)*4*SPB+3)*SR)
    T=lambda b,q:((b-a)*4+float(q))*SPB
    # phrases: runs of notes with no rest between
    ns=[]
    for n in W.V[ln]:
        if n['syl']=='~': ns[-1]['e']=T(n['bar'],n['beat']+n['len']); continue
        ns.append(dict(s=T(n['bar'],n['beat']),e=T(n['bar'],n['beat']+n['len']),m=W.midi(n['pitch']),syl=n['syl'].rstrip('-')))
    R=441; K=N//R+1; tk=np.arange(K)*R/SR       # control points, 100 a second
    lev=np.array([W.level(name,a+int(x/SPB//4),(x/SPB)%4) for x in tk]); out=np.zeros(N)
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
        hzs=np.interp(t,tk,hz); phase=2*np.pi*np.cumsum(hzs)/SR; shift=1 if not down else .88   # men: longer throats
        y=np.zeros(N)
        for h in range(1,int(5600/hz.min())+1):
            fr=h*hz; env=np.zeros(K)
            for (c,g0,bw) in zip(range(3),(1,.5,.32),(95,130,190)): fc=fo[:,c]*shift; env+=g0/(1+((fr-fc)/bw)**2)
            env=(env+.05*np.exp(-fr/1500))*h**(-1.05+.25*lev.mean())*(fr<6000)*np.exp(-np.maximum(fr-3200,0)/1500)
            y+=np.interp(t,tk,env*amp)*np.sin(h*phase+rnd.uniform(0,6.28))
        br=rnd.normal(0,1,N); B=np.fft.rfft(br); q=np.fft.rfftfreq(N,1/SR); br=np.fft.irfft(B*np.exp(-((q-2600)/1500)**2),N); y+=br*np.interp(t,tk,amp)*.012*np.abs(y).max()
        out+=y
    return out/np.sqrt((out**2).mean())
def hall(y,t60,wet,pre=.04,dark=2600):
    g=np.random.default_rng(7); L=int(t60*1.1*SR); tt=np.arange(L)/SR; ir=g.normal(size=(L,2))*np.exp(-6.9*tt/t60)[:,None]; ir[:int(pre*SR)]=0
    q=np.fft.rfftfreq(L,1/SR); ir=np.fft.irfft(np.fft.rfft(ir,axis=0)/(1+(q/dark)**2)[:,None],L,axis=0); ir/=np.sqrt((ir**2).sum(0)); M=len(y)+L
    w=np.fft.irfft(np.fft.rfft(y,M,axis=0)*np.fft.rfft(ir,M,axis=0),M,axis=0); d=np.vstack([y,np.zeros((L,2))]); return d*(1-wet)+w*wet
def write(y,fn,title):
    y=y/np.abs(y).max()*.84; e=np.nonzero(np.abs(y).max(1)>2e-3)[0][-1]; y=y[:e]; f=int(1.0*SR); y[-f:]*=np.linspace(1,0,f)[:,None]
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-b:a','192k','-metadata','title='+title,'-metadata','comment=Synthetic voices. Piano samples: Salamander Grand Piano by Alexander Holm, CC BY 3.0',fn],input=y.astype(np.float32).tobytes(),check=True)
    print(fn,round(len(y)/SR,1),'s; loudness per 4 s',[round(20*np.log10(np.sqrt((y[i:i+4*SR]**2).mean())+1e-9)) for i in range(0,len(y)-SR,4*SR)])
if __name__=='__main__':
    out=sys.argv[1]; V=[];PI=[]
    for name,(l1,l2) in W.LINES.items():
        A=track(name,l1,1,False,7); B=track(name,l2,2,name=='first',7)
        v=np.stack([A*.75+B*.45,A*.45+B*.75],1); v=hall(v,4.2,.62)
        # piano track alone
        import mido; mf=mido.MidiFile(f'{W.HERE}/midi/passages/parsifal-grail-{name}.mid'); mf.tracks=[mf.tracks[0]]+mf.tracks[3:]; mf.save('/tmp/pianoonly.mid'); p=RP.render('/tmp/pianoonly.mid')
        n=max(len(v),len(p)); f=lambda x:np.vstack([x,np.zeros((n-len(x),2))]); v,p=f(v),f(p); v/=np.sqrt((v[:20*SR]**2).mean()); p/=np.sqrt((p[:20*SR]**2).mean()); V.append(v); PI.append(p)
    gap=np.zeros((int(.6*SR),2)); keep=[int(((z-a+1)*4*SPB+2.6)*SR) for n,a,z in W.pas]
    for L in(V,PI):
        for i in(0,1): L[i]=L[i][:keep[i]]; k=int(1.6*SR); L[i][-k:]*=np.linspace(1,0,k)[:,None]
    write(np.vstack([V[0]+.42*PI[0],gap,V[1]+.42*PI[1]]),out+'/Nehmet hin - stand-in voices with piano.mp3','Parsifal, Nehmet hin, stand-in voices with piano')
    write(np.vstack([PI[0],gap,PI[1]]),out+'/Nehmet hin - piano only.mp3','Parsifal, Nehmet hin, piano only')
    write(np.vstack([V[0],gap,V[1]]),out+'/Nehmet hin - stand-in voices only.mp3','Parsifal, Nehmet hin, stand-in voices only')
