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
let footH=202,P=null,pieces=[],open_=false,near_=null,lit=[],inner=null,drag=false,auto=true,lastSaid='',raf_=0

/* ---------- which players are on the page: whoever is playing around now, or everyone when far away */
let wide=true,shownKey=''
const short=()=>P.s.core.T<90||!!P.act
const setWide=v=>{if(wide===v)return;wide=v;setTimeout(bits)}
const pinched=()=>{const lo=inner.least(),sp=inner.cam.sp;if(wide?sp>lo*(short()?1.15:2.4):sp<lo*(short()?1.02:1.5))setWide(!wide);if(sp<=lo*1.05)auto=true}
function around(){
 const k=P.s.core
 // a player kept in front has the page alone, at reading size
 if(!wide&&!every&&pins.size)return near_=k.LN.filter(l=>pins.has(l.id)||k.front.includes(l.id)).map(l=>l.id)
 if(wide)return near_=k.LN.map(l=>l.id)
 if(every)return near_=cast()
 // whoever plays in these four bars or the next one. The page changes only where four new bars begin, and someone who has stopped stays for four bars more
 const b=k.barAt(k.pos)&~3,a=k.B[b][4],z=k.B[Math.min(k.B.length-1,b+(phone()?4:5))][4]+.01,was=new Set(near_||[]),keep=k.B[Math.max(0,b-4)][4]
 const on=k.LN.filter(l=>l.s.some(n=>n.at<z&&n.at+n[8]>(was.has(l.id)?keep:a))||k.front.includes(l.id)).map(l=>l.id);return near_=on.length?on:near_||k.LN.slice(0,2).map(l=>l.id)
}
// two ways to see the players: all of the scene, each in one fixed place, or only those playing now
let every=mem.get('players')!=='now',castOf='',cast_=[]
const steady_=()=>every&&!wide&&!!P?.s
function cast(){
 const K=P.s.core;if(!P.act)return K.LN.map(l=>l.id);const s=P.act.scenes[P.act.sceneAt(K.pos)],key=P.id+s.a+K.piano;if(key===castOf)return cast_;castOf=key
 const keys=id=>/^(piano|bells$)/.test(id),who=new Set(s.who.filter(id=>P.act.sings.has(id)||(K.piano?keys(id):playedBy(s)!=='Orchestra'||!keys(id))));return cast_=K.LN.filter(l=>who.has(l.id)).map(l=>l.id)
}
// for the viewer: without a line, the bars in which everyone's place is fixed; with one, how much that player has to do there
// for those playing now, the bars around the moment they came together
let now_=[0,16]
const room=l=>{const K=P?.s?.core,s=K&&P.act?.scenes[P.act.sceneAt(K.pos)];return l?(s?.over[l.id]?.length||0):!every&&!wide&&K?now_:s?[s.a-1,s.z]:[0,K?K.B.length:1e9]}
function setEvery(v){every=v;mem.set('players',v?'all':'now');auto=true;near_=null;shownKey='';if(wide&&P.s.core.T>90&&!P.act)dive(0);regroup();P.s.stage.focus(P.s.core.pos);tools()}
let wheel=+(mem.get('wheel')||0)
const LOUDNESS=[1,.45,0];let sung=+(mem.get('sung')||0)
function setSung(i){sung=i;mem.set('sung',i);P.s.core.sung=LOUDNESS[i];tools()}
const hasSingers=()=>P.act?P.act.scenes[Math.max(0,sceneNow)].who.some(id=>P.act.sings.has(id)):P.s.core.voices.size>0
const group=(k,names,at,label)=>`<div role="group"${label?` aria-label="${label}"`:''}>${names.map((n,i)=>`<button data-set="${k}:${i}" aria-pressed="${i===at}">${n}</button>`).join('')}</div>`
const pickPlayers=()=>group('every',['All players','Playing now'],+!every,'Which players to show'),pickSingers=()=>group('sung',['Singers','Softer','Off'],sung,'How loud the singers are')
function tools(){const t=$('tools'),chords=Chords.has()?`<div><button data-set="chords:${+!Chords.on}" aria-pressed="${Chords.on}">Chords</button></div>`:'',w=P.name+every+sung+hasSingers()+phone()+chords;if(t.w===w)return;t.w=w;t.innerHTML=phone()?`<button class="pillb" data-set="every:${+every}" aria-label="${every?'All players are shown. Show only those playing now':'Only those playing now are shown. Show all players'}">${every?'All':'Now'}</button>`:chords+pickPlayers()+(hasSingers()?pickSingers():'');if(open_)extra()}
// players who sound outside the part of the page on show
let awayT=0
function away(){
 const now=performance.now();if(now-awayT<350)return;awayT=now;const g=inner,K=P.s.core,lo=[],hi=[];if(g&&steady_()&&P.s.stage.tall&&P.s.on){const R=g.rows(),y0=$('top').offsetTop+30,y1=g.H-foot()-56;K.LN.forEach((l,i)=>{if(!R[i].tv)return;const n=l.s.findLast(n=>n.at<=K.pos+4);if(!n||n.at+n[8]<K.pos-2)return;const y=g.v.oy+(R[i].y+2)*g.v.sp;if(y<y0)lo.push(l);else if(y>y1)hi.push(l)})}
 for(const [id,a,t] of [['above',lo.reverse(),'Above: '],['below',hi,'Below: ']]){const b=$(id),w=a.length?t+a.slice(0,phone()?1:2).map(l=>l.name).join(', ')+(a.length>(phone()?1:2)?` and ${a.length-(phone()?1:2)} more`:''):'';if(b.w!==w){b.w=w;if(w)b.textContent=w;b.classList.toggle('on',!!w);b.tabIndex=w?0:-1}b.go=a[0]&&K.LN.indexOf(a[0])}
}
function scrollTo_(b){const g=inner;if(b.go===undefined)return;g.view();const up=b.id==='above',L=g.H-foot()-56,r=g.rows()[b.go];P.s.stage.go({t:P.s.core.pos,sx:g.cam.sx,sp:g.cam.sp,ry:up?r.ty+6:r.ty-4,sy:up?L:82+Chords.height()},600)}
function regroup(){if(lit.length&&near_&&lit.every(l=>near_.includes(l)))return;const old=shownKey;around();shownKey=near_.join()+(wide?'w':'w'+(P.act?P.act.sceneAt(P.s.core.pos):''));if(old!==shownKey){const b=P.s.core.barAt(P.s.core.pos)&~3;now_=[Math.max(0,b-4),Math.min(P.s.core.B.length,b+13)];P.s.stage.arrange();if(steady_()&&old&&old.split('w')[0]!==near_.join())P.s.stage.focus(P.s.core.pos)}}

/* ---------- the pieces. Nothing here is about opera only: a symphony has notes, passages and a clock too */
const own=(cfg,x)=>({...cfg,...x.more,parts:null,places:x.places??cfg.places,show:()=>near_||cfg.score.lines.map(l=>l.id),tell:()=>P&&bits(),engine:x.engine,scene:null,credit:x.credit??cfg.credit,
 stage:{...cfg.stage,...x.stage,anchor:w=>w*(phone()?.36:.38),ruler:()=>P?.scene?0:topH,short:shortName,head:()=>(P?.scene?0:topH+Chords.height())+(wide?30:34),pad:()=>foot()+56,light:.34,hands,steady:steady_,room,near:()=>!wide&&!!P?.s},
 state:{auto:()=>auto&&!wide&&!drag,drawn:frame_}})
