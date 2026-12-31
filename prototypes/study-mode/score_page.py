"""musicxml + score/voices/grail-text.json -> grail-score.html (or the path given), print it to PDF from a browser.  Needs verovio (pip)."""
import verovio,json,html,sys
from lxml import etree
d=json.load(open('score/voices/grail-text.json')); body=''; e=html.escape
def music(n,h):   # verovio drops a clef change at the very start of a bar on a part's second staff: move it to the end of the bar before
    t=etree.parse(f'musicxml/parsifal-grail-{n}.musicxml')
    for p in t.findall('.//part'):
        ms=p.findall('measure')
        for a,b in zip(ms,ms[1:]):
            x=b.find('attributes')
            if x is not None and x.find('clef') is not None and b.index(x)<2: a.append(x)
    v=verovio.toolkit(); v.setOptions(dict(pageWidth=2700,pageHeight=h,scale=40,adjustPageHeight=True,footer='none',header='none',pageMarginTop=30,breaks='auto',svgViewBox=True)); v.loadData(etree.tostring(t).decode())
    return [v.renderToSVG(i+1) for i in range(v.getPageCount())]
def section(title,sub,svg,rest=''): return f'<section><h1>{title}</h1><p class=w>{sub}</p>{svg}{rest}</section>'
AT=dict(light=(26,35),titurel=(0,0),fade=(36,53),bread=(54,70),blood=(71,87),knights=(88,123),selig=(124,135))
def stage(n): lo,hi=AT.get(n,(0,0)); return ''.join(f'<p class=dir><b>Bar {x["bar"]}.</b> <i>{e(x["german"])}</i><br>{e(x["english"])}</p>' for x in d['stage'] if lo<=x['bar']<=hi)
st={s['passage']:s for s in d['statements']}; big={}
for n,title,sub in(('first','“Nehmet hin”, first statement',''),('link','Between the statements, bars 7 to 19','Orchestra alone'),('second','“Nehmet hin”, second statement',''),('light','The light falls on the cup, bars 26 to 35','Orchestra alone'),('titurel','Titurel, bars 36 to 40',''),('fade','The light fades, bars 41 to 53','Orchestra alone'),('bread','“Wein und Brod”, bars 54 to 70',''),('blood','“Blut und Leib”, bars 71 to 87','Youths, from the middle height of the dome'),('knights','“Nehmet vom Brod”, bars 88 to 123','Knights, both halves'),('selig','“Selig in Liebe”, bars 124 to 135','Boys, youths and knights')):
    if n in('blood','knights','selig'):   # the words get pages of their own
        for i,p in enumerate(music(n,1900 if n!='selig' else 3400)): body+=section(title+(' (continued)' if i else ''),(sub or e(st[n]['singers']))+'.',(stage(n) if n=='selig' and i==0 else '')+p)
        if n=='selig':   # five short lines share a page
            t=''
            for s in (x for x in d['statements'] if x['passage']==n): t+=f'<p class=w>{e(s["singers"])}</p><p class=g>{e(s["german"])}</p><p class=e>{e(s["english"])}</p>'
            ks=list(dict.fromkeys(k for x in d['statements'] if x['passage']==n for k in x['notes'])); body+=section(title+': the words','English: a guide to the meaning, draft.','',t+'<ul>'+''.join(f'<li><b>{d["notes"][k]["flag"].capitalize()}.</b> {e(d["notes"][k]["text"])}</li>' for k in ks)+'</ul>'); continue
        for i,s in enumerate(x for x in d['statements'] if x['passage']==n):
            w=''.join(f'<span><b>{e(a)}</b><i>{e(b)}</i></span>' for a,b in s['words']); nt=''.join(f'<li><b>{d["notes"][k]["flag"].capitalize()}.</b> {e(d["notes"][k]["text"])}</li>' for k in s['notes'])
            body+=section(title+(': the words' if n=='blood' else f': the words, {i+1} of 5' if n=='selig' else ': the wine' if i else ': the bread'),e(s['singers'])+'.','',f'<p class=g>{e(s["german"])}</p><p class=e>{e(s["english"])} <small>a guide to the meaning, draft</small></p><div class=ws>{w}</div><ul>{nt}</ul>')
    elif n in st:
        s=st[n]; pg=music(n,3000 if n not in('bread','blood') else 2000); assert len(pg)==1 or n in('bread','blood'),(n,len(pg)); dirs=stage(n)
        for p in pg[:-1]: body+=section(title,e(s['singers'])+'.',dirs+p); dirs=''; title+=' (continued)'
        w=''.join(f'<span><b>{e(a)}</b><i>{e(b)}</i></span>' for a,b in s['words'])
        nt=''.join(f'<li><b>{d["notes"][k]["flag"].capitalize()}.</b> {e(d["notes"][k]["text"])}</li>' for k in s['notes'] if n!='second' or k=='mein-genitive')
        body+=section(title,e(s['singers'])+'. Bars count from “Sehr langsam” in the Grail scene.',pg[-1],f'<p class=g>{e(s["german"])}</p><p class=e>{e(s["english"])} <small>a guide to the meaning, draft</small></p><div class=ws>{w}</div><ul>{nt}</ul>')
    else:
        for i,p in enumerate(music(n,1650 if n=='light' else 1900)):
            dirs=stage(n) if i==0 else ''
            body+=section(title+(' (continued)' if i else ''),sub+', in Rubinstein\'s piano version.',dirs+p)
open(sys.argv[1] if len(sys.argv)>1 else 'grail-score.html','w').write('<meta charset=utf8><style>@page{size:Letter landscape;margin:11mm}body{font:10.5pt Georgia,serif;margin:0;color:#1c1a17}section{break-after:page;height:190mm;overflow:hidden}section:last-child{break-after:auto}h1{font-size:16pt;margin:0}.w{margin:2px 0 4px;color:#555}svg{width:100%;max-height:106mm;display:block}.dir{font-size:9pt;margin:3px 0}section:not(:has(>.g))>svg{max-height:170mm}section:has(>.dir)>svg{max-height:148mm}.g{font-size:13pt;font-style:italic;margin:6px 0 0}.e{font-size:12pt;margin:2px 0 6px}small{color:#777}.ws span{display:inline-block;margin:0 14px 4px 0}.ws i{display:block;font-size:9pt;color:#555}ul{margin:4px 0;padding-left:16px;font-size:9pt}</style>'+body)
