"""prelude.txt and the scenes of SCENES (read by hand), opera.json (by computer), facts.txt and Neon's texts -> ../design/surface/chords-data.js
python3 opera.py STUDY_DATA > opera.json; python3 build.py opera.json parsifal-prelude.json"""
import json,pathlib,re,sys
from chord import *;from table import table
H=pathlib.Path(__file__).resolve().parent;
SCENES=[('act1',111,283,'forest.txt','facts-forest.txt','forest'),('act1',1072,184,'walk.txt','facts-walk.txt','walk')] # act, its first bar there, how many bars, chords, facts, the name in neon-output-NAME.json and fixes-NAME.json
ROM={'i':0,'ii':1,'iii':2,'iv':3,'v':4,'vi':5,'vii':6}
SCALE={'M':[0,2,4,5,7,9,11],'m':[0,2,3,5,7,8,11]} # the seventh step is the raised one, as in viio7
def root(num,key):
    """the half tone a numeral stands on, in a key"""
    num=re.sub(r'6/4|6(?=~|$)','',num.rstrip('~'));m='m' if key[0].islower() else 'M';b=pc(key[0].upper()+key[1:])
    if '/' in num:num,to=num.split('/');b=(root(to,key))%12;m='m' if re.match('[iv]+',to) else 'M'
    a,n=re.match(r'(b|#)?([ivIV]+)',num).groups();return (b+SCALE[m][ROM[n.lower()]]+{'b':-1,'#':1,None:0}[a])%12
def big(num):n=re.match(r'[b#]?([ivIV]+)',num)[1];return n.isupper()
def right(keys,ch):
    """every numeral must stand on the root of its chord, capital for major"""
    for b,t,c,r in ch:
        if c in '-.':continue
        k=next(k for x,y,k in reversed(keys) if (x,y)<=(b,t));R,kd,_=read(c)
        if k=='-':continue
        assert root(r,k)==pc(R),(b,t,c,r,k,root(r,k),pc(R));assert big(r)==(kd in('','7','maj7','+','7sus4')),(b,t,c,r)
keys,ch=table();right(keys,ch)
if __name__=='__main__':
    o=json.load(open(sys.argv[1]));load=lambda f:json.loads((H/f).read_text()) if (H/f).exists() else {}
    N,X=load('neon-output.json'),load('fixes.json')
    def text(kind,k,plain,N=N,X=X):
        t=X.get(kind,{}).get(k) or N.get(kind,{}).get(k) or plain;t=t.replace("'",'’');return re.sub(r'"([^"]*)"',r'“\1”',t)
    F=[l.rstrip('\n') for l in open(H/'facts.txt') if l[0]!='#'];say={};pas=[]
    for l in F:
        if l[0]=='P':b,t,_,f=l[2:].split('|');pas.append([int(b),t,text('passages',b,f)])
        else:b,f=l[2:].split('|');say[b]=text('chords',b,f)
    d=json.load(open(sys.argv[2]));B={b['bar']:b for b in d['bars']};n=lambda x:int(x) if x==int(x) else x
    # where nothing sounds for a beat or more, the chord ends
    E=sorted((B[q['bar']]['start']+q['beat'],B[q['bar']]['start']+q['beat']+q['len']) for l in d['lines'] for q in l['notes']);rests=[];e=0
    for a,z in E:
        if a-e>=.99 and e:rests.append((e,a))
        e=max(e,z)
    out=[[b,n(t),c,r] for b,t,c,r in ch]
    def place(q):b=max(k for k in B if B[k]['start']<=q+1e-6);return b,round(q-B[b]['start']+1,2)
    for a,z in rests:
        out.sort(key=lambda c:(c[0],c[1]))
        pa,pz=place(a),place(z);old=[c for c in out if (c[0],c[1])<pz];last=[c for c in out if (c[0],c[1])<=pa][-1]
        out=[c for c in out if not pa<=(c[0],c[1])<pz]+[[pa[0],n(pa[1]),'.','']]
        if not any((c[0],c[1])==pz for c in out):out.append([pz[0],n(pz[1])]+old[-1][2:] if old[-1][2]!='.' else [pz[0],n(pz[1])]+last[2:])
    out.sort(key=lambda c:(c[0],c[1]));used=set()
    for c in out:
        k=f'{c[0]}.{c[1]}' if isinstance(c[1],float) else f'{c[0]}.{c[1]}'
        if k in say:c.append(say[k]);used.add(k)
    assert used==set(say),set(say)-used
    hand=dict(keys=[[b,n(t),k] for b,t,k in keys],chords=out,says=pas);auto={};scenes={};mine={}
    for act,first,bars,f,facts,name in SCENES:
        k2,c2=table(H/f);right(k2,c2);N2,X2=load(f'neon-output-{name}.json'),load(f'fixes-{name}.json');says,say={},{}
        for l in open(H/facts):
            l=l.rstrip('\n')
            if l[0]=='P':b,t,_,x=l[2:].split('|');says[int(b)]=[int(b)+first-1,t,text('passages',b,x,N2,X2)]
            elif l[0]=='C':b,x=l[2:].split('|');say[b]=text('chords',b,x,N2,X2)
        L=[]
        for b,t,c,r in c2:
            e=[b+first-1,n(t),c,r];k=f'{b}.{n(t)}'
            if k in say:e.append(say.pop(k))
            L.append(e)
        assert not say,say
        scenes.setdefault(act,[]).append(dict(a=first,z=first+bars-1,keys=[[b+first-1,n(t),k] for b,t,k in k2],chords=L,says=list(says.values())));mine.setdefault(act,[]).append((first,first+bars-1))

    for a in o:
        L=[];p=None
        for i,(b,t,c,s) in enumerate(o[a]['chords']):
            c=c if c in '-.' or s>=.75 else '-'
            if a=='act1' and b<=110:continue
            if any(x<=b<=y for x,y in mine.get(a,[])):p=None;continue
            if c!=p:L.append(f'{b}:{n(t)}:{c}')
            p=c
        auto[a]=' '.join(L)
    (H/'../design/surface/chords-data.js').write_text('/* The chords of Parsifal. Made by prototypes/theory/build.py. hand: the prelude, read by hand; scenes: other scenes read by hand, from bar a to bar z of their act: keys [bar, beat, key], chords [bar, beat, chord, its numeral, what to say about it], says [bar, title, text]. auto: named by computer from the notes, bar:beat:chord.\n   Beats are quarter notes from 1. - no full chord, . silence. h7 half-diminished, o7 diminished seventh, small letters: minor keys, key -: no settled key, ~ a chord in passing */\nconst CHORDS='+json.dumps(dict(hand=hand,scenes=scenes,auto=auto),ensure_ascii=False,separators=(',',':'))+'\n')
    print(len(out),'by hand,',{a:[len(x['chords']) for x in v] for a,v in scenes.items()},'in scenes,',{a:len(v.split()) for a,v in auto.items()},'by computer; rests',[place(a) for a,z in rests])