// one act as a single piece: its scenes, who sings in it, and what is said about it
const SOLO=/^(gur|kun|amf|pars|tit|kli|alt|rit\d|kn\d)$/
const actKind=l=>/^(gur|amf|tit|pars|kli|rit\d|kn[34])$/.test(l)?'solo':/^(kun|kn[12]|knSA|alt)$/.test(l)?'women':/^(boy|ks|kalt|kS|kA)/.test(l)?'boys':/B\d?$|^rit\dB|^b\d/.test(l)?'bass':/ten|T\d?$|^kna|^t\d/.test(l)?'men':'women'
const HAND='Instruments play the sung lines: cellos for the low voices, violas for Parsifal and the tenors, a clarinet for Kundry and the other women, a flute for the boys. The bells are played on the piano. All notes and words were entered by hand from the 1882 vocal score, and the speeds are ours. Piano: Salamander Grand by Alexander Holm, <a href="https://creativecommons.org/licenses/by/3.0/" target="_blank" rel="noopener">CC BY 3.0</a>. '
// each voice is played by an instrument of its own range
const VOX=(id,kind)=>/^pars|ten|T\d?$|^t\d/.test(id)?'violas':{women:'clarinet',boys:'flute',men:'violas'}[kind]||'celli'
// tape: the recordings of the whole act, if there are any
function actPiece(D,tape){
 const A=Act(D,`${D.id}/${D.id}`),seats=[...[...PIT_SEATS,['hp','Harp','s','hp hp2'],['band','Stage band','b','stp stb1 stb2 drum']].map(([i,n,f,l])=>[i,n,f,({cl:l+' bcl',tb:l+' tb4',timp:l+' timp2'}[i]||l).split(' ').filter(x=>D.lines.some(q=>q.id===x)).join(' ')]).filter(g=>g[3]),...D.groups],col=id=>COL[seats.find(g=>g[3].split(' ').includes(id))[2]],missing=A.scenes.some(s=>!s.ok)
 const about=A.scenes.flatMap(s=>{const a=(s.about&&ABOUT[s.about]||[]).map(p=>s.about==='prelude'?p.map(runsOn):p.map(inAct(s.a-1))).filter(p=>p[0]<=s.z-s.a+1).map(p=>[p[0]+s.a-1,...p.slice(1)]);return a.length?a:s.moments.length?[...(s.moments[0][0]>s.a?[[s.a,s.name]]:[]),...s.moments.map(([b,t])=>[b,t])]:[[s.a,s.name]]})
 const sound=Object.fromEntries(D.lines.filter(l=>A.sings.has(l.id)).map(l=>[l.id,[VOX(l.id,actKind(l.id)),{gur:0,kun:.2,amf:-.15,pars:.1,tit:0,kli:-.1}[l.id]??(l.id.length*7+l.id.charCodeAt(l.id.length-1))%9/12-.33,SOLO.test(l.id)?1.15:/^kna/.test(l.id)?.6:actKind(l.id)==="boys"?.5:.75]]))
 const full=()=>A.scenes.flatMap(s=>D.orch.filter(([a,z])=>a<=s.z&&z>=s.a).map(([a,z])=>a<=s.a&&z>=s.z?s.name:`${s.name}, bars ${A.num(Math.max(a,s.a)-1)} to ${A.num(Math.min(z,s.z)-1)}`)).join(', and in ')
 const cfg=()=>own({score:A.score,act:A,sections:seats,rows:[],kind:Object.fromEntries(D.lines.map(l=>[l.id,actKind(l.id)])),sound:{...sound,pianoR:['piano',.1,.2],pianoL:['piano',-.1,.2],bells:['piano',.3,.5],bell1:['piano',.25,.5],bell2:['piano',.35,.5],bcl:['clarinet',-.05,.6],tb4:['trombone',.4,.55],timp2:['timpani',.1,.6],stp:['trumpet',-.1,.7],stb1:['trombone',0,.7],stb2:['trombone',.1,.7],drum:['snareRoll',0,.5],thunder:['thunder',.1,.8],hp:['harp',-.45,.7],hp2:['harp',-.35,.7]},wash:A.wash,all:'Everyone',paint:cv=>A.picture(cv,A.scenes,col),stage:{left:965,wide:D.x.at(-1),wash:A.wash}},{engine:A.engine(tape||[]),places:A.scenes.map(s=>[s.a,s.name]),
  stage:{fams:[['Single voices',[...A.sings].filter(l=>SOLO.test(l)).join(' ')],['Choirs',[...A.sings].filter(l=>!SOLO.test(l)).join(' ')],['Woodwinds','fl ob eh cl bcl bn cbn'],['Brass','hn tp tb tu stp stb'],['Timpani','timp drum thunder'],['Strings','vn1 vn2 va vc cb'],['Harp','hp hp2'],['Piano','pianoR pianoL bells bell']].filter(f=>f[1])},
  credit:(tape?'The orchestra is our own recording, made in Logic Pro with its own instruments, from notes entered by hand from the full score. When you slow down, hold a player or take one out, free sampled instruments play instead: ':'You hear the 1882 piano arrangement by Joseph Rubinstein, '+(D.orch?`except in ${full()}. There the full orchestra plays, from notes entered by hand from the full score, on free sampled instruments. `:'because the orchestra for this act is not in the app yet. '))+(tape||D.orch?(tape?'the':'The')+' oboe stands in for the English horn, the clarinet for the bass clarinet, and the bassoon for the contrabassoon. ':'')+HAND+(tape||D.orch?'Orchestra samples: Versilian Studios Chamber Orchestra 2. ':'')+'Notes engraved with Verovio.'+(missing?' Parts of this act are still being typed, so after the first missing part the bars are counted from 1 in each scene.':'')})
 return{id:D.id,name:D.name,sub:'Parsifal. '+(missing?`${A.scenes.filter(s=>s.ok).length} of ${A.scenes.length} parts ready`:'The whole act, scene by scene'),act:A,secs:A.secs(),col,about,all:{sections:seats},seats:{sections:seats,rows:[]},cfg}
}
// the prelude's own texts tell of its concert ending; in the act the music goes on instead
// texts written for one scene alone, told inside its act: bars count from the start of the act, and the orchestra is there
const inAct=o=>t=>typeof t!=='string'?t:t.replace(/( at )(\d{3})\b/g,(_,a,b)=>a+(+b+o)).replace(/\b(bars? )(\d+)(?:( to )(\d+))?/gi,(_,w,a,k,b)=>w+(+a+o)+(b?k+(+b+o):'')).replace('and the piano plays alone','and the orchestra plays alone').replace('In the opera, the orchestra','The orchestra').replace(/ Here you hear Joseph Rubinstein’s piano arrangement[^.]*\./g,'')
const runsOn=t=>typeof t!=='string'?t:t.replace(', and the violins finish the earlier climbing shape high up.','.').replace(/This version ends with a concert ending, whereas in the theatre the music runs on into Act I\./,'The music runs on into Act I.').replace(/ In 111 and 112 .*closes it\.$/,' The music runs on into Act I.')
let PIT_FULL // filled once full.js is here
const PIECES=()=>(PIT_FULL={sections:PIT_SEATS,rows:[[0,4],[4,8],[8,11],[11,16]]},[
 actPiece(ACT1,TAPES.act1),actPiece(ACT2,TAPES.act2),actPiece(ACT3,TAPES.act3),
 {id:'prelude',name:'Prelude',sub:'Parsifal. On its own, with its concert ending. Orchestra, 12 minutes',about:ABOUT.prelude,seats:PRELUDE_CFG,cfg:()=>own(PRELUDE_CFG,{engine:Tape(PRELUDE_CLOCK,{orchestra:'tape/orch7v-',piano:'tape/piano3v-'}),places:[[1,'Opening tune'],[20,'In C minor'],[39,'Grail'],[44,'Faith'],[78,'Tune in pieces']],
  credit:'The recording was made in Logic Pro with its own instruments, from notes entered by hand from the 1923 Philharmonia score. When you hold a line, or slow the music down, free sampled instruments play it: Versilian Studios Chamber Orchestra 2, with the oboe standing in for the English horn and the bassoon for the contrabassoon. The piano version is by Joseph Rubinstein, 1882. Its last bars, 111 to 116, are our own arrangement, because his goes on into the opera there. Piano: Salamander Grand by Alexander Holm, <a href="https://creativecommons.org/licenses/by/3.0/" target="_blank" rel="noopener">CC BY 3.0</a>. Notes engraved with Verovio.'})},
 {id:'garden',name:'Klingsor’s garden',sub:'Parsifal, Act II. Voices, piano and a drawn scene',scene:true,seats:WALTZ_CFG,cfg:()=>own({...WALTZ_CFG,sound:Object.fromEntries(Object.entries(WALTZ_CFG.sound).map(([k,v])=>[k,v[0]==='choir'?['clarinet',v[1],v[2]*.8]:v]))},{credit:WALTZ_CFG.credit.replace('The singers are a computer stand-in that sings vowels, not words.','A clarinet plays each sung line, from free samples: Versilian Studios Chamber Orchestra 2.')})}])

