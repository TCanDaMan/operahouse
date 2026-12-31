/* Chords and theory, for those who want them: a lane between the bar numbers and the first staff with the key and the name of every chord, and a card for each chord.
   Data: chords-data.js (prototypes/theory). The prelude and the scenes in CHORDS.scenes were read by hand and have keys, numerals and texts; everything else was named by computer and has names only.
   surface.js calls: Chords.height (room for the lane), draw (every frame), tap (true when a tap was for the lane), says (what the panel tells), has, on, set. */
const Chords=(()=>{
const LET='CDEFGAB',STEP=[0,2,4,5,7,9,11],pc=n=>(STEP[LET.indexOf(n[0])]+[...n.slice(1)].reduce((s,c)=>s+(c==='#'?1:-1),0)+24)%12
const KIND={'':[[0,0],[2,4],[4,7]],m:[[0,0],[2,3],[4,7]],7:[[0,0],[2,4],[4,7],[6,10]],m7:[[0,0],[2,3],[4,7],[6,10]],maj7:[[0,0],[2,4],[4,7],[6,11]],h7:[[0,0],[2,3],[4,6],[6,10]],o7:[[0,0],[2,3],[4,6],[6,9]],o:[[0,0],[2,3],[4,6]],'+':[[0,0],[2,4],[4,8]],'7sus4':[[0,0],[3,5],[4,7],[6,10]]}
const LONG={'':'major chord',m:'minor chord',7:'seventh chord, with a major third',m7:'minor seventh chord',maj7:'major seventh chord',h7:'half-diminished chord',o7:'diminished seventh',o:'diminished chord','+':'augmented chord','7sus4':'seventh chord with a suspension'}
const up=(r,l,h)=>{const a=LET[(LET.indexOf(r[0])+l)%7],d=(pc(r)+h-pc(a)+18)%12-6;return a+(d>0?'#':'b').repeat(Math.abs(d))}
const read=s=>{const m=s.match(/^([A-G](?:##|#|bb|b)?)(maj7|m7|m|h7|o7|o|\+|7sus4|7|)(?:\/([A-G](?:##|#|bb|b)?))?$/);return{r:m[1],k:m[2],b:m[3]||m[1],n:KIND[m[2]].map(x=>up(m[1],...x))}}
const sign=s=>s.replace(/##/g,'𝄪').replace(/#/g,'♯').replace(/b/g,'♭'),word=n=>n[0]+({'':'','#':'-sharp',b:'-flat','##':' double sharp',bb:' double flat'}[n.slice(1)])
const show=s=>{const c=read(s);return sign(c.r)+c.k.replace('h7','ø7').replace('o7','°7').replace(/^o$/,'°')+(c.b!==c.r?'/'+sign(c.b):'')}
const roman=r=>r.replace('~','').replace(/^#/,'♯').replace(/\/b/,'/♭').replace(/^b/,'♭').replace('h7','ø7').replace('o7','°7').replace(/o$/,'°')
const keyName=k=>k==='-'?'No settled key':word(k[0].toUpperCase()+k.slice(1))+(/[a-g]/.test(k[0])?' minor':' major')
/* ---------- what a chord does in its key, from its numeral */
const JOB={I:'The home chord.',i:'The home chord.',ii:'It usually leads on to the dominant.',iii:'It shares two notes with the home chord.',IV:'The subdominant: a step away from home, with less pull than the dominant.',iv:'The subdominant: a step away from home, with less pull than the dominant.',V:'The dominant: it pulls toward the home chord.',v:'The chord on the fifth note, in its minor form. It pulls home less than the major one.',vi:'It shares two notes with the home chord and can stand in its place.',VI:'It shares two notes with the home chord and can stand in its place.',vii:'It pulls toward the home chord, as the dominant does.','#iii':'A minor chord from outside the key, two whole steps above the home note.',bVII:'A major chord from outside the key, a whole step below the home note.',bII:'A major chord from outside the key, a half step above the home note.'}
const DEG={i:[0,0],ii:[1,2],iii:[2,4],iv:[3,5],v:[4,7],vi:[5,9],vii:[6,11]},FLAT={i:[0,0],ii:[1,2],iii:[2,3],iv:[3,5],v:[4,7],vi:[5,8],vii:[6,10]}
function job(r,key,c){
 const [a,to]=r.replace('~','').split('/'),b=a.replace(/(6|7)$/,'').replace(/[ho+]$/,''),out=[]
 if(to&&to!=='4'){const minor=/^[iv]+$/.test(to),home=up(key[0].toUpperCase()+key.slice(1),...(/[a-g]/.test(key[0])?FLAT:DEG)[to.toLowerCase()]),n=word(home)+(minor?' minor':' major');out.push(/^V|^vii/.test(a)?`It pulls toward ${n}, for a moment as if that were home.`:`It belongs to ${n} rather than to ${keyName(key)}.`)}
 else if(r==='i6/4'||r==='I6/4')out.push('The home chord with its fifth note in the bass. It is not at rest yet.')
 else if(b==='bVII'&&/[a-g]/.test(key[0]))out.push('A major chord a whole step below the home note.')
 else out.push(a==='io'?'The home chord with its fifth lowered, so that it cannot rest.':JOB[b]||'')
 if(c.b!==c.r&&!/6\/4/.test(r))out.push(`${word(c.b)} is in the bass.`)
 if(r.endsWith('~'))out.push('Here it is only passed through.');return out.join(' ')
}
/* ---------- the chords of one piece, with the time of each */
let owner=null,L=null,cache={}
function list(){
 if(!P?.s)return null;const id=P.id;if(id in cache)return cache[id];const B=P.s.core.B,at=(b,t)=>B[b-1][4]+t-1,out=[]
 // the parts read by hand: bars a to z of this piece
 const parts=[...(id==='prelude'?[{a:1,z:B.length,...CHORDS.hand}]:id==='act1'?[{a:1,z:110,...CHORDS.hand}]:[]),...(CHORDS.scenes?.[id]||[])],T=P.s.core.T
 if(!parts.length&&!CHORDS.auto[id])return cache[id]=null
 const keys=[],says=[];for(const H of parts){const ks=H.keys.filter(k=>k[0]<=H.z);for(const [b,t,c,r,say] of H.chords)if(b<=H.z)out.push({at:at(b,t),b,t,c,r,say,hand:true,key:ks.findLast(k=>k[0]<b||k[0]===b&&k[1]<=t)?.[2]})
  keys.push(...ks.map(([b,t,k])=>({at:at(b,t),k,b})));const S=H.says.filter(p=>p[0]<=H.z);says.push(...S.map((p,i)=>[...p,(S[i+1]?.[0]??H.z+1)-1]))}
 if(id!=='prelude')for(const w of CHORDS.auto[id].split(' ')){const [b,t,c]=w.split(':');out.push({at:at(+b,+t),b:+b,t:+t,c})}
 out.sort((a,b)=>a.at-b.at);out.forEach((c,i)=>{c.i=i;c.end=out[i+1]?.at??T;c.x=/^[-.]$/.test(c.c)?null:read(c.c);if(c.x)c.s=show(c.c)})
 // between the parts read by hand the names come from the computer: a band without a key
 const zone=[...keys];if(id!=='prelude'){let e=0;for(const H of [...parts,{a:B.length+1}]){const from=e?(B[e]?.[4]??T):0,to=B[H.a-1]?.[4]??T;if(to-from>.01){zone.push({at:e===110?at(114,1):from,k:null})}e=H.z}}
 zone.sort((a,b)=>a.at-b.at);zone.forEach((z,i)=>z.end=zone[i+1]?.at??T);return cache[id]={all:out,zone,says}
}
const find=t=>{const a=L.all;let i=0,j=a.length;while(i<j){const m=i+j>>1;a[m].at<=t+1e-4?i=m+1:j=m}return a[i-1]}
/* ---------- the lane */
let on=mem.get('chords')==='1',boxes=[],seen='',cv=null,W=0,lane=0
const has=()=>!!(L=list()),live=()=>on&&has(),H_=()=>phone()?50:58,height=()=>live()?H_():0
// one tint for each key: near on the circle of fifths, near in colour
const FIFTH=k=>{const n=k[0].toUpperCase()+k.slice(1);let f='FCGDAEB'.indexOf(n[0])-1+[...n.slice(1)].reduce((s,c)=>s+(c==='#'?7:-7),0);return/[a-g]/.test(k[0])?f-3:f},tint=k=>k&&k!=='-'?`hsl(${((FIFTH(k)+7)*30+20)%360} ${/[a-g]/.test(k[0])?30:52}% ${/[a-g]/.test(k[0])?80:86}%)`:'#182e2b0f'
const SERIF='Baskerville,"Times New Roman",serif',SANS='"Helvetica Neue",Arial,sans-serif'
function draw(v){
 cv??=$('chords');if(!live()||P.scene){if(!cv.hidden){cv.hidden=true;boxes=[];seen='';$('music').style.setProperty('--lane','0px')};return}
 const h=H_(),g=inner,w=g.W,q=Math.min(2,devicePixelRatio||1),K=P.s.core,now=find(K.pos),PL=v.a>.5?v.PL:0,key=[P.id,v.ox,v.k,v.a,v.R,w,PL,now?.i,h].join();if(key===seen&&!cv.hidden)return;seen=key;cv.hidden=false;lane=v.R
 if(cv.width!==Math.round(w*q)||cv.height!==Math.round(h*q)){cv.width=Math.round(w*q);cv.height=Math.round(h*q);cv.style.width=w+'px';cv.style.height=h+'px'}cv.style.top=v.R+'px';$('music').style.setProperty('--lane',h+'px')
 const c=cv.getContext('2d'),X=t=>v.ox+v.ux(t)*v.k,small=phone();c.setTransform(q,0,0,q,0,0);c.clearRect(0,0,w,h);c.fillStyle='#fbf8f0';c.fillRect(0,0,w,h);c.textBaseline='alphabetic';boxes=[]
 c.save();c.beginPath();c.rect(PL,0,w,h);c.clip()
 // the keys: a band as long as each lasts, its name staying in sight
 c.font=`600 ${small?12:13}px ${SANS}`;for(const z of L.zone){const a=Math.max(PL,X(z.at)),b=Math.min(w,X(z.end));if(b<=a)continue;c.fillStyle=tint(z.k);c.fillRect(a,0,b-a-1,19);const t=z.k?keyName(z.k):'Chord names by computer, not checked',s=z.k==='-'?'No key':z.k?sign(z.k[0].toUpperCase()+z.k.slice(1))+(/[a-g]/.test(z.k[0])?' minor':''):'By computer',W_=c.measureText(t).width;c.fillStyle='#182e2b';if(b-a>W_+14)c.fillText(t,a+7,14);else if(b-a>c.measureText(s).width+8)c.fillText(s,a+4,14)}
 // the chords: where names would run into each other, the longer lasting ones stay. The one that sounds is always there
 const f=small?18:21,t0=g.timeAt(PL-40),t1=g.timeAt(w+20),vis=[];let i=Math.max(0,(find(t0)?.i??0));for(;i<L.all.length&&L.all[i].at<t1;i++)if(L.all[i].x)vis.push(L.all[i])
 c.font=`${f}px ${SERIF}`;const taken=[],y=small?35:39,fits=(a,b)=>taken.every(([p,q])=>b<p||a>q),rank=o=>(o===now?1e6:0)+(o.r?.endsWith('~')?-1e3:0)+(o.end-o.at)
 for(const o of [...vis].sort((a,b)=>rank(b)-rank(a)||a.at-b.at)){
  const m=c.measureText(o.s).width,x0=X(o.at),stay=o===now||x0<PL,x=stay?Math.max(PL+8,Math.min(x0,X(o.end)-m-6)):x0+2;if(x0<PL&&X(o.end)-m-6<PL+8&&o!==now)continue
  if(!fits(x-5,x+m+7)){c.fillStyle='#182e2b50';c.fillRect(x0,21,1.5,5);continue}
  taken.push([x-5,x+m+7]);boxes.push([x-6,x+m+8,o]);if(o===now){c.fillStyle='#be3b21';c.beginPath();c.roundRect(x-6,21,m+12,o.r?h-22:y-13,7);c.fill()}
  c.fillStyle=o===now?'#fffaf0':o.r?.endsWith('~')?'#5d6a64':'#182e2b';c.fillText(o.s,x,y);if(o.r){c.font=`${small?11.5:13}px ${SANS}`;c.fillStyle=o===now?'#fffaf0':'#4c5a54';c.fillText(roman(o.r),x+.5,h-(small?4:5));c.font=`${f}px ${SERIF}`}
 }
 c.restore();if(PL>110){c.fillStyle='#4c5a54';c.font=`600 14px ${SANS}`;c.fillText('Key',14,14);c.fillText('Chord',14,y-1)}
 c.fillStyle='#182e2b1f';c.fillRect(0,h-1,w,1)
 if(card!==null&&P.s.on&&card>=0&&now&&now.i!==card&&now.x)shut_()
}
/* ---------- the card of one chord */
let card=null
const keysOf=c=>{ // two octaves of a piano from the lowest note of the chord, each name on its key
 const low=pc(c.b),on=new Map(),put=(n,m)=>on.set(m,n);put(c.b,low);for(const n of c.n){let m=pc(n);while(m<=low)m+=12;if(n!==c.b)put(n,m)}
 const hi=Math.max(...on.keys()),a=low>4?5:0,z=Math.max(a+16,hi+1),white=[],black=[];for(let m=a;m<=z||[1,3,6,8,10].includes((m-1)%12);m++){if([1,3,6,8,10].includes(m%12))black.push([m,white.length]);else white.push(m)}
 const u=26,W=white.length*u,lab=(n,x,y,f)=>`<text x="${x}" y="${y}" text-anchor="middle" font-size="${n.length>2?9:12}" font-weight="600" fill="${f}">${sign(n)}</text>`
 return{midi:[...on.keys()],svg:`<svg class="kb" viewBox="0 0 ${W} 84" role="img" aria-label="${[...on.values()].map(word).join(', ')}">${white.map((m,i)=>`<rect x="${i*u+.5}" y=".5" width="${u-1}" height="83" rx="3" fill="${on.has(m)?'#be3b21':'#fffdf6'}" stroke="#182e2b55"/>${on.has(m)?lab(on.get(m),i*u+u/2,74,'#fffaf0'):''}`).join('')}${black.map(([m,i])=>`<rect x="${i*u-8.5}" y="0" width="17" height="52" rx="2.5" fill="${on.has(m)?'#be3b21':'#182e2b'}"${on.has(m)?' stroke="#fffdf6" stroke-width="1.5"':''}/>${on.has(m)?lab(on.get(m),i*u,45,'#fffaf0'):''}`).join('')}</svg>`}
}
function strike(o){
 const K=P.s.core,m=keysOf(o.x).midi,b=m[0]+(m[0]<4?48:36),all=[b,...m.map(x=>x+(m[0]<4?60:48))];if(P.s.on||K.loading)P.s.stop()
 const p=K.warm();p.then(async r=>{r.ctx.resume();await(r.pianoIn?r.pianoIn():r.orch.load(['piano']));const out=r.keys??=r.orch.bus({gain:1,reverb:.16}),t=r.ctx.currentTime+.03;[...new Set(all)].forEach((midi,i)=>r.orch.note({instrument:'piano',midi,at:t+i*.012,duration:2.4,velocity:i?.5:.6,out}))}).catch(()=>hint('The piano did not load. Check the connection, then try again.',4000))
}
const near=(o,d)=>{let i=o.i+d;while(L.all[i]&&!L.all[i].x)i+=d;return L.all[i]}
function open(o,x){
 const el=$('chord'),c=o.x,k=keysOf(c),no=P.act?P.act.num(o.b-1):o.b;shutCard();card=o.i;el.o=o
 const step=(d,t,n)=>{const p=near(o,d);return`<button class="round" data-step="${d}" aria-label="${t}"${p?'':' disabled'}>${n}</button>`}
 el.innerHTML=`<div class="ch"><h3>${o.s}</h3><p>${word(c.r)} ${LONG[c.k]}<small>${no?`Bar ${no}, `:''}beat ${Math.floor(o.t)}</small></p>${step(-1,'The chord before',BACK)}${step(1,'The next chord',NEXT)}</div>${k.svg}`
 +(o.r?`<p class="job"><b>${roman(o.r)}</b><span><strong>${keyName(o.key)}</strong> ${job(o.r,o.key,c)}</span></p>`:'')+(o.say?`<p class="why">${o.say}</p>`:'')
 +`<div class="ga"><button class="pill hot" data-strike>${PLAY}Hear the chord</button><button class="pill" data-from>${PLAY}Play from here</button></div><p class="fine">${o.hand?'Read by hand from the full score. A chord can have more than one fair name.':'Named by computer from the notes and not checked. Where we have read the chords ourselves, it agrees most of the time, not always.'}</p>`
 gloss(el);el.hidden=false;const w=el.offsetWidth,g=inner;g.view();const px=x??g.xAt(o.at);el.style.left=Math.max(12,Math.min(innerWidth-w-12,px-w/2))+'px';el.style.top=Math.min(lane+H_()+8,innerHeight-el.offsetHeight-12)+'px';seen='';inner.need()
}
function passage(p,x){ // what is said about these bars, over the music: while words are sung the panel shows the words
 const el=$('chord'),no=b=>P.act?P.act.num(b-1):b;shutCard();card=-1;el.o=null;el.innerHTML=`<div class="ch"><h4>${p[1]}<small>Bars ${no(p[0])} to ${no(p[3])}</small></h4></div><p class="say">${p[2]}</p>`
 gloss(el);el.hidden=false;const w=el.offsetWidth;el.style.left=Math.max(12,Math.min(innerWidth-w-12,x-w/2))+'px';el.style.top=Math.min(lane+H_()+8,innerHeight-el.offsetHeight-12)+'px'
}
function shut_(){card=null;const el=$('chord');if(el)el.hidden=true}
function go(o){const K=P.s.core;if(P.s.on||K.loading)P.s.stop();K.pos=o.at+.001;regroup();P.act?.ready(K.pos).then(()=>P.s.stage.need()).catch(lost);inner.need();open(o,innerWidth*.38);strike(o)}
function tap([x,y]){
 if(!live()||cv.hidden)return false;if(card!==null)shut_();if(y<lane||y>lane+H_())return false
 if(y<lane+20){inner.view();const p=says(P.s.core.barAt(inner.timeAt(x))+P.s.core.first);if(p){passage(p,x);return true}}
 const hit=boxes.find(b=>x>=b[0]&&x<=b[1]);let o=hit?.[2];if(!o){inner.view();o=find(inner.timeAt(x));if(!o?.x){hint(o?.c==='.'?'Nothing sounds here.':'There is no full chord to name here.',2600);return true}}
 if(P.s.on||P.s.core.loading)P.s.stop();open(o,x);learned('chord');return true
}
function set(v){on=v;mem.set('chords',v?'1':'0');shut_();seen='';lastSaid='';if(v&&P?.s){P.s.core.warm().catch(()=>{});if(has())hint('Tap a chord or a key to read about it.',4200)};if(P?.s){P.s.stage.arrange();if(!wide)P.s.stage.focus(P.s.core.pos,350);else P.s.stage.need()}tools();say();if(open_)extra()}
// what is said about the harmony of this passage: [first bar, title, text, last bar]
function says(bar){return live()&&L.says.findLast(p=>p[0]<=bar&&bar<=p[3])||null}
function hands(){
 const el=$('chord');el.onclick=e=>{if(e.target.closest('.g'))return;const b=e.target.closest('button');if(!b)return;const o=el.o;if(b.dataset.step)go(near(o,+b.dataset.step));else if('strike'in b.dataset)strike(o);else if('from'in b.dataset){shut_();P.s.core.pos=o.at+.001;regroup();if(wide)dive(0);go_()}}
 document.addEventListener('pointerdown',e=>{if(card!==null&&!e.target.closest('#chord,#gloss,#cv'))shut_()},true)
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&card!==null&&$('gloss').hidden){e.stopPropagation();shut_()}},true)
}
return{height,draw,tap,says,has,set,hands,shut:shut_,get on(){return on},list:()=>list(),show,job,read}
})()
