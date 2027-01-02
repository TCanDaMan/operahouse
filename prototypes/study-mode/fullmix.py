"""The whole prelude from the separately exported lines.  python3 fullmix.py <lines dir> <brass trial dir> <strings and winds dir> out.mp3 [folder for one file per line]
Who plays, where they sit and how loud: template/orchestra.json.  Balance moves for this piece: template/parsifal-prelude.json.
Players, chosen by ear on the soundboard (Tyler, 2026-12-31): individual horns, trumpet SECTION, trombone SECTION (the Studio brass sounded jazzy)."""
import sys, os, json, glob, tempfile, subprocess, numpy as np, build as B, perform as P, polish as Z, carry as K, fades as F, phrase as H, join as L, distance as Q, strings3 as N3
from multiprocessing import get_context
from concurrent.futures import ProcessPoolExecutor as Workers, as_completed      # a worker that dies stops the run instead of hanging it
from mix import logic_hall, SR, LAST, LINES, IR, seg, pan, dB, lufs, DEPTH, fam, at
T=P.TEMPLATE['families']; GAIN={k:v['gain'] for k,v in T.items()}
SECTIONS={'tp1':5,'tp2':6,'tp3':7,'tb1':8,'tb2':9,'tb3':10,'hn1':1,'hn2':2,'hn3':3,'hn4':4}     # file numbers of the orchestral players
NEW={('fl1',''):1,('fl2',''):2,('fl3',''):3,('cl1',''):4,('cl2',''):5,('cl3',''):6,('vn1',''):7,('vn1','b'):8,('vn2',''):9,('vn2','b'):10,('va',''):11,('va','b'):12,('vc',''):13,('vc','b'):14,('cb',''):15,('timp',''):16}
PIECE=json.load(open(P.HERE+'/template/parsifal-prelude.json'))
END=at(LAST+1)+5; POLISH=True
def convolve(x,ir):
    """overlap-add, one channel"""
    n=len(ir); N=2**18; h=N-n+1; H=np.fft.rfft(ir.astype(np.float32),N); x=x.astype(np.float32); y=np.zeros(len(x)+N,np.float32)
    for i in range(0,len(x),h): y[i:i+N]+=np.fft.irfft(np.fft.rfft(x[i:i+h],N)*H,N)[:len(y)-i].astype(np.float32)
    return y[:len(x)]
ROOM=logic_hall()
def in_hall(x,p):
    """strings in Logic's hall, everyone else in ours: Tyler tried all in one hall and liked it less (2027-01-02)"""
    if not(p in P.SECTION and P.TEMPLATE.get('strings_room')=='logic'): return np.stack([convolve(x[:,c],IR[:,c]) for c in(0,1)],1)
    return np.stack([convolve(x[:,0],ROOM[0][:,c])+convolve(x[:,1],ROOM[1][:,c]) for c in(0,1)],1)
def rms(y): return 20*np.log10(np.sqrt((y**2).mean())+1e-9)
def spans(p): return [(at(n['bar'],float(n['beat'])),at(n['bar'],float(n['beat']))+0,n) for n in B.snd if n['part']==p]
def when(q): return float(np.interp(float(q),*np.array([(x+0,y) for x,y in P.Clock('whole',1,LAST).pts]).T))
def low_bassoon(ld):
    """The contrabassoon's 11 notes were recorded an octave too low (a reading mistake, fixed 2026-12-31).  Until it is recorded again,
    each note is borrowed from the nearest pitch Logic's low bassoon really played, moved at most three semitones."""
    g=lambda p:seg(glob.glob(f'{ld}/{[x[0] for x in LINES].index(p)+1:02d}*')[0],0,END); src={p:g(p) for p in('cbn','bn3')}; out=np.zeros((int(END*SR),2),np.float32)
    pool=[(n['midi'],'bn3',n) for n in B.snd if n['part']=='bn3' and n['sus']>=1.4 and 50<=n['bar']<=60]+[(n['midi']-12,'cbn',n) for n in B.snd if n['part']=='cbn' and n['midi']-12>=25]
    for n in (x for x in B.snd if x['part']=='cbn'):
        pit,p,q=min(pool,key=lambda c:(abs(c[0]-n['midi']),-c[2]['sus'])); r=2**((n['midi']-pit)/12); s,e=when(n['t']),when(n['t']+n['sus']); L=int((e-s+.1)*SR)
        c=src[p][int((when(q['t'])+.02)*SR):int((when(q['t']+q['sus'])-.12)*SR)]; k=int(.3*SR); loop=c.copy()
        while (len(loop)-2)/r<L:
            f=np.linspace(0,1,k)[:,None]; add=c[k:]; loop=np.vstack([loop[:-k],loop[-k:]*(1-f)**.5+add[:k]*f**.5,add[k:]])
        x=np.arange(L)*r; i=x.astype(int); h=(x-i)[:,None]; v=loop[i]*(1-h)+loop[i+1]*h; v*=dB(-31)/np.sqrt((v**2).mean())
        A=int(.08*SR); R=int(.14*SR); v[:A]*=np.linspace(0,1,A)[:,None]; v[-R:]*=np.linspace(1,0,R)[:,None]; i=int(s*SR); out[i:i+L]+=v.astype(np.float32); print('contrabassoon',n['bar'],n['midi'],'from',p,pit)
    return out
