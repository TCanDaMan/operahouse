"""Logic's Trombones and French Horn Solo are two recordings each: a round one for a light touch and a blaring one from velocity 89 on.  Measured 2027-01-02: between 85 and 92 the trombones get 18 dB more overtones, the horns 9, while the loudness hardly moves.
So one note of a soft line that happens to cross the line blares (Tyler: "an out of place trombone blasting").  Here a note that stands alone in the other recording is drawn to the tone of its neighbours: less above its fifth overtone, or more.
Trumpets, tuba and woodwinds have no such step."""
import numpy as np, polish as Z
SW={'Trombones':(88.5,13),'French Horn Solo':(89.5,6.5)}
def strays(ns,sw,near=4.):
    """[(start, end, pitch, +1 blares alone / -1 dull alone)]"""
    out=[]; on=np.array([n[0] for n in ns])
    for i,(a,z,m,v) in enumerate(ns):
        w=sum_=0.
        for b,y,_,u in ns[max(0,i-12):i+13]:
            if b==a or b>z+near or y<a-near: continue
            d=min(y-b,2.)/(1+max(0,b-z,a-y)); w+=d; sum_+=d*(u>sw)
        if not w: continue
        share=sum_/w; loud=v>sw
        if loud and share<.34 and v<sw+9: out.append((a,z,m,1))            # a real forte or accent, further over the step, may blare
        if not loud and share>.75 and v>sw-12: out.append((a,z,m,-1))
    return out
def one_tone(y,ns,patch,SR=48000,skip=()):
    if patch not in SW or not ns: return y
    sw,db=SW[patch]; s=[x for x in strays(ns,sw) if not any(a<x[1] and x[0]<z for a,z in skip)]
    for sign in(1,-1):
        q=[x for x in s if x[3]==sign]
        if not q: continue
        for lo,hi in((0,52),(52,64),(64,128)):
            r=[x for x in q if lo<=x[2]<hi]
            if not r: continue
            f0=440*2**((np.median([x[2] for x in r])-69)/12)*4; t=np.zeros(len(y)//480+2); g=-db if sign>0 else db*.55
            for a,z,*_ in r: t[max(0,int(a*100)-2):int(z*100)+25]=1
            w=np.hanning(9)[1:-1]; t=np.convolve(np.pad(t,3,'edge'),w/w.sum(),'valid'); k=np.interp(np.arange(len(y)),np.arange(len(t))*480,t).astype(np.float32)[:,None]
            hi_=y-Z.lowpass(y,f0,1).astype(np.float32); y=y+hi_*k*np.float32(10**(g/20)-1)
    return y.astype(np.float32)
if __name__=='__main__':
    import json,glob
    for f in sorted(glob.glob(Z.P.HERE+'/midi/scenes/*.json')):
        j=json.load(open(f)); N=Z._load(f[:-5]+'-orchestra.mid'); b=np.array(j['barStarts']); r=[]
        for k,x in enumerate(j['orchestra']):
            if x['patch'] in SW: r+=[(int(np.searchsorted(b,a+.05)),x['part'],'blares' if s>0 else 'dull',m) for a,z,m,s in strays(N[k],SW[x['patch']][0])]
        print(j['scene'],len(r),sorted(r)[:14])
