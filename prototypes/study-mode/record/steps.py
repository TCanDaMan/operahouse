"""sudden drops/jumps in a mix: loudness over .25 s against .25 s later"""
import sys,numpy as np
sys.path.insert(0,'/tmp/a'); import lv,json
j=json.load(open('/home/claude/operahouse/prototypes/study-mode/data/bar-times.json')); j=j if isinstance(j,list) else j.get('bars',list(j.values())[0]); j=np.array([x['start'] for x in j])
for f in sys.argv[1:]:
    x=lv.load(f); h=800; n=len(x)//h; e=10*np.log10(np.convolve((x[:n*h]**2).reshape(n,h).mean(1),np.ones(5)/5,'same')+1e-9); d=e[10:]-e[:-10]; out=[]
    for s in(-1,1):
        v=s*d; v=np.where(np.maximum(e[10:],e[:-10])>-38,v,0).copy()
        for _ in range(14):
            i=int(v.argmax())
            if v[i]<7: break
            t=(i+5)*.05; b=int(np.searchsorted(j,t,'right')); out.append(f"{b}+{t-j[b-1]:.1f}s {s*v[i]:+.0f}"); v[max(0,i-20):i+20]=0
    print(len(out),' | '.join(out))