/* ---------- hands on the music */
// which way a drag goes: up and down is easy, sideways has to be meant, more so while the music plays (the native app uses the same numbers).
// Movement since the start, in points; '' is not decided yet. In the picture of the whole piece there is nothing to scroll.
const SURE={still:[14,2],playing:[28,3]}
function wayOf(dx,dy,playing,up=9,whole=false){
 const x=Math.abs(dx),y=Math.abs(dy);if(whole)return Math.hypot(x,y)<9?'':x>=y?'x':'y'
 const [far,times]=SURE[playing?'playing':'still'];return x>=far&&x>=times*y?'x':y>=up?'y':''
}
function hands(g,cv){
 inner=g;const F=new Map();let mode='',start=null,t0=0,timer=0,vel=0,lastX=0,lastT=0,was=false,spin=0,grab=null,way=null,far=false,struck='',on=false,moved=false
 const k=()=>P.s.core,xy=e=>{const r=cv.getBoundingClientRect();return[e.clientX-r.left,e.clientY-r.top]}
 const over=(x,y)=>{g.view();if(g.v.a>.85&&g.v.apart>.5){const l=g.rowAt(y);if(l&&Math.abs(g.noteY({3:60,y:80},g.rows()[k().LN.indexOf(l)])-y)<g.v.sp*9)return{l,n:g.near(x,y,60)}}const h=g.near(x,y,70);return h&&{l:h.l,n:h}}
 const release=()=>{cancelAnimationFrame(spin);spin=0}
 function hold(id,[x,y],e){
  const h=over(x,y);if(!h)return;const f=F.get(id);if(f)f.line=h.l.id;lit=[...new Set([...F.values()].map(v=>v.line).filter(Boolean))];lead()
  const K=k()
  if(!P.s.on){const n=h.n;if(n){const key=n.l.id+n.n.i;if(key!==struck){struck=key;g.glow(600);K.pluck(n.l.id,n.n[3],n.n);ring(e,K.col(n.l.id))}}}
  tag(h.l,e);learned('hold')
 }
 function drop(){lit=[];lead();$('who').classList.remove('on');struck=''}
 function to(t){const K=k(),a=K.pos;K.pos=t;brush(a,K.pos);regroup();g.need()}
 // moving through the music by hand sounds the notes that pass under the line
 let lastBrush=0;function brush(a,b){const now=performance.now();if(!k().rec||now-lastBrush<55||a===b)return;const lo=Math.min(a,b),hi=Math.max(a,b),got=[];for(const id of k().front.length?k().front:near_)for(const n of k().byId[id].s){if(n.at>hi)break;if(n.at>=lo&&got.length<3&&!got.some(x=>x[1][3]===n[3])){got.push([id,n]);break}}if(got.length){lastBrush=now;got.forEach(([id,n])=>k().pluck(id,n[3],n));g.glow(200)}}
 cv.onpointerdown=e=>{
  e.preventDefault();cv.focus({preventScroll:true});try{cv.setPointerCapture(e.pointerId)}catch{}if(!F.size){on=P.s.on||k().loading||!!spin&&was;was=moved=false}release();g.land();const p=xy(e);F.set(e.pointerId,{p,line:null});shut();quiet()
  if(e.pointerType==='pen'&&g.v.a>.7){const h=g.grabAt(...p);if(h){grab={...h,b:h.n.b||0,y:p[1]};mode='bend';P.s.bendNote(h.l,h.n,grab.b,true);learned('pen');return}}
  if(F.size===1){mode='wait';start=p;t0=performance.now();vel=0;lastX=p[0];lastT=t0;g.view();far=g.v.a<.35&&!P.act;clearTimeout(timer);timer=setTimeout(()=>{if(mode==='wait'){mode='hold';hold(e.pointerId,F.get(e.pointerId).p,e)}},on?600:230)}
  else if(mode==='hold')hold(e.pointerId,p,e)
  else{clearTimeout(timer);if(mode==='drag')endDrag(false);mode='pinch';way=null}
 }
 cv.onpointermove=e=>{
  const f=F.get(e.pointerId);if(!f)return;const p=xy(e),o=f.p;f.p=p
  if(mode==='bend'){const b=Math.max(-7,Math.min(7,grab.b+Math.round((grab.y-p[1])/Math.max(g.cam.sp/2,7))));if(b!==(grab.n.b||0))P.s.bendNote(grab.l,grab.n,b);return}
  // while the music plays, bringing a line forward makes the rest softer: so it takes a longer rest, and a finger that then moves is moving the page. In silence it slides from note to note
  if(mode==='hold'&&on&&F.size===1&&Math.hypot(p[0]-start[0],p[1]-start[1])>=12){drop();mode='wait';moved=true}
  if(mode==='hold')return hold(e.pointerId,p,e)
  // two fingers: apart or together changes the size around the point between them, up or down moves the score
  if(mode==='pinch'&&F.size>1){const q=[...F].find(([i])=>i!==e.pointerId)[1].p,f=Math.hypot(p[0]-q[0],p[1]-q[1])/Math.max(24,Math.hypot(o[0]-q[0],o[1]-q[1]));way??={};
   if(g.cam.sp<=g.least()*1.01&&f<1){way.out=(way.out||1)*f;if(way.out<.72){F.clear();mode='';return leave()}}else way.out=1
   zoomAt(f,(p[1]+q[1])/2);if(!wide)g.cam.sy+=(p[1]-o[1])/2;return}
  if(mode==='scroll'){const now=performance.now();up(p[1]-o[1]);vel=.75*vel+.25*(p[1]-o[1])/Math.max(1,now-lastT);lastT=now;return}
  if(mode==='wait'){const dx=p[0]-start[0],dy=p[1]-start[1];if(!moved&&Math.hypot(dx,dy)>=9){moved=true;clearTimeout(timer)}const w=wayOf(dx,dy,on,9,wide||far);if(!w)return;clearTimeout(timer)// from here on the finger moves one thing only: the score up and down, or the music back and forth
   if(w==='y'){mode='scroll';up(dy);lastT=performance.now();learned('scroll');if(on&&!P.s.on&&!k().loading)k().start();return}mode='drag';drag=true;was=on;if(P.s.on||k().loading)P.s.stop();k().warm().catch(()=>{});lastX=p[0]}
  if(mode==='drag'){const now=performance.now(),dx=p[0]-lastX;g.view();if(far)to(g.timeAt(p[0]));else{to(g.timeAt(g.xAt(k().pos)-dx));}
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
  if(mode==='hold'){if(!F.size){mode='';drop()}else{const id=[...F.keys()][0];lit=[...new Set([...F.values()].map(v=>v.line).filter(Boolean))];lead()}return}
  if(mode==='pinch'){if(!F.size)mode='';return}
  if(mode==='drag'){mode='';return endDrag(ok)}
  if(mode==='scroll'){mode='';if(performance.now()-lastT>70)vel=0;if(ok&&!still.matches&&Math.abs(vel)>.12){let last=performance.now();const roll=now=>{const dt=Math.min(40,now-last);last=now;vel*=Math.exp(-dt/320);up(vel*dt);spin=Math.abs(vel)>.03?requestAnimationFrame(roll):0};spin=requestAnimationFrame(roll)}return}
  if(mode!=='wait')return;mode='';if(!ok||moved){if(on&&!P.s.on&&!k().loading)k().start();return}
  const p=f.p;g.view();if(Chords.tap(p))return
  if(g.v.a>.8&&p[0]<g.v.PL&&p[1]>g.v.R){const l=g.rowAt(p[1]);if(l){pin(l.id);return}}
  const w=g.v.sp>4?g.wordAt(...p):null;if(w!==null&&w!==undefined){word(w);return}
  ring(e,'#be3b21');if(P.s.on||k().loading)return P.s.stop()
  // far away, a tap goes to that place in the piece and dives in
  if(wide){k().pos=g.timeAt(p[0]);dive()}else{const t=g.timeAt(p[0]),x=g.xAt(k().pos);if(Math.abs(p[0]-x)>90&&!P.fresh)glideTo(t)}
  go_()
 }
 const up=d=>{if(wide||!P.s.stage.tall)return;g.land();g.view();g.cam.sy+=d;g.need()}
 const zoomAt=(f,y)=>{if(g.cam.sp<=g.least()*1.01&&f<1)return;auto=false;g.size(f,y);pinched();regroup();learned('pinch')}
 // a trackpad moves the page, up and down or back and forth, one of the two at a time; the wheel of a mouse changes the size. A pinch on a trackpad arrives as a wheel with ctrl held
 const W={t:0,kind:'',axis:'',x:0,y:0,on:false}
 cv.onwheel=e=>{
  e.preventDefault();const d=e.deltaMode?16:1,now=performance.now(),y=xy(e)[1];if(e.ctrlKey||e.metaKey){W.t=now;return zoomAt(Math.exp(-Math.max(-60,Math.min(60,e.deltaY*d))*.008),y)}
  if(now-W.t>220){W.kind=W.axis='';W.x=W.y=0;W.on=P.s.on||k().loading||!!cv.again}W.t=now
  W.kind||=wheel?['','wheel','pad'][wheel]:e.deltaX||!e.deltaMode&&(e.wheelDeltaY===undefined||Math.abs(e.wheelDeltaY+3*e.deltaY)<1.5)?'pad':'wheel'
  if(W.kind==='wheel'&&!e.shiftKey&&!e.deltaX)return zoomAt(1.13**Math.max(-3,Math.min(3,e.wheelDeltaY?e.wheelDeltaY/120:-Math.sign(e.deltaY))),y)
  const dx=(e.shiftKey&&!e.deltaX?e.deltaY:e.deltaX)*d,dy=e.shiftKey?0:e.deltaY*d;W.x+=dx;W.y+=dy;if(!W.axis){W.axis=e.shiftKey?'x':wayOf(W.x,W.y,W.on,5,wide);if(!W.axis)return}
  if(W.axis==='y'){up(-dy);learned('scroll');return}
  g.land();g.view();const on=P.s.on;if(on)P.s.stop();to(g.timeAt(g.xAt(k().pos)+dx));learned('drag');clearTimeout(cv.t);if(on||cv.again){cv.again=true;cv.t=setTimeout(()=>{cv.again=false;k().start()},260)}
 }
 // Safari on a Mac tells of a trackpad pinch in its own way
 let scale=1;cv.addEventListener('gesturestart',e=>{scale=1});cv.addEventListener('gesturechange',e=>{if(F.size)return;zoomAt(e.scale/scale,xy(e)[1]);scale=e.scale})
 cv.onkeydown=e=>{const n={ArrowRight:1,ArrowLeft:-1,PageDown:8,PageUp:-8}[e.key];if(e.key===' '||e.key==='Enter')toggle();else if(n)P.s.core.seek(k().B[Math.max(0,Math.min(k().B.length-1,k().barAt(k().pos)+n))][4]);else if('+=-'.includes(e.key)){auto=false;g.size(e.key==='-'?1/1.4:1.4);pinched()}else if(e.key==='Escape')back();else return;e.preventDefault();e.stopPropagation();regroup();bits()}
}
const pins=new Set(),seats=new Map(),pinned=()=>[...pins]
function lead(){const K=P.s.core,on=lit.length?[...new Set([...lit,...[...seats.values()].flat()])]:[...new Set([...pins,...[...seats.values()].flat()])];if(K.front.join()===on.join())return;K.front=on;if(K.rec){K.rec.lit=on;K.rec.lean?.()}regroup();bits();pitNow()}
function pin(id){pins.has(id)?pins.delete(id):pins.add(id);lead();const K=P.s.core;hint(pins.size?pinned().map(i=>K.byId[i].name).join(' and ')+' in front. Tap the name again to put '+(pins.size>1?'one':'it')+' back.':'Everyone is equal again.',3600);bits()}
function ring(e,c){const d=document.createElement('i');d.className='ring';d.style.cssText=`left:${e.clientX}px;top:${e.clientY}px;border-color:${c}`;$('music').append(d);setTimeout(()=>d.remove(),720)}
function tag(l,e){const w=$('who');w.textContent=lit.length>1?lit.map(i=>P.s.core.byId[i].name).join(' + '):l.name;w.style.background=P.s.core.col(l.id);const b=w.offsetWidth,x=Math.max(10,Math.min(innerWidth-b-10,e.clientX-b/2)),y=Math.max(12,e.clientY-(e.pointerType==='mouse'?74:112));w.style.transform=`translate(${x}px,${y}px)`;w.classList.add('on')}

/* ---------- going in and out */
function dive(ms=1500){auto=true;setWide(false);const g=inner;regroup();if(ms)P.s.stage.visit(P.s.core.pos,ms);learned('play');bits()}
function glideTo(t){const K=P.s.core,a=K.pos,t0=performance.now();if(P.s.on)P.s.stop();K.pos=t;regroup()}
// what follows a piece, offered when its last bar has been played
const AFTER={prelude:['Go on into Act I','act1',111],act1:['Go on into Act II','act2',1],act2:['Go on into Act III','act3',1]}
function after(){const K=P.s.core,a=!P.s.on&&!K.loading&&K.pos>=K.T-.02&&AFTER[P.id],b=$('next');if(b.hidden!==!a)b.hidden=!a;if(a&&b.dataset.p!==P.id){b.dataset.p=P.id;b.innerHTML=a[0]+NEXT}}
function go_(){if(P.s.core.pos>=P.s.core.T-.02){P.s.core.pos=0;regroup()}const g=P.act?.gap(P.s.core.pos);if(g){if(!g.next)return stopGap(g);P.s.core.pos=g.next.t0;regroup()}P.fresh=false;learned('play');P.s.core.start();bits()}
function toggle(){quiet();if(P.s.on||P.s.core.loading)return P.s.stop();if(wide)dive();go_()}
function out(){pins.clear();lead();auto=true;setWide(true);regroup();P.s.stage.whole(1300)}
function back(){if($('foot').classList.contains('open'))return shut();leave()}

/* ---------- the way in, front.js, lies over the player */
const shelf=show=>show?leave():$('shelf').hidden=true
const make=p=>p.s??=makeScore(p.cfg())
function enter(p,from,stay){
 if(p.act&&!stay){make(p);P?.s.stop();P=p;FULL=p.s;$('shelf').hidden=true;mem.set('piece',p.id);return page(true)}
 const f=from?.getBoundingClientRect();Chords.shut();pins.clear();seats.clear();lit=[];if(p.s)p.s.core.front=[];const same=P===p;if(P&&!same)P.s.stop();P=p;make(p);FULL=p.s;p.s.core.sung=LOUDNESS[sung];castOf='';near_=null;wide=true;auto=true;shownKey='';p.fresh=true
 $('music').classList.toggle('scene',!!p.scene);$('cv').setAttribute('aria-label',`${p.name}. Tap to play or stop, drag to move through time, pinch to change the size. Keys: space, arrows, plus and minus.`)
 // each piece keeps its own viewer, so the canvas is handed over fresh
 const cv=$('cv').cloneNode();$('cv').replaceWith(cv);size();p.s.stage.load();p.s.stage.attach(cv);if(!same&&!p.act)p.s.core.pos=0;p.s.stage.whole(0);regroup();if(p.scene)Garden.attach({lines:p.s.core.LN,pos:()=>p.s.core.pos,front:()=>p.s.core.front,words:p.s.core.SCORE.text[0].words,lift:pin})
 lastSaid='';sceneNow=-1;P.act?atScene():(pit(),strip());say();bits();$('shelf').hidden=true;$('page').hidden=true;
 if(f&&!still.matches)$('music').animate([{clipPath:`inset(${f.top}px ${innerWidth-f.right}px ${innerHeight-f.bottom}px ${f.left}px round 20px)`,opacity:.7},{clipPath:'inset(0 0 0 0 round 0)',opacity:1}],{duration:460,easing:'cubic-bezier(.3,.8,.3,1)'})
 mem.set('piece',p.id);cv.focus({preventScroll:true});setTimeout(()=>nudge(),700)
}

/* ---------- the act on one page: a row for every scene, as long as it lasts. A tap on a row starts at the scene's first bar, a tap on a moment's name starts there, and only a drag along the row starts anywhere else */
const clockOf=s=>s<90?'1 minute':Math.round(s/60)+' minutes'
function page(show){
 const el=$('page');if(!show){el.hidden=true;return}
 P.s.stop();quiet();shut();const len=P.secs,most=Math.max(...len),K=P.s.core;mem.set('at-'+P.id,K.pos.toFixed(1))
 el.innerHTML=`<header><button class="pillb" id="pback">${BACK}${titleOf(trail.at(-1)?.v||'parsifal')}</button><h1>${P.name}</h1><p>${P.sub.split('.')[0]}. Tap a scene to play it from the beginning, or a label to start there. Drag along a scene to start anywhere else.</p></header><div class="rows">`+P.act.scenes.map((s,i)=>`<div class="act-row"><h2>${s.name}</h2><p>${s.ok?`<strong>${playedBy(s)}</strong>, ${clockOf(len[i])}`+(s.read?'':', <b>unchecked</b>'):'Not ready yet'}</p><div class="lane" data-i="${i}" style="width:${Math.max(22,len[i]/most*100).toFixed(1)}%"><button class="all" ${s.ok?'':'disabled'} aria-label="Play ${s.name} from the beginning"><canvas aria-hidden="true"></canvas></button>${s.moments.map(([b,t])=>`<button class="at" data-bar="${b}" style="left:${((K.B[b-1][4]-s.t0)/(s.t1-s.t0)*100).toFixed(2)}%">${t}</button>`).join('')}<i></i></div></div>`).join('')+`</div><p class="fine">Orchestra or piano: who plays under the singers. A piano scene waits for its orchestra to be entered. Typed from the 1882 vocal score and the full score. A second reading checked samples, so a few wrong notes may remain.${P.act.scenes.some(s=>s.ok&&!s.read)?' Unchecked means no second reading yet.':''}${P.act.scenes.some(s=>!s.ok)?' Striped parts are still being typed, and the music stops there.':''}</p>`
 el.hidden=false;$('pback').onclick=leave
 el.querySelectorAll('.lane').forEach(b=>{
  const s=P.act.scenes[b.dataset.i],mark=b.querySelector('i'),tm=e=>{const r=b.getBoundingClientRect();return s.t0+Math.max(0,Math.min(.999,(e.clientX-r.left)/r.width))*(s.t1-s.t0)}
  P.act.picture(b.querySelector('canvas'),[s],P.col,24);if(K.pos>=s.t0&&K.pos<s.t1&&K.pos>0){mark.style.left=(K.pos-s.t0)/(s.t1-s.t0)*100+'%';mark.className='on'}
  // moment names that would run into each other wait until a finger is near them
  let end=-9;b.querySelectorAll('.at').forEach(x=>{const l=x.offsetLeft,w=x.offsetWidth;if(l<end||l+w>b.clientWidth)x.classList.add('no');else end=l+w+8})
  if(!s.ok)return
  let on=false,x0=0;const see=e=>{const t=tm(e),bar=P.act.barAt(t)+1,m=s.moments.findLast(m=>m[0]<=bar);mark.className='on';mark.style.left=(t-s.t0)/(s.t1-s.t0)*100+'%';const w=$('who');w.textContent=m?m[1]:s.name;w.style.background='#182e2b';const r=b.getBoundingClientRect();w.style.transform=`translate(${Math.max(10,Math.min(innerWidth-w.offsetWidth-10,e.clientX-w.offsetWidth/2))}px,${Math.max(8,r.top-w.offsetHeight-6)}px)`;w.classList.add('on')}
  // under 10 pixels of movement is a tap, and the buttons answer it; more is a drag along the scene
  let far=false,id=0;b.onpointerdown=e=>{if(!e.isPrimary||e.button)return;on=true;far=false;id=e.pointerId;x0=e.clientX}
  b.onpointermove=e=>{if(!on||e.pointerId!==id)return;if(!far&&Math.abs(e.clientX-x0)>10){far=true;b.setPointerCapture(id)}if(far)see(e)}
  b.onpointercancel=()=>{on=far=false;$('who').classList.remove('on')}
  b.onpointerup=e=>{if(!on)return;on=false;$('who').classList.remove('on');if(far)go(tm(e))}
  b.onclick=e=>{if(far){far=false;return}const m=e.target.closest('.at');go(m?K.B[m.dataset.bar-1][4]:s.t0)}
  b.parentNode.querySelector('h2').onclick=()=>go(s.t0)
  const go=t=>{K.warm().then(()=>K.rec.pianoIn()).catch(()=>{});const from=b;trail.push({v:P.id});enter(P,from,true);K.pos=t;landed=[P.id,t];P.act.ready(t).then(()=>{regroup();P.s.stage.need()}).catch(lost);dive(0);go_()}
 })
}
const lost=()=>hint('This part of the score did not load. Check the connection, then try again.',6000)
// the strip under the score, and the seats, belong to the scene being played
let sceneNow=-1
/* ---------- where am I: the scene, the moment in it, who is on stage, and the tune that sounds, from where.js */
// who plays a scene: the full orchestra, or the piano arrangement until the orchestra has been entered
const playedBy=s=>{const o=(P.act.A.orch||[]).filter(([a,z])=>a<=s.z&&z>=s.a);return!s.who.includes('vn1')?'Piano':o.length&&!o.some(([a,z])=>a<=(s.about==='prelude'?111:s.a)&&z>=s.z)?'Orchestra in part':'Orchestra'}
function here(){
 const K=P.s.core,bar=K.barAt(K.pos)+1,s=P.act.scenes[P.act.sceneAt(K.pos)],w=WHERE[P.id]?.[s.name]||{},b=bar-s.a+1,k=Object.keys(w.m||{}).map(Number).filter(x=>x<=b).pop(),m=s.moments.findLast(m=>m[0]<=bar),u=w.u||[]
 return{s,b,title:m?.[1],who:w.m?.[k]?.[0]||'',now:m&&w.m?.[k]?.[1]||'',scene:w.t||'',tunes:u,tune:s.ok&&u.find(x=>x[0]<=b&&x[1]>=b)?.[2]||''}
}
// a tune as its own small drawing: how long and how high each note is
const shape=(k,h=22)=>{const n=TUNES[k][2],T=Math.max(...n.map(x=>x[0]+x[1])),lo=Math.min(...n.map(x=>x[2])),hi=Math.max(...n.map(x=>x[2]));return`<svg viewBox="0 0 ${T*10} 40" width="${(T*h/3.4).toFixed(0)}" height="${h}" preserveAspectRatio="none" aria-hidden="true">${n.map(([t,d,p])=>`<rect x="${t*10}" y="${(34-(p-lo)/(hi-lo)*32).toFixed(1)}" width="${d*10-1.5}" height="5" rx="2"/>`).join('')}</svg>`}
function jump(bar){const K=P.s.core,on=P.s.on||!!K.loading;if(on)P.s.stop();K.pos=K.B[bar-1][4]+.001;landed=[P.id,K.pos];P.act.ready(K.pos).then(()=>{regroup();P.s.stage.focus(K.pos,0);P.s.stage.need()}).catch(lost);if(wide)dive(0);lastSaid='';say();if(on)go_()}
// for the first seconds after arriving somewhere, the panel says where that is, then it follows the singers
let landed=null;const landing=()=>landed&&landed[0]===P.id&&P.s.core.pos>=landed[1]-.5&&P.s.core.pos<landed[1]+9
// the music stops where the notes are missing. It never runs on into the next part as if nothing were left out
function stopGap(g){P.s.stop();hint(`${g.s.name} is not ready yet. `+(g.next?`Tap to go on with ${g.next.name}.`:'The act stops here for now.'),7000)}
function strip(){const c=$('map').querySelector('canvas');P.act?P.act.picture(c,[P.act.scenes[sceneNow]],P.col):P.s.core.paint(c)}
const span=()=>{const s=P.act&&P.act.scenes[sceneNow];return s?[s.t0,s.t1]:[0,P.s.core.T]}
function atScene(){const i=P.act.sceneAt(P.s.core.pos);if(i===sceneNow)return;sceneNow=i;const s=P.act.scenes[i];whereNow='';pill();strip()
 // a scene with the orchestra: its instruments are made ready as soon as you are there
 if((P.act.A.orch||[]).some(([a,z])=>a<=s.z&&z>=s.a))P.s.core.warm().then(r=>r.ahead?.()).catch(()=>{})
 const g=P.all.sections.filter(g=>g[3].split(' ').some(l=>s.who.includes(l))).map(g=>[g[0],g[1],g[2],g[3].split(' ').filter(l=>s.who.includes(l)).join(' ')]),n=g.length,k=n>9?4:n>4?Math.ceil(n/2):4;P.seats=s.who.includes('vn1')?house(g):{sections:g,rows:Array.from({length:Math.ceil(n/k)},(_,r)=>[r*k,Math.min(n,r*k+k)])};pit()}
// a scene with the full orchestra: singers in front of you on stage, the orchestra below them, each row as in the pit
const HOUSE=['tp tb tu hn timp','fl ob eh cl bn cbn','vn1 vn2 va vc cb hp']
function house(g){
 const pit=HOUSE.join(' ').split(' '),up=g.filter(s=>!pit.includes(s[0])),k=up.length>6||up.map(s=>s[1]).join('').length>50&&up.length>4?Math.ceil(up.length/2):6,sections=[],rows=[],row=r=>{if(r.length)rows.push([sections.length,sections.length+r.length]);sections.push(...r)}
 for(let i=0;i<up.length;i+=k)row(up.slice(i,i+k));for(const h of HOUSE)row(h.split(' ').flatMap(id=>g.filter(s=>s[0]===id)));return{sections,rows}}

let whereNow=''
function pill(){const h=here(),k=h.s.a+h.tune;if(k===whereNow)return;whereNow=k;$('where').innerHTML=`<span>${h.s.name}</span>`+(h.s.ok?h.s.read?'':' <b>Unchecked</b>':' <b>Not ready yet</b>')+(h.tune?`<em>${shape(h.tune,18)}${TUNES[h.tune][0]}</em>`:'')}

/* ---------- every drawn frame: the knob rides on the line, the words follow */
function frame_(v){
 const K=P?.s.core;if(!K||!v)return;const x=v.ox+v.ux(K.pos)*v.k,kn=$('knob');kn.style.transform=`translateX(${Math.max(34,Math.min(innerWidth-34,x))}px)`
 if(P.s.on){regroup();let s=0;for(const l of K.LN){const n=l.s.findLast(n=>n.at<=K.pos);if(n&&n.at+n[8]>K.pos)s=Math.max(s,n[9])}kn.style.setProperty('--loud',s.toFixed(2))}else kn.style.setProperty('--loud',0)
 if(P.act){atScene();pill();const g=P.s.on&&P.act.gap(K.pos);if(g&&K.pos>g.s.t0+1.5)stopGap(g)}const [t0,t1]=span();glow_();away();Chords.draw(v);$('mapNow').style.left=(K.pos-t0)/(t1-t0)*100+'%';$('map').classList.toggle('on',!wide);after();say();if(P.scene)Garden.need()
}
/* ---------- the pit: every seat, lit while it sounds. Hold one with a thumb, or tap it to keep it in front */
function pit(){
 const c=P.seats;$('pit').classList.toggle('tight',c.rows.length>4);$('pit').innerHTML=c.rows.map(([a,b])=>`<div>${c.sections.slice(a,b).map(([id,name,f,l])=>`<button data-seat="${l}" style="--c:${COL[f]}" aria-pressed="false"><i>${dots(l.split(' ')).map(x=>`<b data-l="${x}"></b>`).join('')}</i>${name}</button>`).join('')}</div>`).join('');bulbs=[...$('pit').querySelectorAll('b')];pitNow()
}
// a light for each player; big groups share four
const dots=l=>l.length<5?l:[0,1,2,3].map(i=>l.filter((_,j)=>j%4===i).join(' '))
let bulbs=[]
function pitNow(){const f=P.s.core.front;$('pit').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.seat.split(' ').every(l=>f.includes(l))))}
function glow_(){const K=P.s.core,on=P.s.on||drag;for(const b of bulbs){let v='0';if(on)for(const l of b.dataset.l.split(' ')){const n=K.byId[l].s.findLast(n=>n.at<=K.pos+.01);if(n&&n.at+n[8]>K.pos)v=(.45+n[9]*.7).toFixed(2)}if(b.v!==v){b.v=v;b.style.setProperty('--v',v)}}}
function pitHands(){
 const el=$('pit');el.onpointerdown=e=>{const b=e.target.closest('button');if(!b)return;e.preventDefault();b.setPointerCapture(e.pointerId);const ls=b.dataset.seat.split(' ');b.t0=performance.now();seats.set(e.pointerId,ls);lead();P.s.core.warm().catch(()=>{})}
 el.onpointerup=el.onpointercancel=e=>{const ls=seats.get(e.pointerId),b=e.target.closest('button');if(!ls)return;seats.delete(e.pointerId);if(e.type==='pointerup'&&b&&performance.now()-b.t0<260){const all=ls.every(l=>pins.has(l));ls.forEach(l=>all?pins.delete(l):pins.add(l));learned('hold')}lead()}
 el.onkeydown=e=>{const b=e.target.closest('button');if(b&&(e.key==='Enter'||e.key===' ')){e.preventDefault();const ls=b.dataset.seat.split(' '),all=ls.every(l=>pins.has(l));ls.forEach(l=>all?pins.delete(l):pins.add(l));lead()}}
 // the whole piece as one thin strip: slide along it to go anywhere
 const m=$('map');let was=false,drag0=null;const go=e=>{const r=m.getBoundingClientRect(),K=P.s.core;const [t0,t1]=drag0||span();K.pos=Math.max(t0,Math.min(t1-.01,t0+(e.clientX-r.left)/r.width*(t1-t0)));regroup();P.s.stage.need()}
 m.onpointerdown=e=>{m.setPointerCapture(e.pointerId);inner.land();quiet();was=P.s.on||!!P.s.core.loading;if(was)P.s.stop();drag=true;drag0=span();go(e)};m.onpointermove=e=>{if(drag&&m.hasPointerCapture(e.pointerId))go(e)};m.onpointerup=m.onpointercancel=()=>{drag=false;if(was)P.s.core.start();bits()}
}
function bits(){
 const K=P?.s?.core;if(!K)return;const on=P.s.on,k=$('knob'),wait=!!K.loading;$('where').hidden=!P.act;after();tools();if(k.dataset.on!==String(on)){k.dataset.on=on;k.innerHTML=on?STOP:PLAY;k.setAttribute('aria-label',on?'Stop':'Play')}k.classList.toggle('wait',wait)
 const b=$('back'),w=titleOf(trail.at(-1)?.v||'parsifal');if(b.dataset.w!==w){b.dataset.w=w;b.innerHTML=BACK+w}
 if(K.noRec)hint('The recorded sound did not load. Check the connection, then tap to try again.',5000)
}

