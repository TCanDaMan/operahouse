import json,glob,subprocess,os,collections,numpy as np
SR=48000; P='/home/claude/operahouse/prototypes/study-mode/record/trombones-again.json'; J=json.load(open(P))
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
N=[rd(f'/tmp/a/tb/0{s+1}Trombones.flac') for s in range(4)]; G=collections.defaultdict(list)
for j in J: G[j['scene'],j['track']].append(j)
db=lambda y:10*np.log10((y**2).mean()+1e-10)
for (sc,t),js in sorted(G.items()):
    d=f'/tmp/a/rec/{sc}/lines'; f=glob.glob(f'{d}/{t:02d}[!0-9]*')[0]; keep=f'/tmp/a/rec/{sc}/lines-first'; os.makedirs(keep,exist_ok=True); b=keep+'/'+os.path.basename(f)
    if not os.path.exists(b): os.rename(f,b) if not os.path.islink(d) and not os.path.islink(f) else subprocess.run(['cp','-L',f,b])
    y=rd(b); o=[]
    for j in js:
        a=j['start']-.12; z=j['end']+1.; n=int((z-a)*SR); i=int(a*SR); k=int((j['at']-.12)*SR); new=N[j['slot']][k:k+n]; new=np.pad(new,((0,n-len(new)),(0,0))); old=y[i:i+n]; n=len(old); new=new[:n]
        w=np.ones(n,np.float32); e=int(.04*SR); w[:e]=np.linspace(0,1,e); q=int(.25*SR); w[-q:]=np.linspace(1,0,q); o.append(f"{j['bar']}:{db(old):.0f}>{db(new):.0f}"); y[i:i+n]=old*(1-w)[:,None]+new*w[:,None]
    if os.path.islink(f): os.unlink(f)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-sample_fmt','s32','-bits_per_raw_sample','24',f],input=y.tobytes(),check=True); print(sc,t,' '.join(o),flush=True)
