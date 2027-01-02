"""Soft is really soft, and the strings sit back in the hall.  Numbers: "quiet" and "distance" in template/orchestra.json.
Tyler, 2027-01-02: "all strings are too loud - they can sound more distant, more in a hall, they're somewhat abrasive. piano is like an almost forte. it can be wayyyyy softer" and, of the
prelude's opening, "really loud, and takes away from the other genuinely grand moments".  Measured: Logic's strings played p at -25 dB, where the brass play f; between p and ff lay 11 dB."""
import numpy as np, perform as P, mix as M, carry as K, polish as Z, fades as F, phrase as H
Q=P.TEMPLATE['quiet']; D=P.TEMPLATE['distance']; HZ=K.HZ; NEW=P.TEMPLATE.get('strings3') if P.TEMPLATE.get('strings_room')=='logic' else None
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
def plucked(p,n):
    """soft plucked notes: Logic's pizzicato at p is as loud as its bowed mf"""
    g=np.zeros(K.N+1)
    for a,z,m,d,e,k in K.notes(p):
        if 'pizz' in k and d<.55: g[max(0,int((a-.04)*HZ)):int((z+.5)*HZ)]=Q.get('pizz',0)
    return np.interp(np.arange(n)/M.SR,np.arange(len(g))/HZ,K.smooth(g,.08)) if g.any() else 0
def quiet(y,p): return y*(10**((gain(p,len(y))+plucked(p,len(y)))/20)).astype(np.float32)[:,None]
def back(y,p):
    """what comes straight from a string section: a little less, and without the edge of the bow, which air and a hall take away"""
    if p not in P.SECTION: return y
    if NEW: return (y*10**(NEW['direct']/20)).astype(np.float32)          # strings3.py: the tone is made in Logic
    s=D['soft']; return ((y*(1-s)+Z.lowpass(y,D['tone'],1).astype(np.float32)*s)*10**(D['direct']/20)).astype(np.float32)
def heard(x):
    """as the ear weighs it: less low end, more of the 2 to 5 kHz where high violins and a blaring trombone cut through"""
    N=Z.fast(len(x)); f=np.fft.rfftfreq(N,1/M.SR); return np.fft.irfft(np.fft.rfft(x.astype(np.float32),N)*((f**2/(f**2+150**2))*(1+.9*(f/2000)**2/(1+(f/2000)**2))).astype(np.float32),N)[:len(x)]
def even(y,p,say=False):
    """no note jumps out of its line: a note much louder than its neighbours, beyond what the marking asks for, is turned down (never up).  Accents stay.  And a fast string figure trails off where it ends.
    Tyler, 2027-01-02: "a stick out instrument suddenly loud on the first note, but then regular for the rest of the phrase"; the violas' arpeggio "sort of arpeggiating and trailing off"."""
    E=Q['even']; SR=M.SR; h=SR//100; n=len(y)//h; e=np.convolve((heard(y.mean(1))[:n*h]**2).reshape(n,h).mean(1),np.ones(6)/6,'same'); L=10*np.log10(e+1e-12); g=np.zeros(n); by={}
    if M.fam(p) in H.T['drums'] or M.fam(p)=='timp': return y
    for a,z,m,d,_,k in K.notes(p):
        if 'pizz' in k or 'trem' in k: continue
        q=by.setdefault(round(a,2),[a,z,d,False]); q[1]=max(q[1],z); q[2]=max(q[2],d); q[3]|='^' in k
    strong=lambda a,z,d:L[int(a*100):max(int(a*100)+5,min(int(z*100)+3,int(a*100)+45,n))].max()-H.db(d)*.6; line=[(a,z,strong(a,z,d)) for a,z,d,_ in sorted(by.values()) if a*100+6<n]
    for r in H.runs(sorted(by.values())):
        r=[x for x in r if x[0]*100+6<n]
        if len(r)>=3 or len(r) and len(line)>4:
            v=np.array([strong(*x[:3]) for x in r])
            for i,(a,z,d,acc) in enumerate(r):
                nb=np.concatenate([v[max(0,i-4):i],v[i+1:i+5]])
                if len(nb)<4: nb=np.array([w for b,e,w in sorted(line,key=lambda q:abs(q[0]-a))[1:9] if abs(b-a)<10])      # a short call: compared with what the same player does just before and after
                if len(nb)<3: continue
                x=v[i]-np.median(nb)
                hard=acc or d==.68                                                      # an accent or sf may stand out, but not by more than "accent" dB
                if not hard and x<-E['over'] and 0<i<len(r)-1 and i+1<len(r) and r[i+1][2]>=d-.02:        # a hole inside a line is filled a little: samples differ from pitch to pitch
                    i0,i1=int(a*100)-2,min(n,int(z*100)); g[max(0,i0):i1]=min(E['up'],-x-E['leave'])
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
def hall(p): return (NEW['hall'] if NEW else D['hall']) if p in P.SECTION else 0
U={}
BOLD=[]     # 'bold' in a piece's template: [family, first bar, last bar]: a unison Tyler loves, as strong as the recordings added up, but without the waver
def _unison(f):
    """Players of one family who play the very same note come from the same recorded samples: added up they don't sound like a group, they blare (+6 dB where they are in step) or waver like a flanger.
    So in the sum one of them plays for all, louder by what a real group would be.  Tyler, 2027-01-02, on the trombones of act bar 113: "the first note is blaring ... then held notes are like flanging with loudness"."""
    if f in U: return U[f]
    ps=[l['id'] for l in K.D['lines'] if M.fam(l['id'])==f]; n=K.N+1; pit={p:np.zeros(n,int) for p in ps}; on={p:np.full(n,1e9) for p in ps}; end={p:np.zeros(n) for p in ps}; G={p:np.zeros(n) for p in ps}
    for p in ps:
        for a,z,m,*_ in K.notes(p):
            s=slice(int(a*HZ),min(n,int(z*HZ))); q=pit[p][s]; pit[p][s]=np.where(q==0,m,-1); on[p][s]=a; end[p][s]=z       # a player with a chord (-1) is left alone
    if len(ps)>1:
        A=np.stack([pit[p] for p in ps]); O=np.stack([np.round(on[p]/.08) for p in ps]); E=np.stack([end[p] for p in ps]); last=np.zeros(len(ps))
        for t in range(n):
            g=np.full(len(ps),np.nan); c=A[:,t]
            for m in set(c[c>0]):
                who=np.flatnonzero(c==m); lead=min(who,key=lambda i:(O[i,t],-E[i,t],i)); g[who]=-60. ; g[lead]=(20 if any(f==x and a<=t/HZ<z for x,a,z in BOLD) else 10)*np.log10(len(who))
            g=np.where(np.isnan(g),np.where(c<0,0.,last),g); last=g                       # the ring of a note stays as the note was
            for i,p in enumerate(ps): G[p][t]=g[i]
    U[f]=G; return G
