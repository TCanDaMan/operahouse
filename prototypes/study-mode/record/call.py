import sys,io,contextlib,subprocess,numpy as np
sys.path[:0]=['.','/tmp/a']; sys.argv=['x','act1-p008','/tmp/a/w22/prototypes/study-mode']
with contextlib.redirect_stdout(io.StringIO()): import scene
import carry as K,distance as Q
SR=48000
def ld(f,t=0,d=12,ch=1): 
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-t',str(d),'-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
L='/tmp/a/rec/act1-p008/lines/'
R={p:ld(L+f'{i}Trombones.flac') for p,i in(('tb1',23),('tb2',24),('tb3',25))}
M=ld('/tmp/a/q/bars-104-158.mp3',51.779,12)
S={p:ld(f'/tmp/a/q/st-p8/{p}.m4a') for p in R}
def an(x,t,w=4096):
    i=int(t*SR); s=x[i:i+w]*np.hanning(w); F=abs(np.fft.rfft(s,65536)); f=np.fft.rfftfreq(65536,1/SR); e=10*np.log10((x[i:i+w]**2).mean()+1e-12); c=(F*f)[60:].sum()/F[60:].sum(); k=F[(f>100)&(f<400)].argmax()+np.searchsorted(f,100)
    return e,c,f[k]
if __name__=='__main__':
    for p in Q.U or [0]: pass
    G=Q._unison('tb'); print('lead',[ (round(t,1),[round(float(G[p][int(t*Q.HZ)]),0) for p in('tb1','tb2','tb3')]) for t in np.arange(0,12,.5)])
    from itertools import combinations
    for a,z in((0,2.4),(2.42,4.2),(4.2,5.67),(5.67,5.96),(5.96,7.12),(7.12,7.7),(7.71,8.88),(8.88,9.46),(9.46,11)):
        s=slice(int(a*SR),int(z*SR)); o=[]
        for p,q in combinations(R,2):
            x,y=R[p][s],R[q][s]; n=2**18; c=np.fft.irfft(np.fft.rfft(x,n)*np.conj(np.fft.rfft(y,n))); k=int(np.argmax(c)); k=k-n if k>n//2 else k; o.append(f'{p}{q} {c.max()/np.sqrt((x**2).sum()*(y**2).sum()):.2f}@{k/48:.0f}ms')
        print(a,o)
    print('t    raw tb1 (dB bright f0)   tb2   tb3  | mix')
    for t in np.arange(5,10.4,.1): print(f'{t:4.1f}',' | '.join('%4.0f %5.0f %4.0f'%an(x,t) for x in (*R.values(),S['tb1'],M)))
