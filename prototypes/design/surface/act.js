/* A long piece, such as a whole act. Its bars, scene names and a coarse picture come first (act1/act1.js, act2/act2.js, act3/act3.js); notes, engraving and words come in sections
   of about 40 bars, and only those around the moment being heard are in use. Made by acts/build_act.py. Nothing here is about opera only. */
const Act=(A,dir)=>{
const B=A.bars,T=B.at(-1)[4]+B.at(-1)[0]*4/B.at(-1)[1],SP=40,size=i=>B[i][0]*4/B[i][1],sings=new Set(A.groups.filter(g=>!['piano','bells'].includes(g[0])).flatMap(g=>g[3].split(' ')))
const score={bars:B,lines:A.lines.map(l=>({...l,n:[],r:[],d:[],sl:[],fm:[],sings:sings.has(l.id)})),tempo:A.tempo,first:1,text:{},stage:A.stage}
const plays=id=>!sings.has(id)&&id!=='bells'&&!id.startsWith('piano'),orchAt=t=>{const b=barAt(t)+1;return(A.orch||[]).some(([a,z])=>a<=b&&b<=z)}
const from=i=>B[A.pieces[i][0]-1][4],to=i=>{const z=A.pieces[i][1]-1;return B[z][4]+size(z)},scenes=A.scenes.map(s=>({...s,t0:B[s.a-1][4],t1:B[s.z-1][4]+size(s.z-1)}))
const sceneAt=t=>{let i=scenes.length-1;while(i&&scenes[i].t0>t+1e-6)i--;return i}
const index=Object.fromEntries(A.lines.map((l,i)=>[l.id,i])),got=new Map();let host=null,shown='',want=''
/* ---------- one section */
function open(P){
 const x=P.x,on=(w,odd)=>{for(let i=0;i<w.length;i+=2)w[i]+=x;return w}
 P.on=P.at.map(([t,v])=>[t,v+x])
 for(const id in P.lines){const l=P.lines[id];l.n=l.n.map((n,i)=>{const a=l.x?.[i]||[0,''];return[n[0]+P.a-1,n[1],n[2],n[3],n[4],a[0],a[1],...n.slice(5)]})
  for(const k of 'glbspdt')l[k]??=[];l.h.forEach(v=>v&&(v[1]+=x));l.g.forEach(v=>v[1]+=x);l.d.forEach(v=>v[0]+=x);l.t.forEach(v=>v[0]+=x);for(const k of 'lbsp')l[k].forEach(v=>on(v));host?.stage.gauge(l,!!l.sy)}
 return P
}
function get(i){let g=got.get(i);if(g){got.delete(i);got.set(i,g);return g}
 g={i,P:null};g.wait=fetch(`${dir}-${i}.json`).then(r=>{if(!r.ok)throw Error(r.status);return r.json()}).then(P=>g.P=open(P)).catch(e=>{got.delete(i);throw e});g.wait.catch(()=>{});got.set(i,g)
 // sections far away are let go, unless they hold a note that has been moved
 if(got.size>16)for(const [k,o] of got){if(Math.abs(k-i)<4||o.P&&Object.values(o.P.lines).some(l=>l.n.some(n=>n.b)))continue;got.delete(k);if(got.size<=16)break}
 return g}
const at=t=>{let i=A.pieces.length-1;while(i&&from(i)>t+1e-6)i--;return i}
/* which sections the page needs around a moment: about 30 bars back and 50 on. The next one is fetched ahead of time */
function around(t){const b=barAt(t),o=[];A.pieces.forEach(([a,z],i)=>{if(z>=b-28&&a<=b+50)o.push(i)});return o}
const barAt=t=>{let a=0,b=B.length-1;while(a<b){const m=a+b+1>>1;B[m][4]<=t+1e-6?a=m:b=m-1}return a}
function near(t){const need=around(t),k=need.join();if(k!==want){want=k;need.forEach(i=>{const g=get(i);if(!g.P)g.wait.then(()=>want===k&&join_()).catch(()=>setTimeout(()=>{if(want===k&&host){want='';near(host.core.pos)}},3000))});const n=need.at(-1)+1;if(n<A.pieces.length)get(n)}
 join_()}
function join_(){
 const on=want.split(',').filter(Boolean).map(i=>got.get(+i)).filter(g=>g?.P).map(g=>g.P),solo=!!host?.core.piano,k=on.map(P=>P.a).join()+solo;if(k===shown||!host)return;shown=k
 const E0=()=>({h:[],g:[],l:[],b:[],s:[],p:[],d:[],t:[],up:4,dn:6,ly:0}),lines=A.lines.map(()=>({n:[],sy:null,me:[],E:null})),text={}
 for(const P of on){Object.assign(text,P.text);for(const id in P.lines){if(P.orch&&(solo?plays(id):id.startsWith('piano')||id==='bells'&&(index.bell1??index.thunder)!==undefined))continue // orchestra or piano, never both; the same for the bells and the thunder of the two scores
  const l=P.lines[id],o=lines[index[id]],n0=o.n.length,E=o.E??=E0();o.n=o.n.concat(l.n)
  if(l.sy){o.sy??={};for(const i in l.sy)o.sy[+i+n0]=l.sy[i];for(const i of l.me||[])o.me.push(i+n0);E.ly=Math.max(E.ly,l.ly)}
  for(const k of 'hglbspdt')E[k]=E[k].concat(l[k]);E.up=Math.max(E.up,l.up);E.dn=Math.max(E.dn,l.dn)}}
 lines.forEach(o=>o.sy??=undefined);const here=on.find(P=>P.a<=barAt(host.core.pos)+1&&P.z>barAt(host.core.pos))
 host.feed({lines,text,at:on.flatMap(P=>P.on),gap:here?.gap||on.find(P=>P.gap)?.gap});api.fed?.()
}
/* ---------- the coarse picture of one scene, or of the whole act */
function picture(cv,list,colour,pad=0){
 const W=cv.clientWidth,H=cv.clientHeight;if(!W)return;const wt=s=>s.ok?s.t1-s.t0:s.about_bars*4.2,sum=list.reduce((n,s)=>n+wt(s),0),L=new Map;let run=0;for(const s of list){L.set(s,run/sum*W);run+=wt(s)}const q=Math.min(2,devicePixelRatio||1),c=cv.getContext('2d');cv.width=W*q;cv.height=H*q;c.scale(q,q);let sc=list[0];const X=t=>L.get(sc)+(t-sc.t0)/(sc.t1-sc.t0)*wt(sc)/sum*W,h=H-pad,Y=m=>h-h*.06-(m-26)/(96-26)*h*.88
 for(const s of list){sc=s;const g=c.createLinearGradient(X(s.t0),0,X(s.t1),0),[a,b]=tint(s);g.addColorStop(0,a);g.addColorStop(1,b);c.fillStyle=g;c.fillRect(X(s.t0),0,X(s.t1)-X(s.t0)+1,H)
  if(!s.ok){c.strokeStyle='#182e2b45';c.lineWidth=1;c.beginPath();for(let x=X(s.t0)-H;x<X(s.t1);x+=9){c.moveTo(x,H);c.lineTo(x+H,0)}c.save();const p=new Path2D;p.rect(X(s.t0),0,X(s.t1)-X(s.t0),H);c.clip(p);c.stroke();c.restore();continue}
  c.lineCap='round';for(const pass of [0,1])for(const id in s.over){const v=sings.has(id);if(+v!==pass)continue;const o=s.over[id];let t=0;c.strokeStyle=colour(id);c.globalAlpha=v?.95:id.startsWith('piano')?.2:.5;c.lineWidth=(v?3.4:1.6)*Math.min(1,.45+H/160);c.beginPath();for(let i=0;i<o.length;i+=3){t+=o[i];const x=X(s.t0+t),y=Y(o[i+2]);c.moveTo(x,y);c.lineTo(Math.max(x+.7,X(s.t0+t+o[i+1])-.8),y)}c.stroke()}
  c.globalAlpha=1}
}
const TINT=[['#f9e8c4','#e7d3c4'],['#e3ead2','#f6e7bd'],['#f3e3bd','#ead0b4'],['#d8e6e6','#e9e4cf'],['#ddd9d0','#e6d2b4'],['#ecc9ba','#dccdd8'],['#e8e2ee','#f3d3ae'],['#e4dcea','#d5dbe0']],tint=s=>TINT[scenes.indexOf(s)%TINT.length]
const wash=scenes.flatMap(s=>[[s.t0/T,tint(s)[0]],[Math.min(1,s.t1/T-1e-6),tint(s)[1]]])
/* ---------- sound: a recording where there is one (the prelude), the sampled players from there on */
const SPECIAL={tr:{timpani:'timpaniRoll'},pizz:{celli:'celliPizz',basses:'celliPizz',violins:'violinsPizz'}} // as in sound.js
/* tapes: the recordings, in order: first and last bar, clock [quarter notes from its start, seconds], files for each sound. singers: how strongly the sampled singers sing over it (a sampler's strength counts twice in dB), one number or a list of [from bar, number]. size: seconds in a piece, if not 20. fade: it goes on beyond its last bar, so it is taken down there. ring: seconds the last chord rings on after the end of the act */
const engine=tapes=>m=>{
 const line=(c,v,i)=>{let a=1,b=c.length-1;while(a<b){const k=a+b>>1;c[k][i]<v?a=k+1:b=k}const p=c[a-1],n=c[a];return p[1-i]+(n[1-i]-p[1-i])*(v-p[i])/(n[i]-p[i])}
 const sec=[],R=tapes.map(r=>({...r,q0:B[r.a-1][4],q1:B[r.z-1][4]+size(r.z-1)}));let s=0
 B.forEach((b,i)=>{const r=R.find(r=>i+1>=r.a&&i<r.z);if(r&&i+1===r.a){r.t0=s;r.len=line(r.clock,r.q1-r.q0,0)}if(r){sec.push(r.t0+line(r.clock,b[4]-r.q0,0));s=r.t0+r.len}else{sec.push(s);s+=size(i)*60/b[3]}})
 const end=s,Base=Tape([[0,0],[1,1]],{})(m),Plain=m.StudySound.prototype,atQ=q=>R.find(r=>q>=r.q0-1e-6&&q<r.q1-1e-6),atS=v=>R.find(r=>v>=r.t0&&v<r.t0+r.len)
 const beat=v=>{const r=atS(v);if(r)return Math.min(r.q1-.001,r.q0+line(r.clock,v-r.t0,1));let a=0,b=B.length-1;while(a<b){const k=a+b+1>>1;sec[k]<=v?a=k:b=k-1}return Math.min(T-.001,B[a][4]+(v-sec[a])*B[a][3]/60)}
 return class extends Base{
  constructor(...a){super(...a);this.endSec=end;this.from=0}
  sec(q){if(q>=T)return end;const r=atQ(q);if(r)return r.t0+line(r.clock,Math.max(0,q-r.q0),0);const i=barAt(q);return sec[i]+(q-B[i][4])*60/B[i][3]}
  bar(q){return this.bars[barAt(q)]}
  at(v){const q=beat(v),b=this.bars[barAt(q)];return{bar:b.n,beat:q-b.start}}
  aim(q){this.from=this.sec(q)}
  usable(r){return!!r&&this.speed===1&&!this.broken&&!!r.files[this.sound]&&!this.part}
  tracks(){return R.filter(r=>r.files[this.sound]).map(r=>({t0:r.t0,len:r.len,size:r.size||20,url:r.files[this.sound],fade:r.fade}))}
  // for one player: a little later and a little earlier, as notes are made ahead of time and ring on
  taped(id){const t=this.playing?this.pos():this.from,r=atS(t);return this.usable(r)&&(!id||plays(id)&&t<r.t0+r.len-2&&(t>r.t0+3||!r.t0))}
  needs(){return this.sound!=='piano'&&atS(this.from)&&!this.taped()?[...new Set(Object.values(m.VOICES).map(v=>v[0]).filter(v=>v!=='choir')),'timpaniRoll','celliPizz','violinsPizz']:['piano',...this.sound==='piano'?[]:this.players(this.from-1,this.from+20)]}
  // the instruments that play between two moments, where the orchestra is in the notes and not in a recording
  players(a,z){const o=new Set;for(const n of this.notes)if(n.a<z&&n.z>a&&(sings.has(n.line)||plays(n.line)&&!this.usable(atQ(n.t)))){let i=m.VOICES[n.line][0];for(const k of n.marks)i=SPECIAL[k]?.[i]||i;if(i!=='piano')o.add(i)}return[...o]}
  // what comes later is fetched while the music plays
  ahead(){if(this.sound==='piano')return;const o=this.players(0,1/0);if(o.length)this.orch.load(o).catch(()=>{})}
  load(f){if(this.taped()){this.pianoIn().catch(()=>{});const o=this.players(this.from-1,this.from+20);return o.length?this.orch.load(o,{onProgress:f}):Promise.resolve()}const n=this.needs();if(n[0]!=='piano')return this.orch.load(n,{onProgress:f});return n.length<2?this.pianoIn(f):this.orch.load(n.slice(1),{onProgress:f}).then(()=>this.pianoIn())}
  // ten short piano notes are here in a moment; the whole piano takes their place as soon as it has come
  async pianoIn(f){const o=this.orch;if(!o.has('piano')){await o.load(['pianoFirst'],{onProgress:f});if(!o.has('piano')&&o.has('pianoFirst'))o.ready.set('piano',o.ready.get('pianoFirst'))}const all=o.load(['piano']);if(!o.has('piano'))await all}
  async play(a,z,o={}){
   this.halt();if(o.speed)this.speed=o.speed;const b=this.bars[a-1],p=this.sec(b.start+(o.from?.beat||0));this.from=p
   if(this.taped()){const c=this.first(p);try{await c.ready}catch(e){console.warn('recording unavailable',e);this.broken=true}}
   await this.load(o.onProgress);if(this.taped())this.lit?.length&&this.all();if(o.lines)this.setLines(o.lines);this.loop=false;this.A=b.sec;this.Z=end+(R.find(r=>r.q1>T-1e-3&&this.usable(r))?.ring||1.5);this.ctx.resume();this.playing=true;this.replan(p);this.frame();this.ahead()
  }
  all(){return this.orch.load([...new Set(Object.values(m.VOICES).map(v=>v[0]).filter(v=>v!=='choir'))]).catch(()=>{})}
  lean(){if(this.lit?.length&&this.playing&&this.taped()&&!this.orch.has('violins'))this.all().then(()=>this.playing&&super.lean());else super.lean()}
  // where a recording ends, the sampled players of the same names come up
  tick(){const on=this.taped('vn1');if(on!==this.under){this.under=on;for(const x of Object.values(this.buses||{}))x.b.fade(1.6*m.VOICES[x.line][2]*this.level(x.line),.06)}super.tick()}
  sing(n,...a){const q=sings.has(n.line)&&atQ(n.t);if(q?.singers&&this.usable(q)){const f=q.singers.findLast?.(x=>n.t>=B[x[0]-1][4]-1e-6)?.[1]??q.singers;n={...n,v:n.v*f,w:n.w*f}}
   const r=plays(n.line)&&!this.lit?.includes(n.line)&&atQ(n.t)
   // a note tied over the end of a recording is held on by the samples
   // (unless the next recording begins right there and holds it itself)
   if(this.usable(r)){let e=r.t0+r.len,x;while((x=atS(e+.001))&&this.usable(x))e=x.t0+x.len;if(a[0]<e-1e-4){if(n.z<e+.3)return;a[0]=e}}
   if(this.sound==='piano'||!n.marks.includes('fp')||a[0]!==n.a)return Plain.sing.call(this,n,...a)
   // fp: struck hard, soft at once
   const g=this.ctx.createGain(),at=Math.max(this.when(...a),this.ctx.currentTime)+.12;g.gain.setValueAtTime(1,at);g.gain.setTargetAtTime(.5,at,.12)
   Plain.sing.call(Object.create(this,{bus:{value:(...b)=>(g.connect(this.bus(...b).input),{input:g})}}),{...n,v:.74,w:.74},...a)}
  // the notes in use have changed: go on from the next one that has not been struck yet
  feed(d){const o=this.notes,next=o[this.i]?.a??(o.length?o.at(-1).a+1e-4:0)
   this.notes=d.lines.flatMap(l=>l.notes.filter(n=>!n.tied).map(n=>{const t=B[n.bar-1][4]+n.beat;return{line:l.id,midi:n.midi,t,a:this.sec(t),z:this.sec(Math.min(t+n.sounds,T)),v:n.dyn,w:n.dynEnd??n.dyn,marks:n.marks||[]}})).sort((x,y)=>x.a-y.a);
   // the thunder machine rolls on through bars of the same loudness
   for(let i=0,h;i<this.notes.length;i++){const n=this.notes[i];if(n.line!=='thunder')continue;if(h&&h.v===n.v&&Math.abs(h.z-n.a)<.01){h.z=n.z;this.notes.splice(i--,1)}else h=n}
   if(!this.playing)return this.ahead()
   this.i=this.notes.findIndex(n=>n.a>=next-1e-5);if(this.i<0)this.i=this.notes.length;clearTimeout(this.timer);this.tick();this.ahead()}
 }
}
// seconds of a scene at our speeds, for its length on the page
const secs=()=>scenes.map(s=>{if(!s.ok)return s.about_bars*3.5;let v=0;for(let i=s.a-1;i<s.z;i++)v+=size(i)*60/B[i][3];return v})
const api={A,orchAt,score,scenes,sceneAt,near,picture,engine,wash,secs,tint,glyphs:A.glyphs,x:A.x,xn:A.xn,far:46*1300,reach:A.reach,sings,T,barAt,join(h){host=h;near(h.core.pos)},
 ready:t=>Promise.all([get(at(t)).wait]).then(()=>near(t)),
 // bar numbers run through the act as far as it is typed without a break, then start at 1 in every scene
 num:i=>{const s=scenes.findLast(s=>s.a-1<=i);return s.ok?i-s.a+1+s.first:null},
 // in a part that is not typed yet: that part, and the next one that is
 gap:t=>{const i=sceneAt(t);return scenes[i].ok?null:{s:scenes[i],next:scenes.slice(i).find(s=>s.ok)}}}
return api
}
