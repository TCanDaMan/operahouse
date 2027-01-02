"""auditions: one passage a role, several instruments, all in one short Logic file (seconds kept in roles.json)"""
import sys,json,mido,bisect,subprocess,re
S='/home/claude/operahouse/prototypes/study-mode/'; V='/tmp/a/solo/prototypes/study-mode/score/voices/'
R=[('kun','act2-p163',40,66),('amf','act1-p068',46,70),('kli','act2-p094',104,129),('tit','act1-p068',12,24),('par','act3-p251',11,41)]
T=mido.MidiFile(ticks_per_beat=960); head=mido.MidiTrack(); head+=[mido.MetaMessage('track_name',name='roles'),mido.MetaMessage('time_signature',numerator=4,denominator=4),mido.MetaMessage('set_tempo',tempo=500000)]; T.tracks.append(head); info=[]; off=2.
for w,sc,a,z in R:
    subprocess.run([sys.executable,'solo.py',sc,V+sc+'.txt','/tmp/a/role.mid',str(z),w],cwd=S,check=True)
    m=mido.MidiFile('/tmp/a/role.mid'); B=json.load(open(S+f'midi/scenes/{sc}.json'))['barStarts']; s0,s1=B[a-1],B[z]; t=0; ev=[]; ks=[(0,0.,500000)]; k=0
    for e in m.tracks[0]:
        k+=e.time
        if e.type=='set_tempo': q=ks[-1]; ks.append((k,q[1]+(k-q[0])*q[2]/1e6/m.ticks_per_beat,e.tempo))
    K=[q[0] for q in ks]; sec=lambda k:(lambda q:q[1]+(k-q[0])*q[2]/1e6/m.ticks_per_beat)(ks[bisect.bisect_right(K,k)-1]); k=0; notes=[]
    for e in m.tracks[1]:
        k+=e.time; x=sec(k)
        if e.is_meta or e.type=='program_change': continue
        if s0-.3<=x<=s1+.3: ev.append((x-s0+off,e)); notes+= [e.note] if e.type=='note_on' and e.velocity else []
    print(w,round(s0),round(s1),len(notes),min(notes),max(notes)); info.append(dict(role=w,scene=sc,bars=[a,z],start=s0,end=s1,at=off)); tr=(ev,w); R[R.index((w,sc,a,z))]=(w,sc,a,z,ev); off+=s1-s0+6
json.dump(info,open('/tmp/a/roles.json','w'))
# four tracks: every role on each, so four instruments can be set per pass
for c in range(10):
    t=mido.MidiTrack(); t+=[mido.MetaMessage('track_name',name=f'roles {c+1}'),mido.Message('program_change',channel=c,program=40)]; p=0; on=[]
    for q in R:
        for x,e in q[4]:
            k=max(p,round(x*1920)); t.append(e.copy(channel=c,time=k-p)); p=k
    T.tracks.append(t)
T.save('/mnt/project-files/study-mode/roles.mid'); print(round(off))
