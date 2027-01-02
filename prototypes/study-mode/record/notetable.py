"""every note of the prelude as it sounds in the mix: python3 notetable.py STEMS out.tsv"""
import sys,os,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
d,out=sys.argv[1],sys.argv[2]; sys.argv=['x']; sys.path.insert(0,'/home/claude/operahouse/prototypes/study-mode')
import mix as M,carry as K,fades as F
SR=12000; names='c c# d eb e f f# g ab a bb b'.split()
def env(f):
    w=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32); h=SR//100; n=len(w)//h
    return w[:n*h].reshape(n,h)
ps=[l['id'] for l in K.D['lines'] if os.path.exists(f'{d}/{l["id"]}.m4a')]
with ThreadPoolExecutor(4) as t: W=dict(zip(ps,t.map(lambda p:env(f'{d}/{p}.m4a'),ps)))
n=min(len(x) for x in W.values()); sm=lambda e:10*np.log10(np.convolve(e,np.ones(6)/6,'same')+1e-9)
T=sm((sum(x[:n] for x in W.values())**2).mean(1)); rows=[]
for p in ps:
    L=sm((W[p][:n]**2).mean(1)); g={}
    for a,z,m,x,y,k in K.notes(p):
        q=g.setdefault(round(a,2),[a,z,[],x,y,set()]); q[1]=max(q[1],z); q[2].append(m); q[3]=max(q[3],x); q[4]=max(q[4],y); q[5]|=set(k)
    for a,z,ms,x,y,k in sorted(g.values()):
        i,j=int(a*100),min(n-1,int(z*100)); 
        if j<=i: continue
        b=F.bar(a); seg=L[i:j]; s=seg[:min(len(seg),35)].max(); e=seg[-min(len(seg),15):].mean(); mid=np.median(seg)
        rows.append([p,b,f'{a-M.at(b):.2f}',f'{z-a:.2f}','+'.join(names[m%12]+str(m//12-1) for m in sorted(set(ms))),f'{x:.2f}',f'{y:.2f}',','.join(sorted(k)) or '-',f'{s:.0f}',f'{mid:.0f}',f'{e:.0f}',f'{np.median(T[i:j]):.0f}'])
open(out,'w').write('player\tbar\tsec_in_bar\tseconds\tpitches\tmark_start\tmark_end\tsigns\tstart_dB\tmiddle_dB\tend_dB\twhole_orchestra_dB\n'+'\n'.join('\t'.join(map(str,r)) for r in rows)+'\n'); print(len(rows))
