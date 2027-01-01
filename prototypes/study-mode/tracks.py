"""what to set in Logic for every scene, track by track -> midi/scenes/TRACKS.md"""
import json,glob,mido
out=['# Tracks, patches and the Monophonic switch, scene by scene','Made by tracks.py. "mono" = Studio Strings track without a chord: Monophonic ON. Tracks with the same patch in a row are given as a range.']
for f in sorted(glob.glob('midi/scenes/*.json')):
    s=f[12:-5]; j=json.load(open(f))
    for kind in('orchestra','strings'):
        m=mido.MidiFile(f'midi/scenes/{s}-{kind}.mid'); tr=[t for t in m.tracks if any(x.type=='note_on' for x in t)]; rows=j[kind]; assert len(tr)==len(rows),(s,kind,len(tr),len(rows)); g=[]; mono=[]
        for r,t in zip(rows,tr):
            now=0; on=set(); chord=0; q={}
            for x in t:
                now+=x.time
                if x.type=='note_on' and x.velocity: q.setdefault(now,set()).add(x.note)
            if all(len(v)==1 for v in q.values()): mono.append(r['track'])
            if g and g[-1][2]==r['patch']: g[-1][1]=r['track']
            else: g.append([r['track'],r['track'],r['patch']])
        out+=['',f'## {s}, {kind}: {len(rows)} tracks, {round(j["seconds"]/60,1)} min',', '.join(f'{a}-{b} {p}' if a!=b else f'{a} {p}' for a,b,p in g)]
        if kind=='orchestra': out.append('mono: '+', '.join(str(r['track']) for r in rows if r['track'] in mono and 'Studio' in (r['patch'] or '')))
open('midi/scenes/TRACKS.md','w').write('\n'.join(out)+'\n')
