"""python3 kn.py SCENE STEMS a z: every note as the ear weighs it (K-weighting): attack, body, brightness (centroid Hz)"""
import sys,os,numpy as np
sc,st,a0,z0=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); sys.argv=['x',sc,'/tmp/a/w22/prototypes/study-mode']; sys.path[:0]=['.','/tmp/a']
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import scene
import subprocess,mix as M,carry as K
SR=24000
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
fq=lambda n:np.fft.rfftfreq(n,1/SR)
def kw(f): return (f**2/(f**2+60**2))*(1+.585*(f/1500)**2/(1+(f/1500)**2))        # high-pass and +4 dB shelf, as in LUFS
def ear(f): return 10**((2+20*np.log10(np.maximum(1e-6,12194**2*f**4/((f**2+20.6**2)*np.sqrt((f**2+107.7**2)*(f**2+737.9**2))*(f**2+12194**2)))))/20)   # A curve: quiet sounds
rows=[]
for l in K.D['lines']:
    p=l['id']; f=f'{st}/{p}.m4a'
    if not os.path.exists(f): continue
    ns=[n for n in sorted(K.notes(p)) if n[0]<z0 and n[1]>a0]
    if not ns: continue
    x=load(f); X=np.fft.rfft(x); y=np.fft.irfft(X*ear(fq(len(x))),len(x))
    for a,z,m,d,e,k in ns:
        r=lambda s,t:20*np.log10(np.sqrt((y[int(s*SR):int(t*SR)]**2).mean())+1e-7)
        w=x[int(a*SR):int(min(z,a+2)*SR)]; S=np.abs(np.fft.rfft(w*np.hanning(len(w))))**2; c=(S*fq(len(w))).sum()/S.sum() if S.sum()>0 else 0
        rows.append((a,p,m,d,e,r(a,min(z,a+.4)),r(a+.4,z) if z-a>.6 else float('nan'),c,z-a,''.join(k)))
for r in sorted(rows): print('%6.2f %-4s %3d %.2f>%.2f  attack %4.0f body %4.0f  bright %5.0f  len %.1f %s'%r)
