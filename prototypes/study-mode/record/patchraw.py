"""How loud each pitch of each Logic patch really comes out (ear-weighted, CC11 taken out), from the raw lines of several scenes -> /tmp/a/patchraw.json"""
import sys,glob,os,re,json,subprocess,mido,bisect,numpy as np,collections
from concurrent.futures import ProcessPoolExecutor
P='/home/claude/operahouse/prototypes/study-mode/'; SR=16000
def times(m):
    tem=[];k=0
    for e in m.tracks[0]:
        k+=e.time
        if e.type=='set_tempo': tem.append((k,e.tempo))
    ks=[0];ss=[0.];T=500000
    for q,u in tem: ss.append(ss[-1]+(q-ks[-1])*T/1e6/m.ticks_per_beat); ks.append(q); T=u
    return lambda k: float(np.interp(k,ks,ss)) if k<=ks[-1] else ss[-1]+(k-ks[-1])*T/1e6/m.ticks_per_beat
def one(a):
    sc,kind,i,f=a; m=mido.MidiFile(P+f'midi/scenes/{sc}-{kind}.mid'); sec=times(m); x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    N=2**18; y=np.zeros(len(x)+N,np.float32); fr=np.fft.rfftfreq(N,1/SR); W=(fr**2/(fr**2+150**2))*(1+.9*(fr/2000)**2/(1+(fr/2000)**2))
    for s in range(0,len(x),N-2048): c=x[s:s+N-2048]; y[s:s+N]+=np.fft.irfft(np.fft.rfft(c,N)*W,N)[:len(y)-s]
    e=(y[:len(y)//160*160]**2).reshape(-1,160).mean(1); k=0;on={};cc=[];out=[];pitched=True; C=[]
    for ev in m.tracks[i]:
        k+=ev.time
        if ev.type=='control_change' and ev.control==11: C.append((sec(k),ev.value))
        elif ev.type=='note_on' and ev.velocity: on[ev.note]=(sec(k),ev.velocity)
        elif ev.type in('note_off','note_on') and ev.note in on: a0,v=on.pop(ev.note); out.append((a0,sec(k),ev.note,v))
    out.sort(); ct=[c[0] for c in C] or [0]; cv=[c[1] for c in C] or [100]; r=[]
    for q,(a0,z,n,v) in enumerate(out):
        if z-a0<.28: continue
        if any(o is not out[q] and o[0]<z-.12 and o[1]>a0+.12 for o in out[max(0,q-6):q+7]): continue        # alone
        s=e[int((a0+.12)*100):int(min(z-.03,a0+1.2)*100)]
        if len(s)<10: continue
        t=np.linspace(a0+.12,min(z-.03,a0+1.2),8); c=np.interp(t,ct,cv); r.append((n,v,round(float(10*np.log10(np.percentile(s,70)+1e-12)-40*np.log10(max(c.max(),15)/100)),1),round(z-a0,2)))
    return re.sub(r'^\d+|\.flac$','',os.path.basename(f)),kind,sc,r
if __name__=='__main__':
    J=[]
    for sc in sys.argv[1:]:
        for kind,d in(('orchestra','lines'),('strings','strings')):
            for f in sorted(glob.glob(f'/tmp/a/rec/{sc}/{d}/*.flac')): J.append((sc,kind,int(os.path.basename(f)[:2]),f))
    D=collections.defaultdict(list)
    with ProcessPoolExecutor(2) as p:
        for n,kind,sc,r in p.map(one,J): D[n]+=r
    json.dump(D,open('/tmp/a/patchraw.json','w')); print({k:len(v) for k,v in D.items()})
