/* The way in: composers, the opera with its drawn story, its tunes and listening paths. Everything here opens the player at one exact bar, and the player leads back.
   It fills #shelf. The player itself is surface.js, an act's own page is page() there. */
const DRAWN=[ // the seven places of the drawing, its proportions, the scenes of the player that belong to each, and which tunes are drawn there
 {k:'Prelude',w:21,m:['open','grail','faith'],id:'act1',of:[0],t:'Prelude',s:'The orchestra alone, before the curtain opens. It lays out the opening tune, the Grail tune and the Faith tune.'},
 {k:'The forest',w:50,m:['open','grail','faith'],id:'act1',of:[1,2,3],t:'Act I: the forest',s:'He does not know his own name. The old knight makes him look at what he has done.'},
 {k:'The Grail hall',w:45,m:['open','grail','faith'],id:'act1',of:[4,5,6,7],t:'Act I: the Grail ceremony',s:'The knights live by the Grail. Each time the king uncovers it, his wound opens. The boy watches and says nothing.'},
 {k:'Klingsor',w:25,m:['grail'],id:'act2',of:[0],t:'Act II: Klingsor’s castle',s:'Klingsor was turned away by the Grail knights and took the spear. The Grail music returns here with its harmony distorted.'},
 {k:'The garden',w:44,m:['open'],id:'act2',of:[1,2,3,4,5,6],t:'Act II: Kundry’s kiss',s:'Kundry kisses Parsifal. He pulls away and cries out the king’s name. For the first time he feels someone else’s pain.'},
 {k:'Good Friday',w:45,m:['open','grail','faith'],id:'act3',of:[0,1,2],t:'Act III: Good Friday',s:'Years have passed. Parsifal returns with the spear on Good Friday, and the meadow is in flower.'},
 {k:'Healing',w:31,m:['open','grail','faith'],id:'act3',of:[3,4],t:'Act III: the ending',s:'Parsifal touches the wound with the spear and heals Amfortas. The last chorus reaches back to the tune of the very beginning.'}]
const SCENES=DRAWN // for the drawing itself, art.js
const TINTS={open:'#be3b21',grail:'#17728a',faith:'#b5760f',fool:'#6b559c',bells:'#8a5a3c',waltz:'#b04a86',meadow:'#3c7a34'}
const CONTOUR={open:[56,60,63,65,65,67,68,67,60,62,63,56,58,60,61,60,58,60,60],last:[56,56,58,58,60,61,63,63,63],grail:[63,65,68,68,70,72,73,75,75],bent:[63,65,68,67,71,69,74,72,70],faith:[63,68,67,65,63,65,67]}
const PATHS=['Going tonight','Motifs','In the pit','Ideas','Stagings'],SUM=DRAWN.reduce((a,s)=>a+s.w,0)
const pieceOf=id=>pieces.find(p=>p.id===id),scenesOf=d=>d.of.map(i=>pieceOf(d.id).act.scenes[i])
const NEXT=draw_('m9 5 7 7-7 7')
/* ---------- where a bar stands in the drawing, from 0 to 1 */
function storyAt(id,bar){let x=0;for(const d of DRAWN){if(d.id===id){const s=scenesOf(d),a=s[0].a,z=s.at(-1).z;if(bar>=a&&bar<=z)return(x+(bar-a)/(z-a+1)*d.w)/SUM}x+=d.w}return null}
function storyBar(f){let x=0;f=Math.max(0,Math.min(.9999,f))*SUM;for(const d of DRAWN){if(f<x+d.w){const s=scenesOf(d),a=s[0].a,z=s.at(-1).z;return[d.id,Math.floor(a+(f-x)/d.w*(z-a+1))]}x+=d.w}}

