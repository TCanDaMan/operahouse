import mido,glob,os
P='/home/claude/operahouse/prototypes/study-mode/midi/'; tot=0
for f in sorted(glob.glob(P+'scenes/*-orchestra.mid')):
    m=mido.MidiFile(f); n=fl=ph=0; ex=[]
    for t in m.tracks[1:]:
        if 'rombone' not in t.name: continue
        k=0; N=[]; on={}
        for e in t:
            k+=e.time
            if e.type=='note_on' and e.velocity: on[e.note]=(k,e.velocity)
            elif e.type in('note_off','note_on') and e.note in on: a,v=on.pop(e.note); N.append((a,k,v,e.note))
        N.sort(); p=[]
        for x in N:
            if p and p[-1] and x[0]-p[-1][-1][1]<960: p[-1].append(x)
            else: p.append([x])
        for q in p:
            b=sum(x[2]>=89 for x in q); mn=min(b,len(q)-b); n+=len(q); fl+=mn; ph+=mn>0
    tot+=fl; print(os.path.basename(f)[:-14],'notes',n,'in the other layer',fl,'phrases',ph)
print(tot)
