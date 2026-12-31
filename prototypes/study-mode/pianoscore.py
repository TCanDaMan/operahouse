"""score/piano/rubinstein.txt -> midi/passages/parsifal-*-piano.mid.  python3 pianoscore.py  (same bars and tempo as perform.py)"""
import re, math, random, os, mido, build as B, perform as P
PC=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def midi(s): m=re.match(r'([A-G])(#|b)?(\d)$',s); return 12*(int(m[3])+1)+PC[m[1]]+{'#':1,'b':-1,None:0}[m[2]]
def load():
    out=[]
    for l in open(B.HERE+'/score/piano/rubinstein.txt'):
        l=l.split('#')[0] if l.startswith('#') else l
        if not l.strip(): continue
        h,body=l.split('|'); hv,b=h.split()
        for tok in body.split():
            t,ps=tok.split(':'); trem='~' in t; q,d=t.replace('~','').split('+')
            for p in ps.split(','): out.append(dict(hand=hv[0],voice=int(hv[1]),bar=int(b),beat=float(q),len=float(d),midi=midi(p),trem=trem))
    return out
def level(b,q):   # the printed loudness, taken from the lines that carry the tune
    if b<=5: return B.level(('vn1',''),B.t0[b]+B.F(q).limit_denominator(64))
    return B.level(('tb1',''),B.t0[b]+B.F(q).limit_denominator(64)) if b<55 else .3
def run(name):
    a,z=P.PASSAGES[name]; ck=P.Clock(name,a,z); lo=ck.t0; ns=[n for n in load() if a<=n['bar']<=z]; rnd=random.Random(name)
    for n in ns: n['t']=float(B.t0[n['bar']])-lo+n['beat']
    ev=[]; top={}
    for n in ns: top[n['t']]=max(top.get(n['t'],0),n['midi'])
    tune=lambda n:n['hand']=='R' and n['voice']==1 and n['midi']==max(m['midi'] for m in ns if m['t']==n['t'] and m['hand']=='R' and m['voice']==1)
    out=[]
    for n in ns:
        L=level(n['bar'],n['beat']); s=next((s for s in B.MARKS['slurs'] if s['part']=='vn1' and a<=5 and s['bar']<=n['bar']<=s['toBar']),None)
        arch=0
        if a==1: arch=.10*math.sin(math.pi*min(1,n['t']/18))
        v=30+70*min(1,L+arch)
        if not tune(n): v-=13 if n['hand']=='R' else 9          # tune sings above the chords
        r=ck.qpersec(n['t']); on=n['t']+rnd.gauss(0,.006)*r+(0 if tune(n) else .012*r)
        if n['trem']:
            if n['midi']!=39: continue                           # Eb2-Eb1 shake in one hand, very soft
            x=on; i=0
            while x<n['t']+n['len']-.1: out.append((x,x+.14,39 if i%2==0 else 27,round(27-3*(x-on)+rnd.gauss(0,1.5)))); x+=.125; i+=1
            continue
        later=[m['t'] for m in ns if m['t']>n['t'] and m['hand']==n['hand'] and m['voice']==n['voice']]
        end=n['t']+n['len']; same=[m['t'] for m in ns if m['midi']==n['midi'] and m['t']>n['t']+1e-6]
        off=end+.06*r
        if same: off=min(off,min(same)-.04*r)
        out.append((max(0,on),off,n['midi'],round(max(15,min(118,v+rnd.gauss(0,1.5))))))
    for s,e,m,v in out: ev+=[(s,mido.Message('note_on',note=m,velocity=max(12,v))),(e,mido.Message('note_off',note=m))]
    # pedal: down just after each change of harmony, up as the next arrives. The bare opening tune gets half pedal, note by note
    ch=sorted({n['t'] for n in ns if n['hand']=='L'} if a>5 else {n['t'] for n in ns})
    for i,q in enumerate(ch): ev+=[(max(0,q-.01),mido.Message('control_change',control=64,value=0)),(q+.10,mido.Message('control_change',control=64,value=127 if a>5 else 60))]
    ev.append((ck.end+.5,mido.Message('control_change',control=64,value=0)))
    mf=mido.MidiFile(ticks_per_beat=960,type=1); prev=None; head=[]
    for b in range(a,z+1):
        if B.bars[b]['beats']!=prev: prev=B.bars[b]['beats']; head.append((float(B.t0[b])-lo,mido.MetaMessage('time_signature',numerator=prev,denominator=4)))
    head+=[(q,mido.MetaMessage('set_tempo',tempo=int(6e7/x))) for q,x in ck.tempo]
    for nm,es in((f'Parsifal {name}',head),('Grand piano',ev)):
        t=mido.MidiTrack(); t.append(mido.MetaMessage('track_name',name=nm)); now=0
        for x,m in sorted(es,key=lambda e:(round(e[0]*960),e[1].type=='note_on')): k=round(x*960); t.append(m.copy(time=k-now)); now=k
        mf.tracks.append(t)
    os.makedirs(B.HERE+'/midi/passages',exist_ok=True); mf.save(f'{B.HERE}/midi/passages/parsifal-{name}-piano.mid'); print(name,len(out),'notes')
if __name__=='__main__':
    for k in P.PASSAGES: run(k)
