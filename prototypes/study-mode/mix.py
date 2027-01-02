"""Mixes the separately exported Logic lines: seats, one shared hall, balance.  Used for the instrument soundboard and to compare players."""
import os, subprocess, re, glob, numpy as np, build as B, perform as P
from concurrent.futures import ThreadPoolExecutor
SR=48000
LAST=max(B.t0); CK=P.Clock('whole',1,LAST); _q,_s=np.array(CK.pts).T
at=lambda b,x=0:float(np.interp(float(B.t0[b])+x,_q,_s)) if b<=LAST else float(_s[-1])
LINES=[(p,div,how) for p,_,_,div,how in P.order()]                     # line i is file number i+1
def seg(f,a,z):
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{a:.4f}','-t',f'{z-a:.4f}','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
    n=int((z-a)*SR); out=np.zeros((n,2)); y=y[:n]; out[:len(y)]=y; return out
def hall(seed=5,sec=3.2):
    """a large hall: 28 ms before the first echo, a few early ones, then a tail that loses its brightness first"""
    g=np.random.default_rng(seed); L=int(sec*SR); t=np.arange(L)/SR; f=np.fft.rfftfreq(L,1/SR); out=np.zeros((L,2))
    for lo,hi,rt in((0,250,2.5),(250,1000,2.3),(1000,2500,1.9),(2500,5000,1.35),(5000,9000,.8)):
        for c in(0,1):
            w=1/(1+np.exp(-(f-lo)/(.06*lo+5)))/(1+np.exp((f-hi)/(.06*hi+5))) if lo else 1/(1+np.exp((f-hi)/20))
            out[:,c]+=np.fft.irfft(np.fft.rfft(g.normal(size=L))*w,L)*10**(-3*t/rt)
    k=int(.045*SR); out[:k]*=np.linspace(0,1,k)[:,None]; out/=np.sqrt((out**2).sum(0))
    for i in range(9): out[int(g.uniform(.0,.05)*SR),i%2]+=g.choice([-1,1])*.16*.85**i
    return np.vstack([np.zeros((int(.028*SR),2)),out])
IR=hall()
def logic_hall():
    """the hall Tyler picked (2027-01-02, strings number 3): what Logic's own two hall sends on its Violins and Violas patches give back for a click on the left and one on the right, without the click.  In: left, right; out: left, right.  Energy 1 for each side"""
    import subprocess
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',os.path.join(os.path.dirname(os.path.abspath(__file__)),'template/logic-hall.flac'),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2,2).transpose(1,0,2)*2
    return x
def wet(y):
    n=len(y)+len(IR); N=2**int(np.ceil(np.log2(n))); return np.fft.irfft(np.fft.rfft(y,N,axis=0)*np.fft.rfft(IR,N,axis=0),N,axis=0)[:len(y)]
def pan(y,p):
    x=(P.seat(p)-64)/64*.8; th=(x+1)*np.pi/4; l,r=np.cos(th)*2**.5,np.sin(th)*2**.5
    m=y.mean(1,keepdims=True); w=.75 if p in P.SECTION else .6; s=(y-m)*w; return np.hstack([m,m])*[l,r]+s
dB=lambda g:10**(g/20)
def lufs(y):
    e=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','ebur128','-f','null','-'],input=y.astype(np.float32).tobytes(),capture_output=True).stderr.decode(); return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1])
DEPTH={k:v['hall'] for k,v in P.TEMPLATE['families'].items()}   # how much hall each family gets; strings sit nearest
fam=lambda p:p.rstrip('0123456789') if p[:2]!='vn' else p
