# lists notes that make (almost) no sound in an exported line
import sys
name,study=sys.argv[1:3]; sys.argv=['scenemix.py',name,study]; sys.path.insert(0,'.')
import scenemix as C, numpy as np, subprocess, glob
from concurrent.futures import ThreadPoolExecutor
N=['c','c#','d','eb','e','f','f#','g','ab','a','bb','b']
nm=lambda k:N[k%12]+str(k//12-1)
bars=C.J['barStarts']
def job(i):
    p=C.FULL[i][0]; f=glob.glob(f'/tmp/a/rec/{name}/lines/{i+1:02d}[!0-9]*')[0]
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    ns=C.Z.NOTES[i]; out=[]; lv=[]
    for n in ns:
        a,z,k=n[:3]; s=y[int((a+.02)*8000):int((min(z,a+1.5)+.15)*8000)]; r=20*np.log10(np.sqrt((s**2).mean())+1e-9) if len(s) else -180
        lv.append(r)
        if r<-62: b=int(np.searchsorted(bars,a+.01)); out.append(f'{b}:{nm(k)}({r:.0f})')
    return f'{i+1:02d} {C.FULL[i][0]:6}{C.FULL[i][3]or"":2}{str(C.FULL[i][4]or""):5} notes {len(ns):4} dur {len(y)/8000:6.1f} median {np.median(lv) if lv else 0:6.1f} max {max(lv) if lv else 0:6.1f} peak {20*np.log10(abs(y).max()+1e-9):5.1f} quiet {len(out)}: '+' '.join(out[:14])
with ThreadPoolExecutor(4) as e:
    for r in e.map(job,range(len(C.FULL))): print(r)
