"""a piano .mid -> mp3 (320 kbps) and FLAC (24-bit), with the Salamander grand (Alexander Holm, CC BY 3.0).  python3 render_piano.py midi/parsifal-prelude-piano.mid out.mp3"""
import subprocess, sys, glob, re, numpy as np, mido
SR=44100; HERE=__file__.rsplit('/',1)[0] if '/' in __file__ else '.'
PC=dict(C=0,Ds=3,Fs=6,A=9)
def dec(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
S={}
for f in glob.glob(HERE+'/player/samples/piano/*.mp3'):
    m=re.search(r'/([A-Z]s?)(\d)\.mp3',f); S[12*(int(m[2])+1)+PC[m[1]]]=f
cache={}
def note(n,v,sec):
    k=min(S,key=lambda s:abs(s-n))
    if k not in cache: cache[k]=dec(S[k])
    a=cache[k]; r=2**((n-k)/12); N=min(int((len(a)-2)/r),int(sec*SR)); p=np.arange(N)*r; i=p.astype(int); g=(p-i)[:,None]; y=a[i]*(1-g)+a[i+1]*g
    R=int(.18*SR)                                                              # the damper: fade BEFORE the tone filter, and give the filter silence to run into,
    if N>R: y[-R:]*=np.linspace(1,0,R)[:,None]**1.5                              # or the cut-off end of a short loud note wraps round and clicks on its first sample
    M=N+4096; F=np.fft.rfft(y,M,axis=0); fr=np.fft.rfftfreq(M,1/SR); fc=500+9000*(v/110)**2.2+2*440*2**((n-69)/12)   # softer touch, darker tone
    y=np.fft.irfft(F/np.sqrt(1+(fr/fc)**2)[:,None],M,axis=0)[:N]; k=44; y[:k]*=np.linspace(0,1,k)[:,None]; y[-k:]*=np.linspace(1,0,k)[:,None]
    return y*10**((v-100)*.36/20)
def render(fn):
    t=0; on={}; ped=[(0,0)]; ns=[]
    for e in mido.MidiFile(fn):
        t+=e.time
        if e.type=='note_on': on[e.note]=(t,e.velocity)
        elif e.type=='note_off' and e.note in on: s,v=on.pop(e.note); ns.append((s,t,e.note,v))
        elif e.type=='control_change' and e.control==64: ped.append((t,e.value))
    y=np.zeros((int((t+5)*SR),2)); 
    for s,e,n,v in ns:
        val=[p for p in ped if p[0]<=e][-1][1]
        if val>=20:
            up=next((p[0] for p in ped if p[0]>e and p[1]<20),e); e2=up if val>90 else min(up,e+.35)
            again=[x[0] for x in ns if x[2]==n and x[0]>s+.01]; e=max(e,min([e2]+again))
        z=note(n,v,e-s+.18); i=int(s*SR); z=z[:len(y)-i]; y[i:i+len(z)]+=z
    g=np.random.default_rng(1); L=int(2.2*SR); tt=np.arange(L)/SR; ir=g.normal(size=(L,2))*np.exp(-tt/.36)[:,None]; ir[:int(.022*SR)]=0
    F=np.fft.rfftfreq(L,1/SR); ir=np.fft.irfft(np.fft.rfft(ir,axis=0)/(1+(F/3200)**2)[:,None],L,axis=0); ir/=np.sqrt((ir**2).sum(0))
    M=len(y)+L; w=np.fft.irfft(np.fft.rfft(y,M,axis=0)*np.fft.rfft(ir,M,axis=0),M,axis=0); y=np.vstack([y,np.zeros((L,2))]); return y+.22*w
def norm(y): end=np.nonzero(np.abs(y).max(1)>1e-4*np.abs(y).max())[0][-1]; y=y[:end]; y=y*(.89/np.abs(y).max()); f=int(1.5*SR); y[-f:]*=np.linspace(1,0,f)[:,None]; return y
if __name__=='__main__':
    y=norm(render(sys.argv[1]))
    y=y.astype(np.float32); tag=['-metadata','title=Parsifal Prelude, piano version by Joseph Rubinstein (1882)','-metadata','comment=Piano samples: Salamander Grand Piano by Alexander Holm, CC BY 3.0. Bars 111-116 (concert ending) are our own reduction.']
    out=sys.argv[2]; jobs=[(out,['-b:a','320k'])]+([(out[:-4]+'.flac',['-c:a','flac','-sample_fmt','s32','-bits_per_raw_sample','24'])] if out.endswith('.mp3') else [])
    for o,how in jobs: subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-',*how,*tag,o],input=y.tobytes(),check=True)
    db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); print('length',round(len(y)/SR,1),'peak',round(float(np.abs(y).max()),2),'loudness per 10 s',[int(db(y[i:i+10*SR])) for i in range(0,len(y)-SR,10*SR)])
