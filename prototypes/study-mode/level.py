"""Every pitch of an instrument equally strong.  Logic's samples are not: the solo clarinet's B flat 4 is 5 dB weak and the B beside it 7 dB strong, so single notes stuck out of their line (Tyler heard it as
"an individual instrument track").  template/pitch.json holds the measured difference for each patch and MIDI pitch; here it is taken out, note by note, in the gap between one note and the next."""
import json,os,numpy as np
T={k:{int(p):d for p,d in v.items()} for k,v in json.load(open(os.path.join(os.path.dirname(__file__),'template','pitch.json')))['patches'].items()}
def table(patch,m):
    t=T[patch]; 
    if m in t: return t[m]
    near=[q for q in t if abs(q-m)<=1]                      # never measured: halfway with its neighbour (neighbours often share a sample)
    return sum(t[q] for q in near)/len(near)/2 if near else 0.
def level(y,notes,patch,SR,most=8):
    if patch not in T or not notes: return y
    ns=sorted((n[0],n[1],n[2]) for n in notes); h=SR//200; n=len(y)//h+2; g=np.zeros(n); last=0.
    for i,(a,z,m) in enumerate(ns):
        d=-max(-most,min(most,table(patch,m))); i0=max(0,round((a-.004)*200)); i1=round(ns[i+1][0]*200) if i+1<len(ns) else n
        g[i0:max(i1,i0)]=d
    w=np.hanning(7)[1:-1]; g=np.convolve(np.pad(g,2,'edge'),w/w.sum(),'valid'); return y*(10**(np.interp(np.arange(len(y)),np.arange(n)*h,g)/20)).astype(np.float32)[:,None]
