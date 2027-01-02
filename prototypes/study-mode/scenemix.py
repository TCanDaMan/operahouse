"""A scene from its exported lines.  python3 scenemix.py act1-p056 STUDY_DIR <orchestra lines> <string section lines> out.mp3 [folder for one file per line] [--only hn3,vc]
The two folders hold the audio exported from NAME-orchestra.mid and NAME-strings.mid (scene.py), named by track number.
Same players, seats, hall, polish and horn rules as the prelude (fullmix.py); balance moves for one scene go in template/NAME.json."""
import sys, os, re, json, glob, subprocess
only=sys.argv.pop(sys.argv.index('--only')+1).split(',') if '--only' in sys.argv else None
if only: sys.argv.remove('--only')
import scene as S
import numpy as np, build as B, perform as P, polish as Z, fullmix as X, mix as M, carry as K, bells as G, join as L, level as V, strings3 as N3, layer as Y
O=f'{S.HERE}/midi/scenes/{S.NAME}'; J=json.load(open(O+'.json')); FULL=P.order(); STR={r['part']+('b' if '(divided)' in r['name'] else ''):r['track'] for r in J['strings']}
if [r['part'] for r in J['orchestra']]!=[x[0] for x in FULL]: sys.exit('the notes have changed since the MIDI was made: record the MIDI that belongs to them, or run scene.py again')
Z.NOTES[:]=Z._load(O+'-orchestra.mid'); own=f'{S.HERE}/template/{S.NAME}.json'; X.PIECE=json.load(open(own)) if os.path.exists(own) else {'ride':{}}
P.TEMPLATE['master']['gain']+=X.PIECE.get('level',0)                      # a scene with a bigger orchestra is taken down a little as a whole
if J.get('phrased'): X.H.shape=lambda y,p,keep=():y                     # the players already breathe with the phrase
def file(d,i):
    f=glob.glob(f'{d}/{i:02d}[!0-9]*'); assert len(f)==1,f'{d}: {len(f)} files for track {i}'; return X.seg(f[0],0,X.END).astype(np.float32)
