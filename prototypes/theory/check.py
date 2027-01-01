"""Every chord of prelude.txt against the notes that sound: chord notes missing, bass, and what else is there. python3 check.py parsifal-prelude.json; for a scene of the opera: python3 check.py STUDY_DATA walk.txt act1-p056, or two stretches as act1-p007+act1-p008"""
import json,sys
from chord import *;from table import table
if len(sys.argv)>2:
    import opera,pathlib;opera.D=pathlib.Path(sys.argv[1]);times,N=[],[];st=[0.]
    for f in sys.argv[3].split('+'):t,n=opera.stretch(f);N+=[(x[0]+len(times),)+tuple(x[1:]) for x in n if x[0]<=len(t)];times+=t
    for x in times:st.append(st[-1]+x[0]*4/x[1])
    E=[(st[b-1]+q,st[b-1]+q+l,m,p) for b,q,l,m,p,_ in N if m and l>0 and b<=len(times)];S=lambda b:st[b-1];T=st[-1];keys,ch=table(sys.argv[2])
else:
    d=json.load(open(sys.argv[1]));B={b['bar']:b for b in d['bars']};S=lambda b:B[b]['start'];T=S(116)+4;keys,ch=table()
    E=[(S(n['bar'])+n['beat'],S(n['bar'])+n['beat']+n['len'],n['midi'],n['pitch'][:-1]) for l in d['lines'] for n in l['notes']]
at=[S(b)+t-1 for b,t,*_ in ch]+[T];bad=0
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
