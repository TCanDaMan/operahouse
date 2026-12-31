/* The surface: the music fills the screen and is played by touching it.
   Tap: play or stop. Drag: move through time under a line that stays put. Pinch: from the whole piece to one note. Hold a line: bring it forward.
   Two fingers moving apart up and down: part the players. Pencil: move a note. Drawing: stage.js. Sound: full.js, tape.js. */
let view='full',look=0,depth=0,session=null,ctx=null
const $=id=>document.getElementById(id),still=matchMedia('(prefers-reduced-motion:reduce)'),depths=['New to it','More detail','For musicians']
// what full.js expects from the page it was first written for
const icon=()=>'',ib=()=>'',tabs=()=>'',render=()=>{},halt=()=>{},save_=()=>{},V={},note=()=>{},wake=()=>null
const mem={get(k){try{return localStorage.getItem('buddy-'+k)}catch{return null}},set(k,v){try{localStorage.setItem('buddy-'+k,v)}catch{}}}
const draw_=(d,box=24)=>`<svg viewBox="0 0 ${box} ${box}" aria-hidden="true"><path d="${d}"/></svg>`
const PLAY=draw_('M7 4.5v15l13-7.5z'),STOP=draw_('M6 4.5h4.4v15H6zM13.6 4.5H18v15h-4.4z'),BACK=draw_('M15 5l-7 7 7 7'),UP=draw_('M5 15l7-7 7 7')
const phone=()=>innerWidth<=760,foot=()=>$('foot').classList.contains('open')?Math.min(footH,innerHeight*.5):footH
let footH=172,P=null,pieces=[],open_=false,near_=null,lit=[],inner=null,drag=false,auto=true,lastSaid='',raf_=0

/* ---------- which players are on the page: whoever is playing around now, or everyone when far away */
let wide=true,shownKey=''
function around(){
 const k=P.s.core,info=P.s.stage.inner,sp=info.cam?.sp??0,lo=info.W?info.least():1
 if(wide?sp>lo*2.7&&sp>1.5:sp<lo*2.05||sp<1.3)wide=!wide
 if(wide||k.LN.length<9&&!k.voices.size)return near_=k.LN.map(l=>l.id)
 const b=k.barAt(k.pos),a=k.B[Math.max(0,b-1)][4],z=k.B[Math.min(k.B.length-1,b+(phone()?3:5))][4]+4,was=new Set(near_||[]),keep=k.B[Math.max(0,b-3)][4]
 // someone who has just stopped stays a moment longer, so the page does not flicker
 const on=k.LN.filter(l=>l.s.some(n=>n.at<z&&n.at+n[8]>(was.has(l.id)?keep:a))).map(l=>l.id);return near_=on.length?on:near_||k.LN.slice(0,2).map(l=>l.id)
}
function regroup(){const old=shownKey;around();shownKey=near_.join();if(old!==shownKey)P.s.stage.arrange()}

/* ---------- the pieces. Nothing here is about opera only: a symphony has notes, passages and a clock too */
const own=(cfg,x)=>({...cfg,parts:null,places:x.places??cfg.places,show:()=>near_||cfg.score.lines.map(l=>l.id),tell:()=>P&&bits(),engine:x.engine,scene:null,credit:x.credit??cfg.credit,
 stage:{...cfg.stage,anchor:w=>w*(phone()?.32:.38),pad:()=>foot()+(phone()?18:14),light:.34,hands},
 state:{auto:()=>auto&&!wide&&!drag,drawn:frame_}})
