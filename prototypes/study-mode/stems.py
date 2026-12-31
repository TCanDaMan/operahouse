"""Every orchestra line on its own, seated in the same hall and at the same level as the full mix, all starting at zero, so they add up to it.
python3 stems.py <lines> <brass> <strings and winds> <out dir> <gain dB>"""
import sys, os, subprocess, numpy as np
from fullmix import *
ld,bd,td,out,g=sys.argv[1:6]; os.makedirs(out,exist_ok=True); n=int(END*SR); ps=[p for p,*_ in LINES if p]; left={p:ps.count(p) for p in ps}; acc={}
for p,div,how,y in lines(ld,bd,td):
    y=pan(y,p).astype(np.float32); k=fam(p)
    if k in PIECE['ride']:
        b,r=np.array(PIECE['ride'][k],float).T; y*=dB(np.interp(np.arange(n)/SR,[at(int(x)) for x in b],r)).astype(np.float32)[:,None]
    acc[p]=acc.get(p,0)+y; left[p]-=1
    if left[p]: continue
    y=acc.pop(p); w=dB(DEPTH[k]); y=np.stack([y[:,c]+convolve(y[:,c]*w,IR[:,c]) for c in(0,1)],1)*dB(float(g))
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','aac','-b:a','96k',f'{out}/{p}.m4a'],input=np.clip(y,-1,1).astype(np.float32).tobytes(),check=True); print(p,round(float(abs(y).max()),2),flush=True)
