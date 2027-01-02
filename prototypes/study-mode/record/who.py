"""python3 who.py SCENE STEMS a z : notes sounding with markings, and raw/new level per half second"""
import sys,os,numpy as np,glob
sc,st,a,z=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); sys.argv=['x',sc,'/tmp/a/w22/prototypes/study-mode']; sys.path[:0]=['.','/tmp/a']
import scene,lv,mix as M,carry as K,fades as F
ps=[l['id'] for l in K.D['lines']]
for p in ps:
    ns=[n for n in sorted(K.notes(p)) if n[0]<z and n[1]>a]
    if not ns: continue
    x=lv.load(f'{st}/{p}.m4a') if os.path.exists(f'{st}/{p}.m4a') else None
    print(p,' '.join(f'{n[0]:.1f}-{n[1]:.1f}:{n[2]}[{n[3]:.2f}>{n[4]:.2f}{"".join(n[5])}]' for n in ns)[:900])
    if x is not None: print('    ',' '.join('%.0f'%(20*np.log10(np.sqrt((x[int(s*16000):int((s+.5)*16000)]**2).mean())+1e-9)) for s in np.arange(a,z,.5)))