def lines(ld,bd,td,only=None):
    skip=[(at(a,b),at(c,d)) for (a,b),(c,d) in PIECE.get('keep',())]
    for i,(p,div,how) in enumerate(LINES):
        if not p or only and p!=only: continue
        new=os.path.join(os.path.dirname(os.path.abspath(ld)),'strings3')
        k=fam(p); snd=T[k]['sound'] if not how else 'now'; g1=lambda d,j:seg(glob.glob(f'{d}/{j:02d}*')[0],0,END).astype(np.float32); y=0
        sing=lambda y:L.sing(y,Z.NOTES[i],p,skip) if p in P.SECTION and not how else y     # strings: one long line
        if snd!='section': y=sing(g1(ld,i+1))
        if snd!='now': y=y+sing(g1(bd,SECTIONS[p]) if p in SECTIONS else g1(td,NEW[p,div]))*dB(T[k].get('match',0))
        if snd=='blend': y=y*dB(-3)
        if p=='cbn': y=low_bassoon(ld)
        if not how and k in L.T['ease']['players']: y=L.untouched(L.ease(y,Z.NOTES[i]),y,skip)       # nobody starts harder than they go on
        if POLISH: y=Z.polish(y,i,p,how)
        if p in P.SECTION and how: y=N3.soft(y)
        if p in P.SECTION and not how and N3.has(new,p,div): y=N3.swap(y,new,p,div,lambda f:seg(f,0,END).astype(np.float32),Z.NOTES[i])
        yield p,div,how,y*dB(GAIN[k])
def played(p,ld,bd,td):
    """all lines of one player, seated.  LINECACHE=folder keeps them, so that trying another balance needs seconds and not minutes"""
    c=os.environ.get('LINECACHE'); f=c and f'{c}/{p}.npy'
    if f and os.path.exists(f): return np.load(f)
    y=sum(pan(v,p).astype(np.float32) for *_,v in lines(ld,bd,td,p))
    if f: os.makedirs(c,exist_ok=True); np.save(f+'.part.npy',y); os.replace(f+'.part.npy',f)
    return y
def moves(y,p):
    """single corrections of this piece ("moves" in its file): player, bar, from and to in seconds after the bar line, dB.  Eased in over 60 ms and out over 250 ms, longer inside a held note"""
    m=[x for x in PIECE.get('moves',()) if x['player']==p]; n=len(y)//480+2; t=np.arange(n)*480/SR; g=np.zeros(n)
    for x in m:
        a,z=at(x['bar'])+x['from'],at(x['bar'])+x['to']; out=.25 if x['dB']<0 else .4; w=np.clip(np.minimum((t-a+.06)/.06,(z+out-t)/out),0,1); g+=x['dB']*(.5-.5*np.cos(np.pi*w))
    return y*dB(np.interp(np.arange(len(y))/SR,t,g)).astype(np.float32)[:,None] if m else y
def again(y,p,total=False):
    """a passage whose finished sound Tyler picked from several ("again" in the piece's file: players, file, from and to in seconds, dB): it takes the place of what the players did there.  In the sum the first of them plays for all"""
    for a in PIECE.get('again',()):
        if p not in a['players']: continue
        i,n=int(a['from']*SR),int((a['to']-a['from'])*SR); new=seg(P.HERE+'/template/'+a['file'],0,a['to']-a['from']).astype(np.float32)[:n]*np.float32(dB(a['dB'])); w=np.ones(n,np.float32); k=int(.2*SR); w[-k:]=np.linspace(1,0,k); w[:960]=np.linspace(0,1,960)
        if total and p!=a['players'][0]: new=new*0
        y=y.copy(); y[i:i+n]=y[i:i+n]*(1-w)[:,None]+np.pad(new,((0,n-len(new)),(0,0)))*w[:,None]
    return y
