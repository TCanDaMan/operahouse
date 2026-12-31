"""glossary_facts.txt + Neon's texts + the acts -> surface/glossary.js (const GLOSSARY). Run: python3 glossary.py FOLDER_WITH_act1_act2_act3
Each entry: id, k (kind), n (name), t (text), f (the forms it takes in a text), at [piece, bar, line] where it can be heard, tune (a key of TUNES), l (lines of the score it belongs to),
of: the opera it belongs to; without it the entry is about music in general, for any opera or symphony."""
import json,pathlib,sys,re
here=pathlib.Path(__file__).parent;acts=pathlib.Path(sys.argv[1]);J=here/'neon-output-5.json';neon=json.loads(J.read_text()) if J.exists() else {}
fix=json.loads((here/'glossary-fixes.json').read_text()) if (here/'glossary-fixes.json').exists() else {}
def curl(t):t=t.replace("'",'’');return re.sub(r'"([^"]*)"',r'“\1”',t)
TUNE=dict(grail='grail',dresdenamen='grail',dove='faith',purefool='fool',compassion='fool',grailbells='bells',maidens='waltz',goodfriday='meadow',motif='open')
LINES=dict(parsifal='pars',amfortas='amf',kundry='kun',gurnemanz='gur',klingsor='kli',titurel='tit',maidens='g1a g2a c1a c2a',squires='kn1',knights='rit1 t1 t2',englishhorn='eh',bassclarinet='bcl',contrabassoon='cbn',timpani='timp',tuba='tu',harp='hp',grailbells='bell1 bells',thundermachine='thunder')
def first(line):
    for a in ('act1','act2','act3'):
        best=None
        for p in acts.glob(f'{a}/{a}-*.json'):
            P=json.loads(p.read_text());L=P['lines'].get(line)
            if L and L['n']:b=L['n'][0][0]+P['a']-1;best=min(best or 1e9,b)
        if best:return [a,best,line]
    raise SystemExit('no notes for '+line)
out=[]
for l in open(here/'glossary_facts.txt'):
    if l[0]=='#':continue
    i,k,n,f,at,t=l.rstrip('\n').split('|');e=dict(id=i,k=k,n=n,t=curl(fix.get(i) or neon.get(i) or t.strip()),f=[x.replace("'",'’') for x in f.split(',') if x])
    if at:m=re.match(r'(act\d):(\d+)$',at);e['at']=[m[1],int(m[2])] if m else first(at)
    if i in TUNE:e['tune']=TUNE[i]
    if i in LINES:e['l']=LINES[i].split()
    if k in('person','thing','word','history') and i!='bayreuth' or i in('grailbells','sehrlangsam'):e['of']='parsifal'
    out.append(e)
(here/'../design/surface/glossary.js').write_text('/* Names and words, explained where they appear. Texts by Gemini 4 Neon from checked facts. Made by prototypes/writing/glossary.py; what the fields mean is written there */\nconst GLOSSARY=[\n'+',\n'.join(json.dumps(e,ensure_ascii=False,separators=(',',':')) for e in out)+']\n')
print(len(out),'entries,',sum(e['id'] in neon for e in out),'by Neon;',[(e['id'],e['at']) for e in out if len(e.get('at',[]))>2])