/* ---------- the words underneath */
const esc=s=>s
let phrase=null,phraseOf=null,phraseGen
function phrases(K){ // when each sung sentence starts and ends, from the notes themselves
 if(phraseOf===K&&phraseGen===K.gen)return phrase;phraseOf=K;phraseGen=K.gen;const m=new Map();for(const l of K.LN)if(l.sy)for(const i in l.sy){const n=l.n[i],w=l.sy[i][2],t=w/100|0,o=m.get(t)||{t,a:1e9,z:0,on:[]};o.a=Math.min(o.a,n.at);o.z=Math.max(o.z,n.at+n[2]);o.on.push([n.at,w]);m.set(t,o)}
 phrase=[...m.values()];phrase.forEach(o=>o.on.sort((a,b)=>a[0]-b[0]));return phrase
}
// when several groups sing at once, the words are those of the group that came in last
function phraseAt(K){const on=phrases(K).filter(o=>K.pos>=o.a-3&&K.pos<=o.z+2),now=on.filter(o=>o.a<=K.pos+.01);return now.sort((a,b)=>b.a-a.a)[0]||on.sort((a,b)=>a.a-b.a)[0]}
// what the score says happens on stage, the last thing said in this scene
const dirAt=bar=>{const s=P.act.scenes[P.act.sceneAt(P.s.core.B[bar-1][4])];return P.act.score.stage.findLast(d=>d[0]<=bar&&d[0]>=s.a)}
// a very long sentence is shown a few phrases at a time while it is sung; opened, the panel has all of it
function part(T,W,i){
 if(T.german.length<=200||open_)return[0,W.length,T.english];i=Math.max(0,i);const cut=(X,p)=>{const o=[0];X.forEach((w,k)=>p.test(w)&&k<X.length-1&&o.push(k+1));return[...o,X.length]},len=(a,b)=>W.slice(a,b).join(' ').length
 const c=cut(W,/[,;:.!?]$/);let a=0,b=0;for(let k=0;k<c.length-1&&c[k]<=i;k++){if(k&&len(a,c[k+1])>150)a=c[k];b=c[k+1]}for(let k=c.indexOf(b)+1;k<c.length&&len(a,c[k])<=150;k++)b=c[k]
 const E=T.english.split(' '),x=cut(W,/[;:.!?]$/),y=cut(E,/[;:.!?]$/),k=x.findLastIndex(v=>v<=i);return[a,b,x.length===y.length&&k<x.length-1?E.slice(y[k],y[k+1]).join(' '):T.english]
}
function say(){
 const K=P.s.core,bar=K.barAt(K.pos)+K.first,no=b=>P.act?P.act.num(b-1):b,hole=P.act?.gap(K.pos),A=P.about||[],i=A.findLastIndex(p=>p[0]<=bar),p=A[i],land=!!P.act&&!!landing(),q=land?null:phraseAt(K),T=q&&K.SCORE.text[q.t],C=Chords.says(bar)
 const now=T?q.on.findLast(o=>o[0]<=K.pos+.01)?.[1]:null,key=[P.id,i+':'+(C?.[0]??''),T?q.t:'',now,depth,wide&&!P.act,open_,P.act?dirAt(bar)?.[0]:'',P.act?here().tune:'',land,hole?.s.name,C?.[0],Chords.on].join('|');if(key===lastSaid)return;const fresh=lastSaid.split('|').slice(0,3).join()!==key.split('|').slice(0,3).join();lastSaid=key
 const el=$('say'),more=`<span class="more">${UP}</span>`;el.className=T&&!wide&&!hole?'words'+(T.german.length>85?' long':'')+(T.german.length>135?' longer':''):''
 if(T&&!wide&&!hole){const W=T.german.split(' '),[g0,g1,en]=part(T,W,T.ids.findLastIndex(w=>w===now));el.innerHTML=`<h2 lang="de">${g0?'… ':''}${W.slice(g0,g1).map((w,j)=>`<b${T.ids[j+g0]===now?' class="now"':''}>${w}</b>`).join(' ')}${g1<W.length?' …':''}</h2>${more}<p>${en}</p>`}
 else if(hole)el.innerHTML=`<h2>${hole.s.name}</h2>${more}<p>Not ready yet. The notes of this part are still being typed.${hole.next?` Tap the music to go on with ${hole.next.name}.`:''}</p>`
 else if(wide&&!P.act)el.innerHTML=`<h2>${P.name}</h2>${more}<p>${P.sub}</p>`
 else if(C)el.innerHTML=`<h2>${C[1]} <small>Bars ${no(C[0])} to ${no(C[3])}</small></h2>${more}<p>${C[2]}</p>`
 else if(p&&!p[2]){const h=here(),d=dirAt(bar);el.innerHTML=`<h2>${p[1]} <small>From bar ${no(p[0])}</small></h2>${more}<p>${h.now||h.scene||(d?'On stage: '+d[1].replace(/^\(|\)$/g,''):'')}</p>`}
 else if(p){const end=(A[i+1]?.[0]??K.B.length+K.first)-1;el.innerHTML=`<h2>${p[1]} <small>Bars ${no(p[0])} to ${no(end)}</small></h2>${more}<p${p[2+depth]?.includes('\n')?' class="two"':''}>${(p[2+depth]||'').replace(/\n+/g,'\n')}</p>`}
 else el.innerHTML=`<h2>${P.name}</h2>${more}<p>${P.sub}</p>`
 if(fresh&&open_)extra()
 else if(open_&&P.act){const i=$('story')?.querySelector('i'),f=storyAt(P.id,bar);if(i&&f!==null)i.style.left=(f*100).toFixed(2)+'%'}
}
function extra(){
 const K=P.s.core,q=phraseAt(K),T=q&&K.SCORE.text[q.t],bar=K.barAt(K.pos)+K.first,A=P.about||[],p=A.findLast(p=>p[0]<=bar),set=(k,names,at)=>`<div role="group">${names.map((n,i)=>`<button data-set="${k}:${i}" aria-pressed="${i===at}">${n}</button>`).join('')}</div>`
 const h=P.act&&here(),row=(a,b)=>b?`<dt>${a}</dt><dd>${b}</dd>`:'',uses=h?[...new Set(h.tunes.map(t=>t[2]))]:[]
 const place=h&&h.s.ok?`<section id="place">${storyStrip(P.id,bar)}<h3>${h.s.name}</h3>${h.scene?`<p>${h.scene}</p>`:''}<dl>${row('Played by',playedBy(h.s)==='Piano'?'Piano. The orchestra of this scene is not entered yet.':playedBy(h.s)+(K.piano?', switched to piano':''))}${row('On stage',h.who)}${row('Now',T&&!landing()?h.now||h.title:'')}${row('Tune now',h.tune&&`${shape(h.tune)} <button class="tl" data-tune="${h.tune}">${TUNES[h.tune][0]}</button> ${TUNES[h.tune][1]}`)}</dl>${uses.length?`<p class="cap">Tunes in this scene. Tap a bar to go there.</p><div class="tunes">${uses.map(k=>`<div${k===h.tune?' class="on"':''}>${shape(k)}<button class="tl" data-tune="${k}">${TUNES[k][0]}</button><span>${h.tunes.filter(t=>t[2]===k).map(t=>`<button data-go="${h.s.a+t[0]-1}" aria-label="${TUNES[k][0]}, bar ${P.act.num(h.s.a+t[0]-2)}">${P.act.num(h.s.a+t[0]-2)}</button>`).join('')}</span></div>`).join('')}</div>`:''}</section>`:''
 const C=T&&!wide&&!(P.act&&landing())&&Chords.says(bar);$('extra').innerHTML=(opened==='where'?place:'')+(C?`<section class="theory"><h3>${C[1]}</h3><p>${C[2]}</p></section>`:'')+(T?`<div id="mean"><div>${T.words.map((w,i)=>`<button lang="de" data-word="${q.t*100+i}" aria-pressed="${picked===q.t*100+i}">${w[0]}</button>`).join(' ')}</div><p aria-live="polite">${meaning_()}</p></div>`+(p&&p[2]?`<p style="max-width:66ch;margin-bottom:18px;white-space:pre-line">${p[2+depth]}</p>`:''):'')+(opened==='where'?'':place)
 +`<div class="pick">${p&&p[2]?set('depth',depths,depth):''}${set('look',['Notes','Notes and ribbons','Ribbons'],look)}${set('piano',['As written','On piano'],+K.piano).replace('As written',P.id==='prelude'||P.act&&(K.byId.vn1?.n.length||P.act.orchAt(K.pos))?'Orchestra':'Voices')}${set('slow',['Normal speed','Slower'],+K.slow)}${Chords.has()?set('chords',['No chords','Chords and theory'],+Chords.on):''}${pickPlayers()}${hasSingers()?pickSingers():''}${set('pull',['One strand','Families','Every player'],[0,.5,1].indexOf(P.s.stage.pulled))}${matchMedia('(any-pointer:fine)').matches?set('wheel',['Wheel: automatic','Wheel zooms','Wheel scrolls'],wheel):''}</div>
 <dl><dt>Tap</dt><dd>play or stop</dd><dt>Left and right</dt><dd>move through the music. Drag, or swipe on a trackpad.</dd><dt>Up and down</dt><dd>see the other players. Drag, or swipe on a trackpad.</dd><dt>Pinch, or mouse wheel</dt><dd>from the whole piece to one note</dd><dt>Hold a line, or a seat</dt><dd>bring that player forward. Use more fingers for more players.</dd><dt>Tap a name, or a seat</dt><dd>keep that player in front</dd><dt>Pencil</dt><dd>move a note and hear it</dd></dl>
 ${T?'<p class="fine">Our English is a draft guide to the meaning. No Wagner scholar has checked it yet.</p>':''}${P.act&&P.act.scenes[sceneNow].ok&&!P.act.scenes[sceneNow].read?'<p class="fine">Unchecked: the notes and words of this scene were typed from the printed score but not yet read a second time.</p>':''}<p class="fine">${K.credit()}</p>`
 const sc=$('story')?.querySelector('canvas');if(sc)illustrate(sc)
}
let picked=null;const meaning_=()=>{if(picked===null)return'Tap a word to see what it means.';const w=P.s.core.SCORE.text[picked/100|0]?.words[picked%100];if(!w)return'Tap a word to see what it means.';if(!w[1])return`<i lang="de">${w[0]}</i>`;return`<i lang="de">${w[0]}</i>: ${w[1]}`}
function word(w){picked=w;hint(meaning_().replace(/<[^>]+>/g,''),4200)}
let opened='';
function sheet(o,by=''){open_=o;opened=by;$('foot').classList.toggle('open',o);$('say').setAttribute('aria-expanded',o);if(o)extra();$('foot').scrollTop=0;$('where').setAttribute('aria-expanded',o);lastSaid='';say();P.s.stage.need()}
const shut=()=>open_&&sheet(false)

