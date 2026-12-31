"""score/piano/rubinstein.txt -> midi/parsifal-prelude-piano.mid and midi/passages/parsifal-*-piano.mid.  python3 pianoscore.py [check]
Same bars and tempo as perform.py. `check` lists every piano note whose pitch no orchestra line is sounding at that moment."""
import re, math, random, os, sys, mido, build as B, perform as P
PC=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11); T0=lambda b:float(B.t0[b])
def pc(s): return (PC[s[0]]+{'#':1,'b':-1}.get(s[1:2],0))%12
def midi(s): m=re.match(r'([A-G])(#|b)?(\d)$',s); return 12*(int(m[3])+1)+PC[m[1]]+{'#':1,'b':-1,None:0}[m[2]]
UP={'d':[0,.125,.25,1/3,5/12],'e':[0,1/12,1/6,.25,.375]}
def load():
    """notes with role: tune, chord, fig (written-out figures) or trem"""
    out=[]
    def add(h,v,b,q,d,ps,role): out.append(dict(hand=h,voice=v,bar=b,beat=q,len=d,ps=[midi(p) if isinstance(p,str) else p for p in ps],role=role))
    for l in open(B.HERE+'/score/piano/rubinstein.txt'):
        l=l.split('#')[0] if l.lstrip().startswith('#') else l
        if not l.strip(): continue
        w=l.split()
        if w[0]=='W':                                              # six chord notes up, the seventh on top, and down again
            n=midi(w[3]); cs={pc(x) for x in w[4].split(',')}; up=[n]
            while len(up)<7: n+=1; up+=[n]*(n%12 in cs)
            for i,p in enumerate(up+up[5:0:-1]): add('F',0,int(w[1]),int(w[2])+i/12,1/12,[p],'fig')
        elif w[0]=='F':
            ts=[i/12 for i in range(int(w[3]),12)] if w[3].isdigit() else UP[w[3]]+[i/12 for i in range(6,12)]
            for q,p in zip(ts,w[4:]):
                if p!='.': add('F',0,int(w[1]),int(w[2])+q,1/12,p.split(','),'fig')
        elif w[0]=='E':
            st=eval(w[3])                                          # 1/8, 1/6
            for i,p in enumerate(w[4:]):
                if p!='.': add('F',0,int(w[1]),float(w[2])+i*st,st,p.split(','),'fig')
        else:
            for tok in l.split('|')[1].split():
                t,ps=tok.split(':'); q,d=t.replace('~','').split('+'); add(w[0][0],int(w[0][1]),int(w[1]),float(q),float(d),ps.split(','),'trem' if '~' in t else 'chord')
    # which voice sings: T if the bar has one, else the top of the right hand, else (right hand shaking) the top of the left
    for b in {n['bar'] for n in out}:
        ns=[n for n in out if n['bar']==b and n['role']=='chord']
        k=next((k for k in (('T',1),('R',1),('L',1),('R',2)) if any((n['hand'],n['voice'])==k for n in ns)),None)
        for n in ns:
            if (n['hand'],n['voice'])==k: n['role']='tune'
    for n in out: n['t']=T0(n['bar'])+n['beat']
    return sorted(out,key=lambda n:n['t'])
