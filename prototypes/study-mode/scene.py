"""Shaped playing for a scene of the opera, ready to record in Logic.  python3 scene.py act1-p056 STUDY_DIR
STUDY_DIR: prototypes/study-mode of the singers' branch (its parse.py, build.py, score/orchestra and data).
Writes midi/scenes/NAME-orchestra.mid   every player; strings for the Studio patches
       midi/scenes/NAME-strings.mid     the bowed strings again, for the Jam Pack sections they are blended with
       midi/scenes/NAME.json            tracks in order with patch and seat, and the second at which each bar starts"""
import sys, os, re, json, math, tempfile
from fractions import Fraction as F
HERE=os.path.dirname(os.path.abspath(__file__)); NAME,ST=sys.argv[1],os.path.abspath(sys.argv[2])
sys.path[:0]=[ST]; sys.path.append(HERE); import parse
D=json.load(open(f'{ST}/data/parsifal-{NAME}.json')); BARS={b['bar']:b for b in D['bars']}
tmp=tempfile.mkdtemp()
def one(s):
    """one name for each player: the first of two timpanists, a single staff of bells, and the harp where there are two in other bars"""
    s=re.sub(r'\btimp1\b','timp',s); s=re.sub(r'\bbell\b(?=[@ ,|])','bell1',s)
    return re.sub(r'\bhp\b(?=[@ ,|])','hp1',s) if TWO else s
TWO='hp1@' in open(f'{ST}/score/orchestra/{NAME}.txt').read()
def copy(fn): t=f'{tmp}/{os.path.basename(fn)}'; open(t,'w').write(one(open(fn).read()) if os.path.exists(fn) else ''); return t
parse.FILES=[copy(f'{ST}/score/orchestra/{NAME}.txt')]; parse.MARKFILE=copy(f'{ST}/score/orchestra/{NAME}-marks.txt')
for m in('fp','sfp','mfp'): parse.DYN.setdefault(m,parse.DYN['p'])
beat=lambda s:F(s or '1').limit_denominator(12)-1                        # printed beats count from 1
OWN=f'{HERE}/template/{NAME}.json'; OWN=json.load(open(OWN)) if os.path.exists(OWN) else {}
notes=parse.notes
def words():
    """the printed words one at a time: a line of the file may hold several ("3:2 dim. 5 cresc.")"""
    for raw in open(parse.MARKFILE):
        m=re.match(r'words (.+?) \|(.*)',raw)
        if not m: continue
        for x in re.finditer(r'(?<=\s)(\d+)(?::([\d.]+))?(?:/\w+)? (?=\D)(.*?)(?=\s\d+(?::[\d.]+)?(?:/\w+)? \D|$)',m[2].split(' #')[0]): yield [q for tok in m[1].split() for q in parse.players(tok)],int(x[1]),x[2] or '',x[3]
def with_words():
    """printed words that change the loudness count as wedges: cresc., abnehmend, dim."""
    bars,cells,ns,mk=notes(); wedge=[]
    for who,b,q,text in words():
        m=re.search('cresc|abnehm|dim',text)
        if m: wedge+=[dict(part=p,div=d,bar=b,beat=beat(q),mark='<' if 'cresc' in text else '>') for p,d in who]
    full={(x['part'],x['bar'],x['beat']) for x in mk if x['mark'] in '<>'}
    wedge+=[dict(part=p,div='',bar=b,beat=F(q),mark=m) for p,b,q,m in OWN.get('wedges',[])]
    return bars,cells,ns,mk+[w for w in wedge if (w['part'],w['bar'],w['beat']) not in full]
parse.notes=with_words; import build as B; parse.notes=notes
EXTRA=[('bcl','Bass clarinet','cl3'),('tb4','Trombone 4','tb3'),('timp2','Timpani 2','timp'),('stp','Stage trumpets','timp2'),('stb1','Stage trombones 1','stp'),('stb2','Stage trombones 2','stb1'),('drum','Side drum','stb2'),('bell1','Grail bells 1','drum'),('bell2','Grail bells 2','bell1'),('hp','Harp','bell2'),('hp1','Harp 1','hp'),('hp2','Harp 2','hp1')]
for p,n,after in EXTRA:
    if p not in [x[0] for x in B.NAMES]: B.NAMES.insert([x[0] for x in B.NAMES].index(after)+1,(p,n,0))
