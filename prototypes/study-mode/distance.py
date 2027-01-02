"""Soft is really soft, and the strings sit back in the hall.  Numbers: "quiet" and "distance" in template/orchestra.json.
Tyler, 2027-01-02: "all strings are too loud - they can sound more distant, more in a hall, they're somewhat abrasive. piano is like an almost forte. it can be wayyyyy softer" and, of the
prelude's opening, "really loud, and takes away from the other genuinely grand moments".  Measured: Logic's strings played p at -25 dB, where the brass play f; between p and ff lay 11 dB."""
import numpy as np, perform as P, mix as M, carry as K, polish as Z, fades as F, phrase as H
Q=P.TEMPLATE['quiet']; D=P.TEMPLATE['distance']; HZ=K.HZ
def gain(p,n):
    """dB for each moment, by the marking the player is at"""
    tab=Q['players'].get(M.fam(p)) or Q['strings' if p in P.SECTION else 'others']; x,y=np.array(tab,float).T; top=np.full(K.N+1,-1.); steps={(round(f[0],2),round(f[1],2)) for f in F.falls(p)}
    for a,z,m,d,e,_ in K.notes(p):
        i,j=int(a*HZ),max(int(a*HZ)+1,int(z*HZ)); v=np.linspace(d,d if (round(a,2),round(z,2)) in steps else e,j-i)      # a note that dies away is shaped by fades.py
        v=v[:len(top)-i]; top[i:i+len(v)]=np.maximum(top[i:i+len(v)],v)
    on=np.flatnonzero(top>=0)
    if not len(on): return np.zeros(n,np.float32)
    nxt=np.clip(np.searchsorted(on,np.arange(len(top))),0,len(on)-1); hold=np.where(top>=0,top,np.nan); last=-1.; out=np.empty(len(top))      # the ring of a note keeps its own level; the next one starts at its own
    for i in range(len(top)):
        if top[i]>=0: last=top[i]
        out[i]=last if last>=0 else top[on[0]]
        if top[i]<0 and on[nxt[i]]-i<=int(.15*HZ) and on[nxt[i]]>=i: out[i]=top[on[nxt[i]]]
    return np.interp(np.arange(n)/M.SR,np.arange(len(top))/HZ,K.smooth(np.interp(out,x,y),Q['glide'])).astype(np.float32)
def quiet(y,p): return y*(10**(gain(p,len(y))/20)).astype(np.float32)[:,None]
def back(y,p):
    """what comes straight from a string section: a little less, and without the edge of the bow, which air and a hall take away"""
    if p not in P.SECTION: return y
    s=D['soft']; return ((y*(1-s)+Z.lowpass(y,D['tone'],1).astype(np.float32)*s)*10**(D['direct']/20)).astype(np.float32)
def even(y,p,say=False):
    """no note jumps out of its line: a note much louder than its neighbours, beyond what the marking asks for, is turned down (never up).  Accents stay.  And a fast string figure trails off where it ends.
    Tyler, 2027-01-02: "a stick out instrument suddenly loud on the first note, but then regular for the rest of the phrase"; the violas' arpeggio "sort of arpeggiating and trailing off"."""
    E=Q['even']; SR=M.SR; h=SR//100; n=len(y)//h; e=np.convolve((y[:n*h]**2).reshape(n,h,-1).mean((1,2)),np.ones(6)/6,'same'); L=10*np.log10(e+1e-12); g=np.zeros(n); by={}
    if M.fam(p) in H.T['drums'] or M.fam(p)=='timp': return y
    for a,z,m,d,_,k in K.notes(p):
        if 'pizz' in k or 'trem' in k: continue
        q=by.setdefault(round(a,2),[a,z,d,False]); q[1]=max(q[1],z); q[2]=max(q[2],d); q[3]|='^' in k
    for r in H.runs(sorted(by.values())):
        r=[x for x in r if x[0]*100+6<n]
        if len(r)>=3:
            v=np.array([L[int(a*100):max(int(a*100)+5,min(int(z*100)+3,int(a*100)+45,n))].max() for a,z,*_ in r])-np.array([H.db(x[2]) for x in r])*.6
            for i,(a,z,d,acc) in enumerate(r):
                nb=np.concatenate([v[max(0,i-4):i],v[i+1:i+5]]); x=v[i]-np.median(nb)
                hard=acc or d==.68                                                      # an accent or sf may stand out, but not by more than "accent" dB
                if x>(E['accent'] if hard else E['over']):
                    c=min(E['most'],x-(E['accent'] if hard else E['leave'])); i0,i1=int(a*100)-2,min(n,int(z*100)); g[max(0,i0):i1]=np.minimum(g[max(0,i0):i1],-c)
                    if say: print(f'{p} bar {F.bar(a)}: {x:.1f} dB over its line, turned down {c:.1f}')
        if p in P.SECTION:                                                                    # a run of fast notes that comes to its end
            i=0
            while i<len(r):
                j=i
                while j<len(r) and r[j][1]-r[j][0]<.32: j+=1
                if j-i>=E['run'] :
                    end=r[j-1][1]; a=max(r[i][0],end-E['trail'][1]); i0,i1=int(a*100),min(n,int(end*100)); stop=min(n,int((r[j][1] if j<len(r) else end+2)*100)); w=np.zeros(n); w[i0:i1]=-E['trail'][0]*np.linspace(0,1,i1-i0)**1.2
                    w[i1:stop]=-E['trail'][0]*np.linspace(1,.3,stop-i1) if j<len(r) else -E['trail'][0]; g+=w
                    if say: print(f'{p} bar {F.bar(end-.05)}: fast figure trails off')
                i=max(j,i+1)
    if not g.any(): return y
    w=np.hanning(9)[1:-1]; g=np.convolve(np.pad(g,3,'edge'),w/w.sum(),'valid'); return y*(10**(np.interp(np.arange(len(y)),np.arange(n)*h+h/2,g)/20)).astype(np.float32)[:,None]
def hall(p): return D['hall'] if p in P.SECTION else 0
