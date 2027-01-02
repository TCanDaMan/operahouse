import sys,glob,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
def job(f):
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32); h=80; n=len(y)//h
    e=10*np.log10((y[:n*h].reshape(n,h).astype(float)**2).mean(1)+1e-12); hit=[]
    # 5 ms frames: a hole of 20-100 ms, 30 dB below both the 40 ms before and after
    k=8; pre=np.array([e[i-k:i].mean() if i>=k else -120 for i in range(n)])
    for L in range(4,22,2):
        i=np.arange(k,n-L-k); post=np.lib.stride_tricks.sliding_window_view(e,k).mean(1)[i+L]; inside=np.lib.stride_tricks.sliding_window_view(e,L).max(1)[i]
        for j in i[(pre[i]>-60)&(post>-60)&(inside<np.minimum(pre[i],post)-30)]: hit.append(round(j*.005,2))
    return f.split('/')[-1],hit[:3],len(hit)
F=sorted(glob.glob(sys.argv[1]+'/lines/*'))+sorted(glob.glob(sys.argv[1]+'/strings/*'))
with ThreadPoolExecutor(4) as e: R=list(e.map(job,F))
print(len(R),'files;',[r for r in R if r[2]])