/* ---------- going from place to place, and back the way you came */
let trail=[],at_='parsifal',chosen=-1,lit_='',ringing=0
const titleOf=v=>v==='player'?'Back to the music':v==='home'?'Composers':v==='parsifal'?'Parsifal':v.startsWith('motif:')?TUNES[v.slice(6)][0]:v.startsWith('words')?'Names and words':v.startsWith('path:')?PATHS[v.slice(5)]:pieceOf(v)?.name||v
const mark=()=>({v:$('shelf').hidden?$('page').hidden?'player':P.id:at_,y:$('shelf').scrollTop,x:$('shelf').querySelector('.panwrap')?.scrollLeft||0})
function visit_(v){trail.push(mark());show_({v,y:0})}
function show_({v,y=0,x=0}){
 hush();if(v==='player'){$('shelf').hidden=$('page').hidden=true;bits();P.s.stage.resize();return}
 P?.s.stop();quiet();shut();if(pieceOf(v)){$('shelf').hidden=true;return enter(pieceOf(v))}
 at_=v;$('page').hidden=true;const el=$('shelf');el.hidden=false;front();el.scrollTop=y;if(v.startsWith('words:')&&!y)el.querySelector(`[data-e="${v.slice(6)}"]`)?.scrollIntoView({block:'center'});const w=el.querySelector('.panwrap');if(w)w.scrollLeft=x;el.querySelector('button')?.focus({preventScroll:true})
}
function leave(){if(!$('shelf').hidden||!$('page').hidden);else if(P){const K=P.s.core;mem.set('last',P.id+':'+(K.barAt(K.pos)+1))}show_(trail.pop()||{v:at_==='home'?'home':'parsifal'})}
/** Open the player at one bar, and play. */
function openAt(id,bar,ls=[]){
 const from=mark(),p=pieceOf(id);hush();trail.push(from);enter(p,null,true);const K=P.s.core;K.pos=K.B[bar-1][4]+.001;K.warm().then(r=>r.pianoIn?.()).catch(()=>{})
 if(P.act){landed=[P.id,K.pos];P.act.ready(K.pos).then(()=>{regroup();P.s.stage.focus(K.pos,0);P.s.stage.need()}).catch(lost)}
 ls.forEach(l=>pins.add(l));lead();dive(0);P.s.stage.focus(K.pos,0);go_();$('cv').focus({preventScroll:true})
}
/* ---------- a tune by itself, on the piano, its shape filling as it sounds */
function hush(){ringing++;for(const x of hush.on||[])x.stop?.();hush.on=[];$('shelf').querySelectorAll('.tune rect.now').forEach(r=>r.classList.remove('now'))}
async function ringTune(k){
 hush();const my=ringing,K=pieces[0].s.core;let r;try{r=await K.warm();await r.pianoIn()}catch{return hint('The piano did not load. Check the connection, then try again.',4000)}if(my!==ringing)return
 const beat=.62,t0=r.ctx.currentTime+.08,N=TUNES[k][2];r.keys??=r.orch.bus({gain:1,reverb:.16});r.ctx.resume();hush.on=N.map(([t,d,m])=>r.orch.note({instrument:'piano',midi:m,at:t0+t*beat,duration:d*beat*1.05,velocity:.62,out:r.keys})).filter(Boolean)
 const bars=[...$('shelf').querySelectorAll('.tune[data-k="'+k+'"] rect')],step=()=>{if(my!==ringing)return;const q=(r.ctx.currentTime-t0)/beat;bars.forEach((b,i)=>b.classList.toggle('now',q>=N[i%N.length][0]&&q<N[i%N.length][0]+N[i%N.length][1]));if(q<N.at(-1)[0]+N.at(-1)[1])requestAnimationFrame(step)};step()
}

