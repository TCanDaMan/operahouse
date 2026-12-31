"""Horns carry over the strings, as they do in a hall (Tyler, 2026-12-31).  Numbers: "carry" in template/orchestra.json.
lift: dB added to a horn, by its marking.  Logic's solo horn gets much too quiet when it plays softly, so soft notes get the most.
unison: dB for a string line while it plays the very notes of a horn.  tremolo: dB for shimmering strings under a horn's tune."""
import json, os, numpy as np, perform as P, mix as M
HERE=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(HERE+'/data/parsifal-prelude.json')); C=P.TEMPLATE['carry']; HZ=50
STR=('vn1','vn2','va','vc','cb'); N=int((M.at(M.LAST+1)+4)*HZ)
def notes(p):
    """(start, end, midi, marking at start, at end, marks), in recorded seconds; tied notes are one"""
    L=next(l for l in D['lines'] if l['id']==p)
    for n in L['notes']:
        if n.get('tied'): continue
        q=float(M.B.t0[n['bar']])+n['beat']; a,z=(float(np.interp(x,M._q,M._s)) for x in(q,q+n['sounds'])); yield a,z,n['midi'],n['dyn'],n.get('dynEnd',n['dyn']),n.get('marks') or []
def smooth(g,sec):
    w=np.hanning(int(sec*HZ)|1); k=len(w)//2; return np.convolve(np.pad(g,k,'edge'),w/w.sum(),'valid')
def horns():
    """per moment: the strongest horn marking, whether it is a tune (more than one note in 2 s), and the pitches"""
    top=np.zeros(N); keys={}; on=[]
    for p in('hn1','hn2','hn3','hn4'):
        x=list(notes(p))
        for i,(a,z,m,v,w,_) in enumerate(x):
            s=slice(int(a*HZ),int(z*HZ)); near=[y for y in x[max(0,i-3):i+4] if y[2]!=m and abs(y[0]-a)<2.5]
            keys.setdefault(m,np.zeros(N,bool))[s]=True
            if near: top[s]=np.maximum(top[s],np.linspace(v,w,s.stop-s.start))
    return top,keys
def gain(p):
    """dB per 1/50 s for one line, or None where nothing changes"""
    f=M.fam(p); g=np.zeros(N)
    if f in C['lift']:
        x,y=np.array(C['lift'][f],float).T; t=[]; v=[]
        for a,z,_,d,e,_ in sorted(notes(p)): t+=[a,max(a+.02,z-.05)]; v+=list(np.interp([d,e],x,y))
        s=np.zeros(N)
        for q in STR:
            for a,z,*_ in notes(q): s[int(a*HZ):int(z*HZ)]=1
        s=smooth(np.maximum.reduce([np.roll(s,k) for k in range(-HZ,HZ+1,10)]),2)      # short gaps do not count
        return smooth(np.interp(np.arange(N)/HZ,t,v),.3)*(C['without_strings']+(1-C['without_strings'])*s)
    if p in STR:
        top,keys=horns()
        for a,z,m,d,e,k in notes(p):
            s=slice(int(a*HZ),int(z*HZ)); h=top[s]
            if not len(h): continue
            if 'trem' in k: g[s]=np.where(h>=max(d,.3)-.02,np.minimum(g[s],C['tremolo']),g[s])
            elif m in keys: g[s]=np.where(keys[m][s]&(h>0),np.minimum(g[s],C['unison']),g[s])
        return smooth(g,.8)
if __name__=='__main__':
    for p in('hn1','hn3',*STR): g=gain(p); print(p,[round(float(g[int(M.at(b,2)*HZ)]),1) for b in range(83,98)])
