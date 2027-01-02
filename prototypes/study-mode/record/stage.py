import sys,subprocess,numpy as np
sys.path.insert(0,'/home/claude/operahouse/prototypes/study-mode'); sys.argv=['x']; import fullmix as X, polish as Z, join as J
SR=48000; A,B=8.,68.
U='/mnt/user-data/uploads/Logic/Parsifal Prelude/Shaped playing/'
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def act(x): h=SR//10; x=x[int(A*SR):int(B*SR)]; e=(x[:len(x)//h*h]**2).reshape(-1,h*2).mean(1); e=e[e>e.max()*.003]; return 10*np.log10(e.mean())
ns=Z._load('/mnt/project-files/study-mode/solo-act1-p056-b.mid')[0]
o=rd('/tmp/a/q/p56.flac')*2.5; n=int(72*SR); o=o[:n]; fit=lambda x:np.pad(x[:n],((0,max(0,n-len(x))),(0,0)))
bn=fit(rd(U+'solo-act1-p056 lines/03Bassoon Solo.flac')); sc=fit(rd(U+'solo-act1-p056 lines/02Studio Cellos.flac')); jc=fit(rd(U+'gur lines/01Cellos.flac')); hn=fit(rd(U+'gur lines/02French Horn Solo.flac'))
to=lambda y,l:y*np.float32(10**((l-act(y))/20))
def eq(x,pts):
    N=Z.fast(len(x)); f=np.fft.rfftfreq(N,1/SR)+1; g=sum(d*np.exp(-(np.log2(f/c)/w)**2) for c,d,w in pts); g=g-12*np.clip(np.log2(f/6000),0,3); return np.stack([np.fft.irfft(np.fft.rfft(x[:,c],N)*10**(g/20),N)[:len(x)] for c in(0,1)],1).astype(np.float32)
def body(x):                                                     # a little warmth, as from a chest
    x=to(x,-20); return .75*x+.25*np.tanh(3*x)/3*1.3
def leg(x): 
    y,k=J.join(x,ns); return J.hold(J.ease(y,ns,.6),ns,lambda t:np.ones(len(t))*.5),k
def stage(x,up,pan=-.08,wet=-5,near=0.):
    """a singer some way back on the stage: early sound from floor, sides and back wall, then the hall"""
    m=x.mean(1); d=Z.lowpass(np.stack([m,m],1),5200,1).astype(np.float32)
    y=np.stack([d[:,0]*(1-pan),d[:,1]*(1+pan)],1); dark=Z.lowpass(d,2600,1).astype(np.float32)
    for ms,g,pn in((7,-9,.1),(13,-10,-.6),(19,-11,.6),(27,-11,-.3),(36,-13,.45),(49,-15,-.5)):
        k=int(ms*48); s=np.zeros_like(dark); s[k:]=dark[:-k]*10**(g/20); y+=s*np.array([1-pn,1+pn],np.float32)
    w=np.stack([X.convolve(y[:,c],X.IR[:,c]) for c in(0,1)],1); w=w*10**((act(y)+wet-act(w))/20); y=y+w; return to(y,act(o)+up)
V={'A bassoon on stage':stage(body(eq(bn,((210,5,1.),(520,2.5,.7),(2600,3,.6)))),6),
   'B bassoon with a horn behind it':None,'C two cellos, sung':None}
b=to(eq(bn,((210,4,1.),(520,2,.7),(2600,3,.6))),-20); h=to(hn,-20)*10**(-7/20); V['B bassoon with a horn behind it']=stage(body(b+h),6)
s,k=leg(sc); j,k2=leg(jc); print('joins',k,k2); V['C two cellos, sung']=stage(eq(to(s,-20)*10**(-3/20)+to(j,-20),((200,2,1.),(3200,-2,.8))),6)
H=480
def gaps(x):
    e=np.convolve((x.mean(1)[:len(x)//H*H]**2).reshape(-1,H).mean(1),np.ones(4)/4,'same'); q=sorted(ns); r=[]
    for a,b2 in zip(q,q[1:]):
        if 0<b2[0]-a[1]+.15<.2 and b2[0]<B:
            i=int(b2[0]*100); bd=np.median(e[i-35:i-12]); r.append(10*np.log10(e[i-5:i+12].min()/bd+1e-9))
    return np.median(r)
print('dip between joined notes: studio %.1f  sung %.1f   bassoon %.1f horn %.1f'%(gaps(sc),gaps(to(s,-20)*.7+to(j,-20)),gaps(bn),gaps(hn)))
i,z=int(A*SR),int(B*SR); hp=None
for nm,y in V.items():
    m=(o+y)[i:z]; f=SR*2; m[:SR//2]*=np.linspace(0,1,SR//2,dtype=np.float32)[:,None]; m[-f:]*=np.linspace(1,0,f,dtype=np.float32)[:,None]; p=abs(m).max(); m=m*min(4.5,.89/p); print(nm,'peak',round(float(p),2),'solo over orchestra',round(act(y)-act(o),1))
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-b:a','320k',f'/mnt/project-files/study-mode/listen/Gurnemanz {nm}.mp3'],input=m.astype(np.float32).tobytes(),check=True)
