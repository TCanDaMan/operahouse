/* The whole prelude: every line of the orchestra as one zoomable score (stage.js), with its sound. Uses helpers from index.html at call time. */
const COL={s:'#be3b21',w:'#17728a',b:'#c27a0a',t:'#182e2b',v:'#6b559c',
 // the people of an act, one color each
 g1:'#17728a',g2:'#a8336b',g3:'#b86a00',g4:'#3c7a34',g5:'#56606b',g6:'#8a5a3c',g7:'#33539c',g8:'#6b559c',g9:'#b04a86'}
let actx,orchestra=null
const makeScore=cfg=>{
const SCORE=cfg.score,SEC=cfg.sections.map(([id,name,f,l])=>({id,name,f,lines:l.split(' ')})),ROWS=cfg.rows,first=SCORE.first||1,PLACES=cfg.places||[],voices=new Set(SCORE.lines.filter(l=>l.sy||l.sings).map(l=>l.id)),act_=cfg.act
const here=()=>view==='full'&&FULL===self
const B=SCORE.bars,LN=SCORE.lines,T=B.at(-1)[4]+B.at(-1)[0]*4/B.at(-1)[1]
const byId=Object.fromEntries(LN.map(l=>[l.id,l])),secOf=id=>SEC.find(s=>s.lines.includes(id)),col=id=>COL[secOf(id).f]
const index=l=>{l.by={};l.n.forEach((n,i)=>{n.i=i;if(n.m0===undefined){n.m0=n[3];n.b=0;n.at=B[n[0]-1][4]+n[1]}(l.by[n[0]]??=[]).push(n)});l.s=l.n.filter(n=>n[8])}
LN.forEach(index)
const barLen=i=>B[i][0]*4/B[i][1],barAt=t=>{let a=0,b=B.length-1;while(a<b){const m=a+b+1>>1;B[m][4]<=t+1e-6?a=m:b=m-1}return a}
let auto=!!cfg.parts,seg=0;const segAt=b=>cfg.parts.findLastIndex(p=>p.from<=b)
let sel=new Set(auto?cfg.parts[0].show:cfg.start||[]),one=0,mix=0,piano=false,slow=false,pos=0,on=false,raf=0,queue=[],qi=0,t0=0,p0=0
// nobody chosen means everybody
const busy=(id,i)=>{const p=cfg.parts,a=p[i].from,z=p[i+1]?.from??1e9;return byId[id].n.some(n=>n[0]>=a&&n[0]<z)}
const lines=()=>cfg.show?cfg.show():sel.size?shownOf().filter(id=>!auto||busy(id,seg)):LN.map(l=>l.id)
const shownOf=()=>SEC.filter(s=>sel.has(s.id)).flatMap(s=>sel.size===1&&one?[s.lines[one-1]]:s.lines).filter(Boolean)
const title=()=>{if(auto)return cfg.parts[seg].title;const s=SEC.filter(s=>sel.has(s.id));return !s.length?cfg.all||'The whole orchestra':s.length>2?s.length+' sections':s.map(s=>s.name).join(' and ')}

/* ---------- time: beats to seconds, following each bar's own tempo */
const sec=[0];B.forEach((b,i)=>sec.push(sec[i]+barLen(i)*60/b[3]))
const toSec=t=>{const i=barAt(t);return sec[i]+(t-B[i][4])*60/B[i][3]},toBeat=s=>{let i=sec.findLastIndex(v=>v<=s+1e-9);i=Math.min(B.length-1,Math.max(0,i));return B[i][4]+(s-sec[i])*B[i][3]/60}

/* ---------- the picture of the whole prelude */
function paint(cv){
 if(cfg.paint)return cfg.paint(cv)
 const W=cv.clientWidth,H=cv.clientHeight;if(!W)return
 const q=Math.min(2,devicePixelRatio||1),c=cv.getContext('2d');cv.width=W*q;cv.height=H*q;c.scale(q,q)
 const g=c.createLinearGradient(0,0,W,0);(cfg.wash||[[0,'#f9e8c4'],[.17,'#f6dcaf'],[.2,'#ccd2d0'],[.32,'#c3ccd0'],[.36,'#f8ebc6'],[.62,'#fbe6b4'],[.7,'#e7d3c4'],[1,'#d9d8d2']]).forEach(([a,b])=>g.addColorStop(a,b));c.fillStyle=g;c.fillRect(0,0,W,H)
 const X=t=>t/T*W,Y=m=>H-(H>90?20:5)-(m-28)/(94-28)*(H-(H>90?30:10)),me=new Set(here()&&sel.size&&!cfg.show?lines():[]),thin=H<40?.45:1;c.lineCap='round'
 for(const pass of [0,1])for(const l of LN){const mine=me.has(l.id);if(!!pass!==mine)continue
  c.strokeStyle=col(l.id);c.globalAlpha=me.size?(mine?.95:.2):.5;c.lineWidth=(mine?3.2:2)*thin
  c.beginPath();for(const n of l.s){const y=Y(n[3]);c.moveTo(X(n.at)+.6,y);c.lineTo(Math.max(X(n.at)+1,X(n.at+n[8])-.8),y)}c.stroke()}
 c.globalAlpha=1
 const im=c.getImageData(0,0,cv.width,cv.height),a=im.data;let s=7;for(let i=0;i<a.length;i+=4){s=Math.imul(s,1664525)+1013904223>>>0;const v=(s/4294967296-.5)*22;a[i]+=v;a[i+1]+=v;a[i+2]+=v}c.putImageData(im,0,0)
}
function map(strip){
 return `<div class="fmap${strip?' strip':''}" data-map role="slider" tabindex="0" aria-label="Bar" aria-valuemin="${first}" aria-valuemax="${B.length+first-1}" aria-valuenow="${barAt(pos)+first}"><canvas aria-hidden="true"></canvas>${strip?'<b></b>':PLACES.map(([b,n])=>`<span style="left:${B[b-1][4]/T*100}%${b===39?';bottom:21px':''}">${n}</span>`).join('')}<i></i></div>`
}
function wire(){
 const m=document.querySelector('[data-map]');if(!m)return
 paint(m.querySelector('canvas'))
 let down=false;const go=e=>{const r=m.getBoundingClientRect(),t=Math.max(0,Math.min(T-.01,(e.clientX-r.left)/r.width*T));if(!here())return open(barAt(t)+1);seek(t,0)}
 m.onpointerdown=e=>{down=true;if(here())try{m.setPointerCapture(e.pointerId)}catch{}go(e)};m.onpointermove=e=>{if(down&&here())go(e)};m.onpointerup=m.onpointercancel=()=>down=false
 m.onkeydown=e=>{const k={ArrowRight:1,ArrowLeft:-1,PageDown:8,PageUp:-8}[e.key];if(!k&&e.key!=='Enter')return;e.preventDefault();e.stopPropagation();if(!here())return open(1);seek(B[Math.max(0,Math.min(B.length-1,barAt(pos)+k))][4])}
}

/* ---------- sound: recorded instruments (sound/, made by build_site.py); the simple synth below is the stand-in when they are missing */
let rec=null,getting=null,noRec=false,loading='',tok=0
const hear=()=>{const m=lines();return mix===0?LN.map(l=>l.id):mix===1?m:LN.map(l=>l.id).filter(id=>!m.includes(id))}
function studyData(){
 const MK=[[4,'^'],[8,'trem'],[16,'tr'],[32,'pizz'],[4096,'fp']]
 return{bars:B.map((b,i)=>({bar:i+1,time:[barLen(i),4],start:b[4],quarterBpm:b[3]})),
  lines:LN.map(l=>({id:l.id,notes:(voices.size&&l.id.startsWith('piano')?struck(l):l.n).map(n=>({bar:n[0],beat:n[1],midi:n.m0,sounds:n[8],dyn:n[9],dynEnd:n[10]??n[9],tied:!!(n[7]&2),marks:MK.filter(m=>n[7]&m[0]).map(m=>m[1])}))}))}
}
// the piano part: tremolos struck note by note, everything else held by the pedal until the bass moves
function struck(l){
 if(!l.n.length)return[]
 const keys=new Map(),at=n=>keys.get(n.at)||[];for(const h of [byId.pianoL,byId.pianoR])for(const n of h.n)(keys.get(n.at)||keys.set(n.at,[]).get(n.at)).push(n)
 const L=new Set(byId.pianoL.n),next=t=>{let a=0,b=bass.length;while(a<b){const m=a+b>>1;bass[m]>t?b=m:a=m+1}return bass[a]}
 const bass=[...new Set([...B.map(b=>b[4]),...byId.pianoL.n.filter(n=>n[7]&256&&n[2]>=.25).map(n=>n.at)])].sort((a,b)=>a-b),out=[]
 for(const n of l.n){
  // one key, one hammer: a note both hands share is struck once
  if(l.id==='pianoR'&&n[8]&&at(n).some(m=>L.has(m)&&m[8]&&m.m0===n.m0))continue
  // a tremolo between two chords, or one chord struck again and again, as the score says which
  if(n[7]&3072||n[7]&8&&at(n).some(m=>m[7]&1024)){const u=B[n[0]-1][3]>90?.25:.125,two=!(n[7]&2048);for(let t=n[7]&1024?u:0;t<n[2]-.01;t+=two?2*u:u){const m=[...n];m[1]=n[1]+t;m[8]=two?u*2:u;m[7]=0;m.m0=n.m0;out.push(m)}continue}
  if(n[7]&8){const pair=at(n).filter(m=>m[7]&8),k=pair.indexOf(n),u=.125*pair.length;for(let t=k*.125;t<n[2]-.01;t+=u){const m=[...n];m[1]=n[1]+t;m[8]=.25;m[7]=0;m.m0=n.m0;out.push(m)}continue}
  const m=[...n];m.m0=n.m0;if(n[8])m[8]=Math.max(n[8],(next(n.at+.01)??T)-n.at);out.push(m)}
 return out.sort((a,b)=>a[0]-b[0]||a[1]-b[1])
}
const vowel=(l,n)=>{let i=n.i;while(i>0&&!l.sy[i])i--;return l.sy[i]?.[3]||'a'}
function standIns(m){
 if(!act_)rec.load=f=>rec.orch.load([...new Set(['piano',...Object.values(cfg.sound||{}).map(v=>v[0]).filter(v=>v!=='choir')])],{onProgress:f});for(const id of voices){if(m.VOICES[id][0]!=='choir')continue;const [,pan,g]=m.VOICES[id],b=rec.orch.bus({gain:1.6*g,reverb:.62,pan});(rec.buses??={})[id]={b,input:b.input,line:id}}
 const play=rec.sing;rec.sing=function(n,start,pass){
  if(piano||!voices.has(n.line)||m.VOICES[n.line][0]!=='choir')return play.call(this,n,start,pass)
  const l=byId[n.line],s=l.s,k=s.findIndex(x=>Math.abs(x.at-n.t)<.002),x=s[k];if(!x)return
  const at=this.when(start,pass),dur=(Math.min(n.z,this.Z)-start)/this.speed,before=s[k-1],next=s[k+1],joined=(a,b)=>a&&b&&Math.abs(a.at+a[8]-b.at)<.02,whole=vowel(l,x),more=next&&!l.sy[next.i];if(dur<.02)return
  this.voices.push(Choir.sing(this.ctx,this.bus(n.line).input,{midi:n.midi,at,dur,vowel:more?whole[0]:l.sy[x.i]?whole:whole.at(-1)===whole[0]||joined(x,next)&&more?whole[0]:whole,from:!l.sy[x.i]&&joined(before,x)&&start<=n.a?before[3]:null,fresh:!!l.sy[x.i],last:!joined(x,next),level:n.v,kind:cfg.kind[n.line]}))}
}
// Call from a tap, so that the browser lets the sound out.
function recorded(){
 actx??=new (window.AudioContext||window.webkitAudioContext)({latencyHint:'playback'});actx.resume()
 return getting??=import('./sound/sound.js').then(m=>{
  if(cfg.sound)Object.assign(m.VOICES,cfg.sound);rec=new (cfg.engine?cfg.engine(m):m.StudySound)(studyData(),'sound/samples/',actx);orchestra?rec.orch=orchestra:orchestra=rec.orch;if(voices.size)standIns(m);rec.level=id=>rec.on.has(id)?(rec.taped?.(id)?(front.includes(id)?1.3:0):weight(id)*held_(id)):0
  // singers go to the stand-in choir; the piano has one set of keys, so softer players simply strike more gently
  const sing=rec.sing;rec.sing=function(n,...a){const w=piano?Math.min(1,weight(n.line)*held_(n.line)):1;if(!w)return;return sing.call(this,w<1?{...n,v:n.v*w,w:n.w*w}:n,...a)};rec.voicing=m.VOICES;showBends()
  rec.onPosition=e=>{if(!on||loading)return;pos=Math.max(floor,Math.min(T-.001,B[e.bar-1][4]+e.beat));sweepF()}
  rec.onEnd=ended
  return rec
 }).catch(e=>{getting=null;throw e})
}
let floor=0
// the player stays at the last bar, where it offers what comes next; the older page goes back to the first
function ended(){stop();if(globalThis.SURFACE){pos=T-.001;sweepF();bits()}else{pos=0;bits();stage.reveal(0,900)}}
function start(){
 halt();const my=++tok;stage.free();on=true;floor=pos;loading='Loading';bits()
 recorded().then(async r=>{
  if(act_){await act_.ready(pos);r.aim(pos)}
  r.sound=piano?'piano':'orchestra';r.part=mix!==0;if(r.taped)r.speed=slow?.65:1
  await r.load((a,b)=>{if(my===tok){loading=`Loading ${Math.round(a/b*100)}%`;bits()}})
  if(my!==tok)return
  if(!r.taped?.()&&!r.orch.has(piano||voices.size?'piano':'violins'))throw Error('no samples')
  const i=barAt(pos);await r.play(i+1,B.length,{lines:hear(),speed:slow?.65:1,from:{bar:i+1,beat:pos-B[i][4]}})
  if(my!==tok){if(!on)r.halt();return}
  loading='';noRec=false;said();bits()
 }).catch(e=>{if(my!==tok)return;console.warn('recorded instruments unavailable',e);loading='';on=false;noRec=true;said();synth()})
}
/* a long piece: the sections around the moment being heard have changed (act.js) */
function feed(w){
 LN.forEach((l,k)=>{const o=w.lines[k];l.n=o.n;l.sy=o.sy;l.me=o.me||[];index(l);l.n.forEach(n=>n.h??=n[4]-BOT[clefAt(l,n[0],n[1])])})
 Object.assign(SCORE.text,w.text);self.core.gen=(self.core.gen||0)+1;stage.feed(w.lines.map(o=>o.E),w.at,w.gap)
 if(rec){rec.feed(studyData());for(const b of bends.values())b.n.of=null;showBends()}
}
const credit=()=>noRec?'The recorded instruments did not load, so these are simple stand-in sounds. Press play to try again.':cfg.credit||'Orchestra: Versilian Studios Chamber Orchestra 2. The oboe stands in for the English horn, the bassoon for the contrabassoon. Piano: Salamander Grand by Alexander Holm, <a href="https://creativecommons.org/licenses/by/3.0/" target="_blank" rel="noopener">CC BY 3.0</a>. Notes engraved with Verovio.'+(cfg.engine?' “On piano” is the prelude as arranged by Joseph Rubinstein, 1882. Its last bars, 111 to 116, are our own arrangement, because his goes on into the opera there.':'')
const said=()=>{const c=$('fcred');if(c)c.innerHTML=credit()}
/** Sound a touched note with the recorded instrument once it is here; the synth answers until then. */
function pluck(id,m,n){
 if(voices.has(id)&&!piano&&rec&&rec.voicing[id][0]==='choir'){if(!rec.on.has(id))rec.setLines(LN.map(l=>l.id));return Choir.sing(actx,rec.bus(id).input,{midi:m,at:actx.currentTime+.01,dur:.7,vowel:n?vowel(byId[id],n):'a',level:.55,kind:cfg.kind[id]})}
 const want=piano?'piano':rec?.voicing[id][0]
 if(rec?.orch.has(want)){
  const o={instrument:want,midi:m,at:actx.currentTime+.01,duration:piano?1.2:.6,velocity:.6}
  if(piano)o.out=rec.keys??=rec.orch.bus({gain:1,reverb:.16});else{if(!rec.on.has(id))rec.setLines(LN.map(l=>l.id));o.out=rec.bus(id).input}
  rec.orch.note(o);return
 }
 recorded().then(r=>r.orch.load([piano?'piano':r.voicing[id][0]])).catch(()=>{})
 const d=session||wake();voice(id,m,ctx.currentTime+.02,.5,d,.8)
}
const VO={fl:{h:[0,1,.28,.08,.03],lp:4200,g:.17,det:[0],a:.09},ob:{h:[0,.5,.75,1,.6,.4,.2,.1],lp:3300,g:.11,det:[0],a:.07},eh:{h:[0,.7,1,.8,.4,.25,.1],lp:2300,g:.12,det:[0],a:.08},hn:{h:[0,1,.7,.4,.2,.1,.05],lp:1100,g:.17,det:[-2,2],a:.11},tp:{h:[0,.7,1,.9,.7,.5,.35,.2,.1],lp:2600,g:.11,det:[-2,2],a:.07},tb:{h:[0,.8,1,.8,.6,.35,.2,.1],lp:1300,g:.15,det:[-3,3],a:.1},tu:{h:[0,1,.6,.3,.12],lp:700,g:.24,det:[0],a:.12},timp:{h:[0,1,.35,.2,.08],lp:420,g:.3,det:[-4,4],a:.03}}
function voice(id,m,t,d,dest,v){
 if(piano||id.startsWith('hp')||id.startsWith('piano'))return note('piano',m,t,Math.max(.25,d),dest,v*.9)
 const k=id.replace(/\d/,'');if(!V[k])V[k]=VO[k]||(k==='drum'||k==='thunder'?VO.timp:k==='cbn'?V.bn:k==='bcl'?V.cl:k==='cb'?V.vc:k==='va'?V.vn:V.br);note(k,m,t,d,dest,v)
}
function synth(){
 halt();const dest=wake(),mine=new Set(lines()),rate=slow?.65:1
 const ls=LN.filter(l=>mix===0||mix===1===mine.has(l.id));queue=ls.flatMap(l=>l.s.filter(n=>n.at+n[8]>pos+.01).map(n=>[Math.max(n.at,pos),l,n])).sort((a,b)=>a[0]-b[0])
 if(piano){const seen=new Set();queue=queue.filter(([t,,n])=>{const k=t.toFixed(2)+n[3];return !seen.has(k)&&seen.add(k)})}
 qi=0;p0=toSec(pos);t0=ctx.currentTime+.08;on=true;const total=sec.at(-1),me=session
 const tick=()=>{
  if(!on||session!==me)return
  const now=p0+(ctx.currentTime-t0)*rate,until=toBeat(Math.min(total-.001,now+.9*rate))
  while(qi<queue.length&&queue[qi][0]<=until){const [t,l,n]=queue[qi++],a=t0+(toSec(t)-p0)/rate,b=t0+(toSec(Math.min(T-.001,n.at+n[8]))-p0)/rate;voice(l.id,n[3],Math.max(ctx.currentTime+.005,a),Math.max(.06,b-a),dest,(.28+n[9]*.75)*(mix===1?.6:.4))}
  if(live.length>900)live.splice(0,live.length-600)
  if(now>=total)return ended()
  pos=Math.max(0,toBeat(now))
  sweepF();raf=requestAnimationFrame(tick)
 }
 tick();bits()
}
function stop(){const was=on;on=false;tok++;loading='';rec?.halt();cancelAnimationFrame(raf);if(was){halt();bits()}}
function seek(t,ms=350){const w=on;if(w)stop();pos=Math.max(0,Math.min(T-.01,t));stage.free();stage.reveal(pos,ms);sweepF();bits();if(w)start()}

/* ---------- the view */
const BOT={drum:18,treble8:23,treble:30,alto:24,tenor:22,bass:18},clefAt=(l,bar,beat)=>l.cl.findLast(c=>c[0]<bar||c[0]===bar&&c[1]<=beat+.002)?.[2]||l.clef,hand=(l,bar)=>l.hands&&(l.hands.findLast(h=>h[0]<=bar)||l.hands[0]),shiftAt=(l,bar)=>l.hands?hand(l,bar)[2]:l.shift,keyOf=(l,i)=>shiftAt(l,i+1)===null?0:B[i][2]+shiftAt(l,i+1)
if(!act_)LN.forEach(l=>l.n.forEach(n=>n.h=n[4]-BOT[clefAt(l,n[0],n[1])]))
const SAYS={'Sehr langsam':'very slow','Wie vorher':'as before','Etwas zurückhaltend':'holding back a little','Sehr gehalten':'very sustained','Etwas gedehnt':'stretched a little','ten.':'held for its full length','ausdrucksvoll':'with expression','sehr gehalten':'very sustained','sehr ausdrucksvoll':'with great expression','sehr getragen':'solemn and very sustained','get.':'the section divides','Dämpfer weg':'mutes off','mit Dämpfer':'with mutes','sehr zart':'very tender','weich':'soft and gentle'}
const NAMES=i=>B[i][2]<0?['C','D♭','D','E♭','E','F','G♭','G','A♭','A','B♭','B']:['C','C♯','D','D♯','E','F','F♯','G','G♯','A','A♯','B']
/* ---------- bending: your notes in Wagner's rhythm, one step of the key at a time */
let bending=false,pick=null,asW=false,ver=0;const bends=new Map()
const nat=d=>12*(Math.floor(d/7)+1)+[0,2,4,5,7,9,11][d%7],keyAlt=(d,f)=>{const i=[3,0,4,1,5,2,6].indexOf(d%7);return f>0?(f>i)+(f>i+7):-(-f>6-i)-(-f>13-i)}
// how far the sound lies from the written note: by bar in a long piece, where the notes come and go, by note otherwise
const crook=(l,n)=>l.hands?hand(l,n[0])[1]:l.tr.findLast(v=>v[0]<=n.i)[1]
// the key as this player reads it, whatever crook the horn or trumpet has in
const readKey=(l,n)=>{const k=B[n[0]-1][2],f=((-crook(l,n)*7)%12+12)%12;return[f,f-12].map(v=>k+v).sort((a,b)=>Math.abs(a)-Math.abs(b))[0]}
const held=(l,n)=>{if(n.held)return n.held;const o=[n];let e=n.at+n[2];for(let j=n.i+1;j<l.n.length&&l.n[j].at<e+.02;j++){const m=l.n[j];if(m[7]&2&&m.m0===n.m0&&Math.abs(m.at-e)<.02){o.push(m);e=m.at+m[2]}}return n.held=o}
// everyone who has the same note at the same moment, at any octave, for the same length: they move together
const mates=(l,n)=>n.mates??=LN.flatMap(m=>m===l?[[l,n]]:m.id==='timp'?[]:m.s.filter(x=>Math.abs(x.at-n.at)<.02&&(x.m0-n.m0)%12===0&&Math.abs(x[8]-n[8])<.3).slice(0,1).map(x=>[m,x]))
const bentTo=(l,n,s)=>{const d=n[4]+s;return s?nat(d)+keyAlt(d,readKey(l,n))+crook(l,n):n.m0}
function setBend(l,n,s){
 const m=bentTo(l,n,s)
 for(const x of held(l,n)){x[3]=m;x.b=s;if(x.y0!==undefined)x.y=x.y0-s*20}
 if(rec){if(n.of!==rec){n.of=rec;n.rec=rec.notes.filter(x=>x.line===l.id&&x.midi===n.m0&&(voices.size&&n[7]&8?x.t>n.at-.002&&x.t<n.at+n[8]-.01:Math.abs(x.t-n.at)<.002))}n.rec.forEach(x=>x.midi=m)}
}
// an accidental only where the key signature, or an earlier note in the bar, would say something else
function spell(l){
 const alt=x=>x[3]-nat(x[4]+x.b)-crook(l,x)
 for(const b of bends.values())if(b.l===l){const n=b.n;n.acc=null;if(!n.b)continue
  const d=n[4]+n.b,e=l.by[n[0]].findLast(x=>x.at<n.at-.001&&x[4]+x.b===d),want=alt(n),is=e?alt(e):shiftAt(l,n[0])===null?0:keyAlt(d,keyOf(l,n[0]-1))
  if(want!==is)n.acc={'-2':'E264','-1':'E260',0:'E261',1:'E262'}[want]}
}
function showBends(){for(const b of bends.values())setBend(b.l,b.n,asW?0:b.s);new Set([...bends.values()].map(b=>b.l)).forEach(spell);ver++}
function bendNote(l,n,s,touch){
 const had=count(),all=mates(l,n),old=NAMES(n[0]-1)[n.m0%12];pick={l,n};if(asW&&!touch){asW=false;showBends()}
 if(!touch){const by=bentTo(l,n,s)-n.m0;for(const [m,x] of all){const k=m.id+':'+x.i,
  // one part may spell B what another spells C flat: go by the sound
  q=s?[s,s+1,s-1].find(q=>q&&bentTo(m,x,q)-x.m0===by)??0:0;if(q)bends.set(k,{l:m,n:x,s:q});else bends.delete(k);setBend(m,x,q);x.acc=null;spell(m)}ver++}
 if(!on){pos=B[n[0]-1][4];if(!rec)wake();pluck(l.id,n[3],n)}
 told=`${l.name}, bar ${n[0]+first-1}: `+(n.b?`${old} is now ${NAMES(n[0]-1)[n[3]%12]}`+(all.length>1?`. ${all.length-1===1?'One other player has':all.length-1+' others have'} the same note, so they move too.`:''):touch?`${old}. Drag it up or down`:`back to Wagner’s ${old}`)
 if(had!==count())bendRow();stage.need();sweepF()
}
const count=()=>new Set([...bends.values()].map(b=>b.n.at.toFixed(2)+'/'+b.n.m0%12)).size
const bendHtml=()=>`<button class="pill${bending?'':' line'}" data-do="fbend" aria-pressed="${bending}">${bending?'Done bending':'Bend the notes'}</button>`+(bends.size?`<button class="pill line" data-do="fwag">${asW?'Hear yours':'Hear Wagner’s'}</button><button class="pill line" data-do="fback">Put ${count()>1?`all ${count()}`:'it'} back</button>`:'')+(cfg.alone?'':`<button class="pill line" data-do="fflip">${voices.size?'Same bar in the prelude':'Same bar, with voices'}</button>`)
function bendRow(f){const el=$('fbend');if(!el)return;el.innerHTML=bendHtml();if(f)(el.querySelector(`[data-do="${f}"]`)||el.firstChild).focus({preventScroll:true})}
function bendKey(k){
 const up={ArrowUp:1,ArrowDown:-1}[k],go={ArrowRight:1,ArrowLeft:-1}[k];if(!up&&!go)return false
 if(!pick||!lines().includes(pick.l.id)){const l=byId[lines()[0]];const n=l.s.find(n=>n.at>=pos-.001)||l.s.at(-1);bendNote(l,n,n.b,true);return true}
 const {l,n}=pick;if(up)bendNote(l,n,Math.max(-7,Math.min(7,n.b+up)));else{const m=l.s[l.s.indexOf(n)+go];if(m){bendNote(l,m,m.b,true);stage.reveal(m.at)}}return true
}
/* ---------- the sung words */
let word=null
const SHELF={corder:'H. L. and F. Corder, about 1880',forman:'Alfred Forman, 1899',glyn:'M. H. Glyn, 1904'}
function sungPanel(){
 if(!cfg.parts)return'';const p=cfg.parts[seg],t=SCORE.text[p.text]
 const dirs=SCORE.stage.filter(d=>d.bar>=p.from&&d.bar<(cfg.parts[seg+1]?.from??Infinity)).map(d=>`<p class="fdir"><b>Bar ${d.bar}, on stage</b><br>${d.english}</p><details><summary>Wagner’s German</summary><p lang="de">${d.german}</p></details>`).join('')
 if(!t)return `<section class="fsung" aria-label="On stage">${dirs||'<p class="fdir">No one sings here. The orchestra plays alone.</p>'}</section>`
 const ids=t.ids
 return `<section class="fsung" aria-label="The words"><p class="fde" lang="de">${t.german.split(' ').map((w,i)=>`<button data-do="fword:${ids[i]}" aria-pressed="${word===ids[i]}">${w}</button>`).join(' ')}</p><p class="fmean" id="fmean" aria-live="polite">${meaning()}</p><p class="fen">${t.english}</p>${p.also?`<p class="fdir">At the same time others sing:</p>${p.also.map(i=>`<p class="fdir"><i lang="de">${SCORE.text[i].german}</i> ${SCORE.text[i].english}</p>`).join('')}`:''}<p class="hint">Our English is a draft guide to the meaning. No Wagner scholar has checked it yet.</p>
 ${!t.notes.length?'':`<details><summary>Where translators disagree</summary>${t.notes.map(n=>`<p><b>${n.flag[0].toUpperCase()+n.flag.slice(1)}.</b> ${n.text}</p>`).join('')}<p><b>${p.text>1?'The same words':'The last line'} in older versions.</b> ${Object.entries(t.older).map(([k,v])=>`“${v.replace(/ \(the (middle|opening).*/,'')}” (${SHELF[k]}${/\(the (middle|opening)/.test(v)?', partly unreadable in the scan':''})`).join('. ')}.</p></details>`}${dirs}</section>`
}
const ABOUTS=cfg.about||[],aboutAt=b=>ABOUTS.findLastIndex(p=>p[0]<=b);let told2=-1
const level=()=>depth<0?0:depth
const aboutHtml=()=>{const i=aboutAt(barAt(pos)+first),p=ABOUTS[i];told2=i;if(!p)return'';const end=(ABOUTS[i+1]?.[0]??B.length+first)-1;return`<h2>${p[1]} <span>bars ${p[0]} to ${end}</span></h2><p>${p[2+level()]}</p>`}
const about=()=>ABOUTS.length?`<section class="fabout" aria-label="What happens here">${tabs(depths,level(),'fdepth','How much to explain')}<div id="fabout">${aboutHtml()}</div></section>`:''
const meaning=()=>word===null?'Tap a word to see what it means.':(([a,b])=>`<i lang="de">${a}</i>: ${b}`)(SCORE.text[word/100|0].words[word%100])
function sayWord(w){word=word===w?null:w;ver++;const m=$('fmean');if(m)m.innerHTML=meaning();document.querySelectorAll('[data-do^="fword:"]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.do==='fword:'+word));told=word===null?'':meaning();stage.need();cap()}
let told='',front=[],lastBar=-1,lastWin=''
const lift=l=>{front=front.includes(l.id)?front.filter(x=>x!==l.id):[...front,l.id];balance();told=front.length?front.map(id=>byId[id].name).join(' and ')+' in front, everyone else softer. Tap the name to put '+(front.length>1?'one':'it')+' back.':'';stage.need();cap();cfg.scene?.need()}
const stage=Stage({...cfg.stage,act:act_,first,B,LN,T,colour:col,clefAt,keyOf,tempo:SCORE.tempo,places:PLACES,state:{
 shown:lines,look:()=>look,pos:()=>pos,on:()=>on&&!loading,bar:barAt,
 pause(){if(on)stop()},done:bits,...cfg.state,nudge:s=>seek(B[Math.max(0,Math.min(B.length-1,barAt(pos)+s))][4]),
 front:()=>front,lift,
 pulled:gripAt,bending:()=>bending,pick:()=>pick,ver:()=>ver,wordOn:()=>word,word:w=>sayWord(w),bend:bendNote,key:bendKey,
 solo(l){const s=secOf(l.id);act('fsec',s.id)},
 touch(t,notes){if(on&&notes===undefined)return;if(on)stop();pos=t;if(notes){if(!rec)wake();notes.forEach(([l,n])=>pluck(l.id,n[3],n));const [l,n]=notes[0];told=`${l.name}: ${NAMES(barAt(n.at))[n[3]%12]}, bar ${n[0]+first-1}`}sweepF();bits()}}})
// the balance: whoever is lifted out comes forward, the rest soften
// all the singers together can be turned down or off; one you bring forward is always heard
let sung=1;const held_=id=>voices.has(id)&&!front.includes(id)?sung:1
const weight=id=>!front.length?1:front.includes(id)?1.2:.2
function balance(){if(!rec)return;rec.setLines([...rec.on]);if(piano&&rec.playing)rec.replan()}
const PULLS=[[.25,'One strand: everyone on the same scale. Lines that merge are playing the same notes.'],[.75,'The four families.'],[2,'Every player on their own line.']]
function gripAt(p){const g=$('fgrip');if(!g)return;g.style.setProperty('--p',p);g.setAttribute('aria-valuenow',Math.round(p*100));g.setAttribute('aria-valuetext',PULLS.find(v=>p<v[0])[1]);if(!front.length){told=PULLS.find(v=>p<v[0])[1];cap()}}
function grip(){
 const g=$('fgrip');if(!g)return;let y0=0,p0=0,moved=false;gripNow()
 g.onpointerdown=e=>{g.setPointerCapture(e.pointerId);y0=e.clientY;p0=stage.pulled;moved=false}
 g.onpointermove=e=>{if(!g.hasPointerCapture(e.pointerId))return;if(Math.abs(e.clientY-y0)>4)moved=true;if(moved)stage.pull(p0+(e.clientY-y0)/104,true)}
 g.onpointerup=e=>{if(moved)return stage.pull([0,.5,1].reduce((m,s)=>Math.abs(s-stage.pulled)<Math.abs(m-stage.pulled)?s:m));const r=g.getBoundingClientRect();stage.pull(e.clientY<r.top+r.height/3?0:e.clientY<r.top+r.height*2/3?.5:1)}
 g.onkeydown=e=>{const d={ArrowDown:.5,ArrowRight:.5,ArrowUp:-.5,ArrowLeft:-.5}[e.key];if(d){e.preventDefault();e.stopPropagation();stage.pull(stage.pulled+d)}}
}
const gripNow=()=>{const g=$('fgrip');if(g){g.style.setProperty('--p',stage.pulled);g.setAttribute('aria-valuenow',Math.round(stage.pulled*100))}}
function wordsHere(a,b){
 const w=[...new Set([...SCORE.tempo.filter(t=>t[1]&&t[0]>=a&&t[0]<=b).map(t=>t[1]),...lines().flatMap(id=>byId[id].w.filter(v=>v[0]>=a&&v[0]<=b).map(v=>v[2]))])]
 return w.slice(0,innerWidth<=760?2:4).map(t=>`<i lang="de">${t.replace(/\.$/,'')}</i> ${SAYS[t]||SAYS[t.replace(/\.$/,'')]||''}`).join('; ')
}
function sweepF(){
 act_?.near(pos);stage.need();cfg.scene?.need();if(globalThis.SURFACE)return void(lastBar=barAt(pos));const m=document.querySelector('.fmap.strip');if(m){m.querySelector('i').style.left=pos/T*100+'%'}
 for(const s of SEC){let loud=0;for(const id of s.lines){const n=byId[id].s.findLast(n=>n.at<=pos+1e-3);if(n&&n.at+n[8]>pos+1e-3)loud=Math.max(loud,.35+n[9]*.75)}const b=document.querySelector(`[data-do="fsec:${s.id}"]`);if(b)b.style.setProperty('--on',Math.min(1,loud))}
 if(ABOUTS.length&&aboutAt(barAt(pos)+first)!==told2){const e=$('fabout');if(e)e.innerHTML=aboutHtml()}
 const b=barAt(pos);if(auto&&here()&&segAt(b+1)!==seg)setTimeout(()=>part(segAt(barAt(pos)+1)))
 if(b!==lastBar){lastBar=b;if(!loading){const p=$('fbar');if(p)p.textContent='Bar '+(b+first)}document.querySelector('[data-map]')?.setAttribute('aria-valuenow',b+first)}
 cap()
}
// the line under the score: the note you touched, or what the German says
function cap(){
 const el=$('fcap');if(!el||!stage.info.cam)return;const [a,b]=stage.window,close=stage.info.sp>3.4,k=told+'|'+(close?barAt(a+.01)+'-'+barAt(b-.01):'far')
 if(k===lastWin)return;lastWin=k;el.innerHTML=told||(close&&look!==2&&wordsHere(barAt(a+.01)+1,barAt(b-.01)+1))||(close?'Tap a note to hear it. Hold, then slide, to play along the line.':'Pinch, double-tap or press + to go in, all the way to one note.')
}
// the scene moves on: bring its singers to the page
function part(i,quiet){
 if(!cfg.parts||i===seg&&auto)return;auto=true;seg=i;sel=new Set(cfg.parts[i].show);one=0;front=[];word=null;told='';ver++;stage.arrange()
 if(!quiet&&here()){const y=scrollY,f=document.activeElement?.dataset?.do,c=document.activeElement?.id;render();scrollTo(0,y);(c?$(c):f&&document.querySelector(`[data-do="${f}"]`))?.focus({preventScroll:true});if(rec?.playing)rec.setLines(hear())}
}
function sceneHead(){
 return cfg.parts?`<div class="fsong"><h1>${cfg.head[0]}</h1><p>${cfg.head[1]}</p>${cfg.scene?cfg.scene.html():''}${cfg.parts.length<2?'':`<div class="tabs" role="group" aria-label="Go to">${cfg.parts.map((p,i)=>p.tab?`<button data-do="fpart:${i}" aria-pressed="${auto&&(i===seg||cfg.parts.findLastIndex((q,k)=>k<=seg&&q.tab)===i)}">${p.tab}</button>`:'').join('')}</div>`}</div>`:''
}
let gripOn=false
function windowBox(){const w=document.querySelector('.strip b');if(!w)return;const [a,b]=stage.window;w.style.left=a/T*100+'%';w.style.width=Math.max(1,(b-a)/T*100)+'%';const far=stage.info.a<.6,g=$('fgrip'),q=$('fpull');g.hidden=far||!gripOn;if(q.disabled!==far)q.disabled=far;cap()}
function bits(){
 cfg.tell?.()
 document.querySelectorAll('.full [data-do="fplay"]').forEach(t=>{t.innerHTML=icon(on?'pause':'play');t.setAttribute('aria-label',on?'Pause':'Play')})
 const p=$('fbar');if(p)p.textContent=loading||'Bar '+(barAt(pos)+first);lastBar=barAt(pos)
}
function parts(){const s=SEC.find(s=>sel.has(s.id));return sel.size===1&&s.lines.length>1?tabs(['All',...s.lines.map((_,i)=>s.id==='tb'&&i===2?'Bass':String(i+1))],one,'fone','Which player'):''}
function nextIn(){const ls=lines();let t=Infinity;for(const id of ls){const l=byId[id];if(l.s.some(n=>n.at<=pos+.01&&n.at+n[8]>pos+.01))return null;const n=l.s.find(n=>n.at>pos);if(n)t=Math.min(t,n.at)}return t===Infinity?null:t}
function html(){
 return `<div class="full"><div class="between fhead"><button class="crumb" data-do="home">${icon('back')} Parsifal</button><div class="looks">${tabs(['Notes','Both','Ribbons'],look,'look','How to see the music')}</div></div>
 ${sceneHead()}
 <div class="fstage"><canvas id="fcv" tabindex="0" role="application" aria-label="The score, ${title()}. Arrow keys move by a bar, plus and minus change the size, space plays."></canvas><div class="fgrip" id="fgrip" role="slider" tabindex="0" aria-label="Pull the lines apart" aria-orientation="vertical" aria-valuemin="0" aria-valuemax="100"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 11.5h18M3 13h18"/></svg><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 4h18M3 12h18M3 20h18"/></svg><i></i></div></div>
 <div class="fcaprow"><p class="fcap" id="fcap" aria-live="polite"></p><div class="fzoom"><button class="circle" id="fpull" data-do="fpull" aria-pressed="${gripOn}" aria-label="Pull the lines apart" title="Pull the lines apart"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9h16M4 12h16M4 15h16M12 6V2m-2.5 2L12 1.5 14.5 4M12 18v4m-2.5-2 2.5 2.5 2.5-2.5"/></svg></button>${ib('plus','fzoom:1','Closer','circle')}${ib('minus','fzoom:-1','Wider','circle')}<button class="circle" data-do="fwhole" aria-label="See all of it" title="See all of it">All</button></div></div>
 <div class="hands" id="fbend" role="group" aria-label="Bend the notes">${bendHtml()}</div>
 ${map(true)}
 <div class="ftrans"><span id="fbar"></span>${ib('rewind','fpage:-1','Earlier')}<button id="fplay" class="circle hot" data-do="fplay"></button>${ib('forward','fpage:1','Later')}<button class="fslow" data-do="fslow" aria-pressed="${slow}">Slower</button></div>
 ${sungPanel()}${about()}<div class="between fwho"><h2>${title()}</h2>${parts()}${cfg.parts&&!auto?'<button class="pill line all" data-do="fauto">Follow the singers</button>':sel.size?'<button class="pill line all" data-do="fsec:all">See everyone</button>':''}</div>
 <div class="pit" role="group" aria-label="${cfg.all?'The performers':'The orchestra'}. Choose whose parts to see.">${ROWS.map(([a,b])=>`<div>${SEC.slice(a,b).map(s=>`<button data-do="fsec:${s.id}" aria-pressed="${sel.has(s.id)}" style="--c:${COL[s.f]}"><i>${'<b></b>'.repeat(s.lines.length)}</i>${s.name}</button>`).join('')}</div>`).join('')}</div>
 <div class="fmix">${sel.size?tabs(['Hear everyone','Hear mine','Hear the rest'],mix,'fmix','Who to hear'):''}<button class="pill line" data-do="fpiano" aria-pressed="${piano}">On piano</button>${sel.size?'<button class="pill line" data-do="fnext">Next entrance</button>':''}</div>
 <p class="hint">Seats light up as they play. Tap seats to bring those players forward, and again to send them back. In the score, drag a player’s name to lift that line out in front.</p><p class="fcred" id="fcred">${credit()}</p></div>`
}
let boxes=0
function after(){
 if(here()){lastWin='';const tb=document.querySelector('.fsong .tabs [aria-pressed=true]');if(tb)tb.parentElement.scrollLeft=tb.offsetLeft-tb.parentElement.offsetLeft-60;stage.load();stage.attach($('fcv'));cfg.scene?.attach({lines:LN,pos:()=>pos,front:()=>front,words:SCORE.text[0].words,lift:id=>lift(byId[id])});grip();bits();sweepF();cancelAnimationFrame(boxes);const f=()=>{if(!here())return;windowBox();boxes=requestAnimationFrame(f)};f()}wire()
}
function open(bar=1,s){halt();if(s){sel=new Set([s]);one=0}told='';if(FULL!==self){FULL.stop();FULL=self}if(cfg.parts){auto=false;part(segAt(bar),true)}view='full';pos=B[bar-1][4];render();scrollTo(0,0);$('app').focus({preventScroll:true});stage.arrange();stage.whole();clearTimeout(open.t);open.t=setTimeout(()=>{if(here())stage.visit(pos,2200)},650)}
function act(cmd,arg){
 const i=+arg,redo=()=>{const y=scrollY;render();scrollTo(0,y);document.querySelector(`[data-do="${cmd}${arg===undefined?'':':'+arg}"]`)?.focus({preventScroll:true})},again=f=>{const w=on;if(w)stop();f();redo();if(w)start()},
  // with recorded sound these change while the music keeps going
  live=f=>{if(!on||!rec?.playing)return again(f);f();redo();rec.setLines(hear());const v=slow?.65:1;if(v!==rec.speed)rec.setSpeed(v)},
  regroup=()=>{const far=stage.info.a<.9;stage.arrange();if(!far)stage.visit(on?pos:Math.max(...[stage.window[0],0]),700)}
 clearTimeout(open.t)
 switch(cmd){
  case 'full':PRELUDE.open(i||1);break
  case 'fsit':PRELUDE.open(1,arg);break
  case 'garden':gardenScore().open(i||1);break
  case 'vox':sungScore().open(i);break
  case 'fpart':{const b=cfg.parts[i].to||cfg.parts[i].from;if(on)stop();pos=B[b-1][4];auto=false;part(i);bits();stage.visit(pos,1200);break}
  case 'fauto':part(segAt(barAt(pos)+1));stage.visit(pos,700);break
  case 'fflip':{const b=barAt(pos)+1;if(!voices.size)sungScore().open(b<=GRAIL.prelude?b:1);else if(b<=SCORE.prelude)PRELUDE.open(b);else{told=`The scene leaves the prelude in bar ${SCORE.prelude}. Go back to an earlier bar to compare them.`;cap()}break}
  case 'fpull':gripOn=!gripOn;$('fpull').setAttribute('aria-pressed',gripOn);windowBox();if(gripOn&&!$('fgrip').hidden)$('fgrip').focus({preventScroll:true});break
  case 'fdepth':depth=i;redo();break
  case 'fword':sayWord(i);break
  case 'look':if(!here())return false;look=i;save_();redo();break
  case 'fplay':if(on)stop();else{const [a,b]=stage.window;if(pos<a-.01||pos>b){pos=Math.min(T-1,B[Math.min(B.length-1,barAt(a+.01)+(a>.5?1:0))][4])}if(!front.length)told='';start();stage.need()}break
  case 'fzoom':stage.zoom(i>0?1.9:1/1.9);break
  case 'fbend':bending=!bending;pick=null;told=bending?'Drag any note up or down. The rhythm stays the same.':'';if(bending&&stage.info.sp<6){const t=Math.max(pos,stage.window[0]);stage.visit(B[barAt(t+.01)][4],900,9)}bendRow('fbend');stage.need();cap();break
  case 'fwag':{asW=!asW;showBends();const t=B[Math.min(...[...bends.values()].map(b=>b.n[0]))-1][4];told=asW?'As Wagner wrote it.':'Your version.';bendRow('fwag');if(!on){const [a,b]=stage.window,near=[...bends.values()].map(b=>B[b.n[0]-1][4]).filter(x=>x>=a-6&&x<b);seek(near.length?Math.min(...near):t);start()}stage.need();cap();break}
  case 'fback':for(const b of bends.values()){setBend(b.l,b.n,0);b.n.acc=null}bends.clear();asW=false;ver++;told='Every note is Wagner’s again.';bendRow('fbend');stage.need();cap();break
  case 'fwhole':stage.whole(1400);break
  case 'fpage':{const [a,b]=stage.window,n=Math.max(1,Math.floor((barAt(b)-barAt(a))*.7));seek(B[Math.max(0,Math.min(B.length-1,barAt(pos)+i*(n>40?8:n)))][4]);break}
  case 'fslow':live(()=>slow=!slow);break
  case 'fmix':(piano?again:live)(()=>mix=i);break
  case 'fpiano':again(()=>piano=!piano);break
  case 'fone':live(()=>one=i);regroup();break
  case 'fsec':live(()=>{one=0;auto=false;if(arg==='all')sel=new Set();else if(sel.has(arg))sel.delete(arg);else sel.add(arg);if(!sel.size)mix=0;front=[];told=''});regroup();break
  case 'fnext':{const t=nextIn();let q=t;if(q===null){q=Infinity;for(const id of lines()){const l=byId[id];let end=pos;for(const n of l.s)if(n.at>end+1.9){q=Math.min(q,n.at);break}else if(n.at+n[8]>end)end=n.at+n[8]}}if(q<T)seek(B[barAt(q)][4]);break}
  default:return false}
 return true
}
const core={SCORE,B,LN,T,byId,col,barAt,first,voices,paint,pluck,credit,start,stop,seek,title,meaning,NAMES,get pos(){return pos},set pos(t){pos=Math.max(0,Math.min(T-.01,t));sweepF()},get loading(){return loading},get rec(){return rec},get noRec(){return noRec},warm:recorded,get front(){return front},set front(ids){front=ids;balance();stage.need()},get piano(){return piano},set piano(v){piano=v;act_?.near(pos)},get sung(){return sung},set sung(v){if(sung!==v){sung=v;balance()}},get slow(){return slow},set slow(v){slow=v}}
const self={feed,core,html,after,act,open,stop,bendNote,draw:stage.resize,map,wire,stage,get on(){return on},toggle:()=>act('fplay')}
act_?.join(self);return self
}
const PIT_SEATS=[['timp','Timpani','t','timp'],['tp','Trumpets','b','tp1 tp2 tp3'],['tb','Trombones','b','tb1 tb2 tb3'],['tu','Tuba','b','tu'],
 ['hn','Horns','b','hn1 hn2 hn3 hn4'],['cl','Clarinets','w','cl1 cl2 cl3'],['bn','Bassoons','w','bn1 bn2 bn3'],['cbn','Contra','w','cbn'],
 ['fl','Flutes','w','fl1 fl2 fl3'],['ob','Oboes','w','ob1 ob2 ob3'],['eh','Eng. horn','w','eh'],
 ['vn1','Violins 1','s','vn1'],['vn2','Violins 2','s','vn2'],['va','Violas','s','va'],['vc','Cellos','s','vc'],['cb','Basses','s','cb']]
const PRELUDE_CFG={score:SCORE,engine:globalThis.SURFACE?null:Tape(PRELUDE_CLOCK,{piano:'tape/piano-'}),sections:PIT_SEATS,rows:[[0,4],[4,8],[8,11],[11,16]],about:ABOUT.prelude,places:[[1,'Opening tune'],[20,'In C minor'],[39,'Grail'],[44,'Faith'],[78,'Tune in pieces']],start:['vn1','vc']},PRELUDE=globalThis.SURFACE?null:makeScore(PRELUDE_CFG)
let FULL=PRELUDE
/** The uncovering of the Grail, Act I, bars 1 to 70. Made when first opened. The page shows whoever is singing. */
const GLOW=[[0.0,'#efe6ee'],[0.178,'#e8e2ee'],[0.211,'#f0dfe0'],[0.219,'#f9d9b4'],[0.249,'#efb9a6'],[0.267,'#e6dbe8'],[0.296,'#dfd9ea'],[0.333,'#f3ead2'],[0.519,'#f6ecd4'],[0.652,'#f3dcc6'],[0.77,'#f1cfae'],[0.905,'#efc9ac'],[0.925,'#e4dcea'],[1,'#dcd6ea']]
const GRAIL_CFG={score:GRAIL,
 sections:[['alto','Altos','v','alto'],['ten1','Tenors','v','ten1'],['tit','Titurel','v','tit'],['boyS','Boy sopranos','v','boyS kS'],['boyA','Boy altos','v','boyA kA'],['boyU','All the boys','v','boyU'],['youth','Youths','v','youth jT'],['kn1','Knights 1','v','rit1T rit1B'],['kn2','Knights 2','v','rit2T rit2B'],['kT','Knight tenors','v','rT1 rT2'],['kB','Knight basses','v','rB1 rB2 rB3'],['piano','Piano','t','pianoR pianoL']],rows:[[0,3],[3,7],[7,11],[11,12]],about:ABOUT.grail,
 head:['The Grail is uncovered','Act I. Hidden voices sing the tune that opened the prelude, the Grail lights up, and Titurel sings. The bread and wine are shared, and the knights sing.'],
 parts:[{from:1,tab:'Altos, tenors',show:['alto','ten1','piano'],title:'Altos, tenors and piano',text:0},{from:7,show:['piano'],title:'The orchestra alone, on piano'},{from:20,tab:'The boys',show:['boyS','boyA','piano'],title:'The boys and piano',text:1},{from:26,to:30,tab:'The light',show:['piano'],title:'The orchestra alone, on piano'},{from:36,tab:'Titurel',show:['tit','piano'],title:'Titurel and piano',text:2},{from:41,tab:'Daylight',show:['piano'],title:'The orchestra alone, on piano'},{from:54,tab:'Bread and wine',show:['boyU','piano'],title:'The boys and piano',text:3},{from:71,tab:'The youths',show:['youth','piano'],title:'The youths and piano',text:4},{from:88,tab:'The knights',show:['kn1','piano'],title:'Half of the knights and piano',text:5},{from:105,show:['kn1','kn2','piano'],title:'All the knights and piano',text:6},{from:124,tab:'All together',show:['boyS','boyA','youth','kT','kB','piano'],title:'Knights, youths, boys and piano',text:8,also:[7,9,10,11]}],
 stage:{engraving:'engraving-grail.json',left:1773,wide:198571,wash:GLOW},wash:GLOW,all:'Voices and piano',places:[[1,'Altos, tenors'],[20,'Boys'],[30,'Light'],[36,'Titurel'],[54,'Bread and wine'],[71,'Youths'],[89,'Knights'],[124,'All together']],
 kind:{alto:'women',ten1:'men',boyS:'boys',boyA:'boys',tit:'solo',boyU:'boys',youth:'women',rit1T:'men',rit1B:'bass',rit2T:'men',rit2B:'bass',kS:'boys',kA:'boys',jT:'men',rT1:'men',rT2:'men',rB1:'bass',rB2:'bass',rB3:'bass'},sound:{youth:['choir',0,0.96],rit1T:['choir',-.4,0.72],rit1B:['choir',-.25,0.72],rit2T:['choir',.4,0.72],rit2B:['choir',.25,0.72],kS:['choir',0,0.76],kA:['choir',.15,0.60],jT:['choir',-.15,0.60],rT1:['choir',-.35,0.60],rT2:['choir',.35,0.60],rB1:['choir',-.25,0.60],rB2:['choir',.25,0.60],rB3:['choir',0,0.60],alto:['choir',-.3,0.96],ten1:['choir',.3,0.96],boyS:['choir',-.3,0.96],boyA:['choir',.3,0.96],tit:['choir',0,0.96],boyU:['choir',0,0.96],pianoR:['piano',.1,.2],pianoL:['piano',-.1,.2]},
 credit:'The singers are a computer stand-in that sings vowels, not words. The orchestra is played here from the 1882 piano arrangement by Joseph Rubinstein. Piano: Salamander Grand by Alexander Holm, <a href="https://creativecommons.org/licenses/by/3.0/" target="_blank" rel="noopener">CC BY 3.0</a>. Notes engraved with Verovio.'}
let SUNG=null;const sungScore=()=>SUNG??=makeScore(GRAIL_CFG)

/** The Flower Maidens' waltz, Act II, 24 bars, under a drawn garden that moves with it (garden.js). */
const WALTZ_CFG={score:GARDEN,alone:true,scene:Garden,
 sections:[['f1','Flower 1','s','f1'],['f2','Flower 2','b','f2'],['f3','Flower 3','w','f3'],['c1','Chorus, high','v','c1'],['c2','Chorus, middle','v','c2'],['c3','Chorus, low','v','c3'],['piano','Piano','t','pianoR pianoL']],rows:[[0,3],[3,6],[6,7]],
 head:['Klingsor’s garden','Act II. The Flower Maidens try to charm Parsifal with a waltz. Each one opens while she sings. Tap one to bring her voice forward.'],
 parts:[{from:1,show:['f1','f2','f3','c1','piano'],title:'Flower Maidens and piano',text:0}],
 stage:{engraving:'engraving-garden.json',left:1041,wide:13818,wash:[[0,'#fae3c0'],[.5,'#f6cdb4'],[1,'#efb9b0']]},wash:[[0,'#fae3c0'],[.5,'#f6cdb4'],[1,'#efb9b0']],all:'All the voices and piano',
 kind:{f1:'women',f2:'women',f3:'women',c1:'women',c2:'women',c3:'women'},sound:{f1:['choir',-.45,1.04],f2:['choir',.45,1.04],f3:['choir',0,1.04],c1:['choir',-.25,0.60],c2:['choir',.25,0.60],c3:['choir',0,0.60],pianoR:['piano',.1,.2],pianoL:['piano',-.1,.2]},
 credit:'These are 24 bars of the waltz, entered by hand from the 1882 vocal score. The speed is our choice: the score says only “Leicht bewegt”, lightly moving. The end of the garden is drawn without its music, which is not in the app yet. The singers are a computer stand-in that sings vowels, not words. The orchestra is played here from the piano arrangement by Joseph Rubinstein. Piano: Salamander Grand by Alexander Holm, <a href="https://creativecommons.org/licenses/by/3.0/" target="_blank" rel="noopener">CC BY 3.0</a>. Notes engraved with Verovio.'}
let WALTZ=null;const gardenScore=()=>WALTZ??=makeScore(WALTZ_CFG)
