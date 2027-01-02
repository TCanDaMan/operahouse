"""the strings of the prelude's opening for a trial in Logic: bars 1 to 13, Studio Strings tracks then section tracks.  python3 record/opening.py out.mid [lastbar]"""
import sys,mido; sys.path.insert(0,'.')
import polish as Z
from mix import at
END=at(int(sys.argv[2]) if len(sys.argv)>2 else 14)-.05
m=mido.MidiFile('midi/recorded-v3.mid'); tem=[];k=0
for e in m.tracks[0]:
    k+=e.time
    if e.type=='set_tempo': tem.append((k,e.tempo))
def sec(q):
    s=0;last=0;T=500000
    for a,t in tem:
        if a>=q: break
        s+=(a-last)*T/1e6/m.ticks_per_beat; last=a; T=t
    return s+(q-last)*T/1e6/m.ticks_per_beat
def cut(t,name):
    o=mido.MidiTrack(); k=0; now=0; on=set(); n=0
    o.append(mido.MetaMessage('track_name',name=name)); ch=next((e.channel for e in t if not e.is_meta),0); o.append(mido.Message('program_change',program=40,channel=ch))
    for e in t:
        k+=e.time
        if e.is_meta and e.type!='set_tempo' and e.type!='time_signature' or e.type=='program_change': continue
        late=sec(k)>=END
        if e.type=='note_on' and e.velocity:
            if late: continue
            on.add(e.note); n+=1
        elif e.type in('note_off','note_on'):
            if e.note not in on: continue
            on.discard(e.note)
        elif late and not e.is_meta: continue
        elif late: continue
        o.append(e.copy(time=k-now)); now=k
    return o,n
out=mido.MidiFile(type=1,ticks_per_beat=m.ticks_per_beat); out.tracks.append(cut(m.tracks[0],'opening')[0])
T=[27,28,30,31,33,36]
for r in('studio','section'):
    for i in T: o,n=cut(m.tracks[i],f'{r} {m.tracks[i].name}'); out.tracks.append(o); print(len(out.tracks)-1,o.name,n,{e.control for e in o if e.type=='control_change'},[e.value for e in o if e.type=='control_change' and e.control==1][:12])
out.save(sys.argv[1]); print(out.length,sys.argv[1])