const PIECES=()=>[
 {id:'prelude',name:'Prelude',sub:'Parsifal, before Act I. Orchestra, 12 minutes',cfg:()=>own(PRELUDE_CFG,{engine:Tape(PRELUDE_CLOCK,{orchestra:'tape/orch-',piano:'tape/piano-'}),places:[[1,'Opening tune'],[20,'In C minor'],[39,'Grail'],[44,'Faith'],[78,'Tune in pieces']],
  credit:'The recording was made in Logic Pro with its own instruments, from notes entered by hand from the 1923 Philharmonia score. When you hold a line, or slow the music down, free sampled instruments play it: Versilian Studios Chamber Orchestra 2, with the oboe standing in for the English horn and the bassoon for the contrabassoon. The piano version is by Joseph Rubinstein, 1882. Its last bars, 111 to 116, are our own arrangement, because his goes on into the opera there. Piano: Salamander Grand by Alexander Holm, <a href="https://creativecommons.org/licenses/by/3.0/" target="_blank" rel="noopener">CC BY 3.0</a>. Notes engraved with Verovio.'})},
 {id:'grail',name:'The Grail is uncovered',sub:'Parsifal, Act I. Voices and piano',cfg:()=>own(GRAIL_CFG,{})},
 {id:'garden',name:'Klingsor’s garden',sub:'Parsifal, Act II. Voices, piano and a drawn scene',scene:true,cfg:()=>own(WALTZ_CFG,{})}]