THUNDER=[(n['t'],n['t']+n['sus']) for n in B.snd if n['part']=='thunder']
if any(n['part']=='thunder' for n in B.snd): print('thunder machine: not for Logic, its own sound is added in the mix'); B.snd=[n for n in B.snd if n['part']!='thunder']
here={n['part'] for n in B.snd}; missing=here-{x[0] for x in B.NAMES}
if missing: sys.exit(f'no name, seat and sound yet for: {sorted(missing)}')
B.NAMES[:]=[x for x in B.NAMES if x[0] in here]
def trills():
    """a trill is played as its two notes in turn, about 11 a second; the upper one follows the key"""
    out=[]
    for n in B.snd:
        if 'tr' not in n['marks'] or n['part'] in('timp','timp2','drum'): out.append(n); continue
        l,a,o=n['sound']; i=parse.STEP.index(l)+1; u=parse.STEP[i%7]; k=B.bars[n['bar']]['fifths']; al=1 if k>0 and u in parse.SHARPS[:k] else -1 if k<0 and u in parse.FLATS[:-k] else 0
        up=12*(o+i//7+1)+parse.SEMI[u]+al; up=n['midi']+(2 if up-n['midi']>2 or up<=n['midi'] else up-n['midi'])
        for x in OWN.get('trills',[]): up=n['midi']+x['up'] if n['part'] in x['parts'].split() and n['bar'] in x['bars'] and ('beat' not in x or abs(n['t']-B.t0[n['bar']]-x['beat']+1)<.05) else up      # a flat or natural printed over the tr
        c=max(4,2*round(float(n['sus'])*60/BARS[n['bar']]['quarterBpm']*5.5)); d=n['sus']/c
        out+=[{**n,'id':f"{n['id']}t{j}",'t':n['t']+j*d,'sus':d,'midi':up if j%2 else n['midi'],'marks':[]} for j in range(c)]; B.MARKS['slurs'].append(dict(part=n['part'],div=n['div'],bar=n['bar'],beat=n['t']-B.t0[n['bar']],toBar=n['bar'],toBeat=n['t']+n['sus']-d-B.t0[n['bar']],toDiv=n['div']))
        print('trill',n['part'],'bar',n['bar'],n['midi'],up)
    return out
def graces():
    """small notes, from template/NAME.json: "after" ends the trill on that beat, "before" leads into the note on it"""
    G=F(1,11); k=0
    for g in OWN.get('grace',[]):
        for p in g['parts'].split():
            pit=[]; main=g.get('main')
            for w in g['notes'].split()+([main] if main else []): l,a,o=re.match(r'([a-g])(##|#|bb|b|=)?(\d)',w).groups(); pit.append(12*(int(o)+1)+parse.SEMI[l]+{'##':2,'#':1,'bb':-2,'b':-1}.get(a,0)+parse.TR.get(parse.fam(p),(0,))[0])
            aim=pit.pop() if main else pit[-1]
            t=B.t0[g['bar']]+F(g['beat']).limit_denominator(12)-1 if g.get('beat') else None; own=[n for n in B.snd if n['part']==p and n['bar']==g['bar']]
            own=[n for n in own if ('tr' in n['marks'] if g['when']=='after' else True) and (t is None or n['t']==t) and ('div' not in g or n['div'] in(g['div'],''))]
            if not own: print('NO PLACE for small notes',p,g); continue
            m=min(own,key=lambda n:abs(n['midi']-aim)); d=min(G,m['sus']/(2*len(pit)) if g['when']=='after' else G); e=m['t']+m['sus'] if g['when']=='after' else m['t']
            if g['when']=='after' and m['midi']!=aim: print('check: small notes end on',pit[-1],'the trill is on',m['midi'],p,g)
            s=e-d*len(pit)
            for n in B.snd:
                if n['part']==p and n['div']==m['div'] and n['t']<s<n['t']+n['sus']<=e+F(1,99) and (n is m or n['midi']!=m['midi'] or g['when']=='before') and (n is m or 'tr' not in n['marks']): n['sus']=s-n['t']
            for j,x in enumerate(pit): B.snd.append({**m,'id':f"{m['id']}g{g['when'][0]}{j}",'t':s+j*d,'sus':d,'midi':x,'marks':[]}); k+=1
    if k: print(k,'small notes')
graces(); B.snd=trills()
def plucked():
    """"pizz." and "Bogen" are printed as words: every note between them is plucked; "stacc." shortens the notes of its bar"""
    w={}
    for who,b,q,text in words():
        for how in re.findall('pizz|Bogen|arco|stacc',text):
            for k in who: w.setdefault(k,[]).append((B.t0[b]+beat(q),how))
    for p,b,q,*how in OWN.get('bogen',[]):      # read later than the words file; a fourth item says "pizz", or "none" for a typed word that stands elsewhere
        at=B.t0[b]+F(q).limit_denominator(12)-1; how=how[0] if how else 'Bogen'; l=w.setdefault((p,''),[])
        if how=='none': l[:]=[i for i in l if i[0]!=at]
        else: l.append((at,how))
    k=0; last={}
    for n in sorted(B.snd,key=lambda n:n['t']):
        key=n['part']; x=sorted(i for (p,v),l in w.items() if p==key and (not v or not n['div'] or v==n['div']) for i in l)      # a word for one half also counts once the section plays together again
        t0,how=next(((t,h) for t,h in reversed(x) if t<=n['t'] and h!='stacc'),(0,''))
        after=next((h for t,h in x if t>t0 and h!='stacc'),'')
        if any(h=='stacc' and B.t0[n['bar']]==t for t,h in x): n['sus']=n['sus']/2
        if how!='pizz': continue
        # where no "Bogen" is entered, the bow comes back with a held, trembling or trilled note, or after two bars of rest if the next word is not "Bogen"
        was=last.get(key)
        if was and was[0]==t0 and (was[2] or n['t']-was[1]>8 and after!='Bogen' or n['sus']>=2 or 'trem' in n['marks'] or re.search(r't\d+$',n['id'])):
            if not was[2]: print('bow assumed back:',n['part']+n['div'],'bar',n['bar'],'(plucked from bar',next(q for q in sorted(B.t0) if B.t0[q]+B.bars[q]['beats']>t0),')')
            last[key]=(t0,n['t'],True); continue
        last[key]=(t0,n['t'],False)
        if 'trem' not in n['marks']: n['marks']=[*n['marks'],'pizz']; k+=1
    print(k,'plucked notes')
plucked()
for n in B.snd:
    if n['part'][:4]=='bell': n['sus']=max(n['sus'],F(3))            # bells ring on
    if n['part']=='drum': n['midi']=38
    if n['part'] in('hp','hp1','hp2'): n['sus']=max(n['sus'],F(4))                    # harp strings ring on
LAST=max(BARS); change=[b for b in sorted(BARS) if b==1 or BARS[b]['time']!=BARS[b-1]['time'] or BARS[b]['keyFifths']!=BARS[b-1]['keyFifths']]
def tempo(b,x):
    """the scene's own speeds, going over smoothly inside a bar that is much slower than the one before"""
    return BARS[b]['quarterBpm']
B.tempo=tempo; sys.path.insert(0,HERE); import perform as P
P.DRUMS|={'timp2','drum','bell1','bell2','hp','hp1','hp2'}; P.SPEAK['timp2']=.004; P.SECTIONS[:]=change+[LAST+1]
def lean(name,b,x):
    """four-bar breathing, and a little room before each new section"""
    f=1+.03*math.sin(2*math.pi*((b-1+x)%4)/4-.6); z=next(s for s in P.SECTIONS if s>b)
    return f*(1-.08*P.smooth(x)) if z==b+1 and z-max(s for s in P.SECTIONS if s<=b)>3 else f
P.lean=lean
def order():
    out=[]
    for p,label,_ in B.NAMES:
        mine=[n for n in B.snd if n['part']==p]; out.append((p,label,40,'',''))
        if any(n['div']=='b' or n['id'] in P.LOW for n in mine if not {'trem','pizz'}&set(n['marks'])): out.append((p,label,40,'b',''))
        out+=[(p,label,40,'',how) for mark,how in(('trem','tremolo'),('pizz','pizzicato')) if any(mark in n['marks'] for n in mine)]
    return out
P.LOW=P.split_chords(); P.order=order
import mix as M, carry as K, phrase as H
def played(p):
    """as in carry.py, from the scene's own notes"""
    for n in B.snd:
        if n['part']==p: k=(p,n['div']); a,z=H.sec(n['t']),H.sec(n['t']+n['sus']); yield a,z,n['midi'],B.level(k,n['t']),B.level(k,n['t']+n['sus']-F(1,64)),n['marks']
K.notes=played; P.SHAPE=H.player
if __name__=='__main__':
    os.makedirs(HERE+'/midi/scenes',exist_ok=True); STR={'vn1','vn2','va','vc','cb'}; o=f'{HERE}/midi/scenes/{NAME}'; full=order()
    P.run(NAME,1,LAST,STUDIO=STR,out=o+'-orchestra.mid')
    snd=B.snd; B.snd=[n for n in snd if n['part'] in STR and not {'trem','pizz'}&set(n['marks'])]; P.order=lambda:[x for x in full if x[0] in STR and not x[4]]; second=P.order(); P.run(NAME,1,LAST,only=STR,STUDIO=set(),out=o+'-strings.mid'); B.snd=snd
    # every track gets a program that Logic turns into a real track (47 or none gives a silent one); the patch is chosen there by hand
    import mido
    for f in('-orchestra.mid','-strings.mid'):
        m=mido.MidiFile(o+f)
        for t in m.tracks[1:]:
            for i,x in enumerate(t):
                if x.type=='program_change': t[i]=x.copy(program=40)
            now=0; ev=[]; on={}                                       # a pitch that comes back while it still sounds is let go first
            for x in t: now+=x.time; ev.append([now,x])
            for e in ev:
                x=e[1]
                if x.type not in('note_on','note_off'): continue
                if x.type=='note_on':
                    if on.get(x.note): on[x.note][0]=max(on[x.note][2],e[0]-12); on.pop(x.note)
                    off=next((y for y in ev[ev.index(e)+1:] if y[1].type=='note_off' and y[1].note==x.note and len(y)==2),None)
                    if off: off.append(e[0]+1); on[x.note]=off
                elif on.get(x.note) is e: on.pop(x.note)
            ev.sort(key=lambda e:(e[0],e[1].type!='note_off' and e[1].type!='track_name',e[1].type=='note_on',e[1].type=='end_of_track')); now=0
            for i,e in enumerate(ev): t[i]=e[1].copy(time=e[0]-now); now=e[0]
        m.save(o+f)
    ck=P.Clock(NAME,1,LAST); q,s=zip(*ck.pts); at=lambda x:next(b+(c-b)*(x-a)/(d-a) if d>a else b for (a,b),(d,c) in zip(ck.pts,ck.pts[1:]) if x<=d)
    T=P.TEMPLATE['families']; fam=lambda p:p if p in T else p.rstrip('0123456789')
    row=lambda i,x,kind:dict(track=i,part=x[0],name=x[1]+(' (divided)' if x[3] else '')+(f' ({x[4]})' if x[4] else ''),patch=('Studio Strings, '+x[4]) if x[4] else T[fam(x[0])]['patches'].get(kind) or next(iter(T[fam(x[0])]['patches'].values())),seat=P.seat(x[0]),**({'check':T[fam(x[0])]['check']} if 'check' in T[fam(x[0])] else {}))
    json.dump(dict(scene=NAME,phrased=True,bars=LAST,seconds=round(ck.pts[-1][1],2),orchestra=[row(i+1,x,'section' if fam(x[0]) in('tp','tb') else 'now') for i,x in enumerate(full)],strings=[row(i+1,x,'section') for i,x in enumerate(second)],barStarts=[round(at(float(B.t0[b])),3) for b in range(1,LAST+1)],**({'thunder':[round(at(float(THUNDER[0][0])),3),round(at(float(THUNDER[-1][1])),3)]} if THUNDER else {})),open(o+'.json','w'),indent=1)
    print(len(full),'tracks and',len(second),'string tracks')
