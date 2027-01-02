"""Bowed strings of many scenes on one timeline, so that Logic records a whole act in one go with one set of instruments.
python3 record/strings_act.py out.mid [prelude] act1-p007 act1-p008 ...      also writes out.json: where each scene starts (seconds) and which track is whose
30 tracks, always the same order: ten Studio lines one note at a time (Monophonic, joined), the same ten for chords (Polyphonic), ten sections.
Time is real time: tempo 120, so one second is half a bar.  Each scene starts on an even second with room before and after it."""
import sys,os,json,mido
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PPQ=960; RATE=2*PPQ
PL=[('vn1','Violins 1'),('vn2','Violins 2'),('va','Violas'),('vc','Cellos'),('cb','Basses')]; LINE=[(p,d) for p,_ in PL for d in('','b')]; NAME=dict(PL)
TRACKS=[(s,p,d) for s in('mono','poly','section') for p,d in LINE]
def clock(m):
    k=0; tem=[]
    for e in m.tracks[0]:
        k+=e.time
        if e.type=='set_tempo': tem.append((k,e.tempo))
    pts=[];s=0;last=0;T=500000
    for a,t in tem: s+=(a-last)*T/1e6/m.ticks_per_beat; pts.append((a,s,t)); last,T=a,t
    import bisect; ks=[p[0] for p in pts]
    def sec(q):
        i=bisect.bisect_right(ks,q)-1
        if i<0: return q*.5/m.ticks_per_beat
        a,s,t=pts[i]; return s+(q-a)*t/1e6/m.ticks_per_beat
    return sec
def events(t,sec):
    k=0; notes=[]; on={}; ctl=[]
    for e in t:
        k+=e.time
        if e.type=='note_on' and e.velocity: on.setdefault(e.note,[]).append((sec(k),e.velocity))
        elif e.type in('note_on','note_off') and on.get(e.note): a,v=on[e.note].pop(0); notes.append([a,max(sec(k),a+.03),e.note,v])
        elif e.type=='control_change' and e.control in(1,11) or e.type=='pitchwheel': ctl.append((sec(k),e))
    return sorted(notes),ctl
def split(notes):
    """notes that really sound together (not the small overlap of a joined line) are a chord"""
    ch=set()
    for i,(a,z,n,v) in enumerate(notes):
        for j in range(i+1,len(notes)):
            b,y,m,_=notes[j]
            if b>=z: break
            lap=min(z,y)-b
            if b-a<.05 or lap>.3 and lap>.35*min(z-a,y-b): ch|={i,j}
    return [x for i,x in enumerate(notes) if i not in ch],[x for i,x in enumerate(notes) if i in ch]
def main(out,names):
    ev={k:[] for k in TRACKS}; info=[]; at=4.; lost=0
    for nm in names:
        if nm=='prelude':
            m=mido.MidiFile(HERE+'/midi/recorded-v3.mid'); src=[(s,m) for s in('studio','section')]
        else: o=f'{HERE}/midi/scenes/{nm}'; src=[('studio',mido.MidiFile(o+'-orchestra.mid')),('section',mido.MidiFile(o+'-strings.mid'))]
        end=0
        for kind,m in src:
            sec=clock(m)
            for t in m.tracks[1:]:
                for p,d in LINE:
                    if t.name!=NAME[p]+(' (divided)' if d else ''): continue
                    notes,ctl=events(t,sec); parts={'mono':split(notes)[0],'poly':split(notes)[1]} if kind=='studio' else {'section':notes}
                    for s,ns in parts.items():
                        e=ev[s,p,d]; last={}
                        for x,c in ctl:
                            key=c.type+str(getattr(c,'control','')); val=getattr(c,'value',getattr(c,'pitch',0))
                            if last.get(key)==val: continue
                            last[key]=val; e.append((at+x,1,c.copy(time=0,channel=0)))
                        for a,z,n,v in ns: e+=[(at+a,2,mido.Message('note_on',note=n,velocity=v)),(at+z,0,mido.Message('note_off',note=n))]; end=max(end,z)
        info.append(dict(scene=nm,start=at,length=round(end,2))); at+=int((end+9)//2*2+2)
    f=mido.MidiFile(type=1,ticks_per_beat=PPQ); h=mido.MidiTrack(); h.append(mido.MetaMessage('set_tempo',tempo=500000)); h.append(mido.MetaMessage('time_signature',numerator=4,denominator=4)); f.tracks.append(h); tr=[]
    for i,(s,p,d) in enumerate(TRACKS):
        t=mido.MidiTrack(); lab=f'{i+1:02d} {s} {p}{d}'; t.append(mido.MetaMessage('track_name',name=lab)); t.append(mido.Message('program_change',program=40)); now=0
        e=[(0,1,mido.Message('control_change',control=11,value=100)),(0,1,mido.Message('control_change',control=1,value=60 if s!='section' else 0))]+ev[s,p,d]+[(at,1,mido.Message('control_change',control=11,value=101))]
        for x,_,c in sorted(e,key=lambda q:(round(q[0]*RATE),q[1])): k=round(x*RATE); t.append(c.copy(time=k-now)); now=k
        f.tracks.append(t); tr.append(dict(track=i+1,kind=s,part=p,div=d,notes=sum(c.type=='note_on' for _,_,c in e)))
    f.save(out); json.dump(dict(scenes=info,end=at,tracks=tr),open(out[:-4]+'.json','w'),indent=1); print(out,f'{at/60:.1f} min',[(x['scene'],x['start']) for x in info]); print([(x['track'],x['kind'],x['part']+x['div'],x['notes']) for x in tr])
if __name__=='__main__': main(sys.argv[1],sys.argv[2:])