/* ---------- hands on the music */
function hands(g,cv){
 inner=g;const F=new Map();let mode='',start=null,t0=0,timer=0,vel=0,lastX=0,lastT=0,was=false,spin=0,grab=null,way=null,far=false,struck=''
 const k=()=>P.s.core,xy=e=>{const r=cv.getBoundingClientRect();return[e.clientX-r.left,e.clientY-r.top]}
 const over=(x,y)=>{g.view();if(g.v.a>.85&&g.v.apart>.5){const l=g.rowAt(y);if(l&&Math.abs(g.noteY({3:60,y:80},g.rows()[k().LN.indexOf(l)])-y)<g.v.sp*9)return{l,n:g.near(x,y,60)}}const h=g.near(x,y,70);return h&&{l:h.l,n:h}}
 const release=()=>{cancelAnimationFrame(spin);spin=0}
 function hold(id,[x,y],e){
  const h=over(x,y);if(!h)return;const f=F.get(id);if(f)f.line=h.l.id;lit=[...new Set([...F.values()].map(v=>v.line).filter(Boolean))]
  const K=k();if(K.rec)K.rec.lit=lit;if(K.front.join()!==lit.join()){K.front=lit;K.rec?.lean?.();bits()}
  if(!K.on_&&!P.s.on){const n=h.n;if(n){const key=n.l.id+n.n.i;if(key!==struck){struck=key;g.glow(600);K.pluck(n.l.id,n.n[3],n.n);ring(e,K.col(n.l.id))}}}
  tag(h.l,e);learned('hold')
 }
 function drop(){if(!lit.length&&!k().front.length)return;lit=[];const K=k();if(K.rec)K.rec.lit=lit;K.front=pinned();K.rec&&(K.rec.lit=K.front);K.rec?.lean?.();$('who').classList.remove('on');struck='';bits()}
 function to(t){const K=k(),a=K.pos;K.pos=t;brush(a,K.pos);regroup();g.need()}
 // moving through the music by hand sounds the notes that pass under the line
 let lastBrush=0;function brush(a,b){const now=performance.now();if(!k().rec||now-lastBrush<55||a===b)return;const lo=Math.min(a,b),hi=Math.max(a,b),got=[];for(const id of near_)for(const n of k().byId[id].s){if(n.at>hi)break;if(n.at>=lo&&got.length<3&&!got.some(x=>x[1][3]===n[3])){got.push([id,n]);break}}if(got.length){lastBrush=now;got.forEach(([id,n])=>k().pluck(id,n[3],n));g.glow(200)}}
 cv.onpointerdown=e=>{
  e.preventDefault();cv.focus({preventScroll:true});try{cv.setPointerCapture(e.pointerId)}catch{}release();g.land();const p=xy(e);F.set(e.pointerId,{p,line:null});shut();quiet()
  if(e.pointerType==='pen'&&g.v.a>.7){const h=g.grabAt(...p);if(h){grab={...h,b:h.n.b||0,y:p[1]};mode='bend';P.s.bendNote(h.l,h.n,grab.b,true);learned('pen');return}}
  if(F.size===1){mode='wait';start=p;t0=performance.now();vel=0;lastX=p[0];lastT=t0;g.view();far=g.v.a<.35;clearTimeout(timer);timer=setTimeout(()=>{if(mode==='wait'){mode='hold';hold(e.pointerId,F.get(e.pointerId).p,e)}},230)}
  else if(mode==='hold')hold(e.pointerId,p,e)
  else{clearTimeout(timer);if(mode==='drag')endDrag(false);mode='pinch';way=null}
 }
 cv.onpointermove=e=>{
  const f=F.get(e.pointerId);if(!f)return;const p=xy(e),o=f.p;f.p=p
  if(mode==='bend'){const b=Math.max(-7,Math.min(7,grab.b+Math.round((grab.y-p[1])/Math.max(g.cam.sp/2,7))));if(b!==(grab.n.b||0))P.s.bendNote(grab.l,grab.n,b);return}
  if(mode==='hold')return hold(e.pointerId,p,e)
  if(mode==='pinch'&&F.size>1){const q=[...F].find(([i])=>i!==e.pointerId)[1].p,dx0=Math.abs(o[0]-q[0]),dy0=Math.abs(o[1]-q[1]),dx=Math.abs(p[0]-q[0]),dy=Math.abs(p[1]-q[1])
   way??={x:dx0,y:dy0};if(!way.kind){const ax=Math.abs(dx-way.x),ay=Math.abs(dy-way.y);if(Math.max(ax,ay)<12)return;way.kind=g.v.a>.6&&ay>ax*2.4&&dy+way.y>(dx+way.x)*1.6?'part':'size'}
   if(way.kind==='part'){g.setPull(P.s.stage.pulled+(dy-dy0)/(g.H*.55),true);return}
   const f=Math.hypot(dx,dy)/Math.max(24,Math.hypot(dx0,dy0));if(g.cam.sp<=g.least()*1.01&&f<1){way.out=(way.out||1)*f;if(way.out<.72){F.clear();mode='';return shelf(true)}}else way.out=1
   auto=false;g.size(f,(p[1]+q[1])/2);if(g.cam.sp<=g.least()*1.06)auto=true;regroup();learned('pinch');return}
  if(mode==='wait'){if(Math.hypot(p[0]-start[0],p[1]-start[1])<9)return;clearTimeout(timer);mode='drag';drag=true;was=P.s.on||k().loading;if(was)P.s.stop();k().warm().catch(()=>{});lastX=o[0]}
  if(mode==='drag'){const now=performance.now(),dx=p[0]-lastX;g.view();if(far)to(g.timeAt(p[0]));else{to(g.timeAt(g.xAt(k().pos)-dx));const c=g.cam;if(Math.abs(p[1]-o[1])>.5&&!auto){c.sy+=p[1]-o[1]}}
   vel=.75*vel+.25*dx/Math.max(1,now-lastT);lastX=p[0];lastT=now;learned('drag')}
 }
 function endDrag(glide=true){
  drag=false;const go=()=>{if(was){was=false;P.s.core.start()}bits()};if(performance.now()-lastT>70)vel=0
  if(!glide||far||still.matches||Math.abs(vel)<.12)return go()
  let last=performance.now();const roll=now=>{const dt=Math.min(40,now-last);last=now;vel*=Math.exp(-dt/320);g.view();to(g.timeAt(g.xAt(k().pos)-vel*dt));if(Math.abs(vel)>.03&&k().pos>0&&k().pos<k().T-.02)spin=requestAnimationFrame(roll);else{spin=0;go()}};spin=requestAnimationFrame(roll)
 }
 cv.onpointerup=cv.onpointercancel=e=>{
  const f=F.get(e.pointerId);if(!f)return;F.delete(e.pointerId);clearTimeout(timer);const ok=e.type==='pointerup'
  if(mode==='bend'){mode='';return}
  if(mode==='hold'){if(!F.size){mode='';drop()}else{const id=[...F.keys()][0];lit=[...new Set([...F.values()].map(v=>v.line).filter(Boolean))];k().front=lit;if(k().rec)k().rec.lit=lit;k().rec?.lean?.()}return}
  if(mode==='pinch'){if(way?.kind==='part'){const q=P.s.stage.pulled;g.setPull([0,.5,1].reduce((m,s)=>Math.abs(s-q)<Math.abs(m-q)?s:m))}if(!F.size)mode='';return}
  if(mode==='drag'){mode='';return endDrag(ok)}
  if(mode!=='wait')return;mode='';if(!ok)return
  const p=f.p;g.view()
  if(g.v.a>.8&&p[0]<g.v.PL&&p[1]>26){const l=g.rowAt(p[1]);if(l){pin(l.id);return}}
  const w=g.wordAt(...p);if(w!==null&&w!==undefined){word(w);return}
  ring(e,'#be3b21');if(P.s.on||k().loading)return P.s.stop()
  // far away, a tap goes to that place in the piece and dives in
  if(g.v.a<.35){k().pos=g.timeAt(p[0]);dive()}else{const t=g.timeAt(p[0]),x=g.xAt(k().pos);if(Math.abs(p[0]-x)>90&&!P.fresh)glideTo(t)}
  go_()
 }
 cv.onwheel=e=>{e.preventDefault();const d=e.deltaMode?16:1;if(e.ctrlKey||e.metaKey){auto=false;if(g.cam.sp<=g.least()*1.01&&e.deltaY>0)return;g.size(Math.exp(-e.deltaY*d*.008));if(g.cam.sp<=g.least()*1.06)auto=true;regroup();return learned('pinch')}g.view();const dx=(Math.abs(e.deltaX)>Math.abs(e.deltaY)?e.deltaX:e.deltaY)*d,on=P.s.on;if(on)P.s.stop();to(g.timeAt(g.xAt(k().pos)+dx));learned('drag');clearTimeout(cv.t);if(on||cv.again){cv.again=true;cv.t=setTimeout(()=>{cv.again=false;k().start()},260)}}
 cv.onkeydown=e=>{const n={ArrowRight:1,ArrowLeft:-1,PageDown:8,PageUp:-8}[e.key];if(e.key===' '||e.key==='Enter')toggle();else if(n)P.s.core.seek(k().B[Math.max(0,Math.min(k().B.length-1,k().barAt(k().pos)+n))][4]);else if('+=-'.includes(e.key)){auto=false;g.size(e.key==='-'?1/1.4:1.4);if(g.cam.sp<=g.least()*1.06)auto=true}else if(e.key==='Escape')back();else return;e.preventDefault();e.stopPropagation();regroup();bits()}
}
const pins=new Set(),pinned=()=>[...pins]
function pin(id){pins.has(id)?pins.delete(id):pins.add(id);const K=P.s.core;K.front=pinned();if(K.rec)K.rec.lit=K.front;K.rec?.lean?.();hint(pins.size?pinned().map(i=>K.byId[i].name).join(' and ')+' in front. Tap the name again to put '+(pins.size>1?'one':'it')+' back.':'Everyone is equal again.',3600);bits()}
function ring(e,c){const d=document.createElement('i');d.className='ring';d.style.cssText=`left:${e.clientX}px;top:${e.clientY}px;border-color:${c}`;$('music').append(d);setTimeout(()=>d.remove(),720)}
function tag(l,e){const w=$('who');w.textContent=lit.length>1?lit.map(i=>P.s.core.byId[i].name).join(' + '):l.name;w.style.background=P.s.core.col(l.id);const b=w.offsetWidth,x=Math.max(10,Math.min(innerWidth-b-10,e.clientX-b/2)),y=Math.max(12,e.clientY-(e.pointerType==='mouse'?74:112));w.style.transform=`translate(${x}px,${y}px)`;w.classList.add('on')}

