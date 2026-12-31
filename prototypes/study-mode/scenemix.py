"""A scene from its exported lines.  python3 scenemix.py act1-p056 STUDY_DIR <orchestra lines> <string section lines> out.mp3 [folder for one file per line] [--only hn3,vc]
The two folders hold the audio exported from NAME-orchestra.mid and NAME-strings.mid (scene.py), named by track number.
Same players, seats, hall, polish and horn rules as the prelude (fullmix.py); balance moves for one scene go in template/NAME.json."""
import sys, os, re, json, glob, subprocess
only=sys.argv.pop(sys.argv.index('--only')+1).split(',') if '--only' in sys.argv else None
if only: sys.argv.remove('--only')
import scene as S
import numpy as np, build as B, perform as P, polish as Z, fullmix as X, mix as M, carry as K
O=f'{S.HERE}/midi/scenes/{S.NAME}'; J=json.load(open(O+'.json')); FULL=P.order(); STR={r['part']+('b' if '(divided)' in r['name'] else ''):r['track'] for r in J['strings']}
if [r['part'] for r in J['orchestra']]!=[x[0] for x in FULL]: sys.exit('the notes have changed since the MIDI was made: record the MIDI that belongs to them, or run scene.py again')
Z.NOTES[:]=Z._load(O+'-orchestra.mid'); own=f'{S.HERE}/template/{S.NAME}.json'; X.PIECE=json.load(open(own)) if os.path.exists(own) else {'ride':{}}
def notes(p):
    """as in carry.py, from the scene's own notes"""
    for n in B.snd:
        if n['part']==p: k=(p,n['div']); a,z=(float(np.interp(float(q),M._q,M._s)) for q in(n['t'],n['t']+n['sus'])); yield a,z,n['midi'],B.level(k,n['t']),B.level(k,n['t']+n['sus']-S.F(1,64)),n['marks']
K.notes=notes
def file(d,i):
    f=glob.glob(f'{d}/{i:02d}[!0-9]*'); assert len(f)==1,f'{d}: {len(f)} files for track {i}'; return X.seg(f[0],0,X.END).astype(np.float32)
def lines(ld,sd,_,want=None):
    for i,(p,_n,_g,div,how) in enumerate(FULL):
        if want and p!=want: continue
        f=X.T[M.fam(p)]; y=file(ld,i+1)
        if f['sound']=='blend' and not how: y=(y+file(sd,STR[p+div])*X.dB(f.get('match',0)))*X.dB(-3)
        yield p,div,how,Z.polish(y,i,p,how)*X.dB(f['gain'])
X.lines=lines
if __name__=='__main__':
    ld,sd,out=sys.argv[3:6]; folder=sys.argv[6] if len(sys.argv)>6 else None
    for d,rows in((ld,J['orchestra']),(sd,J['strings'])):
        gone=[f"{r['track']:02d} {r['name']}" for r in rows if (not only or r['part'] in only) and len(glob.glob(f"{d}/{r['track']:02d}[!0-9]*"))!=1]
        if gone: sys.exit(f'{d}: no single file for {gone}')
    if only: X.LINES=[x for x in M.LINES if x[0] in only]
    y,f=X.mix(ld,sd,None,folder); X.report(f); top=P.TEMPLATE['master']; peak=abs(y).max(); print('peak before limiting',round(20*np.log10(peak),1),'dB'); y=X.limit(y,top['peak']); y*=min(1,.95/abs(y).max()); a=3*X.SR; y[-a:]*=np.linspace(1,0,a,dtype=np.float32)[:,None]
    print('LUFS',X.lufs(y),'seconds',round(len(y)/X.SR)); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(X.SR),'-ac','2','-i','-','-b:a','192k',out],input=y.astype(np.float32).tobytes(),check=True)
    if folder: json.dump(J['barStarts'],open(folder+'/bar-times.json','w'))
