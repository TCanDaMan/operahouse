"""musicxml + score/voices/grail-text.json -> grail-score.html, print it to PDF from a browser.  Needs verovio (pip)."""
import verovio,json,html
d=json.load(open('score/voices/grail-text.json')); body=''
for s in d['statements']:
    n=s['passage']; t=verovio.toolkit(); t.setOptions(dict(pageWidth=2700,pageHeight=3000,scale=40,adjustPageHeight=True,footer='none',header='none',pageMarginTop=30,breaks='auto',svgViewBox=True))
    t.loadFile(f'musicxml/parsifal-grail-{n}.musicxml'); assert t.getPageCount()==1,t.getPageCount()
    w=''.join(f'<span><b>{html.escape(a)}</b><i>{html.escape(b)}</i></span>' for a,b in s['words'])
    nt=''.join(f'<li><b>{d["notes"][k]["flag"].capitalize()}.</b> {html.escape(d["notes"][k]["text"])}</li>' for k in s['notes'] if k in('unsrer-liebe','mein-genitive') or n=='first')
    body+=f'<section><h1>“Nehmet hin”, {n} statement</h1><p class=w>{html.escape(s["singers"])}. Bars count from “Sehr langsam” in the Grail scene.</p>{t.renderToSVG(1)}<p class=g>{html.escape(s["german"])}</p><p class=e>{html.escape(s["english"])} <small>a guide to the meaning, draft</small></p><div class=ws>{w}</div><ul>{nt}</ul></section>'
open('grail-score.html','w').write('<meta charset=utf8><style>@page{size:Letter landscape;margin:11mm}body{font:10.5pt Georgia,serif;margin:0;color:#1c1a17}section{break-after:page;height:190mm;overflow:hidden}section:last-child{break-after:auto}h1{font-size:16pt;margin:0}.w{margin:2px 0 4px;color:#555}svg{width:100%;max-height:128mm;display:block}.g{font-size:13pt;font-style:italic;margin:6px 0 0}.e{font-size:12pt;margin:2px 0 6px}small{color:#777}.ws span{display:inline-block;margin:0 14px 4px 0}.ws i{display:block;font-size:9pt;color:#555}ul{margin:4px 0;padding-left:16px;font-size:9pt}</style>'+body)
