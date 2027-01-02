# python3 clipmix.py prelude|SCENE lastbar out [folder]
import sys,os,json,numpy as np
what,last,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; R='/home/claude/operahouse/prototypes/study-mode'; os.chdir(R); sys.path.insert(0,R)
folder=sys.argv[4] if len(sys.argv)>4 else None
if what=='prelude':
    sys.argv=['x']; import fullmix as X; a=['/tmp/a/pl/Lines','/tmp/a/pl/Brass trial','/tmp/a/pl/Strings and winds trial']
else:
    d={'act1-p008':'/tmp/a/p8','act1-p007':'/tmp/a/p7','act1-p056':'/tmp/a/p56'}.get(what,'/tmp/a/rec/'+what); sys.argv=['scenemix.py',what,'/tmp/a/w22/prototypes/study-mode']; import scenemix as S; X=S.X; a=[d+'/lines',d+'/strings',None]
X.END=X.at(last+1)+3
Z=X.Z
for i,v in enumerate(Z.NOTES):
    k=[q for q in v if q[0]<X.END-1]; v[:]=k if len(k) else v[:0]
y,f=X.mix(*a,folder); X.report(f); print('peak',round(20*np.log10(abs(y).max()),1)); y=X.limit(y,X.P.TEMPLATE['master']['peak']); n=int(2.5*X.SR); y[-n:]*=np.linspace(1,0,n,dtype=np.float32)[:,None]; X.save(y,out)
print(' '.join(f'{b}:{20*np.log10(np.sqrt((y[int(X.at(b)*X.SR):int(X.at(b+1)*X.SR)]**2).mean())+1e-9):.0f}' for b in range(1,last+1)))
