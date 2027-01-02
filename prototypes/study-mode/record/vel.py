"""python3 vel.py SCENE : for each brass note of tb/tp: velocity, CC11 and brightness of the raw Logic line -> where the patch changes sample"""
import sys,glob,subprocess,numpy as np,mido,json
P='/home/claude/operahouse/prototypes/study-mode/'; sc=sys.argv[1]; fam=sys.argv[2]
m=mido.MidiFile(P+f'midi/scenes/{sc}-orchestra.mid'); SR=24000; out=[]
tem=[];k=0
for e in m.tracks[0]:
    k+=e.time
    if e.type=='set_tempo': tem.append((k,e.tempo))
ks=[0];ss=[0.];T=500000
for q,u in tem: ss.append(ss[-1]+(q-ks[-1])*T/1e6/m.ticks_per_beat); ks.append(q); T=u
sec=lambda k: float(np.interp(k,ks,ss)) if k<=ks[-1] else ss[-1]+(k-ks[-1])*T/1e6/m.ticks_per_beat
for i,t in enumerate(m.tracks[1:],1):
    if not t.name.startswith(fam): continue
    f=glob.glob(f'/tmp/a/rec/{sc}/lines/{i:02d}[!0-9]*')[0]; x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    k=0;on={};cc=100;last=-9
    for e in t:
        k+=e.time
        if e.type=='control_change' and e.control==11: cc=e.value
        if e.type=='note_on' and e.velocity: on[e.note]=(sec(k),e.velocity,cc,sec(k)-last)
        elif e.type in('note_off','note_on') and e.note in on:
            a,v,c,g=on.pop(e.note); z=sec(k); last=z
            if z-a<.2: continue
            s=x[int((a+(z-a)*.45)*SR):][:2048]
            if len(s)<2048: continue
            s=s*np.hanning(2048); F=abs(np.fft.rfft(s))**2; fr=np.fft.rfftfreq(2048,1/SR); f0=440*2**((e.note-69)/12)
            hi=10*np.log10(F[(fr>6.5*f0)&(fr<10000)].sum()/F[fr<6.5*f0].sum()+1e-9); out.append((v,c,e.note,round(z-a,2),round(g,2),round(hi,1),round(a,2),t.name,round(10*np.log10((s**2).mean()+1e-12)),F.bar if False else 0))
if __name__=='__main__':
    import collections
    d=collections.defaultdict(list)
    for o in out: d[o[0]//4*4].append(o[5])
    for v in sorted(d): print(v,len(d[v]),'bright %.0f (%.0f..%.0f)'%(np.median(d[v]),np.percentile(d[v],15),np.percentile(d[v],85)))
    for o in out[:10]: print(o)