/* ---------- one hint at a time, each until it has been done once */
const HINTS=[['play','Tap the music to play'],['hold','Hold your finger on a line to bring that player forward'],['drag','Drag left or right to move through time'],['scroll','Drag up or down to see the other players'],['pinch',matchMedia('(pointer:coarse)').matches?'Pinch to go from the whole piece to one note':'Pinch, or turn the mouse wheel, to change the size']]
let hintT=0,done=new Set((mem.get('done')||'').split(','))
function hint(t,ms=0){const h=$('hint');h.textContent=t;h.classList.add('on');clearTimeout(hintT);if(ms)hintT=setTimeout(quiet,ms)}
function quiet(){$('hint').classList.remove('on')}
function learned(k){if(done.has(k))return;done.add(k);mem.set('done',[...done].join());quiet();clearTimeout(learned.t);learned.t=setTimeout(nudge,k==='play'?6000:9000)}
function nudge(){const h=HINTS.find(h=>!done.has(h[0])&&(h[0]!=='scroll'||P?.s.stage.tall));if(!h||!$('shelf').hidden||!$('page').hidden||!$('door').hidden||open_)return;if(h[0]!=='play'&&!P.s.on)return void(learned.t=setTimeout(nudge,5000));hint(h[1],h[0]==='play'?0:7000)}