/* ---------- going in and out */
function dive(ms=1500){auto=true;wide=false;const g=inner;regroup();if(ms)P.s.stage.visit(P.s.core.pos,ms);learned('play');bits()}
function glideTo(t){const K=P.s.core,a=K.pos,t0=performance.now();if(P.s.on)P.s.stop();K.pos=t;regroup()}
function go_(){P.fresh=false;learned('play');P.s.core.start();bits()}
function toggle(){quiet();if(P.s.on||P.s.core.loading)return P.s.stop();if(wide)dive();go_()}
function out(){auto=true;P.s.stage.whole(1300);setTimeout(()=>{if(P){regroup();bits()}},1350)}
function back(){if($('foot').classList.contains('open'))return shut();wide?shelf(true):out()}

/* ---------- the shelf: every piece as its own drawn strip */
function shelf(show){
 const el=$('shelf');if(!show){el.hidden=true;return}
 P?.s.stop();quiet();el.innerHTML=`<h1>${NAME}</h1>`+pieces.map((p,i)=>`<button class="strip" data-i="${i}"><canvas aria-hidden="true"></canvas><span><b>${p.name}</b>${p.sub}</span></button>`).join('')
 el.hidden=false;el.querySelectorAll('.strip').forEach(b=>{const p=pieces[b.dataset.i];make(p);p.s.core.paint(b.querySelector('canvas'));b.onclick=()=>enter(p,b)});el.querySelector('.strip').focus({preventScroll:true})
}
const make=p=>p.s??=makeScore(p.cfg())
function enter(p,from){
 const f=from?.getBoundingClientRect();pins.clear();lit=[];const same=P===p;if(P&&!same)P.s.stop();P=p;make(p);FULL=p.s;near_=null;wide=true;auto=true;shownKey='';p.fresh=true
 $('music').classList.toggle('scene',!!p.scene);$('cv').setAttribute('aria-label',`${p.name}. Tap to play or stop, drag to move through time, pinch to change the size. Keys: space, arrows, plus and minus.`)
 // each piece keeps its own viewer, so the canvas is handed over fresh
 const cv=$('cv').cloneNode();$('cv').replaceWith(cv);size();p.s.stage.load();p.s.stage.attach(cv);if(!same)p.s.core.pos=0;p.s.stage.whole(0);regroup();if(p.scene)Garden.attach({lines:p.s.core.LN,pos:()=>p.s.core.pos,front:()=>p.s.core.front,words:p.s.core.SCORE.text[0].words,lift:pin})
 lastSaid='';say();bits();$('shelf').hidden=true;
 if(f&&!still.matches)$('music').animate([{clipPath:`inset(${f.top}px ${innerWidth-f.right}px ${innerHeight-f.bottom}px ${f.left}px round 20px)`,opacity:.7},{clipPath:'inset(0 0 0 0 round 0)',opacity:1}],{duration:460,easing:'cubic-bezier(.3,.8,.3,1)'})
 mem.set('piece',p.id);cv.focus({preventScroll:true});setTimeout(()=>nudge(),700)
}

