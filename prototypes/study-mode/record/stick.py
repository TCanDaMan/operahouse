"""notes that stick out of their line: python3 stick.py LINESDIR (prelude)   loudness of every note against its neighbours, minus what the marking explains"""
import sys,os,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
d=sys.argv[1]; R='/home/claude/operahouse/prototypes/study-mode'; os.chdir(R); sys.path.insert(0,R)
if len(sys.argv)>2: sc=sys.argv[2]; sys.argv=['scene.py',sc,'/tmp/a/w22/prototypes/study-mode']; import scene
import mix as M, carry as K, phrase as H, fades as F
SR=12000
def job(p):
    f=f'{d}/{p}.m4a'
    if not os.path.exists(f): return []
    w=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); h=SR//100; n=len(w)//h; e=(w[:n*h]**2).reshape(n,h).mean(1); e=np.convolve(e,np.ones(6)/6,'same'); L=10*np.log10(e+1e-10); out=[]
    ns={}
    for a,z,m,dy,de,k in K.notes(p):
        if 'pizz' in k: continue
        q=ns.setdefault(round(a,2),[a,z,m,dy]); q[1]=max(q[1],z); q[2]=max(q[2],m)
    for r in H.runs(sorted(ns.values())):
        if len(r)<3: continue
        v=np.array([np.max(L[int(a*100):max(int(a*100)+5,min(int(z*100)+3,int(a*100)+45))]) if int(a*100)+5<n else -99 for a,z,*_ in r]); mk=np.array([H.db(x[3]) for x in r])*.6
        u=v-mk
        for i,(a,z,m,dy) in enumerate(r):
            nb=np.concatenate([u[max(0,i-4):i],u[i+1:i+5]]); x=u[i]-np.median(nb); pos='first' if i==0 else 'last' if i==len(r)-1 else 'near end' if i>=len(r)-4 else 'inside'
            if x>(4 if pos!='inside' else 5) and v[i]>-50: out.append((round(x,1),p,F.bar(a),round(a-M.at(F.bar(a)),1),pos,round(z-a,2),m,round(v[i])))
    return out
ps=[l['id'] for l in K.D['lines'] if l['id'] not in('timp','timp2','drum','bell1','bell2','hp','hp1','hp2')]
with ThreadPoolExecutor(4) as t: o=sum(t.map(job,ps),[])
for x in sorted(o,reverse=True)[:70]: print(*x)
print(len(o))
