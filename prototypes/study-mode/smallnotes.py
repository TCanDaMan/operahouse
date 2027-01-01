"""small-notes/NAME.txt (a reader's list: part | bar | beat | main note | kind | small notes | upper note) -> template/NAME.json
   python3 smallnotes.py NAME LISTFILE"""
import json,re,sys
NAME,F=sys.argv[1:3]
SEMI=dict(c=0,d=2,e=4,f=5,g=7,a=9,b=11); AC={'##':2,'#':1,'bb':-2,'b':-1}
PIT=r'\b([a-g])(##|#|bb|b|=)?(\d)\b'
def midi(w): l,a,o=re.match(PIT,w).groups(); return 12*(int(o)+1)+SEMI[l]+AC.get(a,0)
num=lambda s:float(s) if '.' in s else int(s)
trills=[]; grace=[]; bogen=[]
for line in open(F):
    if line.startswith('bogen'): _,p,b,q=[x.strip() for x in line.split('|')]; bogen+=[[p,int(b),num(re.match(r'[\d.]+',q)[0])]]; continue
    if line.startswith('#') or line.count('|')<6: continue
    part,bar,beat,main,kind,small,upper=[x.strip() for x in line.split('|')][:7]
    if part=='part': continue
    part=part.replace(',',' '); a,*z=re.findall(r'\d+',bar); bars=list(range(int(a),int((z or [a])[0])+1)); dv=re.match(r'(\w+)\.(\w)$',part)
    if dv: part=dv[1]
    u=re.match(PIT,upper)
    if u and 'tr' in kind:
        up=midi(upper)-midi(main)
        if up not in(1,2,3): print('?? upper note',line.strip())
        trills.append({"parts":part,"bars":bars,"up":up,**({"beat":num(beat)} if len(bars)==1 else {})})
    notes=' '.join(m[0] for m in re.finditer(PIT,small))
    if notes:
        when='before' if kind.startswith('before') else 'after'
        for b in bars: grace.append({"parts":part,"bar":b,"when":when,"notes":notes,"beat":num(beat),"main":re.match(PIT,main)[0],**({"div":dv[2]} if dv else {})})
about="What belongs to this scene only. grace: small notes in written pitch, read from the 1906 study score on 2027-01-01. trills: how far up the upper note lies, in half steps. ride: balance moves [bar, dB]."
j=lambda L:',\n  '.join(map(json.dumps,L))
o='{\n "about": '+json.dumps(about)+',\n "ride": {},\n "trills": [\n  '+j(trills)+'\n ],\n "bogen": '+json.dumps(bogen)+',\n "grace": [\n  '+j(grace)+'\n ]\n}\n'
json.loads(o); open(f'template/{NAME}.json','w').write(o); print(len(trills),'trills',len(grace),'small-note places')
