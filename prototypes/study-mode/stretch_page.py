"""The score of a stretch with its words, as a page to print. Used by build_stretch.py. Needs verovio (pip).
Only the singers who sing in a passage get a staff there; each line of music is one picture, so that lines never break across pages."""
import verovio,html,copy
from concurrent.futures import ProcessPoolExecutor as PP
from lxml import etree as E
e=html.escape
def parts_of(pc):    # [(first bar, last bar, singers with a staff)]
    act={b:{l for l in pc.lines for n in pc.V[l] if n['bar']==b} for b in range(pc.a,pc.z+1)}
    if any(p.k[0]=='G' for p in pc.P):
        for p in pc.P:
            if p.k[0]=='G' and any(p.ch): act[p.b].add('bells')
    runs=[]
    for b in range(pc.a,pc.z+1):
        s=act[b]
        if runs and runs[-1][2]==s: runs[-1][1]=b
        else: runs.append([b,b,set(s)])
    while len(runs)>1:          # join short runs to the neighbour that is most like them
        i=min(range(len(runs)),key=lambda i:runs[i][1]-runs[i][0]); n=runs[i][1]-runs[i][0]+1
        if n>=(9 if not runs[i][2] else 5): break
        j=min((k for k in(i-1,i+1) if 0<=k<len(runs)),key=lambda k:len(runs[k][2]^runs[i][2])); a,b=sorted((i,j)); runs[a:b+1]=[[runs[a][0],runs[b][1],runs[a][2]|runs[b][2]]]
    return runs
def cut(root,ids,a,z,keep):  # the bars a to z of the parts wanted, with clef, key and metre written at the start
    R=E.Element('score-partwise',version='3.1'); pl=E.SubElement(R,'part-list'); names=root.findall('part-list/score-part')
    for i,l in enumerate(ids):
        if l not in keep: continue
        pl.append(copy.deepcopy(names[i])); src=root.findall('part')[i]; pt=E.SubElement(R,'part',id=src.get('id')); now={}
        for m in src:
            b=int(m.get('number'))
            if b>z: break
            if b<a:
                for at in m.findall('attributes'):
                    for x in at: now[(x.tag,x.get('number'))]=x
                continue
            m=copy.deepcopy(m); pt.append(m)
            if b==a and now:
                h=m.find('attributes')
                if h is not None and m.index(h)==0:
                    for x in h: now[(x.tag,x.get('number'))]=x
                    m.remove(h)
                h=E.Element('attributes'); m.insert(0,h)
                if a>1 and not any(x.tag=='time' for y in src if y.get('number')==str(a) for x in y.findall('attributes/time')):
                    now[('time',None)]=copy.deepcopy(now[('time',None)]); now[('time',None)].set('print-object','no')
                for t in('divisions','key','time','staves','clef'):
                    for k in sorted((k for k in now if k[0]==t),key=str): h.append(copy.deepcopy(now[k]))
        last=pt[-1]; t=last.findall('attributes')     # no clef change after the last bar line
        if t and last.index(t[-1])==len(last)-1 and len(last)>1: last.remove(t[-1])
    return E.tostring(R).decode()
def draw(x,wide=2700):
    verovio.enableLog(verovio.LOG_OFF); v=verovio.toolkit(); v.setOptions(dict(pageWidth=wide,pageHeight=200,scale=36,footer='none',header='none',pageMarginTop=0,pageMarginBottom=0,pageMarginLeft=20,pageMarginRight=20,breaks='auto',svgViewBox=True,adjustPageHeight=True,mnumInterval=1,minLastJustification=.6,xmlIdSeed=x[1])); v.loadData(x[0])
    L=[v.renderToSVG(i+1) for i in range(v.getPageCount())]
    return draw(x,wide+150) if len(L)>1 and wide<3200 and L[-1].count('class="measure"')<2 else L      # no line with a single bar left over
def page(pc,fn,out):
    T=pc.text; pp=[s[0] for s in pc.o['S']]; title=T.get('title') or pc.name; root=E.parse(fn).getroot(); ids=pc.lines+(['bells'] if any(p.k[0]=='G' for p in pc.P) else [])+['piano']; runs=parts_of(pc)
    with PP() as ex: L=list(ex.map(draw,[(cut(root,ids,a,z,s|{'piano'}),i+1) for i,(a,z,s) in enumerate(runs)]))
    body=f'<h1>{e(title)}</h1><p class=w>Draft, typed by eye from the vocal score of 1882, printed pages {min(pp)} to {max(pp)}. Piano version by Joseph Rubinstein. The clefs of the piano staves are ours.</p>'
    body+=''.join(f'<div class=m>{s}</div>' for l in L for s in l); used=[]; w=''
    for s in T['statements']:
        ws=''.join(f'<span><b>{e(a)}</b><i>{e(b)}</i></span>' for a,b in s['words'])
        for k in s.get('notes',[]): k in used or used.append(k)
        w+=f'<div class=st><p class=w>{e(s["singers"])}</p><p class=g>{e(s["german"])}</p><p class=e>{e(s["english"])}</p><div class=ws>{ws}</div></div>'
    body+=f'<article><h1>The words</h1><p class=w>German as sung. The English is a guide to the meaning, not a singing version, and a draft until an expert has read it.</p>{w}'
    def tx(k): x=T['notes'][k]; return (x.get('flag','').capitalize(),x['text']) if isinstance(x,dict) else (k.replace('-',' ').capitalize(),x)
    if used: body+='<h1>Notes on single words</h1><ul>'+''.join(f'<li><b>{e(tx(k)[0] or k)}.</b> {e(tx(k)[1])}</li>' for k in used)+'</ul>'
    if T.get('stage'): body+='<h1>Stage directions</h1>'+''.join(f'<p class=dir><b>Bar {x["bar"]}.</b> <i>{e(x["german"])}</i><br>{e(x["english"])}</p>' for x in T['stage'])
    body+='</article>'
    open(out,'w').write('<meta charset=utf8><style>@page{size:Letter;margin:11mm 10mm}body{font:10.5pt Georgia,serif;margin:0;color:#1c1a17}.m{break-inside:avoid;margin:0 0 5mm}h1{font-size:15pt;margin:0 0 2px}article{break-before:page}article h1{margin-top:14px;break-after:avoid}.w{margin:2px 0 3px;color:#555;font-size:9.5pt}svg{width:100%;height:auto;max-height:255mm;display:block}.st{break-inside:avoid;margin:0 0 11px}.g{font-size:12.5pt;font-style:italic;margin:0}.e{font-size:11.5pt;margin:1px 0 4px}.ws span{display:inline-block;margin:0 13px 3px 0;vertical-align:top}.ws i{display:block;font-size:8.5pt;color:#555}ul{padding-left:16px;font-size:9.5pt}.dir{font-size:9.5pt;break-inside:avoid}</style>'+body)
    print([(a,z,sorted(s)) for a,z,s in runs]); print(sum(map(len,L)),'lines of music')