/* ---------- the pages */
const row=(name,to,meta='')=>`<button class="item" data-to="${to}"><span class="round">${to.startsWith('at:')?PLAY:NEXT}</span><span>${name}</span>${meta?`<span class="range">${meta}</span>`:''}</button>`
const barName=(id,bar)=>{const p=pieceOf(id);return'Bar '+(p.act?p.act.num(bar-1):bar)}
const inScene=(d,i,b)=>{const s=pieceOf(d).act.scenes[i];return s.a+b-1}
const lineOf=(p,x,y,W,H)=>{const lo=Math.min(...p),hi=Math.max(...p),g=W/p.length,Y=m=>y+H*(1-(m-lo)/(hi-lo||1)),k=Math.min(7,g*.45);return p.map((m,i)=>(i?'':'M'+x+' '+Y(m))+'H'+(x+g*(i+1)-k)+(i<p.length-1?'C'+(x+g*(i+1))+' '+Y(m)+' '+(x+g*(i+1))+' '+Y(p[i+1])+' '+(x+g*(i+1)+k)+' '+Y(p[i+1]):'')).join('')}
function threads_(){
 const el=$('shelf').querySelector('.threads');if(!el)return;const W=el.clientWidth,H=el.clientHeight;let x=0,o='';el.setAttribute('viewBox',`0 0 ${W} ${H}`)
 DRAWN.forEach((s,i)=>{const sw=s.w/SUM*W;for(const m of s.m){const c=m==='open'&&i===6?'last':m==='grail'&&i===3?'bent':m,cw=Math.min(sw*.74,m==='open'?170:110),d=lineOf(CONTOUR[c],x+(sw-cw)*(m==='grail'?.72:m==='faith'?.3:.5),{open:.06,grail:.2,faith:.33}[m]*H,cw,H*.085);o+=`<g class="${m}" data-to="motif:${m}"><title>${TUNES[m][0]}</title><path d="${d}" stroke="#0000" stroke-width="34"/><path d="${d}" stroke="#fff6df" stroke-width="10"/><path d="${d}" stroke="${TINTS[m]}" stroke-width="5"/></g>`}x+=sw})
 el.innerHTML=o
}
const story=(plain,marks='')=>`<div class="panwrap"><div class="pan${plain?' low':''}" data-only="${plain?'':lit_}"><canvas class="art" data-art="pan" aria-hidden="true"></canvas>${plain?'':`<div class="cols">${DRAWN.map((s,i)=>`<button style="flex-grow:${s.w}" data-place="${i}" aria-pressed="${chosen===i}">${s.k}</button>`).join('')}</div><svg class="threads"></svg>`}${marks}</div></div>`
function placeCard(){
 if(chosen<0)return'<p class="tip">Tap a place in the drawing to see its scenes. Tap a colored line to follow that tune.</p>';const d=DRAWN[chosen]
 return`<div class="card"><div><h3>${d.t}</h3><p>${d.s}</p><button class="textb" data-to="${d.id}">${pieceOf(d.id).name}, scene by scene</button></div><div>${scenesOf(d).map(s=>row(s.name,`at:${d.id}:${s.a}`,s.who.includes('vn1')?'Orchestra':'Piano')).join('')}</div></div>`
}
const depthTabs=()=>`<div class="seg" role="group" aria-label="How much detail">${depths.map((n,i)=>`<button data-depth="${i}" aria-pressed="${i===depth}">${n}</button>`).join('')}</div>`
const big=k=>`<div class="tune" data-k="${k}" style="--c:${TINTS[k]}">${shape(k,150)}</div>`
const head=(back,extra='')=>`<header><div>${back?`<button class="pillb" data-back>${BACK}${back}</button>`:''}</div>${extra}</header>`
const VIEWS={
 home:()=>`${head('',`<div class="brand">${NAME}</div>`)}<h1>Composers</h1><section><h2>Richard Wagner</h2><p class="lead">Born in Leipzig in 1813, died in Venice in 1883. Parsifal, first performed in Bayreuth on 26 July 1882, is his last opera.</p><div class="works"><button class="work" data-to="parsifal"><canvas class="art" data-art="hero" aria-hidden="true"></canvas><b>Parsifal</b><span>Three acts, 1882</span></button><div class="work wait"><b>Das Rheingold</b><span>Planned next. No music is entered yet.</span></div></div></section>`,
 parsifal:()=>{const last=(mem.get('last')||'').split(':'),lp=pieceOf(last[0]),ls=lp?.act&&lp.act.scenes.find(s=>s.a<=+last[1]&&s.z>=+last[1])
  return`${head(trail.length?titleOf(trail.at(-1).v):'Composers',`<div class="brand">${NAME}</div>`)}
  <div class="poster"><canvas class="art" data-art="hero" aria-hidden="true"></canvas><div><p>Richard Wagner</p><h1>Parsifal</h1><div class="acts"><button class="pill hot" data-to="at:act1:1">${PLAY}Play from the beginning</button>${ls?`<button class="pill" data-to="at:${last[0]}:${last[1]}">Go on: ${ls.name}</button>`:''}</div></div></div>
  <section><div class="between"><h2>The whole opera</h2><div class="keys" role="group" aria-label="Show one tune">${['open','grail','faith'].map(k=>`<button style="--c:${TINTS[k]}" data-lit="${k}" aria-pressed="${lit_===k}">${TUNES[k][0]}</button>`).join('')}</div></div>${story()}<div id="placeCard">${placeCard()}</div></section>
  <section><h2>Tunes</h2><div class="tuneGrid">${Object.keys(TUNES).map(k=>`<button data-to="motif:${k}" style="--c:${TINTS[k]}">${shape(k,44)}<b>${TUNES[k][0]}</b></button>`).join('')}</div></section>
  <section><h2>Who is who</h2>${people()}</section>
  <section><h2>Listening paths</h2><div class="paths">${PATHS.map((p,i)=>`<button class="path" data-to="path:${i}"><canvas class="art" data-art="${i}" aria-hidden="true"></canvas>${p}</button>`).join('')}</div></section>
  <section><h2>All the music</h2><div class="strips">${pieces.map(p=>`<button class="strip" data-to="${p.act?p.id:`at:${p.id}:1`}"><canvas data-strip="${p.id}" aria-hidden="true"></canvas><span><b>${p.name}</b>${p.sub}</span></button>`).join('')}</div></section>`},
 motif(k){
  const spots=['act1','act2','act3'].flatMap(id=>pieceOf(id).act.scenes.flatMap(s=>(WHERE[id]?.[s.name]?.u||[]).filter(u=>u[2]===k).map(u=>({id,s,bar:s.a+u[0]-1})))),of=new Map();for(const p of spots){const q=p.id+p.s.name;of.set(q,[...of.get(q)||[],p])}
  const about={open:1,grail:39,faith:44}[k],A=about&&ABOUT.prelude.find(p=>p[0]===about),first=spots[0]
  return`${head(titleOf(trail.at(-1)?.v||'parsifal'))}<div class="band" style="--c:${TINTS[k]}"><div><h1>${TUNES[k][0]}</h1><p class="lead">${TUNES[k][1]}</p><div class="acts"><button class="pill" data-ring="${k}">${PLAY}Hear the tune alone</button><button class="pill hot" data-to="at:${first.id}:${first.bar}">${PLAY}Hear it in the opera</button></div></div>${big(k)}</div>
  <section><h2>Where it sounds</h2>${story(true,spots.map(p=>`<button class="spot" style="left:${(storyAt(p.id,p.bar)*100).toFixed(2)}%;--c:${TINTS[k]}" data-to="at:${p.id}:${p.bar}" aria-label="${p.s.name}, ${barName(p.id,p.bar)}" title="${p.s.name}, ${barName(p.id,p.bar)}"></button>`).join(''))}
  <div class="spots">${[...of.values()].map(l=>`<div><p><b>${l[0].s.name}</b> ${pieceOf(l[0].id).name}</p><div>${l.map(p=>`<button class="chip" data-to="at:${p.id}:${p.bar}">${PLAY}${barName(p.id,p.bar)}</button>`).join('')}</div></div>`).join('')}</div><p class="fine">Only the places we are sure of are listed. The tune also sounds in changed forms that are not marked yet.</p></section>
  ${A?`<section><div class="between"><h2>In the prelude</h2>${depthTabs()}</div><p class="read" id="told">${A[2+depth]}</p></section>`:''}
  <section><h2>Other tunes</h2><div class="tuneGrid">${Object.keys(TUNES).filter(q=>q!==k).map(q=>`<button data-to="motif:${q}" style="--c:${TINTS[q]}">${shape(q,44)}<b>${TUNES[q][0]}</b></button>`).join('')}</div></section>`},
 path(i){
  const part_=(t,p,rows='')=>`<section><h2>${t}</h2><p class="lead">${p}</p>${rows}</section>`,open=row('The opening tune','at:act1:1','Bar 1'),grail=row('The Grail tune','at:act1:39','Bar 39'),faith=row('The Faith tune','at:act1:44','Bar 44'),last=()=>row('The last chorus',`at:act3:${inScene('act3',4,96)}`,'Act III')
  return`${head(titleOf(trail.at(-1)?.v||'parsifal'))}<div class="pathHead"><canvas class="art" data-art="${i}" aria-hidden="true"></canvas><h1>${PATHS[i]}</h1></div>`+[
   ()=>part_('Amfortas','Amfortas must uncover the Grail to keep the knights alive. Each time, his wound opens, and in Act I he begs not to do it.',row('Amfortas’s lament',`at:act1:${inScene('act1',5,26)}`,'Act I'))+part_('The opening tune','Play it, then listen for it again in Act I, where it is sung.',open+row('The tune with words',`at:act1:${inScene('act1',6,1)}`,'Act I'))+part_('The Grail and Faith tunes','The Grail tune climbs. The Faith tune starts high and comes down.',grail+faith)+part_('The three acts','One place to hear in each.',row('A stranger has shot a swan',`at:act1:${inScene('act1',3,1)}`,'Act I')+row('Klingsor’s castle','at:act2:1','Act II')+last()),
   ()=>part_('The tunes that come back','A motif is a musical idea you can recognise when it comes back.',Object.keys(TUNES).map(k=>row(TUNES[k][0],'motif:'+k)).join('')),
   ()=>part_('Bass trombone','The trombones rest for the first six bars.',open)+part_('Low brass chords','When the tune comes back, the trombones join the horns and bassoons on soft chords. Listen up through the flutes and clarinets for the trumpet, oboes and violins.',row('Sit with the trombones','at:prelude:7:tb1,tb2,tb3','Bar 7')),
   ()=>part_('Amfortas’s wound','The falling part of the opening tune is linked with Amfortas. The spear that wounded him is also what heals him.',row('Hear the fall','at:act1:3','Bar 3')+row('The spear heals him',`at:act3:${inScene('act3',4,11)}`,'Act III'))+part_('Compassion','In Act I Parsifal sees the king in pain and says nothing. In Act III he comes back and heals him.',last()),
   ()=>part_('Bayreuth, 1882','The premiere set the ceremony in a richly detailed hall.',row('The Grail is uncovered',`at:act1:${inScene('act1',6,1)}`,'Act I'))+part_('Bayreuth, 1951','Wieland Wagner stripped back the scenery. Klingsor appeared caught in lines of light.',row('Klingsor’s castle','at:act2:1','Act II')+'<a class="textb" href="https://www.wagnersociety.ie/Bayreuth%20Tim%20King.pdf#page=12" target="_blank" rel="noopener">Read about New Bayreuth</a>')][i]()}
}
const artSeen=new ResizeObserver(es=>es.forEach(({target:t})=>t.isConnected&&illustrate(t)))
function front(){
 const el=$('shelf'),[k,a]=at_.split(':');artSeen.disconnect();el.innerHTML=`<div class="wrap">${VIEWS[k](k==='path'?+a:a)}</div>`
 el.querySelectorAll('canvas.art').forEach(c=>artSeen.observe(c));threads_();el.querySelectorAll('[data-strip]').forEach(c=>{const p=pieceOf(c.dataset.strip);p.act?p.act.picture(c,p.act.scenes,p.col):make(p).core.paint(c)})
}
function frontHands(){
 const el=$('shelf');el.onclick=e=>{
  const b=e.target.closest('[data-to],[data-place],[data-back],[data-lit],[data-ring],[data-depth]');if(!b)return;const d=b.dataset
  if('back'in d)return trail.length?leave():show_({v:'home'})
  if(d.place){chosen=chosen===+d.place?-1:+d.place;el.querySelectorAll('[data-place]').forEach(x=>x.setAttribute('aria-pressed',+x.dataset.place===chosen));$('placeCard').innerHTML=placeCard();if(chosen>=0){const w=el.querySelector('.panwrap'),q=w.querySelectorAll('[data-place]')[chosen];w.scrollTo({left:q.offsetLeft-(w.clientWidth-q.offsetWidth)/2,behavior:still.matches?'auto':'smooth'})}if(chosen>=0)$('placeCard').scrollIntoView({block:'nearest',behavior:still.matches?'auto':'smooth'});return}
  if(d.lit){lit_=lit_===d.lit?'':d.lit;el.querySelector('.pan').dataset.only=lit_;el.querySelectorAll('[data-lit]').forEach(x=>x.setAttribute('aria-pressed',x.dataset.lit===lit_));if(lit_)ringTune(lit_);else hush();return}
  if(d.ring)return ringTune(d.ring)
  if(d.depth){depth=+d.depth;mem.set('depth',depth);const y=el.scrollTop;front();el.scrollTop=y;return}
  if(d.to.startsWith('at:')){const[,id,bar,ls]=d.to.split(':');return openAt(id,+bar,ls?ls.split(','):[])}
  if(at_==='home'&&d.to==='parsifal')trail=[];else if(at_.startsWith('motif:')&&d.to.startsWith('motif:'))return show_({v:d.to});visit_(d.to)}
}
/* ---------- in the player: where this moment stands in the drawn story */
const storyStrip=(id,bar)=>{const f=storyAt(id,bar);return f===null?'':`<div id="story" role="button" tabindex="0" aria-label="The whole opera. Tap to go to another place."><canvas data-art="pan" aria-hidden="true"></canvas><i style="left:${(f*100).toFixed(2)}%"></i></div>`}
