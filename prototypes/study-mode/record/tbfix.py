"""trombone phrases whose notes wander across the patch's sample switch (velocity 88/89): one layer a phrase (two only for a real crescendo), recorded again in one short file"""
import mido,glob,os,json,bisect
P='/home/claude/operahouse/prototypes/study-mode/'; LIM=89; SW=16
def read(sc):
    m=mido.MidiFile(P+f'midi/scenes/{sc}-orchestra.mid'); tem=[];k=0
    for e in m.tracks[0]:
        k+=e.time
        if e.type=='set_tempo': tem.append((k,e.tempo))
    ks=[0];ss=[0.];T=500000
    for q,u in tem: ss.append(ss[-1]+(q-ks[-1])*T/1e6/m.ticks_per_beat); ks.append(q); T=u
    def sec(k):
        i=bisect.bisect_right(ks,k)-1; i=min(i,len(ks)-1)
        if i==len(ks)-1: return ss[-1]+(k-ks[-1])*T/1e6/m.ticks_per_beat
        return ss[i]+(ss[i+1]-ss[i])*(k-ks[i])/max(1,ks[i+1]-ks[i])
    for i,t in enumerate(m.tracks[1:],1):
        if 'rombone' not in t.name: continue
        k=0; ev=[]
        for e in t:
            k+=e.time
            if not e.is_meta and e.type!='program_change': ev.append((sec(k),e))
        yield i,t.name,ev
def layers(v):
    c=[lambda x:max(0,x-LIM+1)+ (1 if x>=LIM else 0),lambda x:max(0,LIM-x)]; best=[[c[s](v[0]),[s]] for s in(0,1)]
    for x in v[1:]: best=[min(([best[r][0]+(SW if r!=s else 0)+c[s](x),best[r][1]+[s]] for r in(0,1)),key=lambda q:q[0]) for s in(0,1)]
    return min(best,key=lambda q:q[0])[1]
out=[mido.MidiTrack() for _ in range(5)]; jobs=[]; cur=[2.]*4; W=[[] for _ in range(4)]
bars=lambda sc:json.load(open(P+f'midi/scenes/{sc}.json'))['barStarts']
for f in sorted(glob.glob(P+'midi/scenes/*-orchestra.mid')):
    sc=os.path.basename(f)[:-14]; B=bars(sc)
    for i,name,ev in read(sc):
        N=[];on={}
        for t,e in ev:
            if e.type=='note_on' and e.velocity: on[e.note]=(t,e.velocity)
            elif e.type in('note_off','note_on') and e.note in on: a,v=on.pop(e.note); N.append([a,t,e.note,v])
        N.sort(); ph=[]
        for x in N:
            if ph and x[0]-max(y[1] for y in ph[-1])<1.2: ph[-1].append(x)
            else: ph.append([x])
        for q in ph:
            L=layers([x[3] for x in q]); new=[max(91,x[3]) if l else min(86,x[3]) for x,l in zip(q,L)]
            if not any((x[3]>=LIM)!=bool(l) for x,l in zip(q,L)): continue
            a,z=q[0][0],max(x[1] for x in q); bar=bisect.bisect_right(B,a)
            if sc=='act1-p056' and 'tage' not in name and B[109]<z and a<B[127]: print('left alone: walk, bar',bar,name); continue
            if sc=='act1-p056' and 'tage' in name and B[109]<z and a<B[127]: print('left alone: walk, bar',bar,name); continue
            if sc=='act1-p008' and a<20: continue
            s=min(range(4),key=lambda s:cur[s]); o=cur[s]-a; jobs.append(dict(scene=sc,track=i,name=name,slot=s,start=a,end=z,at=cur[s],bar=bar,notes=len(q),moved=sum((x[3]>=LIM)!=bool(l) for x,l in zip(q,L))))
            V={(round(x[0],4),x[2]):v for x,v in zip(q,new)}; cc={}
            for t,e in ev:
                if t<a-.02 and e.type in('control_change','pitchwheel'): cc[(e.type,getattr(e,'control',0))]=e
            W[s]+=[(cur[s]-.3,0,e) for e in cc.values()]
            for t,e in ev:
                if a-.02<=t<=z+.02:
                    if e.type=='note_on' and e.velocity: e=e.copy(velocity=V[(round(t,4),e.note)])
                    W[s].append((t+o,1,e))
            cur[s]+=z-a+4.
tr=[mido.MidiTrack() for _ in range(5)]; tr[0]+=[mido.MetaMessage('track_name',name='trombones again'),mido.MetaMessage('time_signature',numerator=4,denominator=4),mido.MetaMessage('set_tempo',tempo=500000)]
for s in range(4):
    tr[s+1]+=[mido.MetaMessage('track_name',name=f'Trombones again {s+1}'),mido.Message('program_change',channel=s,program=40)]; p=0
    for t,_,e in sorted(W[s],key=lambda x:(x[0],x[1])): k=max(p,round(t*1920)); tr[s+1].append(e.copy(time=k-p,channel=s)); p=k
m=mido.MidiFile(ticks_per_beat=960); m.tracks+=tr; m.save('/mnt/project-files/study-mode/trombones-again.mid'); json.dump(jobs,open(P+'record/trombones-again.json','w'),indent=0)
import collections; print(collections.Counter(j['scene'] for j in jobs),sum(j['moved'] for j in jobs),'notes moved','seconds',cur)
