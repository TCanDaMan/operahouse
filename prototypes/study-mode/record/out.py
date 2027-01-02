"""python3 out.py SCENE STEMS a z : in the whole mix: notes that stand out. ear-weighted level of each note against (1) its line's neighbours, (2) the sum of everybody else; prints those over the limits"""
import sys,os,subprocess,numpy as np
sc,st,a0,z0=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); study=sys.argv[5] if len(sys.argv)>5 else '/tmp/a/w22/prototypes/study-mode'; sys.path[:0]=['.','/tmp/a']
import io,contextlib
if sc!='prelude':
    sys.argv=['x',sc,study]
    with contextlib.redirect_stdout(io.StringIO()): import scene
import mix as M,carry as K,fades as F,phrase as H
from concurrent.futures import ThreadPoolExecutor
SR=16000
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
def ear(f): f=f+1e-3; return 10**((2+20*np.log10(12194**2*f**4/((f**2+20.6**2)*np.sqrt((f**2+107.7**2)*(f**2+737.9**2))*(f**2+12194**2))))/20)
def env(p):
    x=load(f'{st}/{p}.m4a'); N=1
    while N<len(x): N*=2
    y=np.fft.irfft(np.fft.rfft(x,N)*ear(np.fft.rfftfreq(N,1/SR)),N)[:len(x)]; h=SR//50; n=len(y)//h; return np.convolve((y[:n*h]**2).reshape(n,h).mean(1),np.ones(5)/5,'same')
ps=[l['id'] for l in K.D['lines'] if os.path.exists(f'{st}/{l["id"]}.m4a')]
with ThreadPoolExecutor(4) as t: E=dict(zip(ps,t.map(env,ps)))
n=min(len(e) for e in E.values()); T=sum(e[:n] for e in E.values()); db=lambda v:10*np.log10(v+1e-9); out=[]
for p in ps:
    g={}
    for a,z,m,d,e,k in K.notes(p):
        q=g.setdefault(round(a,2),[a,z,m,d,k]); q[1]=max(q[1],z); q[3]=max(q[3],d)
    r=[q for q in sorted(g.values()) if q[1]*50<n and int(q[1]*50)>int(q[0]*50)+2]
    lv=[db(E[p][int(a*50):int(min(z,a+.8)*50)].max()) for a,z,*_ in r]
    for i,(a,z,m,d,k) in enumerate(r):
        if not a0<=a<=z0: continue
        nb=[lv[j] for j in range(max(0,i-4),min(len(r),i+5)) if j!=i and abs(r[j][0]-a)<8 and abs(r[j][3]-d)<.13]; own=lv[i]-np.median(nb) if len(nb)>1 else 0
        s=slice(int(a*50),int(min(z,a+.8)*50)); rest=db((T[s]-E[p][s]).mean()); over=db(E[p][s].mean())-rest
        if lv[i]>-52 and (('pizz' in k and over>3 and d<.55) or (own>4 and over>-6) or (own>2.5 and over>2 )): out.append((round(own+max(0,over),1),F.bar(a),round(a,2),p,m,d,'^' if '^' in k else '',f'own line +{own:.1f}, over the others {over:+.1f}, level {lv[i]:.0f}'))
# steps of the whole
S=db(np.convolve(T,np.ones(15)/15,'same')); d=S[20:]-S[:-20]; v=np.where(S[20:]>-50,d,0).copy()
for _ in range(40):
    i=int(v.argmax()); 
    if v[i]<7: break
    t=(i+10)/50
    if a0<=t<=z0: print(f'step up {v[i]:.0f} dB at {t:.1f} s bar {F.bar(t)}')
    v[max(0,i-60):i+60]=0
print(len(out))
for o in sorted(out,reverse=True)[:60]: print(*o)