def share(y,p):
    if p in P.SECTION or M.fam(p) in ('timp','hp','bell','drum') : return y
    g=_unison(M.fam(p)).get(p)                                            # None: not in the list of lines (it never plays)
    if g is None: return y
    g=10**(g/20)
    if (g==1).all(): return y
    w=np.hanning(5)[1:-1]; g=np.convolve(np.pad(g,1,'edge'),w/w.sum(),'valid'); return y*np.interp(np.arange(len(y))/M.SR,np.arange(len(g))/HZ,g).astype(np.float32)[:,None]
_B=[]
def alone(y,p):
    """strong swells without the brass are smaller than the climaxes: everyone but the brass steps back from mf upwards, strings most, unless three or more brass players join in strongly.
    Tyler, 2027-01-02: "the forte swells are still a bit too loud when the strings are alone in the beginning and passages like that"."""
    A=Q.get('alone'); f=M.fam(p)
    if not A or f in A['brass']+['timp','drum','bell']: return y
    n=K.N+1
    if not _B:
        b=np.zeros(n)
        for l in K.D['lines']:
            if M.fam(l['id']) in A['brass']:
                v=np.zeros(n)
                for a,z,m,d,e,_ in K.notes(l['id']): i,j=int(a*HZ),min(n,int(z*HZ)); v[i:j]=np.maximum(v[i:j],np.linspace(d,e,max(0,j-i)))
                b+=np.clip((v-.45)/.2,0,1)
        _B.append(K.smooth(np.clip(b/3,0,1),1.5))
    v=np.zeros(n)
    for a,z,m,d,e,_ in K.notes(p): i,j=int(a*HZ),min(n,int(z*HZ)); v[i:j]=np.maximum(v[i:j],np.linspace(d,e,max(0,j-i)))
    on=np.flatnonzero(v>0)
    if not len(on): return y
    v=np.interp(np.arange(n),on,v[on]); x,t=np.array(A['strings' if p in P.SECTION else 'others'],float).T; g=K.smooth(np.interp(v,x,t)*(1-_B[0]),.8)
    return y*(10**(np.interp(np.arange(len(y))/M.SR,np.arange(n)/HZ,g)/20)).astype(np.float32)[:,None]
def offstage(y,p,piece,at):
    """players behind the scene ("offstage" in the piece's file: players, from and to in bars, direct and hall in dB, tone in Hz): hardly any straight sound, duller, mostly hall.  Returns (straight, for the hall)"""
    far=y
    for o in piece.get('offstage',()):
        if M.fam(p) not in o['players'] and p not in o['players']: continue
        t=np.arange(0,len(y)+4800,4800)/M.SR; w=np.interp(t,[at(o['from'])-.3,at(o['from'])-.1,at(o['to']),at(o['to'])+.5],[0,1,1,0]); w=np.interp(np.arange(len(y)),t*M.SR,w).astype(np.float32)[:,None]; d=Z.lowpass(y,o['tone'],1).astype(np.float32)
        y,far=y*(1-w)+d*w*np.float32(10**(o['direct']/20)),far*(1-w)+d*w*np.float32(10**(o['hall']/20))
    return y,far