/* ---------- every drawn frame: the knob rides on the line, the words follow */
function frame_(v){
 const K=P?.s.core;if(!K||!v)return;const x=v.ox+v.ux(K.pos)*v.k,kn=$('knob');kn.style.transform=`translateX(${Math.max(34,Math.min(innerWidth-34,x))}px)`
 if(P.s.on){regroup();let s=0;for(const l of K.LN){const n=l.s.findLast(n=>n.at<=K.pos);if(n&&n.at+n[8]>K.pos)s=Math.max(s,n[9])}kn.style.setProperty('--loud',s.toFixed(2))}else kn.style.setProperty('--loud',0)
 say();if(P.scene)Garden.need()
}
function bits(){
 const K=P?.s?.core;if(!K)return;const on=P.s.on,k=$('knob'),wait=!!K.loading;if(k.dataset.on!==String(on)){k.dataset.on=on;k.innerHTML=on?STOP:PLAY;k.setAttribute('aria-label',on?'Stop':'Play')}k.classList.toggle('wait',wait)
 const b=$('back'),w=wide?'All music':P.scene||K.T<120?'See all of it':'Whole piece';if(b.dataset.w!==w){b.dataset.w=w;b.innerHTML=BACK+w}
 if(K.noRec)hint('The recorded sound did not load. Check the connection, then tap to try again.',5000)
}