// the buttons at the top have the height to themselves; bar numbers and music begin below them
let topH=54
// names as a printed score shortens them, for narrow screens
const SHORT=[[/^Second (choir|maidens|knights)/,(_,a)=>a[0].toUpperCase()+a.slice(1)+' II'],[/^First (choir|maidens|knights)/,(_,a)=>a[0].toUpperCase()+a.slice(1)+' I'],[/^A voice from above/,'Voice'],[/^(High )?above/i,'Ab.'],[/^Everyone/,'All'],[/^All the boys/,'Boys'],[/^Boy /,'Boy '],[/Chorus/,'Ch.'],[/Choir/,'Ch.'],[/Maidens/i,'Mai.'],[/Knights?/,'Kn.'],[/Squires?/,'Sq.'],[/Youths/,'Yo.'],[/Flower/,'Fl. M.'],[/Low sopranos/,'Mez.'],[/,? ?sopranos/i,' S.'],[/,? ?altos/i,' A.'],[/,? ?tenors?/i,' T.'],[/,? ?basses/,' B.'],[/, lower/,'b'],[/, (high|middle|low)/,' $1'],[/Gurnemanz/,'Gurn.'],[/Kundry/,'Kun.'],[/Amfortas/,'Amf.'],[/Parsifal/,'Pars.'],[/Titurel/,'Tit.'],[/Klingsor/,'Kli.'],[/Flute/,'Fl.'],[/Oboe/,'Ob.'],[/English horn/,'E. H.'],[/Bass clarinet/,'B. Cl.'],[/Clarinet/,'Cl.'],[/Contrabassoon/,'C. Bn.'],[/Bassoon/,'Bn.'],[/Horn/,'Hn.'],[/Stage trumpets/,'St. Tpt.'],[/Stage trombones/,'St. Tbn.'],[/Stage bells/,'St. Bells'],[/Trumpet/,'Tpt.'],[/Trombone/,'Tbn.'],[/Timpani/,'Timp.'],[/Side drum/,'S. D.'],[/Thunder machine/,'Thun.'],[/Violins/,'Vln.'],[/Violas/,'Vla.'],[/Cellos/,'Vc.'],[/^Basses/,'D. B.'],[/Piano, right/,'Pno. R'],[/Piano, left/,'Pno. L']]
const shortName=n=>SHORT.reduce((s,[a,b])=>s.replace(a,b),n).trim().replace(/, /g,' ')
function size(){const f=$('foot'),t=$('top');topH=t.offsetTop+Math.max(44,t.offsetHeight)+2;footH=f.classList.contains('open')?footH:f.offsetHeight||202}
function boot(){
 pieces=PIECES();pieces.forEach(p=>p.s=null);size()
 pitHands();$('knob').onclick=toggle;$('back').onclick=back;$('next').onclick=()=>{const[,id,bar]=AFTER[P.id],t=[...trail];openAt(id,bar);trail=t;bits()};$('where').onclick=()=>open_?sheet(false):sheet(true,'where');$('say').onclick=()=>sheet(!open_);$('say').onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();sheet(!open_)}}
 $('above').onclick=$('below').onclick=e=>scrollTo_(e.currentTarget);$('tools').onclick=e=>{const b=e.target.closest('button');if(!b)return;const [k,i]=b.dataset.set.split(':');if(k==='every'){setEvery(i==='0');hint(every?'All players: everyone keeps one place. Drag up and down to see them all.':'Playing now: only the players of this moment.',3600)}else if(k==='chords')Chords.set(i==='1');else setSung(+i)}
 $('extra').onclick=e=>{const st=e.target.closest('#story');if(st){const r=st.getBoundingClientRect(),[id,bar]=storyBar((e.clientX-r.left)/r.width);if(id===P.id)jump(P.act.scenes[P.act.sceneAt(P.s.core.B[bar-1][4])].a);else{const t=trail;openAt(id,pieceOf(id).act.scenes.find(s=>s.a<=bar&&s.z>=bar).a);trail=t.slice(0,-1)}return}const b=e.target.closest('button');if(!b)return;if(b.dataset.tune){const m=mark();P.s.stop();shut();trail.push(m);show_({v:'motif:'+b.dataset.tune});return}if(b.dataset.go){jump(+b.dataset.go);return}if(b.dataset.word){picked=+b.dataset.word;extra();return}const [k,i]=b.dataset.set.split(':'),K=P.s.core,on=P.s.on;if(k==='depth'){depth=+i;mem.set('depth',i)}else if(k==='look'){look=+i;mem.set('look',i);auto=true;setTimeout(()=>P.s.stage.focus(K.pos))}else if(k==='pull')P.s.stage.pull(+i/2);else if(k==='wheel'){wheel=+i;mem.set('wheel',i)}else if(k==='every')return setEvery(i==='0');else if(k==='sung')return setSung(+i);else if(k==='chords')return Chords.set(i==='1');else{if(on)P.s.stop();K[k]=!!+i;if(on)K.start()}lastSaid='';say();extra();P.s.stage.need()}
 addEventListener('resize',()=>{size();P?.s.stage.resize();if(P&&(!P.act||sceneNow>=0))strip();if(!$('shelf').hidden)threads_();else if(!$('page').hidden)page(true)});new ResizeObserver(()=>P?.s.stage.resize()).observe($('hold'))
 addEventListener('keydown',e=>{if(e.key==='Escape')back()});for(const t of['gesturestart','gesturechange','contextmenu','dblclick'])document.addEventListener(t,e=>e.preventDefault(),{passive:false})
 $('gcv').onclick=null;depth=+(mem.get('depth')||0);const l=mem.get('look');frontHands();glossHands();Chords.hands()
 if(l!==null){look=+l;enter(pieces[0],null,true);show_({v:'parsifal'});return}
 enter(pieces[0],null,true);const d=$('door');d.hidden=false;quiet();d.innerHTML=`<canvas data-art="hero" aria-hidden="true"></canvas><div><h1>Do you read music?</h1><p>It only changes how you see it first. You can switch at any time.</p><div class="ways">${[['Yes','Start with the score'],['A little','The score, with its shapes lit up'],['Not yet','Start with ribbons of sound']].map(([a,b],i)=>`<button data-i="${i}">${mini(i)}<span><b>${a}</b>${b}</span></button>`).join('')}</div></div>`
 illustrate(d.firstChild);d.querySelectorAll('button').forEach(b=>b.onclick=()=>{look=+b.dataset.i;depth=[2,1,0][look];mem.set('look',look);mem.set('depth',depth);d.hidden=true;P.s.core.warm().then(r=>r.first?.(0)).catch(()=>{});lastSaid='';say();show_({v:'parsifal'})})
}
// the first piano notes are fetched while the page is being looked at, so the first tap sounds at once
const EARLY=new Map();globalThis.EARLY=EARLY
addEventListener('load',()=>setTimeout(()=>{const u=new URL('sound/samples/pianoFirst.json',document.baseURI).href;EARLY.set(u,fetch(u));import('./sound/sound.js').catch(()=>{})},300))
document.write('<script src="full.js"><\/script><script src="tape.js"><\/script><script src="front.js"><\/script><script src="glossary.js"><\/script><script src="gloss.js"><\/script><script src="chords-data.js"><\/script><script src="chords.js"><\/script><script>boot()<\/script>')
