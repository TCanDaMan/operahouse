"""dB per bar, old against new: python3 bars.py a.flac b.flac"""
import sys,os,numpy as np
sys.path.insert(0,'/tmp/a'); import lv,json
j=json.load(open('/home/claude/operahouse/prototypes/study-mode/data/bar-times.json')); j=j if isinstance(j,list) else j.get('bars',list(j.values())[0]); j=[x['start'] for x in j]
w=[lv.load(f) for f in sys.argv[1:3]]
for b in range(1,len(j)+1):
    z=j[b] if b<len(j) else j[b-1]+5; r=[]
    for x in w:
        s=x[int(j[b-1]*lv.SR):int(z*lv.SR)]; r.append(20*np.log10(np.sqrt((s**2).mean())+1e-9))
    print(f'{b}:{r[0]:.0f}/{r[1]:.0f}',end='  ' if b%12 else '\n')
