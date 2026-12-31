"""The score of a stretch with its words, as a page to print. Used by build_stretch.py. Needs verovio (pip)."""
import verovio,html
from lxml import etree
e=html.escape
def page(pc,fn,out):
    t=etree.parse(fn); T=pc.text
    v=verovio.toolkit(); v.setOptions(dict(pageWidth=2700,pageHeight=1950,scale=36,footer='none',header='none',pageMarginTop=20,pageMarginLeft=30,pageMarginRight=30,breaks='auto',condense='auto',condenseTempoPages=True,svgViewBox=True,adjustPageHeight=False,spacingSystem=10,mnumInterval=1,justifyVertically=True)); v.loadData(etree.tostring(t).decode())
    n=v.getPageCount(); body=''; pp=[s[0] for s in pc.o['S']]; title=T.get('title') or pc.name
    def music(i): return v.renderToSVG(i+1)
    note=f'Draft, typed by eye from the vocal score of 1882, printed pages {min(pp)} to {max(pp)}. Piano version by Joseph Rubinstein.'
    for i in range(n): body+=f'<section>{f"<h1>{e(title)}</h1><p class=w>{note}</p>" if i==0 else ""}<div class=m>{music(i)}</div></section>'
    used=[]; w=''
    for s in T['statements']:
        ws=''.join(f'<span><b>{e(a)}</b><i>{e(b)}</i></span>' for a,b in s['words']); nt=''
        for k in s['notes']:
            x=T['notes'][k]; k in used or used.append(k)
        w+=f'<div class=st><p class=w>{e(s["singers"])}</p><p class=g>{e(s["german"])}</p><p class=e>{e(s["english"])}</p><div class=ws>{ws}</div></div>'
    body+=f'<article><h1>The words</h1><p class=w>German as sung. The English is a guide to the meaning, not a singing version, and a draft until an expert has read it.</p>{w}'
    def tx(k): x=T['notes'][k]; return (x.get('flag','').capitalize(),x['text']) if isinstance(x,dict) else ('',x)
    if used: body+='<h1>Notes on single words</h1><ul>'+''.join(f'<li><b>{e(tx(k)[0] or k)}.</b> {e(tx(k)[1])}</li>' for k in used)+'</ul>'
    if T.get('stage'): body+='<h1>Stage directions</h1>'+''.join(f'<p class=dir><b>Bar {x["bar"]}.</b> <i>{e(x["german"])}</i><br>{e(x["english"])}</p>' for x in T['stage'])
    body+='</article>'
    open(out,'w').write('<meta charset=utf8><style>@page{size:Letter landscape;margin:9mm}body{font:10.5pt Georgia,serif;margin:0;color:#1c1a17}section{break-after:page;height:196mm;display:flex;flex-direction:column;overflow:hidden}.m{flex:1;min-height:0}h1{font-size:15pt;margin:0 0 2px}article h1{margin-top:14px}.w{margin:2px 0 3px;color:#555;font-size:9.5pt}svg{width:100%;height:100%;display:block}.st{break-inside:avoid;margin:0 0 11px}.g{font-size:12.5pt;font-style:italic;margin:0}.e{font-size:11.5pt;margin:1px 0 4px}.ws span{display:inline-block;margin:0 13px 3px 0;vertical-align:top}.ws i{display:block;font-size:8.5pt;color:#555}ul{padding-left:16px;font-size:9.5pt}.dir{font-size:9.5pt;break-inside:avoid}</style>'+body); print(n,'pages of music')