/* ---------- the words underneath */
const esc=s=>s
let phrase=null,phraseOf=null
function phrases(K){ // when each sung sentence starts and ends, from the notes themselves
 if(phraseOf===K)return phrase;phraseOf=K;const m=new Map();for(const l of K.LN)if(l.sy)for(const i in l.sy){const n=l.n[i],w=l.sy[i][2],t=w/100|0,o=m.get(t)||{t,a:1e9,z:0,on:[]};o.a=Math.min(o.a,n.at);o.z=Math.max(o.z,n.at+n[2]);o.on.push([n.at,w]);m.set(t,o)}
 phrase=[...m.values()];phrase.forEach(o=>o.on.sort((a,b)=>a[0]-b[0]));return phrase
}
function say(){
 const K=P.s.core,bar=K.barAt(K.pos)+K.first,A=P.s.about||[],i=A.findLastIndex(p=>p[0]<=bar),p=A[i],q=phrases(K).find(o=>K.pos>=o.a-3&&K.pos<=o.z+2),T=q&&K.SCORE.text[q.t]
 const now=T?q.on.findLast(o=>o[0]<=K.pos+.01)?.[1]:null,key=[P.id,i,T?q.t:'',now,depth,wide,open_].join('|');if(key===lastSaid)return;const fresh=lastSaid.split('|').slice(0,3).join()!==key.split('|').slice(0,3).join();lastSaid=key
 const el=$('say'),more=`<span class="more">${UP}</span>`;el.className=T&&!wide?'words':''
 if(T&&!wide){const hot=now===null||now===undefined?-1:T.ids.findLastIndex(w=>w===now);el.innerHTML=`<h2 lang="de">${T.german.split(' ').map((w,j)=>`<b${T.ids[j]===now?' class="now"':''}>${w}</b>`).join(' ')}</h2><p>${T.english}</p>${more}`}
 else if(wide)el.innerHTML=`<h2>${P.name}<small>${P.sub}</small></h2><p>Tap anywhere to play from there.</p>${more}`
 else if(p){const end=(A[i+1]?.[0]??K.B.length+K.first)-1;el.innerHTML=`<h2>${p[1]}<small>Bars ${p[0]} to ${end}</small></h2><p>${p[2+depth]}</p>${more}`}
 else el.innerHTML=`<h2>${P.name}<small>${P.sub}</small></h2><p></p>${more}`
 if(fresh&&open_)extra()
}
function extra(){
 const K=P.s.core,q=phrases(K).find(o=>K.pos>=o.a-3&&K.pos<=o.z+2),T=q&&K.SCORE.text[q.t],bar=K.barAt(K.pos)+K.first,A=P.s.about||[],p=A.findLast(p=>p[0]<=bar),set=(k,names,at)=>`<div role="group">${names.map((n,i)=>`<button data-set="${k}:${i}" aria-pressed="${i===at}">${n}</button>`).join('')}</div>`
 $('extra').innerHTML=(T?`<div id="mean"><div>${T.words.map((w,i)=>`<button lang="de" data-word="${q.t*100+i}" aria-pressed="${picked===q.t*100+i}">${w[0]}</button>`).join(' ')}</div><p aria-live="polite">${meaning_()}</p></div>`+(p?`<p style="max-width:66ch;margin-bottom:18px">${p[2+depth]}</p>`:''):'')
 +`<div class="pick">${A.length?set('depth',depths,depth):''}${set('look',['Notes','Notes and ribbons','Ribbons'],look)}${set('piano',['As written','On piano'],+K.piano).replace('As written',P.id==='prelude'?'Orchestra':'Voices')}${set('slow',['Normal speed','Slower'],+K.slow)}</div>
 <dl><dt>Tap</dt><dd>play or stop</dd><dt>Drag</dt><dd>move through the music</dd><dt>Pinch</dt><dd>from the whole piece to one note</dd><dt>Hold a line</dt><dd>bring that player forward. Use more fingers for more players.</dd><dt>Tap a name</dt><dd>keep that player in front</dd><dt>Two fingers, up and down</dt><dd>gather the players together or part them</dd><dt>Pencil</dt><dd>move a note and hear it</dd></dl>
 ${T?'<p class="fine">Our English is a draft guide to the meaning. No Wagner scholar has checked it yet.</p>':''}<p class="fine">${K.credit()}</p>`
}
let picked=null;const meaning_=()=>{if(picked===null)return'Tap a word to see what it means.';const w=P.s.core.SCORE.text[picked/100|0].words[picked%100];return`<i lang="de">${w[0]}</i>: ${w[1]}`}
function word(w){picked=w;hint(meaning_().replace(/<[^>]+>/g,''),4200)}
function sheet(o){open_=o;$('foot').classList.toggle('open',o);$('say').setAttribute('aria-expanded',o);if(o)extra();else $('foot').scrollTop=0;lastSaid='';say();P.s.stage.need()}
const shut=()=>open_&&sheet(false)

