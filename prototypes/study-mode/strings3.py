"""The strings Tyler picked on 2027-01-02 ("3 is the one"; the prelude's opening number 5: "that sounds really good"): soft starts, long releases, joined notes and a darker tone made in Logic, heard in Logic's own hall.
One folder per scene, recorded by record/strings_act.py and cut by record/cut_act.sh: vn1-studio.flac vn1-section.flac vn1b-studio.flac ...
Their tone stays as Logic made it.  Only their loudness follows the older recording and what was done to it (long lines held even, arpeggios further back), slowly, so that no note changes its shape."""
import os,numpy as np,perform as P,polish as Z
T=P.TEMPLATE.get('strings3',{}); SR=48000
def has(d,p,div): return os.path.exists(f'{d}/{p}{div}-section.flac')
def _env(x,h=4800):
    n=len(x)//h; w=np.hanning(27)[1:-1]; w/=w.sum(); return np.convolve(np.pad((x[:n*h].astype(np.float64)**2).reshape(n,-1).mean(1),12,'edge'),w,'valid')
def swap(old,d,p,div,read):
    """the new recording in place of the older one (old: as the older chain leaves it), as loud as that was from moment to moment: a gain that moves slowly, over about 2.5 seconds, the way opening number 5 was made"""
    g=T['gain'][p]; y=read(f'{d}/{p}{div}-studio.flac')*np.float32(10**(g[0]/20))+read(f'{d}/{p}{div}-section.flac')*np.float32(10**(g[1]/20))
    a,b=10*np.log10(_env(old)+1e-10),10*np.log10(_env(y)+1e-10); c=a-b; on=a>max(-75,a.max()-45); m=np.median(c[on]) if on.any() else 0; c=np.clip(c,m-14,m+10)
    short=a-b-c; w=np.flatnonzero((a>max(-60,a.max()-30))&(abs(short)>7))      # places the new recording can't follow: a note missing in one of the two?
    if len(w): print(p+div,'not as loud as before at',[f'{x*.1:.0f}s {short[x]:+.0f}' for k,x in enumerate(w) if not k or x-w[k-1]>20][:12])
    return y*(10**(np.interp(np.arange(len(y)),np.arange(len(c))*4800+2400,c)/20)).astype(np.float32)[:,None]
def soft(y):
    """tremolo and plucked notes keep the older recording: without the edge of the bow, which air and a hall take away"""
    D=P.TEMPLATE['distance']; s=D['soft']; return (y*(1-s)+Z.lowpass(y,D['tone'],1).astype(np.float32)*s).astype(np.float32)