# what the orchestra is doing: (start,end,pitch,part key)
ORCH=[(float(n['t']),float(n['t']+n['len']),n['midi'],(n['part'],n['div'])) for n in B.ns]
def loud(t,pcs,tune):
    """printed loudness: for the tune, of the lines that share its note; for the rest, of the middle of the orchestra"""
    on=[(p,k) for a,z,p,k in ORCH if a-.01<=t<z-.01]
    if not on: return .22
    x=B.F(t).limit_denominator(64); al=sorted(B.level(k,x) for _,k in on); same=[B.level(k,x) for p,k in on if p%12 in pcs]
    return max(same) if tune and same else al[len(al)//2]
def check(ns):
    bad={}; tot=0
    for n in ns:
        for p in n['ps']:
            tot+=1; a,z=n['t'],n['t']+n['len']
            if not any(x<z-.02 and y>a+.02 and q%12==p%12 for x,y,q,_ in ORCH): bad.setdefault(n['bar'],[]).append((n['role'],round(n['beat'],2),p))
    print(tot,'notes,',sum(map(len,bad.values())),'not in the orchestra at that moment')
    for b in sorted(bad): print(b,' '.join(f"{r[0]}{q}:{'C Db D Eb E F Gb G Ab A Bb B'.split()[p%12]}{p//12-1}" for r,q,p in bad[b]))
def run(name,fn):
    a,z=P.PASSAGES[name]; ck=P.Clock(name,a,z); lo=ck.t0; ns=[dict(n,t=n['t']-lo) for n in load() if a<=n['bar']<=z]; rnd=random.Random(name); out=[]
    solo=lambda b:not any(n['bar']==b and (n['hand']=='L' or n['role'] in('fig','trem')) for n in ns)
    starts={}
    for n in ns:
        if n['role']!='trem':
            for p in n['ps']: starts.setdefault(p,[]).append(n['t'])
    for n in ns:
        t,ps,role=n['t'],n['ps'],n['role']; L=loud(t+lo,{p%12 for p in ps},role=='tune')
        if a<=n['bar']<=5 or 20<=n['bar']<=24: L+=.10*math.sin(math.pi*min(1,((t+lo-T0(1 if n['bar']<6 else 20))/18)))
        v=30+72*min(1,L); r=ck.qpersec(t)
        if role=='trem':                                           # soft shake, near eight strokes a second, breathing in and out
            st=min((1/12,.125,1/6,.25),key=lambda s:abs(r/s-8)); N=max(2,round(n['len']/st)); lows,top=(ps[:-1],ps[-1:]) if len(ps)>1 else (ps,ps)
            for i in range(N):
                q=t+i*n['len']/N; g=v-17-4*math.cos(2*math.pi*i/N)+(4 if i==0 else 0)
                for p in (lows if i%2==0 else top): out.append((q+rnd.gauss(0,.004)*r,q+n['len']/N*1.05,p,g+rnd.gauss(0,1.6)))
            continue
        if role=='fig':                                            # the wash: quiet, a little fuller at the top of each wave
            x=n['beat']%1; g=v-19+5*math.sin(math.pi*min(1,x*1.7)); out+=[(t+rnd.gauss(0,.004)*r,t+n['len']*1.3,p,g+rnd.gauss(0,1.6)) for p in ps]; continue
        bass=n['hand']=='L' and min(ps)==min(p for m in ns if m['t']==t and m['hand']=='L' and m['role']!='trem' for p in m['ps'])
        wide=max(ps)-min(ps)>14 and n['hand']=='L'
        for i,p in enumerate(sorted(ps)):
            sing=role=='tune' and p==max(ps); g=v+(3 if sing else -9 if bass and p==min(ps) else -14)
            on=t+rnd.gauss(0,.006)*r+(0 if sing else .012*r)+(i*.045*r if wide else 0); off=t+n['len']+.06*r
            nx=[s for s in starts[p] if s>t+1e-6]
            if nx: off=min(off,min(nx)-.04*r)
            out.append((max(0,on),max(on+.02,off),p,g+rnd.gauss(0,1.5)))
    # two voices on the same key at once: one note, the louder and the longer
    out.sort(); keep={}; done=[]
    for s,e,p,v in out:
        k=keep.get(p)
        if k and s-k[0]<.03: k[1]=max(k[1],e); k[3]=max(k[3],v); continue
        if k: k[1]=min(k[1],s-.01)
        keep[p]=[s,e,p,v]; done.append(keep[p])
    ev=[]
    for s,e,p,v in done: s=max(0,s); ev+=[(s,mido.Message('note_on',note=p,velocity=round(max(14,min(118,v))))),(max(s+.02,e),mido.Message('note_off',note=p))]
    # pedal: fresh whenever something new enters that does not belong to what is ringing; under figures only when their harmony moves
    ped=[]
    for b in range(a,z+1):
        bn=[n for n in ns if n['bar']==b]; full=0 if solo(b) else 1; ring=set(); fig=any(n['role']=='fig' for n in bn); t0=T0(b)-lo
        if b in(84,89): ped+=[(t0,1),(t0+.5,1)]; continue
        if 106<=b<=109: ped.append((t0,1)); continue
        for t in sorted({n['t'] for n in bn}):
            at=[n for n in bn if n['t']==t]; new={p%12 for n in at for p in n['ps']}
            if fig:
                if abs(t-round(t*2)/2)>1e-6 and t!=t0: continue
                new={p%12 for n in bn if n['role']!='tune' and t<=n['t']<t+.5 for p in n['ps']} or new
            if t==t0 or not new<=ring: ped.append((t,full)); ring=set()
            ring|=new
    for q,f in ped: ev+=[(max(0,q-.01),mido.Message('control_change',control=64,value=0)),(q+.09,mido.Message('control_change',control=64,value=127 if f else 60))]
    ev.append((ck.end+1,mido.Message('control_change',control=64,value=0)))
    mf=mido.MidiFile(ticks_per_beat=960,type=1); prev=None; head=[]
    for b in range(a,z+1):
        if B.bars[b]['beats']!=prev: prev=B.bars[b]['beats']; head.append((T0(b)-lo,mido.MetaMessage('time_signature',numerator=prev,denominator=4)))
    head+=[(q,mido.MetaMessage('set_tempo',tempo=int(6e7/x))) for q,x in ck.tempo]
    for nm,es in((f'Parsifal {name}',head),('Grand piano',ev)):
        t=mido.MidiTrack(); t.append(mido.MetaMessage('track_name',name=nm)); now=0
        for x,m in sorted(es,key=lambda e:(round(e[0]*960),e[1].type=='note_on')): k=round(x*960); t.append(m.copy(time=k-now)); now=k
        mf.tracks.append(t)
    os.makedirs(os.path.dirname(fn),exist_ok=True); mf.save(fn); print(name,len(done),'notes,',round(ck.pts[-1][1]),'s')
if __name__=='__main__':
    if 'check' in sys.argv: check(load())
    else:
        for k in P.PASSAGES: run(k,B.HERE+('/midi/parsifal-prelude-piano.mid' if k=='whole' else f'/midi/passages/parsifal-{k}-piano.mid'))
