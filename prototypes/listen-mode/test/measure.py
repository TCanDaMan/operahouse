# Independent check of a bar list on a real recording of the opening tune: when does each new pitch overtake the old one?
# usage: python3 measure.py audio.f32(mono 11025) semitones_sharp times.txt("beat:sec ...")
import numpy as np,sys
from scipy.signal import stft
x=np.fromfile(sys.argv[1],'f4')[:60*11025];sh=float(sys.argv[2]);at=dict((float(a),float(b)) for a,b in (q.split(':') for q in open(sys.argv[3]).read().split()))
T=[[1,56],[2.5,60],[4,63],[4.75,65],[5,65],[6.5,67],[7.5,68],[8,67],[9,60],[9.75,62],[10,63],[12.5,56],[13,58],[13.5,60],[14,61],[16.5,60],[17.5,58],[19.5,60],[20,60]]
f,t,S=stft(x,11025,nperseg=2048,noverlap=2048-110,nfft=8192);A=abs(S)
def en(m): return sum(np.sqrt(A[(f>440*2**((m+o+sh-.45-69)/12))&(f<440*2**((m+o+sh+.45-69)/12))].max(0)) for o in (0,12,24))
out={};E=en(56);i=(t<6);th=(np.median(E[t<3])+E[i].max())/2;out[1]=t[np.argmax(np.convolve(E>th,np.ones(20)/20,'valid')>.95)]
for (b0,m0),(b1,m1) in zip(T,T[1:]):
  if m0==m1: continue
  d=en(m1)-en(m0);g=at[b1];w=np.where((t>g-1.2)&(t<g+1.2))[0]
  # best single step from old to new inside the window
  c=[d[w[k:]].clip(-1,1).sum()-d[w[:k]].sum() for k in range(len(w))];D=d[w]/np.abs(d[w]).max();c=[D[k:].sum()-D[:k].sum() for k in range(len(w))]
  out[b1]=t[w[int(np.argmax(c))]]
e=[]
for b,s in out.items(): e.append(at[b]-s);print(f'beat {b:5} heard {s:6.2f}  list {at[b]:6.2f}  diff {at[b]-s:+.2f}')
e=np.abs(e);print('median',round(float(np.median(e)),2),'max',round(float(e.max()),2),'n',len(e))
