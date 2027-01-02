import mido,sys,glob,subprocess,numpy as np,re
n=sys.argv[1]; m=mido.MidiFile(f'/mnt/project-files/study-mode/scenes/{n}-orchestra.mid')
tm=[];tk=0
for x in m.tracks[0]:
    tk+=x.time
    if x.type=='set_tempo': tm.append((tk,x.tempo))
import bisect
K=[a for a,_ in tm];S=[0]
for i in range(1,len(tm)): S.append(S[-1]+(tm[i][0]-tm[i-1][0])*tm[i-1][1]/1e6/m.ticks_per_beat)
def sec(k):
    i=max(0,bisect.bisect_right(K,k)-1); return S[i]+(k-K[i])*tm[i][1]/1e6/m.ticks_per_beat
for want in sys.argv[2:]:
    i=int(want); tr=m.tracks[i]; f=glob.glob(f'/tmp/a/rec/{n}/lines/{i:02d}*.flac')[0]
    tk=0;on=[];off=[]
    for x in tr:
        tk+=x.time
        if x.type=='note_on' and x.velocity: on.append(sec(tk))
        elif x.type in('note_on','note_off'): off.append(sec(tk))
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,'f4')
    h=40; e=np.sqrt(np.convolve(a**2,np.ones(h)/h)[::h]+1e-12); ef=200
    R=[]
    for t in on:
        # notes after a gap
        if any(t-1.2<o<t-.01 for o in on) or any(t-1.0<o<t+.01 for o in off): continue
        k=int(t*ef); w=e[max(0,k-200):k+200]; 
        if len(w)<400: continue
        base=w[:80].mean(); pk=w.max()
        if pk<8*base or pk<1e-3: continue
        R.append((round(t,1),round((np.argmax(w>pk*.15)-200)/ef*1000)))
    print(n,tr.name,'offsets ms:',R[:3],'...',R[len(R)//2-1:len(R)//2+1],'...',R[-5:])
