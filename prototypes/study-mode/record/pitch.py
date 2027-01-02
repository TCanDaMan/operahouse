"""per patch: the level of each pitch against a smooth line over its neighbours (velocity taken out) -> template/pitch.json"""
import json,numpy as np,collections
D=json.load(open('/tmp/a/patchraw.json')); out={}
for n,r in D.items():
    if len(r)<60 or n in('Timpani','Harp','Tubular Bells'): continue
    a=np.array([x[:3] for x in r],float); v=a[:,1]; p=a[:,0].astype(int); y=a[:,2]
    ps=sorted(set(p)); b=0; L={}
    for _ in range(8):                                                   # one slope for velocity, one level for each pitch, in turn
        z=y-b*(v-75); L={q:np.median(z[p==q]) for q in ps}; w=y-np.array([L[q] for q in p]); m=abs(w)<12; b=np.polyfit(v[m]-75,w[m]+b*0,1)[0] if m.sum()>20 else b
    C={q:int((p==q).sum()) for q in ps}; good=[q for q in ps if C[q]>=5]
    x=np.array(good); g=np.array([L[q] for q in good]); w=np.sqrt(np.minimum([C[q] for q in good],40)); co=np.polyfit(x-x.mean(),g,1 if len(good)<9 else 2,w=w); d=g-np.polyval(co,x-x.mean())
    spread=[np.percentile(abs((y-b*(v-75))[p==q]-L[q]),60) for q in good]
    out[n]={int(q):round(float(e),1) for q,e in zip(good,d)}; print(f'{n:22s} slope {b*10:.1f}/10  sd {d.std():.1f}  scatter {np.median(spread):.1f} ',' '.join(f'{q}:{e:+.0f}({C[q]})' for q,e in zip(good,d) if abs(e)>=3))
json.dump(out,open('/tmp/a/pitch.json','w'))
