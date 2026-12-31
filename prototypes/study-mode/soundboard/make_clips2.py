"""Strings and woodwinds for the soundboard.  python3 soundboard/make_clips2.py <lines> <brass trial> <strings+winds trial>"""
import sys, glob, subprocess; sys.path.insert(0,__file__.rsplit('/',2)[0])
from mix import *
import fullmix as F
LD,BD,TD=sys.argv[1:4]
NEW={('fl1',''):1,('fl2',''):2,('fl3',''):3,('cl1',''):4,('cl2',''):5,('cl3',''):6,('vn1',''):7,('vn1','b'):8,('vn2',''):9,('vn2','b'):10,('va',''):11,('va','b'):12,('vc',''):13,('vc','b'):14,('cb',''):15,('timp',''):16}
g1=lambda d,i:glob.glob(f'{d}/{i:02d}*')[0]
def env(y): h=480; n=len(y)//h; return np.sqrt((y[:n*h]**2).reshape(n,h,-1).mean((1,2)))+1e-7
def lag(a,b):
    """how late b speaks against a, in seconds"""
    m=min(len(a),len(b)); a,b=a[:m],b[:m]; x,y=[np.diff(np.log(np.convolve(env(v),np.ones(7)/7,'same')+1e-4)) for v in(a,b)]; best=max(range(-10,31),key=lambda k:(x[10:len(x)-31]*y[10+k:len(x)-31+k]).sum()); return best*.01
def make(name,fams,b0,b1,tail=1.4,timp=22):
    a=max(0,at(b0)-.05); z=at(b1+1)+tail; pre=min(a,3.); lo=a-pre; D0=W0=0; G={o:{} for o in('now','section','blend')}
    for i,(p,div,how) in enumerate(LINES):
        if not p: continue
        f=fam(p)
        if p in F.SECTIONS: y=seg(g1(BD,F.SECTIONS[p]),lo,z)*dB(F.GAIN[f])
        elif f=='timp': y=seg(g1(TD,16),lo,z)*dB(F.GAIN[f])
        else: y=seg(g1(LD,i+1),lo,z)
        if f in fams and not how:
            G['now'].setdefault(f,[]).append((p,y)); G['section'].setdefault(f,[]).append((p,seg(g1(TD,NEW[p,div]),max(0,lo),z+.4)))
        elif f in fams:
            for o in G: G[o].setdefault('_'+f,[]).append((p,y))          # tremolo and plucked notes stay on the Studio strings
        else: y=pan(y,p); D0=D0+y; W0=W0+y*dB(DEPTH.get(f,-8))
    n=int((z-lo)*SR)
    for f in fams:
        if f not in G['now']: continue
        s0=sum(y for _,y in G['now'][f]); s1=sum(y for _,y in G['section'][f])
        if abs(s0).max()<1e-4: G['section'][f]=G['now'][f]; continue
        l=max(0,lag(s0,s1)); k=int(l*SR); new=[(p,y[k:k+n]) for p,y in G['section'][f]]; q=dB(lufs(s0)-lufs(sum(y for _,y in new)))
        G['section'][f]=[(p,y*q) for p,y in new]; G['blend'][f]=[(p,y*dB(-3)) for p,y in G['now'][f]+G['section'][f]]; print(' ',f,'late by',round(l,2),'gain',round(20*np.log10(q),1))
    for o in G:
        d=w=0
        for f,l in G[o].items():
            for p,y in l: y=pan(y,p); d=d+y; w=w+y*dB(DEPTH.get(fam(p),-8))
        for mode in('solo','all'):
            D,W=(d,w) if mode=='solo' else (d+D0,w+W0); y=(D+wet(W))[int(pre*SR):]; e=int(.05*SR); y[:e]*=np.linspace(0,1,e)[:,None]; g=int(tail*SR); y[-g:]*=np.linspace(1,0,g)[:,None]**2
            L=lufs(y); k=dB(-19-L); pk=abs(y*k).max(); y=y*k*(min(1,.97/pk))
            subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-b:a','160k',f'{F.__file__.rsplit("/",1)[0]}/soundboard/clips/{name}-{o}-{mode}.mp3'],input=y.astype(np.float32).tobytes(),check=True); print(name,o,mode,round(len(y)/SR,1),'s peak',round(pk,2),flush=True)
if __name__=='__main__':
    S={'vn1','vn2','va','vc','cb'}
    for a in [('softstrings',S,1,4),('fullstrings',S,68,71),('winds',{'fl','cl'},73,76)]:
        if len(sys.argv)<5 or a[0] in sys.argv[4:]: make(*a)
