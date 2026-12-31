"""The whole prelude from the separately exported lines.  python3 fullmix.py <lines dir> <brass trial dir> <strings and winds dir> [out.mp3]
Who plays, where they sit and how loud: template/orchestra.json.  Balance moves for this piece: template/parsifal-prelude.json.
Players, chosen by ear on the soundboard (Tyler, 2026-12-31): individual horns, trumpet SECTION, trombone SECTION (the Studio brass sounded jazzy)."""
import sys, json, glob, subprocess, numpy as np, build as B, perform as P
from mix import SR, LINES, IR, seg, pan, dB, lufs, DEPTH, fam, at
T=P.TEMPLATE['families']; GAIN={k:v['gain'] for k,v in T.items()}
SECTIONS={'tp1':5,'tp2':6,'tp3':7,'tb1':8,'tb2':9,'tb3':10,'hn1':1,'hn2':2,'hn3':3,'hn4':4}     # file numbers of the orchestral players
NEW={('fl1',''):1,('fl2',''):2,('fl3',''):3,('cl1',''):4,('cl2',''):5,('cl3',''):6,('vn1',''):7,('vn1','b'):8,('vn2',''):9,('vn2','b'):10,('va',''):11,('va','b'):12,('vc',''):13,('vc','b'):14,('cb',''):15,('timp',''):16}
PIECE=json.load(open(P.HERE+'/template/parsifal-prelude.json'))
END=at(117)+3
def convolve(x,ir):
    """overlap-add, one channel"""
    n=len(ir); N=2**18; h=N-n+1; H=np.fft.rfft(ir,N); y=np.zeros(len(x)+N,np.float32)
    for i in range(0,len(x),h): y[i:i+N]+=np.fft.irfft(np.fft.rfft(x[i:i+h],N)*H,N)[:len(y)-i].astype(np.float32)
    return y[:len(x)]
def rms(y): return 20*np.log10(np.sqrt((y**2).mean())+1e-9)
def spans(p): return [(at(n['bar'],float(n['beat'])),at(n['bar'],float(n['beat']))+0,n) for n in B.snd if n['part']==p]
def when(q): return float(np.interp(float(q),*np.array([(x+0,y) for x,y in P.Clock('whole',1,116).pts]).T))
def low_bassoon(y):
    """Logic's bassoon has no notes under B0: borrow its own lowest good note, slowed down to pitch"""
    ns=[n for n in B.snd if n['part']=='cbn']; good=max((n for n in ns if 25<=n['midi']<=28),key=lambda n:n['sus'])
    a,z=when(good['t'])+.05,when(good['t']+good['sus'])-.1; src=y[int(a*SR):int(z*SR)].copy(); out=y.copy()
    for n in ns:
        if n['midi']>=25: continue
        s,e=when(n['t']),when(n['t']+n['sus']); L=int((e-s+.12)*SR); r=2**((n['midi']-good['midi'])/12)
        core=src[int(.0*SR):]; k=int(.35*SR); loop=core.copy()                    # sustain by cross-fading the note into itself
        while (len(loop)-2)/r<L:
            f=np.linspace(0,1,k,dtype=np.float32)[:,None]; add=core[k:].copy(); loop=np.vstack([loop[:-k],loop[-k:]*(1-f)**.5+add[:k]*f**.5,add[k:]])
        q=np.arange(L)*r; i=q.astype(int); g=(q-i)[:,None]; v=loop[i]*(1-g)+loop[i+1]*g
        A=int(.09*SR); R=int(.15*SR); v[:A]*=np.linspace(0,1,A)[:,None]; v[-R:]*=np.linspace(1,0,R)[:,None]
        i=int(s*SR); out[i:i+L]=out[i:i+L]*.0+v.astype(np.float32)
    return out
def lines(ld,bd,td):
    for i,(p,div,how) in enumerate(LINES):
        if not p: continue
        k=fam(p); snd=T[k]['sound'] if not how else 'now'; g1=lambda d,j:seg(glob.glob(f'{d}/{j:02d}*')[0],0,END).astype(np.float32); y=0
        if snd!='section': y=g1(ld,i+1)
        if snd!='now': y=y+(g1(bd,SECTIONS[p]) if p in SECTIONS else g1(td,NEW[p,div]))*dB(T[k].get('match',0))
        if snd=='blend': y=y*dB(-3)
        if p=='cbn': y=low_bassoon(y)
        yield p,div,how,y*dB(GAIN[k])
def mix(ld,bd,td):
    n=int(END*SR); D=np.zeros((n,2),np.float32); W=np.zeros((n,2),np.float32); fams={}
    for p,div,how,y in lines(ld,bd,td):
        k=fam(p); y=pan(y,p).astype(np.float32)
        if k in PIECE['ride']:
            b,g=np.array(PIECE['ride'][k],float).T; y*=dB(np.interp(np.arange(n)/SR,[at(int(x)) for x in b],g)).astype(np.float32)[:,None]
        D+=y; W+=y*dB(DEPTH[k]); fams[k]=fams.get(k,0)+(y**2).mean(1)
    for c in(0,1): D[:,c]+=convolve(W[:,c],IR[:,c])
    return D,fams
def limit(y,top):
    """turns the few loudest instants down smoothly (10 ms ahead, 200 ms back)"""
    h=240; n=len(y)//h+1; e=np.zeros(n); q=abs(y).max(1); q=np.pad(q,(0,n*h-len(q))).reshape(n,h).max(1); g=np.minimum(1,top/np.maximum(q,1e-9))
    g=np.minimum.reduce([g]+[np.roll(g,-k) for k in(1,2)]+[np.roll(g,1)]); s=g.copy()
    for i in range(1,n): s[i]=min(g[i],s[i-1]+(1-s[i-1])*.025)
    s=np.minimum(np.convolve(np.pad(s,1,'edge'),[.25,.5,.25],'valid'),np.minimum(s,1)+0)
    return y*np.interp(np.arange(len(y)),np.arange(n)*h+h/2,s)[:,None].astype(np.float32)
def report(fams,step=1):
    for k,e in fams.items(): print(f'{k:5}',' '.join(f'{max(-99,10*np.log10(e[int(at(b)*SR):int(at(b+1)*SR)].mean()+1e-10)):4.0f}' for b in range(1,117,step)))
if __name__=='__main__':
    y,f=mix(*sys.argv[1:4]); np.save('/tmp/a/full.npy',y); report(f)
    M=P.TEMPLATE['master']; k=dB(M['lufs']-lufs(y)); print('peak before limiting',round(20*np.log10(abs(y).max()*k),1),'dB'); y=limit(y*k,M['peak'])
    y=y*min(1,.95/abs(y).max()); a=int(3*SR); y[-a:]*=np.linspace(1,0,a,dtype=np.float32)[:,None]
    print('L-R',round(rms(y[:,0])-rms(y[:,1]),2),'LUFS',lufs(y),'peak',round(abs(y).max(),2),'seconds',round(len(y)/SR))
    if len(sys.argv)>4: subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-b:a','192k','-metadata','title=Parsifal Prelude','-metadata','artist=Study recording, computer orchestra',sys.argv[4]],input=y.astype(np.float32).tobytes(),check=True)
