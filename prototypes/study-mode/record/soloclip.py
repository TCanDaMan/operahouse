import sys,subprocess,glob,numpy as np
sys.path.insert(0,'/home/claude/operahouse/prototypes/study-mode'); sys.argv=['x']; import fullmix as X, polish as Z

SR=X.SR
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2)
U='/mnt/user-data/uploads/Logic/Parsifal Prelude/Shaped playing/solo-act1-p056 lines/'
def act(x):            # level while it sounds
    h=SR//10; e=(x[:len(x)//h*h]**2).reshape(-1,h*2).mean(1); e=e[e>e.max()*.003]; return 10*np.log10(e.mean())
o=rd("/tmp/a/q/p56.flac")*2.5; n=len(o); oa=act(o[int(14*SR):int(139*SR)]); print('orchestra',round(oa,1))
def solo(f,pan,up):
    x=rd(U+f).mean(1); x=np.pad(x,(0,max(0,n-len(x))))[:n]; x=x*10**((oa+up-act(np.stack([x,x],1)))/20); y=np.stack([x*(1-pan),x*(1+pan)],1); ir=X.IR; wet=np.stack([X.convolve(y[:,c].astype(np.float32),ir[:,c])[:n] for c in(0,1)],1); wet*=10**((act(y)-9-act(wet))/20); return (y+wet).astype(np.float32)
h=solo('04French Horn Solo.flac',.15,3)
for name,f in(('1 solo cello','01Solo Cello.flac'),('2 cellos','02Studio Cellos.flac'),('3 bassoon','03Bassoon Solo.flac')):
    y=o+solo(f,-.12,4)+h; p=abs(y).max(); print(name,round(20*np.log10(p),1)); y=y*min(2.2,.9/p)
    X.save(y[:n],f'/tmp/a/q/Gurnemanz {name}.mp3')