def part(a):
    """one player or section: played, polished, seated and heard in the hall -> its own file, and a raw copy for the sum"""
    p,ld,bd,td,out=a; n=int(END*SR); y=played(p,ld,bd,td); k=fam(p); y=H.shape(F.fades(y,p),p,PIECE.get('keep',()))      # held notes die away together, lines breathe
    for r in ('all',k):                                                      # "all": the whole orchestra together
        if r not in PIECE['ride']: continue
        b,g=np.array(PIECE['ride'][r],float).T; y*=dB(np.interp(np.arange(n)/SR,[at(int(x)) for x in b],g)).astype(np.float32)[:,None]
    g=K.gain(p)
    if g is not None: y*=dB(np.interp(np.arange(n)/SR,np.arange(len(g))/K.HZ,g)).astype(np.float32)[:,None]   # horns over strings
    y=moves(Q.alone(Q.quiet(Q.even(y,p,True),p),p),p); y,far=Q.offstage(y,p,PIECE,at); y=Q.back(y,p)                     # soft is soft; strings sit back: less straight from them, more from the hall
    e=np.array([10*np.log10((y[int(at(b)*SR):int(at(b+1)*SR)]**2).sum(1).mean()+1e-10) for b in range(1,LAST+1) if at(b+1)<=END]); w=dB(DEPTH[k]+Q.hall(p)); m=dB(P.TEMPLATE['master']['gain'])
    y=(y*np.float32(dB(T[k].get('direct',0)))+in_hall(far*np.float32(w),p))*np.float32(m)
    y=again(y,p)
    if out: subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','aac','-b:a','192k','-aac_tns','0','-aac_pns','0','-aac_is','0',f'{out}/{p}.m4a'],input=np.clip(y,-1,1).astype(np.float32).tobytes(),check=True)
    Q.BOLD[:]=[(f,at(a),at(z+1)) for f,a,z in PIECE.get('bold',())]; y=Q.share(y,p); y=again(y,p,True)                                                          # one plays for all who share a note: only in the sum, not in the player's own file
    fn=tempfile.mktemp('.npy'); np.save(fn,y.astype(np.float32)); return p,e,fn
def mix(ld,bd,td,out=None,jobs=4):
    """sections of strings are several lines each: past 7 minutes of music they go in pairs and past 15 one at a time, or memory runs out"""
    if out: os.makedirs(out,exist_ok=True)
    ps=list(dict.fromkeys(x[0] for x in LINES if x[0])); D=0; fams={}
    big=[p for p in ps if p in P.SECTION]; rest=[p for p in ps if p not in big]
    # measured at their highest: a string section 5.6 MB a second of music, anybody else 4.3.  Singles play beside the strings as far as memory goes, the rest of them after the strings
    side=int(min(3,(float(os.environ.get('OPERA_MEM',14))-.0056*END)/(.0043*END))); after=int(np.clip((float(os.environ.get('OPERA_MEM',14))-.5)/(.0043*END),1,4)); k=14*side
    for some in ([(ps,jobs)],) if END<=400 else ([(big,1),(rest[:k],side)],[(rest[k:],after)]) if side else ([(rest,after)],[(big,1)]): D=_run(some,D,fams,ld,bd,td,out)
    return D,{k:10*np.log10(sum(v)+1e-10) for k,v in fams.items()}
def _run(some,D,fams,ld,bd,td,out):
    pools=[(x,Workers(n,mp_context=get_context('fork'))) for x,n in some if x]
    try:
        for job in as_completed([w.submit(part,(p,ld,bd,td,out)) for x,w in pools for p in x]):
            p,e,fn=job.result(); D=D+np.load(fn); os.remove(fn); fams.setdefault(fam(p),[]).append(10**(e/10)); print(p,'done',flush=True)
    finally:
        for _,w in pools: w.shutdown(cancel_futures=True)
    return D
def limit(y,top):
    """turns the few loudest instants down smoothly (10 ms ahead, 200 ms back)"""
    h=240; n=len(y)//h+1; e=np.zeros(n); q=abs(y).max(1); q=np.pad(q,(0,n*h-len(q))).reshape(n,h).max(1); g=np.minimum(1,top/np.maximum(q,1e-9))
    g=np.minimum.reduce([g]+[np.roll(g,-k) for k in(1,2)]+[np.roll(g,1)]); s=g.copy()
    for i in range(1,n): s[i]=min(g[i],s[i-1]+(1-s[i-1])*.025)
    s=np.minimum(np.convolve(np.pad(s,1,'edge'),[.25,.5,.25],'valid'),np.minimum(s,1)+0)
    return y*np.interp(np.arange(len(y)),np.arange(n)*h+h/2,s)[:,None].astype(np.float32)
def save(y,out,tags=[]):
    """the lossless master (24-bit FLAC) and beside it the 320 kbps copy made from the same sound"""
    raw=y.astype(np.float32).tobytes(); base=os.path.splitext(out)[0]; src=['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-']
    subprocess.run(src+['-c:a','flac','-sample_fmt','s32','-bits_per_raw_sample','24',*tags,base+'.flac'],input=raw,check=True); subprocess.run(src+['-b:a','320k',*tags,base+'.mp3'],input=raw,check=True)
def report(fams):
    for k,e in fams.items(): print(f'{k:5}',' '.join(f'{max(-99,x):4.0f}' for x in e))
if __name__=='__main__':
    out=sys.argv[4]; y,f=mix(*sys.argv[1:4],sys.argv[5] if len(sys.argv)>5 else None); report(f); T0=P.TEMPLATE['master']
    print('peak before limiting',round(20*np.log10(abs(y).max()),1),'dB'); y=limit(y,T0['peak']); y=y*min(1,.95/abs(y).max()); a=int(2*SR); y[-a:]*=np.linspace(1,0,a,dtype=np.float32)[:,None]
    print('L-R',round(rms(y[:,0])-rms(y[:,1]),2),'LUFS',lufs(y),'peak',round(float(abs(y).max()),2),'seconds',round(len(y)/SR))
    save(y,out,['-metadata','title=Parsifal Prelude','-metadata','artist=Study recording, computer orchestra'])
