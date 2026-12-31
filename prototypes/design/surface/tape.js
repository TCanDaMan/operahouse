/* A finished recording under the score. It is cut into 20-second pieces that overlap by a tenth of a second, so it starts fast and any bar is close.
   It runs on the same clock as the sampled players (StudySound), so a line you hold can sound over it. clock: [quarter notes, seconds]. */
const Tape=(clock,files)=>m=>{
const LEN=20,LAP=.05,find=(v,i)=>{let a=1,b=clock.length-1;while(a<b){const k=a+b>>1;clock[k][i]<v?a=k+1:b=k}return a}
const line=(v,i,o)=>{const k=find(v,i),p=clock[k-1],q=clock[k];return p[o]+(q[o]-p[o])*(v-p[i])/(q[i]-p[i])}
return class extends m.StudySound{
 constructor(...a){super(...a);for(const b of this.bars){b.sec=this.sec(b.start);b.spb=(this.sec(b.start+b.time[0])-b.sec)/b.time[0]}this.endSec=clock.at(-1)[1];this.cuts=new Map();this.rolling=[];this.main=this.ctx.createGain();this.main.connect(this.ctx.destination)}
 sec(q){return line(q,0,1)}
 at(s){const q=line(Math.min(s,clock.at(-1)[1]-.001),1,0),b=this.bar(q);return{bar:b.n,beat:q-b.start}}
 // a recording has everyone in it: slower, or with players left out, it hands over to the samples
 taped(){return this.speed===1&&!this.broken&&!!files[this.sound]&&!this.part}
 cut(i){
  const k=this.sound+i;if(i<0||i*LEN>=this.endSec)return null;let c=this.cuts.get(k);if(c)return c
  c={i,at:Math.max(0,i*LEN-LAP),buf:null};c.ready=fetch(files[this.sound]+i+'.mp3').then(r=>{if(!r.ok)throw Error(r.status);return r.arrayBuffer()}).then(b=>this.ctx.decodeAudioData(b)).then(b=>c.buf=b).catch(e=>{this.cuts.delete(k);throw e})
  c.ready.catch(()=>{});this.cuts.set(k,c);while(this.cuts.size>5)this.cuts.delete(this.cuts.keys().next().value);return c
 }
 load(o){const all=super.load.bind(this);if(this.taped())return Promise.resolve();return all(o)}
 async play(from,to,o={}){
  this.halt();if(o.speed)this.speed=o.speed;const a=this.bars[from-1],p=o.from?this.sec(a.start+o.from.beat):a.sec
  if(this.taped()){const c=this.cut(Math.floor(p/LEN));try{await c.ready}catch(e){console.warn('recording unavailable',e);this.broken=true}}
  if(!this.taped())await super.load(o.onProgress);else super.load().catch(()=>{})
  if(o.stale?.())return
  if(o.lines)this.setLines(o.lines);this.loop=false;this.A=a.sec;this.Z=this.endSec+1.5;this.whole=true;this.ctx.resume();this.playing=true;this.replan(p);this.frame()
 }
 still(){for(const r of this.rolling){r.g.gain.cancelScheduledValues(0);r.g.gain.setTargetAtTime(0,this.ctx.currentTime,.02);try{r.s.stop(this.ctx.currentTime+.12)}catch{}}this.rolling=[]}
 halt(){super.halt();if(this.rolling)this.still()}
 replan(p){if(!this.keep)this.still();super.replan(p)}
 // only the sampled players change; the recording runs on underneath, softer
 lean(){const near=this.lit?.length&&this.orch.has('violins');this.main.gain.setTargetAtTime(near?.3:1,this.ctx.currentTime,.07);if(this.playing&&this.taped()){const p=this.pos();clearTimeout(this.timer);this.hush();this.struck=new Map();this.i=this.notes.findIndex(n=>n.a>=p);if(this.i<0)this.i=this.notes.length
   for(const n of this.notes){if(n.a>=p)break;if(n.z>p+.05)this.sing(n,p,0)}this.tick()}}
 // the last chord rings out: to the end of the recording, or a moment longer than the samples are held
 tick(){
  if(this.whole&&this.taped()){const c=this.cuts.get(this.sound+Math.floor((this.endSec-.001)/LEN));if(c?.buf)this.Z=Math.max(this.endSec,c.at+c.buf.duration-.05)}
  super.tick();if(!this.playing||!this.taped())return
  const now=this.ctx.currentTime,p=this.pos()
  for(let i=Math.floor(p/LEN);i*LEN<p+4;i++){const c=this.cut(i);if(!c)break;if(!c.buf||this.rolling.some(r=>r.c===c))continue
   const s=this.ctx.createBufferSource(),g=this.ctx.createGain();s.buffer=c.buf;s.connect(g).connect(this.main);const at=Math.max(now+.005,this.when(c.at,0)),off=(at-this.t0)*this.speed+this.u0-c.at;if(off>=c.buf.duration)continue
   g.gain.setValueAtTime(0,at);g.gain.linearRampToValueAtTime(1,at+(off<LAP?LAP*2-off:.03));const out=this.when((i+1)*LEN-LAP,0);if(out>at+.1&&(i+1)*LEN<this.endSec){g.gain.setValueAtTime(1,out);g.gain.linearRampToValueAtTime(0,out+LAP*2)}
   s.start(at,Math.max(0,off));const r={c,s,g};this.rolling.push(r);s.onended=()=>{this.rolling=this.rolling.filter(x=>x!==r);g.disconnect()}}
  this.cut(Math.floor(p/LEN)+1)
 }
 sing(n,...a){if(this.taped()&&!this.level(n.line))return;return super.sing(n,...a)}
}}
