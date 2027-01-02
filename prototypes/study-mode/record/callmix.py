import sys,glob,os,subprocess; sys.path.insert(0,'/tmp/a')
import numpy as np; from call import SR,K,Q
import mix as M, polish as Z, fullmix as X
def ld(f,t,d): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-t',str(d),'-i',f,'-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
D=24.; n=int(D*SR); ST='/tmp/a/q/st-p8/'
fit=lambda x:np.pad(x[:n],((0,max(0,n-len(x))),(0,0)))
N=[(0,2.42),(2.42,4.2),(4.2,5.67),(5.67,5.96),(5.96,7.12),(7.12,7.71),(7.71,8.88),(8.88,9.46),(9.46,17.36)]
def rms(y): return 20*np.log10(np.sqrt((y**2).mean())+1e-9)
def ear(y): return np.stack([Q.heard(y[:,c]) for c in(0,1)],1)
bg=sum(fit(ld(f,0,D)) for f in glob.glob(ST+'*.m4a') if os.path.basename(f)[:-4] not in('tb1','tb2','tb3','tp1'))
old=fit(ld(ST+'tb1.m4a',0,D)); L0=rms(ear(old[:int(9*SR)]))
def make(src,tone,direct,hall,even=.8):
    y=fit(ld(src,2,D)); h=480; e=ear(y); m=len(y)//h; E=10*np.log10(np.convolve((e[:m*h]**2).sum(1).reshape(m,h).mean(1),np.ones(12)/12,'same')+1e-12)
    lv=[np.median(E[int((a+min(.15,(z-a)*.3))*100):int((z-.03)*100)][:150]) for a,z in N]; t=np.median(lv)
    # each note to the same loudness, and inside a note the swell is flattened by half
    g=np.zeros(m); c=np.linspace(0,0,len(N))
    for (a,z),l in zip(N,lv): g[int(a*100):int(z*100)]=(t-l)*even
    for a,z in N[:-1]:
        s=slice(int((a+.06)*100),int((z-.02)*100)); w=E[s]; g[s]+=np.clip((np.median(w)-w)*.6,-4,4)
    g[int(17.36*100):]=g[int(17.3*100)]; g=np.convolve(np.pad(g,6,'edge'),np.hanning(15)[1:-1]/np.hanning(15).sum(),'valid')[:m]
    y*=(10**(np.interp(np.arange(n),np.arange(m)*h,g)/20)).astype(np.float32)[:,None]
    d=Z.lowpass(y,tone,1).astype(np.float32); w=np.stack([X.convolve(d[:,c],M.IR[:,c]) for c in(0,1)],1)
    out=d*10**(direct/20)+w*10**(hall/20)*.5*1.0
    return out*10**((L0-rms(ear(out[:int(9*SR)])))/20),lv
def show(nm,y):
    e=ear(y); f=lambda t:10*np.log10((e[int(t*SR):int((t+.1)*SR)]**2).mean()+1e-12); v=[[f(t) for t in np.arange(a+.1,z-.05,.08)] for a,z in N[:8]]
    print(f'{nm:28}',' '.join('%.0f'%np.mean(x) for x in v),' waver %.1f dB'%np.mean([np.std(x) for x in v if len(x)>3]))
if __name__=='__main__':
    show('now',old); A='/tmp/a/call/'
    R=dict(ratio=M.DEPTH)
    for nm,f in(('1 trombones','02Trombones'),('2 studio trombone','03Studio Trombone 1'),('3 bass trombone','08Studio Bass Trombone'),('4 horns','05French Horns'),('5 solo horn','06French Horn Solo'),('6 trumpets','07Trumpets')):
        for tone,dr,hl in((1600,-8,0),(1600,0,0),(2200,0,-4)):
            y,lv=make(A+f+'.flac',tone,dr,hl); show(f'{nm} {tone} {dr} {hl}',y)