/* ---------- one hint at a time, each until it has been done once */
const HINTS=[['play','Tap the music to play'],['hold','Hold your finger on a line to bring that player forward'],['drag','Drag the music to move through time'],['pinch','Pinch to go from the whole piece to one note']]
let hintT=0,done=new Set((mem.get('done')||'').split(','))
function hint(t,ms=0){const h=$('hint');h.textContent=t;h.classList.add('on');clearTimeout(hintT);if(ms)hintT=setTimeout(quiet,ms)}
function quiet(){$('hint').classList.remove('on')}
function learned(k){if(done.has(k))return;done.add(k);mem.set('done',[...done].join());quiet();clearTimeout(learned.t);learned.t=setTimeout(nudge,k==='play'?6000:9000)}
function nudge(){const h=HINTS.find(h=>!done.has(h[0]));if(!h||!$('shelf').hidden||!$('door').hidden||open_)return;if(h[0]!=='play'&&!P.s.on)return void(learned.t=setTimeout(nudge,5000));hint(h[1],h[0]==='play'?0:7000)}

function size(){footH=parseInt(getComputedStyle(document.documentElement).getPropertyValue('--foot'))||172}
function boot(){
 pieces=PIECES();pieces.forEach(p=>p.s=null);size()
 $('knob').onclick=toggle;$('back').onclick=back;$('say').onclick=()=>sheet(!open_);$('say').onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();sheet(!open_)}}
 $('extra').onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.word){picked=+b.dataset.word;extra();return}const [k,i]=b.dataset.set.split(':'),K=P.s.core,on=P.s.on;if(k==='depth'){depth=+i;mem.set('depth',i)}else if(k==='look'){look=+i;mem.set('look',i)}else{if(on)P.s.stop();K[k]=!!+i;if(on)K.start()}lastSaid='';say();extra();P.s.stage.need()}
 addEventListener('resize',()=>{size();P?.s.stage.resize();if(!$('shelf').hidden)shelf(true)});new ResizeObserver(()=>P?.s.stage.resize()).observe($('hold'))
 addEventListener('keydown',e=>{if(e.key==='Escape')back()});for(const t of['gesturestart','gesturechange','contextmenu','dblclick'])document.addEventListener(t,e=>e.preventDefault(),{passive:false})
 $('gcv').onclick=null;depth=+(mem.get('depth')||0);const l=mem.get('look'),first=pieces.find(p=>p.id===mem.get('piece'))||pieces[0]
 if(l!==null){look=+l;enter(first);return}
 enter(pieces[0]);const d=$('door');d.hidden=false;quiet();d.innerHTML=`<div><h1>Do you read music?</h1><p>It only changes how you see it first. You can switch at any time.</p><div class="ways">${[['Yes','Start with the score'],['A little','The score, with its shapes lit up'],['Not yet','Start with ribbons of sound']].map(([a,b],i)=>`<button data-i="${i}">${mini(i)}<span><b>${a}</b>${b}</span></button>`).join('')}</div></div>`
 d.querySelectorAll('button').forEach(b=>b.onclick=()=>{look=+b.dataset.i;depth=[2,1,0][look];mem.set('look',look);mem.set('depth',depth);d.hidden=true;P.s.core.warm().then(r=>r.cut?.(0)).catch(()=>{});lastSaid='';say();P.s.stage.need();$('cv').focus({preventScroll:true});nudge()})
}
document.write('<script src="full.js"><\/script><script src="tape.js"><\/script><script>boot()<\/script>')
