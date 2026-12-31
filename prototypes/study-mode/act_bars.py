"""Joins the stretches of an act: counts bars, checks that the printed pages follow without a gap and that notes tied over a join are there before it.
python3 act_bars.py   writes score/voices/act2-bars.json and act3-bars.json"""
import glob,json,os
from stretch import load,midi
H=os.path.dirname(os.path.abspath(__file__))+'/score/voices/'; END={2:(94,201),3:(202,261)}
for a,(p0,p1) in END.items():
    n=0; out=[]; page=p0; gaps=[]; old=None
    for f in sorted(glob.glob(f'{H}act{a}-p*.txt')):
        if 'reread' in f: continue
        o=load(f); S=o['S']; k=S[-1][3]-S[0][2]+1; name=os.path.basename(f)[:-4]
        if S[0][0]!=page: gaps.append(f'pages {page}-{S[0][0]-1} missing before {name}'); old=None
        sound={midi(x) for p in o['P'] if p.b==S[-1][3] for q,d,ns in p.notes() if q+d==o['size'](p.b) for x,_ in ns}
        if old is not None:
            t={x for p in o['P'] if p.b==S[0][2] and p.q==0 for q,d,ns in p.notes() if q==0 for x,ti in ns if ti}
            for x in t:
                if midi(x) not in old: gaps.append(f'{name}: {x} is tied over the join but does not sound at the end of the stretch before')
        old=sound; out.append(dict(name=name,page=S[0][0],add=n,bars=k,act=[n+1,n+k])); n+=k; page=S[-1][0]+1
    if page!=p1+1: gaps.append(f'pages {page}-{p1} missing at the end')
    json.dump(dict(about='Act-long bar number = bar in the stretch + add.',total=n,gaps=gaps,stretches=out),open(f'{H}act{a}-bars.json','w'),indent=1)
    print(a,n,gaps)
