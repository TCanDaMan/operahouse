# plan.py SCENE : click batches (y per track, patch spot) for the Logic work
import re,sys,json
t=open('/home/claude/operahouse/prototypes/study-mode/midi/scenes/TRACKS.md').read()
b=re.search(rf'## {sys.argv[1]}, orchestra.*?\n(.*?)\nmono: (.*?)\n',t,re.S); s=re.search(rf'## {sys.argv[1]}, strings.*?\n(.*?)\n',t,re.S).group(1)
T={}; mono={int(x) for x in b[2].split(',')}; last=None
for m in re.finditer(r'(\d+)(?:-(\d+))? ([^\d].*?)(?=, \d+(?:-\d+)? [A-Zs]|$)',b[1]):
    a,z,p=int(m[1]),int(m[2] or m[1]),m[3]
    how=''
    if p.startswith('Studio'):
        if 'Strings' in p: how='Trem' if 'trem' in p else 'Pizz'; p=last
        last=p
    if p.startswith('Bass Clarinet'): p='Clarinet Solo'
    for i in range(a,z+1): T[i]=(p,how)
y=lambda i:round(166+15.09*(i-1))
w=[(i,p) for i,(p,h) in T.items() if not p.startswith('Studio')]; st=[(i,p,h) for i,(p,h) in T.items() if p.startswith('Studio')]
def alt(L):
    out=[];L=list(L)
    while L:
        k=next((j for j,x in enumerate(L) if not out or x[1]!=out[-1][1]),None)
        if k is None: out.append(('SAME',L[0][1]));k=0
        out.append(L.pop(k))
    return out
Y={'Studio Cellos':298,'Studio Double Basses':317,'Studio Violas':336,'Studio Violins 1':355,'Studio Violins 2':374,'English Horn':216,'Flute Solo':254,'French Horn Solo':292,'Harp':425,'Oboe':521,'Timpani':692,'Trombones':711,'Trumpets':731,'Tuba':750,'Tubular Bells':769}
from collections import Counter
def mixd(L):
    out=[]; L=list(L)
    while L:
        c=Counter(x[1] for x in L); ok=[x for x in L if not out or x[1]!=out[-1][1]] or L; x=max(ok,key=lambda x:(c[x[1]],-x[0])); out.append(x); L.remove(x)
    return out
print(len(T),'tracks'); v1=[y(i) for i,p,h in st if p=='Studio Violins 1']; print('V1 (V2 first, then 355)',v1)
print('STRINGS',[(y(i),Y[p]) for i,p in mixd([(i,p) for i,p,h in st if p!='Studio Violins 1'])])
# interleave winds: group 1 unscrolled Bassoon 221 + Clarinet 355, group 2 scrolled
print('UNSCROLLED bn221 cl355',[(y(x[0]),{'Bassoon Solo':221,'Clarinet Solo':355}[x[1]]) if x[0]!='SAME' else x for x in alt([x for x in w if x[1] in('Bassoon Solo','Clarinet Solo')])])
from collections import Counter
L=[x for x in w if x[1] not in('Bassoon Solo','Clarinet Solo')]; out=[]
while L:
    c=Counter(x[1] for x in L); ok=[x for x in L if not out or x[1]!=out[-1][1]] or L; x=max(ok,key=lambda x:(c[x[1]],-x[0])); out.append(x); L.remove(x)
print('SCROLLED',[(y(i),Y[p]) for i,p in out])
print('SETTINGS',[(i,y(i),('mono ' if i in mono else '')+h) for i,p,h in st]); print('strings file:',s)
