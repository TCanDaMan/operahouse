import mido,sys,glob,subprocess,os
def L(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
for n in sys.argv[1:]:
    p=f'/mnt/project-files/study-mode/scenes/{n}-orchestra.mid'
    if not os.path.exists(p):
        p=(glob.glob(f'/tmp/a/w22/prototypes/study-mode/**/{n}-orchestra.mid',recursive=True)or[None])[0]
    m=mido.MidiFile(p)
    d=f'/tmp/a/rec/{n}/lines'
    fs=sorted(glob.glob(d+'/*.flac')); mx=max(map(L,fs)) if fs else None
    ts=[];tk=0
    for x in m.tracks[0]:
        tk+=x.time
        if x.type in('time_signature',): ts.append((tk,f'{x.numerator}/{x.denominator}'))
    print(n,'midi end',round(m.length,2),'longest file',mx and round(mx,2),'end tick',tk, 'maxtick',max(sum(x.time for x in t) for t in m.tracks), 'last ts',ts[-3:],m.ticks_per_beat)
