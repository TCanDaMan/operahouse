import sys; name,study=sys.argv[1:3]; sys.argv=['x',name,study]; sys.path[:0]=['.','/tmp/a']
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import scenemix as C
import numpy as np, subprocess, json
b=C.J['barStarts']; occ={}
for i,x in enumerate(C.FULL):
    for n in C.Z.NOTES[i]:
        for k in range(len(b)):
            if n[0]<(b[k+1] if k+1<len(b) else 1e9) and n[1]>b[k]+.02: occ.setdefault(k+1,set()).add(x[0])
print('bars without any player:',[k for k in range(1,len(b)+1) if k not in occ])
r=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,np.float32)
def levels(d,bt):
    o={}
    for p in ('vn1','vn2','va','vc','cb','hn1','cl1','bn1','ob1','timp'):
        y=r(f'{d}/{p}.m4a'); o[p]=np.array([10*np.log10((y[int(s*8000):int(e*8000)]**2).mean()+1e-10) for s,e in zip(bt,bt[1:])])
    return o
pj=json.load(open('/mnt/project-files/study-mode/lines/bar-times.json')); pt=[x['start'] for x in pj['bars']]
wj=json.load(open('/mnt/project-files/study-mode/scenes/act1-p056/bar-times.json')); wj=wj if isinstance(wj,list) else [x['start'] for x in wj['bars']]
for nm,d,bt in (('prelude','/tmp/a/st7',pt),('walk','/tmp/a/p56/stems6',wj),(name,f'/tmp/a/rec/{name}/stems',b)):
    o=levels(d,bt); q=lambda a,c:(lambda m:f'{np.median((o[a]-o[c])[m]):5.1f} ({m.sum()})')((o[a]>-60)&(o[c]>-60))
    print(nm,'cb-vc',q('cb','vc'),'vc-va',q('vc','va'),'vn1-va',q('vn1','va'),'vn2-va',q('vn2','va'),'hn1-vc',q('hn1','vc'),'cl1-va',q('cl1','va'),'bn1-vc',q('bn1','vc'),'timp-cb',q('timp','cb'))
for p in ():
    print(p,sorted({'%d:%02d'%divmod(int(n[0]),60) for i,x in enumerate(C.FULL) if x[0]==p for n in C.Z.NOTES[i]})[:40])
