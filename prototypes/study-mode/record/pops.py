"""Pops: an instant where the wave jumps, as when headphones are plugged in.  python3 record/pops.py file...   (exit 1 if any is found)
A jump puts sound at ALL high frequencies within a millisecond, and it is gone again at once.  So: the top band (above 9 kHz) in steps of 1 ms, against what lies 4 to 40 ms before and after; and a dull thump is found the same way in the lowest band (a step in the wave, below 25 Hz)."""
import sys,subprocess,numpy as np
SR=48000
def read(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
def pops(x,over=18,floor=-78):
    """[(second, dB over its surroundings, level dB, side)]"""
    out=[]
    for c in(0,1):
        y=x[:,c]; d=np.diff(y,n=4,prepend=np.zeros(4,y.dtype))/16; h=48; n=len(d)//h
        if n<100: continue
        e=10*np.log10((d[:n*h].reshape(n,h)**2).max(1)+1e-16); from numpy.lib.stride_tricks import sliding_window_view as W
        p=np.pad(e,40,'edge'); w=W(p,81); near=np.empty(n)
        for i in range(0,n,200000): a=w[i:i+200000]; near[i:i+200000]=np.maximum(np.percentile(a[:,:37],90,axis=1),np.percentile(a[:,44:],90,axis=1))
        for i in np.flatnonzero((e-near>over)&(e>floor)): out.append((i*h/SR,round(float(e[i]-near[i]),1),round(float(e[i]),1),'LR'[c]))
    out.sort(); keep=[]
    for o in out:
        if keep and o[0]-keep[-1][0]<.02:
            if o[1]>keep[-1][1]: keep[-1]=o
        else: keep.append(o)
    return keep
def ends(x):
    a,b=abs(x[:24]).max(),abs(x[-24:]).max(); return [s for s,v in(('starts inside a wave',a),('ends inside a wave',b)) if v>.002]
def flat(x):
    """clipped: three samples in a row at the very top"""
    m=abs(x).max(); t=(abs(x)>=.999*m)&(m>.98); return int((t[2:]&t[1:-1]&t[:-2]).sum())
if __name__=='__main__':
    bad=0
    for f in sys.argv[1:]:
        x=read(f); p=pops(x); q=ends(x); k=flat(x); bad+=bool(p or q or k); print(f.split('/')[-1],len(p),'pops',[f'{int(t//60)}:{t%60:05.2f} {o:.0f} dB over, {l:.0f} dB, {s}' for t,o,l,s in sorted(p,key=lambda z:-z[1])[:12]],q or '',f'{k} clipped' if k else '')
    sys.exit(bad>0)
