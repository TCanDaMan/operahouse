"""Chord names for all of Parsifal, by computer: python3 opera.py STUDY_DATA_DIR > opera.json   {act: {bars, chords:[[bar, beat, name, sure]]}}; bars count through the act"""
import json,pathlib,sys
from name import segments
from chord import *
D=pathlib.Path(sys.argv[1]);SC=pathlib.Path(__file__).resolve().parent.parent/'design/surface/acts'
def stretch(f):
    if f=='prelude':
        d=json.load(open(D/'parsifal-prelude.json'));bars=[b for b in d['bars'] if b['bar']<=110];return [b['time'] for b in bars],[(n['bar'],n['beat'],n['len'],n['midi'],n['pitch'][:-1],l['id']) for l in d['lines'] for n in l['notes'] if n['bar']<=110]
    v=json.load(open(D/('parsifal-grail-voices.json' if f=='grail' else f'parsifal-{f}.json')));o=json.load(open(D/('orchestra-grail-nehmet-hin.json' if f=='grail' else f'orchestra-{f}.json')))
    acc=lambda a:'#'*a if a>0 else 'b'*-a
    N=[(n['bar'],n['beat'],n['len'],n['midi'],n['sound'][0].upper()+acc(n['sound'][1]),n['part']) for n in o['notes'] if n['part'] not in('drum','thunder')]
    for l in v['lines']:
        if l['id'].startswith('piano') or l['id'] in('bells','thunder') :continue
        N+=[(n['bar'],n['beat'],n['len'],n['midi'],n['pitch'].rstrip('0123456789-'),l['id']) for n in l['notes']]
    return [b['time'] for b in v['bars']],N
def act(a):
    times,N=[],[]
    for s in json.load(open(SC/f'{a}.json'))['scenes']:
        for f in s['from']:
            t,n=stretch(f);k=len(times);n=[x for x in n if x[0]<=len(t)];times+=t;N+=[(x[0]+k,)+x[1:] for x in n]
    st=[0.]
    for t in times:st.append(st[-1]+t[0]*4/t[1])
    return times,st,[(st[b-1]+q,st[b-1]+q+l,m,p) for b,q,l,m,p,_ in N if m and l>0],N
if __name__=='__main__':
    import bisect;out={}
    for a in('act1','act2','act3'):
        times,st,E,_=act(a);E.sort();bars=[(st[i],st[i+1]-st[i]) for i in range(len(times))];S=[]
        # a scene at a time would lose the joins, so the act is cut into runs of 60 bars only for the spelling search
        from name import run,CH,KIND,spell;import name
        starts=[e[0] for e in E];full=name.spell
        name.spell=lambda _,x,z,r,k:full(E[bisect.bisect_left(starts,x-12):bisect.bisect_left(starts,z)],x,z,r,k)
        for x,z,c,sure in segments(E,bars):
            b=bisect.bisect_right(st,x+1e-6);S.append([b,round(x-st[b-1]+1,2),c,sure])
        name.spell=full;out[a]={'bars':len(times),'chords':S};print(a,len(times),'bars',len(S),'chords',file=sys.stderr)
    json.dump(out,sys.stdout,separators=(',',':'))
