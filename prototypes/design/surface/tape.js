/* A finished recording under the score. It is cut into pieces of 20 seconds (or r.size) that overlap by a tenth of a second, so it starts fast and any bar is close.
   It runs on the same clock as the sampled players (StudySound), so a line you hold can sound over it. clock: [quarter notes, seconds]. */
const Tape=(clock,files)=>m=>{
const LAP=.05,find=(v,i)=>{let a=1,b=clock.length-1;while(a<b){const k=a+b>>1;clock[k][i]<v?a=k+1:b=k}return a}
const line=(v,i,o)=>{const k=find(v,i),p=clock[k-1],q=clock[k];return p[o]+(q[o]-p[o])*(v-p[i])/(q[i]-p[i])}
return class extends m.StudySound{
 constructor(...a){super(...a);for(const b of this.bars){b.sec=this.sec(b.start);b.spb=(this.sec(b.start+b.time[0])-b.sec)/b.time[0]}this.endSec=clock.at(-1)[1];this.cuts=new Map();this.rolling=[];this.main=this.ctx.createGain();this.main.connect(this.ctx.destination)}
 sec(q){return line(q,0,1)}
 at(s){const q=line(Math.min(s,clock.at(-1)[1]-.001),1,0),b=this.bar(q);return{bar:b.n,beat:q-b.start}}
 // a recording has everyone in it: slower, or with players left out, it hands over to the samples
 taped(){return this.speed===1&&!this.broken&&!!files[this.sound]&&!this.part}
 // the recordings there are, on the clock of the piece: where each starts, how long it lasts, its files. An act can have several (act.js)
 tracks(){return[{t0:0,size:20,len:this.endSec,url:files[this.sound]}]}
 cut(r,i){
  const k=r.url+i;if(i<0||i*r.size>=r.len)return null;let c=this.cuts.get(k);if(c)return c
  c={i,at:r.t0+Math.max(0,i*r.size-LAP),buf:null};c.ready=fetch(k+'.mp3').then(r=>{if(!r.ok)throw Error(r.status);return r.arrayBuffer()}).then(b=>this.ctx.decodeAudioData(b)).then(b=>c.buf=b).catch(e=>{this.cuts.delete(k);throw e})
  c.ready.catch(()=>{});this.cuts.set(k,c);while(this.cuts.size>(r.size>40?3:5))this.cuts.delete(this.cuts.keys().next().value);return c
 }
 // the piece that sounds at one moment
 first(p){const r=this.tracks().find(r=>p>=r.t0&&p<r.t0+r.len);return r&&this.cut(r,Math.floor((p-r.t0)/r.size))}
 load(o){const all=super.load.bind(this);if(this.taped())return Promise.resolve();return all(o)}
 async play(from,to,o={}){
  this.halt();if(o.speed)this.speed=o.speed;const a=this.bars[from-1],p=o.from?this.sec(a.start+o.from.beat):a.sec
  if(this.taped()){const c=this.first(p);try{await c.ready}catch(e){console.warn('recording unavailable',e);this.broken=true}}
  if(!this.taped())await super.load(o.onProgress);else super.load().catch(()=>{})
  if(o.stale?.())return
  if(o.lines)this.setLines(o.lines);this.loop=false;this.A=a.sec;this.Z=this.endSec+1.5;this.whole=true;this.ctx.resume();this.playing=true;this.replan(p);this.frame()
 }
 // taken down on a gain of its own, so that a fade under way goes on and nothing jumps
 still(){const t=this.ctx.currentTime;for(const r of this.rolling){r.o.gain.setTargetAtTime(0,t,.015);try{r.s.stop(t+.15)}catch{}}this.rolling=[]}
 halt(){super.halt();if(this.rolling)this.still()}
 replan(p){if(!this.keep)this.still();super.replan(p)}
 // only the sampled players change; the recording runs on underneath, softer
 lean(){const near=this.lit?.length&&this.orch.has('violins');this.main.gain.setTargetAtTime(near?.3:1,this.ctx.currentTime,.07);if(this.playing&&this.taped()){const p=this.pos();clearTimeout(this.timer);this.hush();this.struck=new Map();this.i=this.notes.findIndex(n=>n.a>=p);if(this.i<0)this.i=this.notes.length
   for(const n of this.notes){if(n.a>=p)break;if(n.z>p+.05)this.sing(n,p,0)}this.tick()}}
 // the last chord rings out: to the end of the recording, or a moment longer than the samples are held
 tick(){
  if(this.whole&&this.taped()){const[r]=this.tracks(),c=this.cuts.get(r.url+Math.floor((r.len-.001)/r.size));if(c?.buf)this.Z=Math.max(this.endSec,c.at+c.buf.duration-.05)}
  super.tick();if(!this.playing||this.speed!==1||this.broken||this.part)return
  const now=this.ctx.currentTime,p=this.pos()
  for(const r of this.tracks()){const LEN=r.size,e=r.t0+r.len;for(let i=Math.floor(Math.max(0,p-r.t0)/LEN);i*LEN<r.len&&r.t0+i*LEN<p+LEN+4;i++){
   const c=this.cut(r,i);if(!c)break;if(!c.buf||c.at>p+4||p>=e||this.rolling.some(r=>r.c===c))continue
   const at=Math.max(now+.005,this.when(c.at,0)),off=(at-this.t0)*this.speed+this.u0-c.at,dur=c.buf.duration,next=(i+1)*LEN<r.len,out=this.when(next?r.t0+(i+1)*LEN-LAP:e,0),last=at+dur-off
   // every start, join and end has a short fade: a wave that begins or stops at once is heard as a pop
   if(off>=dur-.06||next&&at>out-.05)continue // too little left of this piece, the next one begins here
   const s=this.ctx.createBufferSource(),g=this.ctx.createGain(),o=this.ctx.createGain();s.buffer=c.buf;s.connect(g).connect(o).connect(this.main)
   g.gain.value=0;g.gain.setValueAtTime(0,at);g.gain.linearRampToValueAtTime(1,at+(i&&off<LAP?LAP*2-off:i||off>.02?.03:.012))
   if(next){g.gain.setValueAtTime(1,out);g.gain.linearRampToValueAtTime(0,out+LAP*2)}
   else{const from=Math.max(out,at+.05),low=r.fade&&last-.02>from;if(low)g.gain.setTargetAtTime(0,from,.5);g.gain.setValueAtTime(low?Math.exp((from-last+.02)/.5):1,last-.02);g.gain.linearRampToValueAtTime(0,last)}
   s.start(at,Math.max(0,off));const x={c,s,g,o};this.rolling.push(x);s.onended=()=>{this.rolling=this.rolling.filter(y=>y!==x);g.disconnect();o.disconnect()}}}
 }
 sing(n,...a){if(this.taped()&&!this.level(n.line))return;return super.sing(n,...a)}
}}