def alone(y,p,f):
    """Studio Strings stop short of the highest notes, so there the section plays by itself: make up for the missing half"""
    top=f.get('studio_top')
    if not top: return y
    g=np.zeros(len(y),np.float32)
    for a,z,k,*_ in K.notes(p):
        if k>top: g[max(0,int((a-.05)*X.SR)):int((z+.6)*X.SR)]=f['alone']
    if not g.any(): return y
    n=int(.12*X.SR); c=np.cumsum(np.pad(g.astype(np.float64),(n//2+1,n-n//2),'edge')); g=(c[n:]-c[:-n])[:len(y)]/n
    return y*(10**(g/20)).astype(np.float32)[:,None]
def clang(y):
    """bells over a loud orchestra: more of their own strike and ring above 300 Hz, where ears and small speakers find them ("presence": [bar, dB] in the piece's file)"""
    c=X.PIECE.get('presence')
    if not c: return y
    N=len(y); K2=Z.fast(N); F=np.fft.rfftfreq(K2,1/X.SR); w=F**2/(F**2+300**2); hi=np.stack([np.fft.irfft(np.fft.rfft(y[:,k],K2)*w,K2)[:N] for k in(0,1)],1).astype(np.float32); t=np.arange(0,N,480)
    g=10**(np.interp(t/X.SR,[J['barStarts'][b-1] for b,_ in c],[d for _,d in c])/20)-1; return y+hi*np.interp(np.arange(N),t,g)[:,None].astype(np.float32)
def lines(ld,sd,_,want=None):
    for i,(p,_n,_g,div,how) in enumerate(FULL):
        if want and p!=want: continue
        new=os.path.join(os.path.dirname(os.path.abspath(ld)),'strings3')
        f=X.T[M.fam(p)]; y=V.level(file(ld,i+1),Z.NOTES[i],J['orchestra'][i]['patch'],X.SR); y=Y.one_tone(y,Z.NOTES[i],J['orchestra'][i]['patch'],X.SR,[(J['barStarts'][a-1],J['barStarts'][z]) for k,a,z in X.PIECE.get('bold',()) if k==M.fam(p)]); long=p in P.SECTION and not how; sung=lambda y:L.sing(y,Z.NOTES[i],p)
        if long: y=sung(y)                                     # strings: no holes between the bows
        if f['sound']=='blend' and not how: y=(y+alone(sung(file(sd,STR[p+div]))*X.dB(f.get('match',0)),p,f))*X.dB(-3)
        if not how and M.fam(p) in L.T['ease']['players']: y=L.ease(y,Z.NOTES[i])       # nobody starts harder than they go on
        if M.fam(p)=='tb': y=L.untouched(L.hold(y,Z.NOTES[i],lambda t,p=p:L.printed(p,t)),y,[(J['barStarts'][a-1],J['barStarts'][z]) for k,a,z in X.PIECE.get('bold',()) if k==M.fam(p)])   # Logic's trombones swell on every long note by themselves (Tyler: "a horn or two sticking out")
        if M.fam(p)=='bell': y=G.deepen(y,Z.NOTES[i],f.get('version',1)); y=clang(y)
        y=Z.polish(y,i,p,how); y=N3.soft(y) if p in P.SECTION and how else y
        if p in P.SECTION and not how and N3.has(new,p,div): y=N3.swap(y,new,p,div,lambda f:X.seg(f,0,X.END).astype(np.float32),Z.NOTES[i])
        yield p,div,how,y*X.dB(f['gain'])
X.lines=lines
def thunder(y,folder):
    """the thunder machine (Act II's end): thunder_astra.py makes its sound, soft at first and then harder; "thunder" in the piece's file = dB against the orchestra where it is loudest"""
    if not J.get('thunder') or (only and 'thunder' not in only): return y
    import tempfile; a,z=J['thunder']; d=tempfile.mkdtemp(); subprocess.run([sys.executable,S.HERE+'/thunder_astra.py'],cwd=d,check=True)
    w=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',d+'/thunder.wav','-ac','1','-ar',str(X.SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
    n=int((z-a)*X.SR); ring=int(2.5*X.SR); i=int(a*X.SR); hard=max(0,min(int(6*X.SR)-n//2,len(w)-n-ring)); w=w[hard:hard+n+ring]; t=np.arange(len(w))/n
    g=10**(np.interp(t,[0,.25,.6,1],[-14,-12,0,0])/20)*np.clip(t*n/(.3*X.SR),0,1)*np.where(t>1,10**(-(t-1)*n/X.SR*24/20),1)
    w=(w*g).astype(np.float32); loud=slice(int(.6*n),n); o=y[i:i+n][loud]; w*=np.sqrt((o**2).mean())/np.sqrt((w[loud]**2).mean())*10**(X.PIECE.get('thunder',-4)/20)
    late=int(.011*X.SR); st=np.stack([w,np.concatenate([np.zeros(late,np.float32),w[:-late]])],1); e=min(len(y),i+len(st)); only_=np.zeros_like(y); only_[i:e]=st[:e-i]
    if folder: X.save(only_,folder+'/thunder.mp3')
    print('thunder from',a,'to',z); return y+only_
if __name__=='__main__':
    ld,sd,out=sys.argv[3:6]; folder=sys.argv[6] if len(sys.argv)>6 else None
    for d,rows in((ld,J['orchestra']),(sd,J['strings'])):
        gone=[f"{r['track']:02d} {r['name']}" for r in rows if (not only or r['part'] in only) and len(glob.glob(f"{d}/{r['track']:02d}[!0-9]*"))!=1]
        if gone: sys.exit(f'{d}: no single file for {gone}')
    if only: X.LINES=[x for x in M.LINES if x[0] in only]
    y,f=X.mix(ld,sd,None,folder); X.report(f); y=thunder(y,folder); top=P.TEMPLATE['master']; peak=abs(y).max(); print('peak before limiting',round(20*np.log10(peak),1),'dB'); y=X.limit(y,top['peak']); y*=min(1,.95/abs(y).max()); a=3*X.SR; y[-a:]*=np.linspace(1,0,a,dtype=np.float32)[:,None]
    print('LUFS',X.lufs(y),'seconds',round(len(y)/X.SR)); X.save(y,out)
    if folder: json.dump(J['barStarts'],open(folder+'/bar-times.json','w'))
