"""Clips for the horn soundboard.  python3 hornboard/make_clips.py <lines> <brass trial>
now: as the page plays it (vendor/orchestra.js, one recording per note, loudness is volume only).  shaped: the same 11 recordings, played better.
solo / section: Logic's French Horn Solo and French Horns."""
import sys, os, json, glob, subprocess; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/..')
from mix import *
import polish as Z
from multiprocessing import Pool
LD,BD=sys.argv[1:3]; HN=['hn1','hn2','hn3','hn4']; IX={p:[x[0] for x in LINES].index(p) for p in HN}
MAN=json.load(open(H+'/../player/samples/manifest.json'))['instruments']['horn']['samples']; BUF={s['file']:seg(f'{H}/../player/samples/{s["file"]}',0,3.16).mean(1) for s in MAN}
_q,_s=np.array(CK.pts).T
when=lambda q:float(np.interp(float(q),*np.array(CK.pts).T))
def lowcut(x,fc):
    F=np.fft.rfft(x,Z.fast(len(x)+4096)); f=np.fft.rfftfreq(Z.fast(len(x)+4096),1/SR); return np.fft.irfft(F/np.sqrt(1+(f/fc)**4),Z.fast(len(x)+4096))[:len(x)]
def stretch(s,midi,L,cents=0,cross=0):
    """L samples of a recording at another pitch, looped; cross: seconds of cross-fade at the loop"""
    b=BUF[s['file']]; r=2**((midi-s['midi']+(s.get('tune',0)+cents)/100)/12); a=int(.01*SR); ls,le=int(s['loopStart']*SR),int(s['loopEnd']*SR); x=b[a:le].copy(); body=b[ls:le].copy(); c=int(cross*SR)
    if c: f=np.linspace(0,1,c); pre=b[ls-c:ls]; body[-c:]=body[-c:]*(1-f)**.5+pre*f**.5; x[-c:]=body[-c:]
    while (len(x)-2)/r<L: x=np.concatenate([x,body])
    q=np.arange(L)*r; i=q.astype(int); g=q-i; return x[i]*(1-g)+x[i+1]*g
def page(p,lo,n,shaped):
    y=np.zeros(n+SR); k=HN.index(p); g=np.random.default_rng(k+3)
    if not shaped:
        for m in (x for x in B.snd if x['part']==p):
            s,e=when(m['t']),when(m['t']+m['sus'])
            if e<lo or s>lo+n/SR: continue
            v=lambda q:.28+.64*B.level((p,''),q); L=int((e-s+.4)*SR); t=np.arange(L)/SR; a,z=v(m['t'])**2,v(m['t']+m['sus']-B.F(1,64))**2
            env=np.interp(t,[0,.003,e-s],[0,a,z]); env[t>e-s]=z*np.exp(-(t[t>e-s]-(e-s))/.06); o=stretch(min(MAN,key=lambda c:abs(c['midi']-m['midi'])),m['midi'],L)*env
            i=int((s-lo)*SR); j=max(0,-i); u=o[j:][:max(0,len(y)-i-j)]; y[i+j:i+j+len(u)]+=u
    else:
        ns=Z.NOTES[IX[p]]
        for h,(s,e,mi,_) in enumerate(ns):
            if e<lo or s>lo+n/SR: continue
            nx=ns[h+1][0] if h+1<len(ns) else 1e9; pv=ns[h-1][1] if h else -9; tied=pv>s-.02; L=int((e-s+.35)*SR); t=np.arange(L)/SR
            q=np.interp(np.linspace(s,e,24),_s,_q); lv=np.array([B.level((p,''),B.F(float(min(x,440))).limit_denominator(960)) for x in q]); d=e-s; x=np.linspace(0,1,24)
            lv=lv*(1+(.16*np.sin(np.pi*x**.9)-.05)*(d>.8)); l=np.interp(t,x*d,np.convolve(np.pad(lv,2,'edge'),np.ones(5)/5,'valid'))
            c=sorted(MAN,key=lambda c:abs(c['midi']-mi)); c=c[1] if k%2 and abs(c[1]['midi']-mi)<=5 else c[0]                     # neighbours use different recordings
            o=stretch(c,mi,L,cents=g.normal(0,3)+(k-1.5)*2.2,cross=.35); o=o*(1+.012*np.sin(2*np.pi*(4.6+.3*k)*t+k))
            o=o+1.3*(o-lowcut(o,750)); dark=lowcut(o,1000+180*2**((mi-57)/12)); full=lowcut(o,4200); br=np.tanh(o/ (abs(o).max()+1e-9)*3.2)*abs(o).max()*.55; br=lowcut(br,5200)     # soft: covered; loud: overtones come in, as in the bell of a real horn
            w=np.clip((l-.22)/.45,0,1); b=np.clip((l-.62)/.4,0,1)*.6; o=(dark*(1-w)*1.25+full*w)*(1-b)+br*b
            A=.05 if tied else .11-.05*float(np.clip(l[0],0,1)); env=(.25+.75*l)**2*np.clip(t/A,0,1)**1.3; R=.09 if nx-e<.03 else .2; env*=np.where(t>d,np.exp(-(t-d)/R*2.2),1); o*=env
            i=int((s-lo)*SR); j=max(0,-i); u=o[j:][:max(0,len(y)-i-j)]; y[i+j:i+j+len(u)]+=u
    y=y[:n]; return np.stack([y,y],1)
def horn(p,o,lo,n):
    z=lo+n/SR
    if o in('now','shaped'): return page(p,lo,n,o=='shaped')
    return seg(glob.glob(f'{LD}/{IX[p]+1:02d}*')[0] if o=='solo' else glob.glob(f'{BD}/{HN.index(p)+1:02d}*')[0],lo,z)
OPT=['now','shaped','solo','section']
def job(a):
    name,ps,b0,b1,x0,x1=a; s0=at(b0,x0)-.08; z=at(b1,x1)+1.5; pre=2.5; lo=s0-pre; n=int((z-lo)*SR); DE=dB(DEPTH['hn']); ref=None
    for o in OPT:
        d=sum(pan(horn(p,o,lo,n),p) for p in ps); y=(d+wet(d*DE*1.25))[int(pre*SR):]; f=int(.05*SR); y[:f]*=np.linspace(0,1,f)[:,None]; g=int(1.4*SR); y[-g:]*=np.linspace(1,0,g)[:,None]**2
        k=dB((-23 if name.startswith('soft') else -18)-lufs(y)); pk=abs(y*k).max(); y=y*k*min(1,.95/pk)
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-b:a','160k',f'{H}/clips/{name}-{o}.mp3'],input=y.astype(np.float32).tobytes(),check=True)
        S=abs(np.fft.rfft(y.mean(1))); f=np.fft.rfftfreq(len(y),1/SR); print(name,o,round(len(y)/SR,1),'s peak',round(pk,2),'brightness',int((S*f).sum()/S.sum()),flush=True)
JOBS=[('softone',['hn1'],9,13,0,4),('softfour',HN,112,113,0,4),('fullone',['hn1'],66,68,0,6),('fullfour',HN,66,69,0,3)]
if __name__=='__main__':
    with Pool(3) as p: p.map(job,JOBS,chunksize=1)
