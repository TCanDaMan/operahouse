"""Names chords from the notes alone: for every half beat, how long and how low each note sounds; then the run of chords that explains it best (Viterbi).
Measured against the hand reading of the prelude: python3 name.py parsifal-prelude.json"""
import json,sys,math
import numpy as np
from chord import *
KINDS={'':0,'m':0,'7':-.05,'m7':-.12,'h7':-.08,'o7':-.08,'o':-.2,'+':-.25,'maj7':-.2,'7sus4':-.3}
CH=[(r,k) for r in range(12) for k in KINDS];TON=np.zeros((len(CH),12))
for i,(r,k) in enumerate(CH):
    for _,h in KIND[k]:TON[i,(r+h)%12]=1
N=TON.sum(1);ROOT=np.array([r for r,k in CH]);BIAS=np.array([KINDS[k] for r,k in CH])
def run(E,bars,switch=(.55,.8,1.3),loose=1.0,bassw=.35):
    """E: (start, end, midi, name) in quarters; bars: (start, length). Gives [(bar, beat, root, kind, bass, how sure)]"""
    T=bars[-1][0]+bars[-1][1];n=int(round(T*2));W=np.zeros((n,12));low=np.full(n,999.);
    for s,e,m,p in E:
        for i in range(max(0,int(s*2+.01)),min(n,int(math.ceil(e*2-.01)))):
            o=min(e,(i+1)/2)-max(s,i/2)
            if o<=0.02:continue
            W[i,m%12]+=2*o
            if o>.12 and m<low[i]:low[i]=m
    snd=W.sum(1);P=np.sqrt(W);S=P.sum(1,keepdims=True);P=np.divide(P,S,out=np.zeros_like(P),where=S>0)
    have=np.array([(W>0.2)]).reshape(n,12).astype(float)
    inn=P@TON.T;miss=(TON.sum(1)-have@TON.T)/N
    sc=inn-loose*(1-inn)-.9*miss+BIAS*.6
    lo=np.where(low<999,low,0).astype(int)%12
    for i in range(n):
        if low[i]<999:
            sc[i]+=bassw*TON[:,lo[i]]*.4;sc[i][ROOT==lo[i]]+=bassw*.5
    voices=(W>.2).sum(1);NC=np.where(voices<=1,1.6,-1.0) # one line alone, or silence
    sc=np.c_[sc,NC];pos=np.zeros(n,int);bs=[b[0] for b in bars]
    onb=np.full(n,switch[2])
    for b,L in bars:
        for q in range(int(L)+1):
            i=int(round((b+q)*2))
            if i<n:onb[i]=switch[1]
        i=int(round(b*2));
        if i<n:onb[i]=switch[0]
    D=np.zeros_like(sc);B=np.zeros(sc.shape,int);D[0]=sc[0]
    for i in range(1,n):
        j=D[i-1].argmax();stay=D[i-1];go=D[i-1][j]-onb[i];B[i]=np.where(stay>=go,np.arange(sc.shape[1]),j);D[i]=np.maximum(stay,go)+sc[i]
    path=[D[-1].argmax()]
    for i in range(n-1,0,-1):path.append(B[i][path[-1]])
    return path[::-1],low,snd,sc,W
def spell(E,a,z,root,kind):
    """the root's name as the score spells it there, choosing the spelling whose chord notes are met most often. A diminished seventh or an augmented chord is the same from each of its notes: the spelling decides which one is the root"""
    c={}
    for s,e,m,p in E:
        o=min(e,z)-max(s,a)
        if o>0:c[p]=c.get(p,0)+o
    roots={'o7':[root+i*3 for i in range(4)],'+':[root+i*4 for i in range(3)]}.get(kind,[root])
    names=[l+a for x in roots for l in LET for a in('','b','#','bb','##') if pc(l+a)==x%12]
    return max(names,key=lambda r:(round(sum(c.get(up(r,*x),0) for x in KIND[kind]),2),-sum(len(up(r,*x)) for x in KIND[kind]),pc(r)==root%12))
def segments(E,bars):
    path,low,snd,sc,W=run(E,bars);out=[];i=0;n=len(path)
    while i<n:
        j=i
        while j<n and path[j]==path[i]:j+=1
        k=path[i]
        if k==len(CH):out.append((i/2,j/2,'.' if snd[i:j].sum()<.3 else '-',0))
        else:
            r,kd=CH[k];name=spell(E,i/2,j/2,r,kd);r=pc(name);lows=[int(x)%12 for x in low[i:j] if x<999];b=max(set(lows),key=lows.count) if lows else r;first=lows[0] if lows else r
            if (first-r)%12 in [h for _,h in KIND[kd]]:b=first
            t=[up(name,*x) for x in KIND[kd]];bn=[x for x in t if pc(x)==b];s=name+kd+('/'+bn[0] if bn and bn[0]!=name else '')
            fit=W[i:j].sum(0);sure=fit[[pc(x) for x in t]].sum()/max(fit.sum(),1e-9);have=min(fit[pc(x)] for x in t)>.2;out.append((i/2,j/2,s,round(float(sure if have else sure*.7),2)))
        i=j
    return out
if __name__=='__main__':
    from table import table
    d=json.load(open(sys.argv[1]));B=[(b['start'],b['time'][0]*4/b['time'][1]) for b in d['bars']]
    E=[(B[n['bar']-1][0]+n['beat'],B[n['bar']-1][0]+n['beat']+n['len'],n['midi'],n['pitch'][:-1]) for l in d['lines'] for n in l['notes']]
    keys,ch=table();T=B[-1][0]+B[-1][1];at=[B[b-1][0]+t-1 for b,t,*_ in ch]+[T];hand=[(at[i],at[i+1],c[2]) for i,c in enumerate(ch)]
    S=segments(E,B);ok=root=near=tot=0;bad=[]
    for i in range(int(T*2)):
        t=i/2+.25;h=next((c for a,z,c in hand if a<=t<z),'.');m=next(x for x in S if x[0]<=t<x[1]);
        if h in '-.':continue
        tot+=1
        if m[2] in '-.':bad.append((t,h,m[2]));continue
        r,k,b=read(h);r2,k2,b2=read(m[2]);A={pc(x) for x in notes(h)};Z={pc(x) for x in notes(m[2])}
        same=A==Z;root+=pc(r)==pc(r2);ok+=same;near+=len(A&Z)>=3 
        if not len(A&Z)>=3:bad.append((t,h,m[2]))
    for lim in(0,.6,.7,.75,.8):
        n=g=0
        for i in range(int(T*2)):
            t=i/2+.25;h=next((c for a,z,c in hand if a<=t<z),'.');m=next(x for x in S if x[0]<=t<x[1])
            if h in '-.' or m[2] in '-.' or m[3]<lim:continue
            n+=1;g+={pc(x) for x in notes(h)}=={pc(x) for x in notes(m[2])}
        print('sure from',lim,': named',f'{n/tot:.0%}','of which as by hand',f'{g/n:.0%}')
    print(f'{tot} half beats: same chord {ok/tot:.0%}, same root {root/tot:.0%}, three notes or more in common {near/tot:.0%};',len(S),'segments, by hand',len(ch));print(bad)
