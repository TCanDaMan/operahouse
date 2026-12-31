"""Every chord of prelude.txt against the notes that sound: chord notes missing, bass, and what else is there. python3 check.py parsifal-prelude.json"""
import json,sys
from chord import *;from table import table
d=json.load(open(sys.argv[1]));B={b['bar']:b for b in d['bars']};E=[]
for l in d['lines']:
    for n in l['notes']:s=B[n['bar']]['start']+n['beat'];E.append((s,s+n['len'],n['midi'],n['pitch'][:-1]))
keys,ch=table();T=B[116]['start']+4;at=[B[b]['start']+t-1 for b,t,*_ in ch]+[T];bad=0
for i,(b,t,c,r) in enumerate(ch):
    a,z=at[i],at[i+1];on={}
    for s,e,m,p in E:
        o=min(e,z)-max(s,a)
        if o>.01:on[m%12]=on.get(m%12,0)+o;
    if c in '-.':
        if c=='.' and sum(on.values())>1.01 or c=='-' and len({m for s,e,m,p in E if min(e,z)-max(s,a)>.3})>8:print(b,t,c,'?',on)
        continue
    want={pc(n):n for n in notes(c)};tot=sum(on.values());out={k:v/tot for k,v in on.items() if k not in want};miss=[want[k] for k in want if k not in on]
    low=[min((m,p) for s,e,m,p in E if s<=x+.02 and e>x+.05)[1] if any(s<=x+.02 and e>x+.05 for s,e,m,p in E) else None for x in (a,(a+z)/2)]
    bass=read(c)[2];w=[]
    if miss:w.append('missing '+' '.join(miss))
    if sum(out.values())>.2:w.append('others '+' '.join(f"{k}:{v:.2f}" for k,v in out.items()))
    if pc(bass) not in [pc(x) for x in low if x]:w.append(f'bass {low}')
    if w:bad+=1;print(b,t,c,r,'|','; '.join(w))
print(len(ch),'lines,',bad,'to look at')
