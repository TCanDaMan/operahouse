/* The page around engine.js. Everything a person has said is in `said`, a list of evidence; each change draws the page again from it. */
{
const $=i=>document.getElementById(i),esc=s=>String(s).replace(/(\S)'/g,'$1’').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';')
const {QUESTIONS,rank,nextQuestion,fitsOf,bits,kin,sounding}=ENGINE
const X='<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 2l12 12M14 2 2 14"/></svg>',PLAY='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4v16l13-8z"/></svg>'
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches
let P=[],said=[],way='ask',all=false,open_=null,asking=null,pr=[]
const label=(q,a)=>QUESTIONS[q].opts.find(o=>o[0]===a)?.[1]
const tell=e=>e.k==='q'?(e.a==='?'?null:e.a==='other'?(e.q==='pic'?'Pictured something else':'Felt like something else'):e.q==='sung'&&e.a==='none'?'Only instruments':label(e.q,e.a)):e.k==='words'?`“${e.text}”`:e.k==='tap'?'Your rhythm':e.k==='draw'?'Your drawing':e.k==='keys'?'Your notes':`Not ${P.find(p=>p.id===e.id)?.name}`
const put=e=>{said=e.k==='q'||e.k==='not'||e.k==='words'?[...said,e]:[...said.filter(x=>x.k!==e.k),e];draw()}

/* ---------- sound: ten piano notes, bent to the ones between */
let ctx,bank,live=[]
const SAMPLES={A1:33,A2:45,Ds3:51,A3:57,Ds4:63,A4:69,Ds5:75,A5:81,Ds6:87}
function wake(){ctx??=new (window.AudioContext||webkitAudioContext)();ctx.resume();return bank??=Promise.all(Object.entries(SAMPLES).map(async([n,m])=>[m,await ctx.decodeAudioData(await(await fetch(`piano/${n}.mp3`)).arrayBuffer())])).catch(e=>{bank=null;throw e})}
function sound(b,m,at,dur,vol=.8){const[root,buf]=b.reduce((a,x)=>Math.abs(x[0]-m)<Math.abs(a[0]-m)?x:a),s=ctx.createBufferSource(),g=ctx.createGain();s.buffer=buf;s.playbackRate.value=2**((m-root)/12);g.gain.setValueAtTime(vol,at);g.gain.setValueAtTime(vol,at+dur);g.gain.exponentialRampToValueAtTime(.001,at+dur+.35);s.connect(g).connect(ctx.destination);s.start(at);s.stop(at+dur+.4);return s}
function hush(){live.forEach(s=>{try{s.stop()}catch{}});live=[];hush.n=(hush.n||0)+1;document.querySelectorAll('.tune .now').forEach(r=>r.classList.remove('now'))}
async function playTune(p,note){
 hush();const my=hush.n;let b;try{b=await wake()}catch{note.textContent='The piano did not load. Check the connection and try again.';return}if(my!==hush.n)return
 const beat=60/p.tune.bpm,t0=ctx.currentTime+.08,on=[];let t=0;for(const[m,d]of p.tune.notes){if(m!==null){live.push(sound(b,m,t0+t*beat,d*beat*.98));on.push([t*beat,d*beat])}t+=d}
 const bars=[...document.querySelectorAll('#card .tune rect')],step=()=>{if(my!==hush.n)return;const q=ctx.currentTime-t0;bars.forEach((r,i)=>r.classList.toggle('now',q>=on[i][0]&&q<on[i][0]+on[i][1]));if(q<t*beat+.1)requestAnimationFrame(step)};step()}
const shape=(notes,W=600,H=110)=>{const s=notes.filter(n=>n[0]!==null).map(n=>n[0]),lo=Math.min(...s),hi=Math.max(...s),len=notes.reduce((a,n)=>a+n[1],0),h=Math.min(13,H/(hi-lo+2)*1.6);let t=0;return`<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true">${notes.map(([m,d])=>{const x=t/len*W;t+=d;return m===null?'':`<rect x="${x.toFixed(1)}" y="${((H-h)*(1-(m-lo)/(hi-lo||1))).toFixed(1)}" width="${Math.max(3,d/len*W-2.5).toFixed(1)}" height="${h.toFixed(1)}" rx="${Math.min(4,h/2)}"/>`}).join('')}</svg>`}

/* ---------- the four ways in */
const withTune=()=>P.filter(p=>p.tune).length
const again='<button class="pill soft" id="again">Start again</button>'
const scope=()=>`<p id="note">This compares with the ${withTune()} pieces whose tune we have so far. The questions cover all ${P.length}.</p>`
const PANELS={
 ask(el){
  asking=nextQuestion(P,said,pr);const N=said.filter(e=>e.k==='q').length
  if(!asking||(pr[order()[0]]>.93&&N>3)){el.innerHTML=asking?`<h2>Is it ${esc(P[order()[0]].name)}?</h2><div class="row" style="margin-top:0"><button class="pill hot" data-open="${P[order()[0]].id}">Look at it</button><button class="pill soft" data-not="${P[order()[0]].id}">No, not that</button></div>`:`<h2>Those are all the questions</h2><p>The likeliest pieces are below. If none is right, it may not be in the list yet: there are ${P.length} pieces so far. You can also tap, draw or play the tune.</p>`;return}
  const n=asking.opts.length;el.innerHTML=`<h2>${asking.ask}</h2><div class="opts" style="--n:${n<=6?n:n===10?5:n===12?6:4}">${asking.opts.map(o=>`<button data-a="${o[0]}">${icon(o[0])}<span>${o[1]}</span></button>`).join('')}</div><div class="row">${asking.more?'<button class="pill soft" data-a="other">None of these</button>':''}<button class="pill soft" data-a="?">Not sure</button></div>`},
 tap(el){
  el.innerHTML=`<h2>Tap the rhythm of the tune</h2><button id="pad">Tap here</button><div id="taps"></div><div class="row">${again}${scope()}</div>`
  let at=[],timer;const pad=$('pad'),show=()=>{const t0=at[0]||0,w=Math.max(4000,(at.at(-1)||0)-t0+400);$('taps').innerHTML=at.map(t=>`<i style="left:${(t-t0)/w*100}%"></i>`).join('')}
  const hit=()=>{const t=performance.now();if(at.length&&t-at.at(-1)>4000)at=[];at.push(t);click();show();clearTimeout(timer);if(at.length>5)timer=setTimeout(()=>{if(pad.isConnected)put({k:'tap',gaps:at.slice(1).map((x,i)=>+((x-at[i])/1000).toFixed(3)).slice(-24)})},900);else timer=setTimeout(()=>{if(pad.isConnected&&at.length>2)$('note').textContent='A few more taps are needed: six or more.'},2500)}
  pad.onpointerdown=e=>{e.preventDefault();pad.focus({preventScroll:true});hit()};pad.onkeydown=e=>{if((e.key===' '||e.key==='Enter')&&!e.repeat){e.preventDefault();pad.classList.add('down');hit()}};pad.onkeyup=()=>pad.classList.remove('down')
  $('again').onclick=()=>{at=[];clearTimeout(timer);show();drop('tap')}},
 draw(el){
  el.innerHTML=`<h2>Draw how the tune goes up and down</h2><canvas id="board" role="img" aria-label="Drawing board. Draw from left to right."></canvas><div class="row">${again}${scope()}</div>`
  const cv=$('board'),c=cv.getContext('2d'),W=cv.clientWidth,H=cv.clientHeight,s=Math.min(2,devicePixelRatio||1);cv.width=W*s;cv.height=H*s;c.scale(s,s);let pts=[]
  const paint=()=>{c.clearRect(0,0,W,H);c.strokeStyle='#182e2b1a';c.lineWidth=1.5;for(let i=1;i<6;i++){c.beginPath();c.moveTo(0,H*i/6);c.lineTo(W,H*i/6);c.stroke()}
   if(!pts.length){c.fillStyle='#5d6a64';c.font='17px "Helvetica Neue",Arial';c.fillText('Low',14,H-14);c.fillText('High',14,28);c.textAlign='center';c.fillText('Draw one line from left to right',W/2,H/2);c.textAlign='left';return}
   c.strokeStyle='#be3b21';c.lineWidth=9;c.lineCap=c.lineJoin='round';c.beginPath();pts.forEach(p=>c.lineTo(...p));c.stroke()}
  const old=said.find(e=>e.k==='draw');if(old)pts=old.pts.map(p=>[p[0]*W,p[1]*H]);paint();let on=false
  cv.onpointerdown=e=>{on=true;cv.setPointerCapture(e.pointerId);pts=[[e.offsetX,e.offsetY]];paint()}
  cv.onpointermove=e=>{if(!on)return;const x=e.offsetX;while(pts.length>1&&pts.at(-1)[0]>=x)pts.pop();pts.push([x,e.offsetY]);paint()}
  cv.onpointerup=cv.onpointercancel=()=>{if(!on)return;on=false;const a=pts[0][0],z=pts.at(-1)[0];if(z-a<W*.25){$('note').textContent='Draw a longer line, across most of the board.';return}
   let j=0;const line=Array.from({length:32},(_,i)=>{const x=a+(z-a)*(i+.5)/32;while(j<pts.length-2&&pts[j+1][0]<x)j++;const[p,q]=[pts[j],pts[j+1]];return+(1-(p[1]+(q[1]-p[1])*Math.max(0,Math.min(1,(x-p[0])/(q[0]-p[0]||1))))/H).toFixed(3)});put({k:'draw',line,pts:pts.filter((_,i)=>i%Math.ceil(pts.length/60)===0||i===pts.length-1).map(p=>[+(p[0]/W).toFixed(3),+(p[1]/H).toFixed(3)])})}
  $('again').onclick=()=>{pts=[];paint();drop('draw')}},
 keys(el){
  const n=innerWidth<760?11:18,whites=[];for(let m=60;whites.length<n;m++)if(![1,3,6,8,10].includes(m%12))whites.push(m)
  el.innerHTML=`<h2>Pick out the tune, in any key</h2><div id="keys">${whites.map(m=>`<button class="w" data-m="${m}" aria-label="${'C . D . E F . G . A . B'.split(' ')[m%12]}"></button>`).join('')}${whites.slice(0,-1).map((m,i)=>[4,11].includes(m%12)?'':`<button class="b" data-m="${m+1}" aria-label="${'C . D . E F . G . A . B'.split(' ')[m%12]} sharp" style="left:calc(4px + (100% - 8px)*${(i+1)/n} - ${30/n}%);width:${60/n}%"></button>`).join('')}</div><div id="got"></div><div class="row">${again}${scope()}</div>`
  let ns=(said.find(e=>e.k==='keys')?.notes||[]).slice();const show=()=>$('got').innerHTML=ns.length?shape(ns.map(m=>[m,1]),Math.max(300,ns.length*40),60).replace(/<rect/g,'<rect fill="#be3b21"'):'';show();wake().catch(()=>{})
  const hit=async b=>{const m=+b.dataset.m;b.classList.add('on');setTimeout(()=>b.classList.remove('on'),180);ns.push(m);ns=ns.slice(-20);show();if(ns.length>3){said=[...said.filter(x=>x.k!=='keys'),{k:'keys',notes:ns.slice()}];draw(true)}try{const k=await wake();sound(k,m,ctx.currentTime,.5)}catch{}}
  $('keys').onpointerdown=e=>{const b=e.target.closest('[data-m]');if(b){e.preventDefault();hit(b)}};$('keys').onkeydown=e=>{const b=e.target.closest('[data-m]');if(b&&(e.key==='Enter'||e.key===' ')&&!e.repeat){e.preventDefault();hit(b)}}
  $('again').onclick=()=>{ns=[];show();drop('keys')}}}
const drop=k=>{said=said.filter(e=>e.k!==k);draw(true)}
function click(){try{ctx??=new (window.AudioContext||webkitAudioContext)();ctx.resume();const o=ctx.createOscillator(),g=ctx.createGain(),t=ctx.currentTime;o.frequency.setValueAtTime(900,t);o.frequency.exponentialRampToValueAtTime(320,t+.05);g.gain.setValueAtTime(.35,t);g.gain.exponentialRampToValueAtTime(.001,t+.08);o.connect(g).connect(ctx.destination);o.start(t);o.stop(t+.1)}catch{}}

/* ---------- drawing the page */
const order=()=>pr.map((v,i)=>i).sort((a,b)=>pr[b]-pr[a]||a-b)
const telling=()=>said.some(e=>e.k==='not'||fitsOf(P,e).some(v=>v!==null))
function draw(keep){
 pr=rank(P,said);const o=order(),top=pr[o[0]],any=telling(),left=Math.max(1,Math.round(2**bits(pr)))
 document.querySelectorAll('[data-way]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.way===way));if(!keep)PANELS[way]($('panel'))
 $('chips').innerHTML=said.map((e,i)=>{const t=tell(e);if(!t)return'';const none=e.k==='words'&&fitsOf(P,e).every(v=>v===null);return`<button data-drop="${i}" aria-label="Remove: ${esc(t)}">${esc(t)}${none?', nothing found':''}${X}</button>`}).join('')+(said.length?'<button data-drop="all">Clear everything</button>':'')
 $('near').hidden=!any;const n=left===1?'One stands out':`About ${left} still likely`;$('count').textContent=n
 $('three').innerHTML=o.slice(0,3).map(i=>`<button data-open="${P[i].id}"><div class="bar"><i style="width:${Math.max(4,pr[i]/top*100).toFixed(0)}%"></i></div><b>${esc(P[i].name)}</b><span>${esc(P[i].composer)}${P[i].work!==P[i].name?', '+esc(P[i].workEn||P[i].work):''}</span></button>`).join('')
 $('dock').classList.toggle('on',any);$('dockN').textContent=n;$('dockB').textContent=P[o[0]].name
 const wall=$('wall'),was=new Map(calm?[]:[...wall.children].map(b=>[b.dataset.open,b.getBoundingClientRect()])),cut=any&&!all?o.filter((i,r)=>r>2&&pr[i]>top*.03&&r<60):any?o:P.map((_,i)=>i).sort((a,b)=>P[a].name.localeCompare(P[b].name))
 $('wallName').textContent=any?(all?'Everything, likeliest first':'Also possible'):`Everything in the list`;$('all').hidden=!any;$('all').textContent=all?'Only the possible ones':`Show all ${P.length}`
 wall.innerHTML=cut.map(i=>{const v=any?(pr[i]/top)**.5:.12;return`<button data-open="${P[i].id}" class="${any&&v<.35?'low':''}" style="font-size:${(17+27*v).toFixed(1)}px">${esc(P[i].name)}</button>`}).join('')
 if(was.size)for(const b of wall.children){const a=was.get(b.dataset.open),z=b.getBoundingClientRect();if(z.top>innerHeight+400)continue;b.animate(a?[{transform:`translate(${a.left-z.left}px,${a.top-z.top}px) scale(${a.height/z.height})`,transformOrigin:'0 0'},{transform:'none',transformOrigin:'0 0'}]:[{opacity:0},{opacity:1}],{duration:420,easing:'cubic-bezier(.2,.7,.2,1)'})}
}
const MEDIUM={film:'film',tv:'television',cartoon:'cartoon',advert:'advert',sport:'sport',game:'game',song:'song',event:'live or on record'}
function show(id){
 const p=P.find(x=>x.id===id);if(!p)return;hush();open_=id;const i=P.indexOf(p),ev=said.map(e=>[tell(e),e.k==='not'?null:fitsOf(P,e)[i],e]).filter(x=>x[0]&&x[1]!==null&&x[2].a!=='other'),find=encodeURIComponent(`${p.composer} ${p.workEn||p.work} ${p.name}`)
 const seen=[...p.seen].sort((a,b)=>!!b.src.length-!!a.src.length)
 $('card').innerHTML=`<header><div><h2 id="cardName">${esc(p.name)}</h2><p class="by">${esc(p.composer)}, ${esc(p.workEn||p.work)}, ${p.year}. ${esc(p.where||'')}</p></div><button class="x" data-shut aria-label="Close">${X}</button></header><p class="lead">${esc(p.about)}</p>
 ${p.tune?`<div class="tune">${shape(p.tune.notes)}</div>`:''}<div class="row">${p.tune?`<button class="pill hot" id="hear">${PLAY}Hear the tune</button>`:''}<a class="pill ${p.tune?'soft':'hot'}" target="_blank" rel="noopener" href="https://www.youtube.com/results?search_query=${find}">Find a recording on YouTube</a></div><p class="by" id="trouble" role="status">${p.tune?(p.tune.checked?'':'Notes typed from memory, not yet checked against a score.'):p.year>1930?'Still in copyright, so its tune is not here.':'We have not typed this tune yet.'}</p>
 ${said.length&&!said.some(e=>e.k==='yes')?`<div class="row"><button class="pill" data-yes="${id}">That’s the one</button><button class="pill soft" data-not="${id}">Not this one</button></div>`:''}
 ${ev.length?`<h3>What you remembered</h3><div class="fit">${ev.map(([t,v])=>`<span class="${v>=.45?'':'no'}">${esc(t)}${v>=.45?'':': not quite'}</span>`).join('')}</div>`:''}
 ${p.words?`<h3>First words</h3><p>${esc(p.words)}</p>`:''}
 ${seen.length?`<h3>Where people hear it</h3><ul class="list">${seen.map(s=>`<li>${s.src.length&&/^https:/.test(s.src[0])?`<a href="${esc(s.src[0])}" target="_blank" rel="noopener">${esc(s.title)}</a>`:esc(s.title)}, ${MEDIUM[s.medium]||'other'}${s.year?', '+s.year:''}${s.what?`<small>${esc(s.what)}</small>`:''}${s.src.length?'':'<small>Not checked yet</small>'}</li>`).join('')}</ul>`:''}
 <h3>Pieces like it</h3><div>${kin(P,p).map(q=>`<button class="textb" data-open="${q.id}">${esc(q.name)}</button>`).join('')}</div>`
 if(p.tune)$('hear').onclick=()=>playTune(p,$('trouble'));if(!$('dlg').open)$('dlg').showModal();$('dlg').scrollTop=0}
document.addEventListener('click',e=>{
 if(e.target===$('dlg'))return $('dlg').close();const b=e.target.closest('button');if(!b)return;const d=b.dataset
 if(d.a){put({k:'q',q:asking.q,a:d.a,seen:asking.opts.map(o=>o[0])});$('panel').scrollIntoView({block:'nearest',behavior:calm?'auto':'smooth'})}
 else if(d.open)show(d.open);else if('shut'in d)$('dlg').close()
 else if(d.not){$('dlg').close();put({k:'not',id:d.not})}
 else if(d.yes){const p=P.find(x=>x.id===d.yes);said=[];way='ask';$('dlg').close();draw();$('panel').innerHTML=`<h2>Found: ${esc(p.name)}</h2><p>${esc(p.composer)}, ${esc(p.workEn||p.work)}. ${esc(p.where||'')}</p><div class="row"><button class="pill hot" data-open="${p.id}">Open it again</button><button class="pill soft" data-way="ask">Look for another</button></div>`;scrollTo({top:0})}
 else if(d.drop){said=d.drop==='all'?[]:said.filter((_,i)=>i!==+d.drop);all=false;draw()}
 else if(d.way){way=d.way;draw()}
 else if(b.id==='all'){all=!all;draw(true)}
 else if(b.id==='dock')$('near').scrollIntoView({behavior:calm?'auto':'smooth'})})
$('dlg').addEventListener('close',()=>{hush();open_=null})
$('say').onsubmit=e=>{e.preventDefault();const t=$('said').value.trim();if(!t)return;$('said').value='';$('said').blur();put({k:'words',text:t.slice(0,80)});$('near').hidden||$('near').scrollIntoView({block:'nearest',behavior:calm?'auto':'smooth'})}
const hot=window.claude?.hot;hot?.snapshot?.(()=>({said,way,typed:$('said').value}))
async function start(d){try{const r=await fetch('pieces.json');if(!r.ok)throw 0;P=await r.json()}catch{$('panel').innerHTML='<h2>The list did not load</h2><p>Check the connection, then reload the page.</p>';return}
 if(Array.isArray(d?.said))said=d.said.filter(e=>e.k!=='q'||QUESTIONS[e.q]);if(PANELS[d?.way])way=d.way;if(d?.typed)$('said').value=d.typed
 $('fine').textContent=`A first version with ${P.length} pieces. What each one sounds like was written from general knowledge. Film titles with a link have been checked against a source; the others, and tunes marked so, have not. Piano: Salamander Grand by Alexander Holm, CC BY 3.0.`;draw()}
if(hot?.ready)hot.ready(start);else start(hot?.data)
}
