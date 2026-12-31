"""Stand-in sound for a stretch: simulated voices that sing vowels only (choir.py), the sampled piano, and simple bells. Used by build_stretch.py.
It is a learning aid, not a recording of singers: the words cannot be understood."""
import re,os,hashlib,types,numpy as np,multiprocessing as mp
from concurrent.futures import ThreadPoolExecutor as TP
from stretch import midi
import choir as C, render_piano as RP
SR=44100; KNOWN=dict(C.VOW)
def vowel(s,first,last):    # the vowel of a sung German syllable, from its spelling; score/voices/vowels.json and choir.py win
    if s in KNOWN: return KNOWN[s]
    w=re.sub(r"[^a-zäöüß]",'',s.lower()); m=re.search(r'(aa|ee|oo|ie|ei|ai|ey|ay|eu|äu|au|[aeiouäöüy])(h?)(.*)',w)
    if not m: return '@'
    v,h,rest=m.groups(); two={'ie':'i','ei':'aI','ai':'aI','ey':'aI','ay':'aI','eu':'OI','äu':'OI','au':'aU','aa':'a','ee':'e','oo':'o'}
    if v in two: return two[v]
    if v=='e' and not first and rest in('','n','r','m','s','t','l','st','nd','ns','rn'): return '@'
    short=not h and (len(rest)>1 and rest[:2] not in('ss','st') or rest in('ch','ck')); return {'a':'a','e':'E' if short else 'e','i':'I','o':'O' if short else 'o','u':'U' if short else 'u','ä':'E','ö':'E' if short else 'e','ü':'y','y':'y'}[v]
CTX={}
def sing(job):
    pc,l,a,ns,seed,down,n=CTX['pc'],*job; i0=pc.start[a]
    W=types.SimpleNamespace(pas=[('x',a,ns[-1]['bar'])],V={l:ns},midi=midi,secs=lambda b,q=0:pc.at(pc.abs(b,0)+q) if b<=pc.z else pc.at(pc.end),level=lambda _,b,q:pc.level(l,i0+(b-a)*4+float(q)),HERE=pc_here)
    C.W=W
    for i,x in enumerate(ns):
        if x['syl'] in('_','~'): continue
        s=x['syl'].rstrip('-'); before=next((y['syl'] for y in reversed(ns[:i]) if y['syl'] not in('_','~')),''); C.VOW[s]=vowel(s,not before.endswith('-'),not x['syl'].endswith('-'))
    lv=[round(pc.level(l,pc.abs(x['bar'],x['beat'])),3) for x in ns]; T=[round(pc.at(pc.abs(x['bar'],x['beat'])),4) for x in ns]
    k=hashlib.md5(repr((l,seed,down,n,ns,lv,T,open(C.__file__).read(),open(__file__).read()[:2300])).encode()).hexdigest(); f=f'/tmp/choir-cache/{k}.npy'
    if os.path.exists(f): return np.load(f)
    y=C.track('x',l,seed,down,n)*np.sqrt(np.mean(lv)/.5); os.makedirs('/tmp/choir-cache',exist_ok=True); np.save(f,y.astype(np.float32)); return y
pc_here=os.path.dirname(os.path.abspath(__file__))
def solo(nm): return not re.search(r'sopran|alt(os|stimmen)|tenors|tenöre|bass(es|ists)|mezzos|ritter \(knights|boys|youths|chor',nm.lower())
def bells(pc,N):
    y=np.zeros(N)
    for s,e,m,v,_ in pc.bells:
        i=int(pc.at(s)*SR); f=440*2**((m-69)/12); t=np.arange(min(N-i,int(6*SR)))/SR
        z=sum(g*np.exp(-t/d)*np.sin(2*np.pi*f*r*t) for r,g,d in((1,.9,2.6),(2,1,2.2),(2.4,.45,1.6),(3,.5,1.2),(4,.6,1.0),(5.33,.25,.5),(6.7,.15,.3)))*np.clip(t/.004,0,1); y[i:i+len(t)]+=z*(v/100)**1.6
    return y
def sound(pc,out):
    import build_stretch as B
    os.makedirs(out,exist_ok=True); CTX['pc']=pc; jobs=[]; N=int((pc.at(pc.end)+3)*SR)
    for k,l in enumerate(pc.lines):
        lo,hi,cl,nm=pc.N[l]; down=2 if B.clefname(cl)=='bass' else 1 if B.clefname(cl)=='treble8' or 'tenor' in nm.lower() and hi<=70 else 0; grp=[]
        for n in pc.V[l]:        # phrases, cut where the singer is silent for more than three seconds
            x=pc.abs(n['bar'],n['beat'])
            if grp and pc.at(x)-pc.at(pc.abs(grp[-1][-1]['bar'],grp[-1][-1]['beat'])+grp[-1][-1]['len'])<3: grp[-1].append(n)
            else: grp.append([n])
        for g in grp: jobs.append((l,g[0]['bar'],g,k+1,down,1 if solo(nm) else 6))
    fn=B.make_midi(pc,'piano')
    pool=mp.get_context('fork').Pool(); p=pool.apply_async(RP.render,(fn,)); ys=pool.map(sing,jobs,chunksize=1); p=p.get(); pool.close()
    v=np.zeros((N,2)); on=np.zeros(N,bool)
    for (l,a,g,k,_,n),y in zip(jobs,ys):
        s=int(pc.at(pc.start[a])*SR); y=y[:N-s]; pan=(.55,.55) if n==1 else (.75,.45) if k%2 else (.45,.75); v[s:s+len(y)]+=y[:,None]*np.array(pan)*(1 if n==1 else .6); x,z=(int(pc.at(pc.abs(i['bar'],i['beat'])+j)*SR) for i,j in((g[0],0),(g[-1],g[-1]['len']))); on[x:z]=True
    dry=not any(j[5]>1 for j in jobs)
    if len(jobs): v=C.hall(v,2.2 if dry else 3.6,.38 if dry else .55)
    n=max(len(v),len(p)); f=lambda x:np.vstack([x,np.zeros((n-len(x),2))]) if len(x)<n else x; v,p=f(v),f(p)
    if pc.bells: b=bells(pc,n); p=p/np.sqrt((p**2).mean()); p+=C.hall(np.stack([b,b],1)[:n],3,.5)[:n]*.35/max(1e-9,np.sqrt((b[b!=0]**2).mean()))
    p/=np.sqrt((p[np.abs(p).max(1)>1e-3*np.abs(p).max()]**2).mean())
    if len(jobs): v/=np.sqrt((v[:N][on]**2).mean())
    keep=int((pc.at(pc.end)+2.6)*SR); k=int(1.6*SR); v,p=v[:keep],p[:keep]
    for x in(v,p): x[-k:]*=np.linspace(1,0,k)[:,None]
    t=pc.name; J=[(p,'piano only')]+([(.75*v+.62*p,'stand-in voices with piano'),(v,'stand-in voices only')] if jobs else [])
    with TP() as ex: list(ex.map(lambda a:C.write(a[0],f'{out}/{t} - {a[1]}.mp3',f'Parsifal, {t}, {a[1]}'),J))
