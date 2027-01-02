// clicks made by the player itself: recordings replaced by a pure tone. node pop.js PORT
const {chromium}=require('playwright');const F=200,SR=48000
const wav=(at,len)=>{const n=Math.round(len*SR),b=Buffer.alloc(44+n*2);b.write('RIFF',0);b.writeUInt32LE(36+n*2,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(1,22);b.writeUInt32LE(SR,24);b.writeUInt32LE(SR*2,28);b.writeUInt16LE(2,32);b.writeUInt16LE(16,34);b.write('data',36);b.writeUInt32LE(n*2,40);for(let i=0;i<n;i++)b.writeInt16LE(Math.round(16000*Math.cos(2*Math.PI*F*(at+i/SR))),44+i*2);return b}
;(async()=>{const b=await chromium.launch({args:['--autoplay-policy=no-user-gesture-required']});const p=await(await b.newContext({viewport:{width:1200,height:760}})).newPage();p.on('pageerror',e=>console.log('ERR',e.message))
await p.route(/mix-320\/\d+\.mp3/,r=>{const u=r.request().url(),i=+u.match(/(\d+)\.mp3/)[1],z=/prelude/.test(u)?20:80;r.fulfill({body:wav(Math.max(0,i*z-.05),z+.1),contentType:'audio/wav'})})
await p.goto(`http://localhost:${process.argv[2]}/`);await p.click('#door button')
const go=async(name,bar,f)=>{await p.evaluate(b=>openAt('act1',b),bar);await p.waitForFunction(()=>P.s.on&&!P.s.core.loading,null,{timeout:60000});
 await p.evaluate(async()=>{const e=P.s.core.rec;window.EE=e;if(!window.NN){const c=e.ctx;const src='registerProcessor("cap",class extends AudioWorkletProcessor{process(i){const x=i[0][0];this.port.postMessage(x?x.slice():new Float32Array(128));return true}})';await c.audioWorklet.addModule(URL.createObjectURL(new Blob([src],{type:'text/javascript'})));window.NN=new AudioWorkletNode(c,'cap');NN.port.onmessage=m=>window.REC?.push(m.data);e.main.connect(NN);NN.connect(c.destination)}window.REC=[]})
 await f();await p.waitForTimeout(500)
 console.log(name.padEnd(36),JSON.stringify(await p.evaluate(([F])=>{const r=REC;REC=null;const n=r.length*128,x=new Float32Array(n);r.forEach((a,i)=>x.set(a,i*128));const k=2*Math.cos(2*Math.PI*F/EE.ctx.sampleRate),hits=[];let last=-1e9,worst=0;for(let i=2;i<n;i++){const d=Math.abs(x[i]-k*x[i-1]+x[i-2]);if(d>worst)worst=d;if(d>.004){if(i-last>200)hits.push([+(i/EE.ctx.sampleRate).toFixed(2),+d.toFixed(3)]);last=i}}return{secs:+(n/EE.ctx.sampleRate).toFixed(1),peak:+x.reduce((m,v)=>Math.max(m,Math.abs(v)),0).toFixed(2),worst:+worst.toFixed(4),hits:hits.slice(0,8)}},[F])))}
const w=t=>p.waitForTimeout(t),seek=s=>p.evaluate(s=>{const e=EE;e.replan(s)},s)
await go('plays on, piece join at 20 s',1,async()=>{await seek(18.5);await w(3000)})
await go('seek just before a join',1,async()=>{for(const s of [19.93,39.97,59.99,80.01,100.03]){await seek(s);await w(450)}})
await go('seek, many places',1,async()=>{for(let i=0;i<14;i++){await seek(3+i*7.31);await w(260)}})
await go('back to the very start',1,async()=>{for(let i=0;i<5;i++){await seek(0);await w(333)}})
await go('pause and go on',5,async()=>{for(let i=0;i<4;i++){await w(300);await p.keyboard.press('Space');await w(400);await p.keyboard.press('Space')}})
await go('seek during a fade',1,async()=>{for(let i=0;i<8;i++){await seek(19.4);await w(520+i*12);await seek(5+i);await w(200)}})
await go('scene join prelude to scene 1',110,async()=>{const t=await p.evaluate(()=>EE.tracks().slice(0,4).map(r=>[r.t0,r.len]));for(const k of [1,2,3]){await seek(t[k][0]-1.2);await w(2600)}})
await go('start of scenes',111,async()=>{const t=await p.evaluate(()=>EE.tracks().map(r=>r.t0));for(const s of t){await seek(s);await w(350)}})
await go('hold a line and let go',104,async()=>{await p.mouse.move(700,420);await p.mouse.down();await w(1500);await p.mouse.up();await w(800)})
await b.close()})()
