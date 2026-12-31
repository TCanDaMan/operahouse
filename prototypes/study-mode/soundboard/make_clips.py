import sys; sys.path[:0]=['/home/claude/operahouse/prototypes/study-mode','/tmp/a']
from mix import *; import lines as Ln
T=[t for t in Ln.midi()]; BR=[t for t in Ln.midi('/mnt/project-files/study-mode/test/brass-trial.mid')]
BIDX=['hn1','hn2','hn3','hn4','tp1','tp2','tp3','tb1','tb2','tb3']
OLD=dict(tp=-7,tb=-7,hn=0); SEC=dict(hn=3.5,tp=-4,tb=7.5)
def brass(p,opt,a,z):
    i=next(k for k,(q,_,_) in enumerate(LINES) if q==p); f=fam(p)
    old=seg(glob.glob(f'/tmp/a/l1/{i+1:02d}*')[0],a,z)*dB(OLD[f])
    if opt=='now': return old
    j=BIDX.index(p); new=seg(glob.glob(f'/tmp/a/b1/{j+1:02d}*')[0],a,z)*dB(SEC[f])
    if opt=='section': return new
    if f!='hn':                                   # a solo player who really swells: the studio line, bent to the shaped loudness
        c=BR[j][2][11]; t=np.arange(len(old))/SR+a; v=np.interp(t,[x for x,_ in c],[y for _,y in c]); old=old*(10**((v-118)*.30/20))[:,None]
    return new*dB(-2)+old*dB(-3 if f!='hn' else -2)
def rest(skip,a,z):
    ii=[i for i,(p,_,_) in enumerate(LINES) if p and fam(p) not in skip]
    with ThreadPoolExecutor(4) as ex: ys=list(ex.map(lambda i:seg(glob.glob(f'/tmp/a/l1/{i+1:02d}*')[0],a,z),ii))
    d=np.zeros_like(ys[0]); w=np.zeros_like(d)
    for i,y in zip(ii,ys):
        p=LINES[i][0]; y=pan(y,p)*dB(OLD.get(fam(p),0) if fam(p) in OLD else 14 if p=='timp' else 0); d+=y; w+=y*dB(DEPTH.get(fam(p),-8))
    return d,w
def clip(name,groups,b0,b1,others='now',tail=1.2):
    a=at(b0)-.05 if b0>1 else 0; z=at(b1+1)+tail; pre=min(a,3.); lo=a-pre
    d0,w0=rest({'hn','tp','tb'},lo,z)
    G={}
    for o in('now','section','blend'):
        for g in('hn','tp','tb'):
            D=0
            for p in BIDX:
                if fam(p)==g: D=D+pan(brass(p,o,lo,z),p)
            G[o,g]=D
    ref={g:lufs(G['now',g]) for g in groups}
    for o in('section','blend'):
        for g in groups: G[o,g]=G[o,g]*dB(ref[g]-lufs(G[o,g]))      # same loudness, so only the sound differs
    for o in('now','section','blend'):
        for mode in('solo','all'):
            if mode=='solo': d=sum(G[o,g] for g in groups); w=sum(G[o,g]*dB(DEPTH[g]) for g in groups)
            else:
                use={g:(o if g in groups else 'section') for g in('hn','tp','tb')}
                d=d0+sum(G[use[g],g] for g in use); w=w0+sum(G[use[g],g]*dB(DEPTH[g]) for g in use)
            y=(d+wet(w))[int(pre*SR):]; f=int(.05*SR); y[:f]*=np.linspace(0,1,f)[:,None]; g=int(tail*SR); y[-g:]*=np.linspace(1,0,g)[:,None]**2
            L=lufs(y); k=dB(-19-L); pk=abs(y*k).max()
            if pk>.97: y=np.tanh(y*k*1.0)*.97 if pk>1.3 else y*k*.97/pk
            else: y=y*k
            fn=f'/tmp/a/board/clips/{name}-{o}-{mode}.mp3'
            subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-b:a','160k',fn],input=y.astype(np.float32).tobytes(),check=True); print(name,o,mode,round(len(y)/SR,1),'s LUFS',L,'peak',round(pk,2),flush=True)
if __name__=='__main__':
    for n,g,a,b in [('horns',['hn'],66,68),('trumpets',['tp'],9,12),('trombones',['tb'],50,54),('brass',['hn','tp','tb'],45,49)]:
        if len(sys.argv)<2 or n in sys.argv[1:]: clip(n,g,a,b)
