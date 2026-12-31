/* The viewer: one canvas and one camera, from the whole prelude down to a single note.
   Far out it is the drawn picture (time across, pitch up). Closer, every line slides to its own row as a ribbon.
   Closer still the engraved notes appear on the ribbons. Engraving: engraving.json, drawn beforehand by Verovio (engrave/). */
const Stage=({B,LN,T,colour,clefAt,keyOf,tempo,places,says,state})=>{
const INK='#182e2b',PAPER='#fbf8f0',RED='#be3b21',SP=40,still=matchMedia('(prefers-reduced-motion:reduce)')
const lerp=(a,b,t)=>a+(b-a)*t,clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),ease=t=>t<.5?4*t*t*t:1-(-2*t+2)**3/2,step=(v,a,b)=>{const t=clamp((v-a)/(b-a),0,1);return t*t*(3-2*t)}
let cv,c,front,base=document.createElement('canvas'),back=base.getContext('2d'),kept='',W=0,H=0,eng=null,asked=false,cam=null,fly=null,raf=0,rows=[],rowsH=1,noise=null,held=0,scrubbing=false,glow=0
const U0=965

/* ---------- where things are: time to engraved x, one entry per moment that has a note */
let at=[[0,U0],[T,144000]],XT=144000
const seek=(a,v,k)=>{let l=0,r=a.length;while(l<r){const m=l+r>>1;(k?k(a[m]):a[m])<v?l=m+1:r=m}return l}
const X=t=>{const i=clamp(seek(at,t,v=>v[0]),1,at.length-1),p=at[i-1],q=at[i];return p[1]+(q[1]-p[1])*(t-p[0])/(q[0]-p[0])}
function place(){
 LN.forEach((l,k)=>{const E=eng?.lines[k]
  l.n.forEach(n=>{const h=E?.h[n.i];n.x=h?h[1]+24:X(n.at);n.y=h?h[2]:(8-n.h)*SP/2})
  l.s.forEach(n=>{const e=n.at+n[8];n.xe=X(Math.min(T,e))+(eng?14:0);n.nx=null})
  for(let i=0;i<l.s.length;i++){const n=l.s[i],e=n.at+n[8];let best=null;for(let j=i+1;j<l.s.length&&l.s[j].at<e+.03;j++){const m=l.s[j];if(Math.abs(m.at-e)<.03){const d=((m[7]^n[7])&384?50:0)+Math.abs(m[3]-n[3]);if(!best||d<best[0])best=[d,m]}}n.nx=best&&best[1]}
  l.long=Math.max(...l.s.map(n=>n[8]))
 })
}
async function load(){
 if(asked)return;asked=true
 try{const r=await fetch('engraving.json');if(!r.ok)throw Error(r.status);const e=await r.json()
  for(const l of e.lines)for(const k of 'sbp')l[k].forEach(v=>{v.a=Infinity;v.z=-Infinity;for(let i=0;i<v.length;i+=2){v.a=Math.min(v.a,v[i]);v.z=Math.max(v.z,v[i])}})
  e.lines.forEach((l,k)=>{let a=0,b=160;const f=y=>{a=Math.min(a,y);b=Math.max(b,y)};l.h.forEach(v=>v&&f(v[2]));l.l.forEach(v=>{f(v[1]);f(v[3])});l.s.forEach(v=>{for(let i=1;i<v.length;i+=2)f(v[i])});l.g.forEach(v=>f(v[2]));l.t.forEach(v=>f(v[1]-20));l.up=-a/SP;l.dn=b/SP})
  e.bars[0]=U0;XT=e.bars.at(-1)+20;at=[[0,Math.min(e.at[0][1]-154,1127)],...e.at.filter(v=>v[0]>0),[T,e.bars.at(-1)]].map(([t,x])=>[t,x+24]);eng=e
 }catch(err){console.warn('engraving unavailable',err);asked=false}
 place();arrange(true);need()
}
place()

/* ---------- glyphs, drawn once per size and then stamped */
const stamps=new Map()
function stamp(g,sp,color){
 const L=Math.ceil(Math.log(sp*Math.min(2,devicePixelRatio||1))/Math.log(1.35)),key=g+'|'+L+color;let s=stamps.get(key);if(s)return s
 const d=eng.glyphs[g][1],n=d.match(/-?\d+(?:\.\d+)?/g).map(Number);let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9
 // V and H would break the pairing; the font uses only M L Q C Z
 for(let i=0;i<n.length;i+=2){x0=Math.min(x0,n[i]);x1=Math.max(x1,n[i]);y0=Math.min(y0,n[i+1]);y1=Math.max(y1,n[i+1])}
 const q=1.35**L*.00288*250/180,p=2,o=document.createElement('canvas');o.width=Math.ceil((x1-x0)*q)+p*2;o.height=Math.ceil((y1-y0)*q)+p*2
 const k=o.getContext('2d');k.translate(p-x0*q,p+y1*q);k.scale(q,-q);k.fillStyle=color;k.fill(new Path2D(d))
 s={o,x:(x0*q-p)/1.35**L,y:(-y1*q-p)/1.35**L,w:o.width/1.35**L,h:o.height/1.35**L};if(stamps.size>500)stamps.clear();stamps.set(key,s);return s
}
const put=(g,x,y,sp,color=INK)=>{const s=stamp(g,sp,color);c.drawImage(s.o,x+s.x*sp,y+s.y*sp,s.w*sp,s.h*sp)}
const G=k=>eng.glyphs.findIndex(g=>g[0]===k)

/* ---------- rows: the lines on show, the rest folded away */
function arrange(now){
 const on=new Set(state.shown());let y=0,prev=-1
 rows=LN.map((l,k)=>{const r=rows[k]||{y:0,v:0},E=eng?.lines[k],show=on.has(l.id)
  if(show){if(prev<0)y=(E?.up??4)+3;else y+=eng&&prev===k-1?(eng.tops[k]-eng.tops[k-1])/SP:(eng?.lines[prev].dn??6)+(E?.up??4)+2.5;prev=k;r.ty=y}else r.ty=y
  r.tv=show?1:0;if(now||still.matches){r.y=r.ty;r.v=r.tv}return r})
 rowsH=y+(eng?.lines[Math.max(0,prev)].dn??6)+2
}
function settle(){let go=false;for(const r of rows){const a=r.ty-r.y,b=r.tv-r.v;if(Math.abs(a)>.02||Math.abs(b)>.01){r.y+=a*.18;r.v+=b*.2;go=true}else{r.y=r.ty;r.v=r.tv}}return go}

/* ---------- the camera: one fixed point (time, row height) held at a place on the glass, and a size */
const least=()=>(W-16)/(XT-U0)*SP,most=()=>Math.min(46,W/9)
const spread=()=>{const a=Math.log(least()*1.35),b=Math.log(clamp((H-40)/rowsH,.8,2.4));return step(Math.log(cam.sp),a,Math.max(a+.7,b))} // 0 picture, 1 rows
const headW=(n,sp)=>{let f=0;const b=state.bar(cam.t);LN.forEach((l,k)=>{if(rows[k].tv)f=Math.max(f,Math.abs(keyOf(l,b)))});return lerp(innerWidth<600?64:78,sp*(4+f*1.05),n)}
const showNotes=(a,sp)=>state.look()===2||!eng?0:a*step(sp,2.2,3.8)
let v={}
function view(){
 const sp=cam.sp,k=sp/SP,a=spread(),n=showNotes(a,sp),PL=lerp(8,headW(n,sp)+10,a),ux=t=>lerp(U0+t/T*(XT-U0),X(t),a)
 let ox=cam.sx-ux(cam.t)*k;ox=clamp(ox,W-8-XT*k,PL-U0*k);cam.sx=ox+ux(cam.t)*k
 const h=rowsH*sp,top=30;let oy=cam.sy-cam.ry*sp;oy=h<=H-top?top+(H-top-h)/2:clamp(oy,H-h,top);cam.sy=oy+cam.ry*sp
 v={sp,k,a,n,PL,ox,oy,ux};return v
}
const xAt=t=>v.ox+v.ux(t)*v.k,picY=m=>H-14-(m-28)/66*(H-46)
const noteX=n=>v.ox+lerp(U0+n.at/T*(XT-U0),n.x,v.a)*v.k,endX=n=>v.ox+lerp(U0+Math.min(T,n.at+n[8])/T*(XT-U0),n.xe,v.a)*v.k
const noteY=(n,r)=>lerp(picY(n[3]),v.oy+(r.y+n.y/SP)*v.sp,v.a)
const timeAt=x=>{let a=0,b=T;for(let i=0;i<30;i++){const m=(a+b)/2;xAt(m)<x?a=m:b=m}return a}
function hold(x,y){view();const t=clamp(timeAt(x),0,T-.01);let ry=(y-v.oy)/v.sp
 if(v.a<.6){const h=near(x,y,60);const k=h?LN.indexOf(h.l):rows.findIndex(r=>r.tv);ry=h?rows[k].ty+h.n.y/SP:rows[Math.max(0,k)].ty+2}
 cam={t,ry,sx:x,sy:y,sp:cam.sp}}
function zoom(f,x=W/2,y=H/2,ms=0){hold(x,y);const sp=clamp(cam.sp*f,least(),most());if(ms)go({...cam,sp},ms);else{fly=null;cam.sp=sp;need()}}
function go(to,ms){
 if(!W)return;if(still.matches)ms=0;view()
 // aim at the target's own point, from wherever that point is now
 const from={t:to.t,ry:to.ry,sp:cam.sp,sx:xAt(to.t),sy:v.oy+to.ry*v.sp};if(!ms){cam=to;fly=null;return need()}
 fly={from,to,t0:performance.now(),ms};cam={...from};need()
}
const readable=()=>innerWidth<=760?7.4:9
function whole(ms=0){go({t:T/2,ry:rowsH/2,sx:W/2,sy:H/2,sp:least()},ms)}
/** Fly to a moment, close enough to read the lines on show. */
function visit(t,ms=1500,sp){
 const n=rows.filter(r=>r.tv).length,fit=(H-34)/rowsH;sp??=n===rows.length?Math.max(.9,fit):clamp(fit,Math.min(4.6,readable()),readable())
 const y=sp*rowsH<H?H/2:30;go({t,ry:sp*rowsH<H?rowsH/2:0,sx:Math.max(W*.3,110),sy:y,sp},ms)
}

/* ---------- drawing */
const need=()=>{if(!raf&&cv)raf=requestAnimationFrame(frame)}
function frame(now){
 raf=0;if(!cv?.isConnected||!W)return
 let more=settle()
 if(fly){const q=clamp((now-fly.t0)/fly.ms,0,1),e=ease(q),f=fly.from,to=fly.to;cam={t:to.t,ry:to.ry,sp:Math.exp(lerp(Math.log(f.sp),Math.log(to.sp),e)),sx:lerp(f.sx,to.sx,e),sy:lerp(f.sy,to.sy,e)};if(q<1)more=true;else fly=null}
 else if(state.on()&&now>held){const p=state.pos();view();const x=xAt(p),aim=Math.max(W*.33,v.PL+30);cam={...cam,t:p,sx:x+(aim-x)*.09,sy:cam.sy};more=true}
 draw();if(more||state.on())need()
}
function wash(){
 const g=c.createLinearGradient(xAt(0),0,xAt(T),0);[[0,'#f9e8c4'],[.17,'#f6dcaf'],[.2,'#ccd2d0'],[.32,'#c3ccd0'],[.36,'#f8ebc6'],[.62,'#fbe6b4'],[.7,'#e7d3c4'],[1,'#d9d8d2']].forEach(([a,b])=>g.addColorStop(a,b))
 c.globalAlpha=1-v.a*.94;c.fillStyle=g;c.fillRect(0,0,W,H)
 if(!noise){noise=document.createElement('canvas');noise.width=noise.height=160;const k=noise.getContext('2d'),im=k.createImageData(160,160);let s=7;for(let i=0;i<im.data.length;i+=4){s=Math.imul(s,1664525)+1013904223>>>0;im.data[i]=im.data[i+1]=im.data[i+2]=s>>>31?255:0;im.data[i+3]=(s>>>8)%34}k.putImageData(im,0,0)}
 c.fillStyle=c.createPattern(noise,'repeat');c.globalAlpha=1-v.a*.8;c.fillRect(0,0,W,H);c.globalAlpha=1
}
function ribbon(l,r,t0,t1,upto){
 const s=l.s;c.beginPath();for(let i=seek(s,t0-l.long,n=>n.at);i<s.length&&s[i].at<t1;i++){const n=s[i];if(n.at+n[8]<t0)continue
  const x=noteX(n),y=noteY(n,r),m=n.nx,xe=endX(n);c.moveTo(x,y)
  if(!m){c.lineTo(Math.max(x+.6,xe-Math.min(6,(xe-x)*.2)),y);continue}
  const x2=noteX(m),w=Math.min((x2-x)*.55,Math.max(5,v.sp*2.4));c.lineTo(x2-w,y);if(v.sp>.3){const y2=noteY(m,r);c.bezierCurveTo(x2-w*.45,y,x2-w*.55,y2,x2,y2)}}
 c.stroke()
}
function draw(){
 view();const {sp,k,a,n,PL,ox,oy}=v,q=Math.min(2,devicePixelRatio||1),key=[sp,ox,oy,W,H,q,!!eng,state.look(),state.shown().length,state.shown()[0],...rows.map(r=>r.v+r.y)].join()
 // the still part is painted once and kept while the camera rests
 c=back;const fresh=key!==kept;kept=key;if(fresh&&(base.width!==cv.width||base.height!==cv.height)){base.width=cv.width;base.height=cv.height}
 if(fresh)paintScore(q)
 c=front;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.drawImage(base,0,0);c.setTransform(q,0,0,q,0,0);paintNow()
}
function paintScore(q){
 const {sp,k,a,n,PL,ox,oy}=v;c.setTransform(q,0,0,q,0,0);c.globalAlpha=1;c.fillStyle=PAPER;c.fillRect(0,0,W,H);wash()
 const t0=timeAt(-20),t1=timeAt(W+20),u0=(-30-ox)/k,u1=(W+30-ox)/k,b0=state.bar(t0),b1=state.bar(t1),look=state.look(),mine=new Set(state.shown()),every=mine.size===LN.length
 c.lineCap='round';c.lineJoin='round'
 const barX=i=>i<B.length?lerp(xAt(B[i][4]),ox+(eng?eng.bars[i]:X(B[i][4]))*k,a):ox+XT*k
 const seen=inSight(mine)
 // staves
 const gap=sp*4*a;if(a>.25&&look!==2){c.strokeStyle='#7d8b83';c.lineWidth=Math.max(.5,sp*.11);c.globalAlpha=(a-.25)/.75*step(sp,1.1,2.4)
  for(const [,r] of seen){if(r.v<.05)continue;c.globalAlpha=r.v*(a-.25)/.75*step(sp,1.1,2.4);c.beginPath();for(let i=0;i<5;i++){const y=oy+(r.y+i)*sp;c.moveTo(Math.max(0,barX(0)),y);c.lineTo(Math.min(W,ox+XT*k),y)}for(let b=b0;b<=b1+1;b++){const x=barX(b);c.moveTo(x,oy+r.y*sp);c.lineTo(x,oy+(r.y+4)*sp)}c.stroke()}}
 if(barX(b0+1)-barX(b0)>12){c.globalAlpha=.16*(look===2?1:1-n);c.strokeStyle=INK;c.lineWidth=1;c.beginPath();for(let b=b0;b<=b1+1;b++){c.moveTo(barX(b),28);c.lineTo(barX(b),H)}c.stroke()}
 // ribbons
 const wide=Math.max(1.8,lerp(2.6,Math.max(1.6,sp*lerp(.95,look===1?1.9:.95,n)),a)),rib=look===1?lerp(.85,.3,n):look===2?.8:lerp(.85,0,n)
 if(rib>.01)for(const pass of [0,1])for(const [l,r] of seen){if(!!pass!==mine.has(l.id))continue
  c.strokeStyle=colour(l.id);c.globalAlpha=rib*r.o*(every?lerp(.62,1,a):1);c.lineWidth=wide;ribbon(l,r,t0,t1)}
 // the engraved notes
 if(n>.01&&eng)for(const [l,r,i] of seen){if(r.v<.05)continue
  const E=eng.lines[i],Y=y=>oy+r.y*sp+y*k,Q=x=>ox+x*k;c.globalAlpha=n*r.v
  const run=(arr,j,f)=>{for(let z=seek(arr,u0-200,w=>w[j]);z<arr.length&&arr[z][j]<u1;z++)f(arr[z])}
  c.strokeStyle=c.fillStyle=INK;c.lineCap='butt'
  c.lineWidth=Math.max(.6,sp*.11);c.beginPath();run(E.l,0,w=>{if(w[1]!==w[3]){c.moveTo(Q(w[0]),Y(w[1]));c.lineTo(Q(w[2]),Y(w[3]))}});c.stroke()
  c.lineWidth=Math.max(.6,sp*.15);c.beginPath();run(E.l,0,w=>{if(w[1]===w[3]){c.moveTo(Q(w[0]),Y(w[1]));c.lineTo(Q(w[2]),Y(w[3]))}});c.stroke()
  c.beginPath();for(const w of E.b)if(w.z>u0&&w.a<u1){c.moveTo(Q(w[0]),Y(w[1]));for(let z=2;z<w.length;z+=2)c.lineTo(Q(w[z]),Y(w[z+1]));c.closePath()}
  for(const w of E.s)if(w.z>u0&&w.a<u1){c.moveTo(Q(w[0]),Y(w[1]));for(let z=2;z+5<w.length;z+=6)c.bezierCurveTo(Q(w[z]),Y(w[z+1]),Q(w[z+2]),Y(w[z+3]),Q(w[z+4]),Y(w[z+5]))}
  run(E.d,0,w=>{c.moveTo(Q(w[0])+sp*.22,Y(w[1]));c.arc(Q(w[0]),Y(w[1]),sp*.22,0,7)});c.fill()
  c.lineWidth=Math.max(.6,sp*.1);c.beginPath();for(const w of E.p)if(w.z>u0&&w.a<u1){c.moveTo(Q(w[0]),Y(w[1]));for(let z=2;z<w.length;z+=2)c.lineTo(Q(w[z]),Y(w[z+1]))}c.stroke()
  run(E.g,1,w=>{if(w[1]>=U0)put(w[0],Q(w[1]),Y(w[2]),sp)})
  for(let z=seek(l.n,t0-1,w=>w.at);z<l.n.length&&l.n[z].at<t1;z++){const w=E.h[l.n[z].i];if(w)put(w[0],Q(w[1]),Y(w[2]),sp)}
  c.font=`italic ${Math.max(11,sp*2)}px Baskerville,"Times New Roman",serif`;c.textAlign='left';c.textBaseline='alphabetic';for(const w of E.t)if(w[0]>u0-900&&w[0]<u1)c.fillText(w[2],Q(w[0]),Y(w[1]))
  c.lineCap='round'
 }
 names(seen,b0,b1,barX,t0)
}
const inSight=mine=>LN.map((l,i)=>[l,rows[i],i]).filter(([l,r])=>{const o=lerp(mine.has(l.id)?1:.25,r.v,v.a);r.o=o;const y=v.oy+r.y*v.sp;return o>.01&&(v.a<.9||y>-v.sp*16&&y<H+v.sp*16)})
// what is sounding: the ribbon fills as far as the music has got
function paintNow(){
 const {sp,k,a,n,PL,ox,oy}=v,p=state.pos(),look=state.look(),live=state.on()||scrubbing||performance.now()<glow,wide=Math.max(1.8,lerp(2.6,Math.max(1.6,sp*lerp(.95,look===1?1.9:.95,n)),a)),seen=live?inSight(new Set(state.shown())):[]
 c.save();c.beginPath();c.rect(a>.5?PL:0,26,W,H);c.clip();c.lineCap=c.lineJoin='round'
 if(live)for(const [l,r,i] of seen){
  for(let z=seek(l.s,p-l.long,w=>w.at);z<l.s.length&&l.s[z].at<=p+.004;z++){const w=l.s[z];if(w.at+w[8]<=p+.004)continue
   const x=noteX(w),y=noteY(w,r),f=(p-w.at)/w[8],x2=lerp(x,Math.max(x,endX(w)),clamp(f,0,1));c.globalAlpha=r.o;c.strokeStyle=colour(l.id);c.lineWidth=wide+lerp(3,0,n);if(n<.9||look){c.beginPath();c.moveTo(x,y);c.lineTo(x2+.5,y);c.stroke()}
   if(n>.01&&eng){const h=eng.lines[i].h[w.i];if(h)put(h[0],ox+h[1]*k,oy+r.y*sp+h[2]*k,sp,RED)}}}
 // playhead
 const px=xAt(p);c.globalAlpha=px<PL-4&&a>.5?0:1;c.strokeStyle=RED;c.lineWidth=2;c.beginPath();c.moveTo(px,26);c.lineTo(px,H);c.stroke();c.restore()
}
function names(seen,b0,b1,barX,t0){
 const {sp,a,n,PL,oy,ox,k}=v,sans='"Helvetica Neue",Arial,sans-serif'
 if(a>.3){const o=(a-.3)/.7,f=c.createLinearGradient(PL-6,0,PL+12,0);f.addColorStop(0,PAPER);f.addColorStop(1,'#fbf8f000');c.globalAlpha=o;c.fillStyle=f;c.fillRect(0,26,PL+12,H)
  const bar=state.bar(Math.max(0,timeAt(PL+4)));let lastY=-99
  for(const [l,r,i] of seen){if(r.v<.3)continue;const y=oy+r.y*sp
   if(n>.01){c.globalAlpha=o*n*r.v;c.strokeStyle='#7d8b83';c.lineWidth=Math.max(.5,sp*.11);c.beginPath();for(let j=0;j<5;j++){c.moveTo(0,y+j*sp);c.lineTo(PL+2,y+j*sp)}c.stroke()
    const cf=clefAt(l,bar+1,Math.max(0,timeAt(PL+4)-B[bar][4])),K={treble:['E050',3,0],bass:['E062',1,-2],alto:['E05C',2,-1],tenor:['E05C',1,1]}[cf];put(G(K[0]),sp*.5,y+K[1]*sp,sp)
    const f=keyOf(l,bar);for(let j=0;j<Math.abs(f);j++){let h=(f<0?[4,7,3,6,2,5,1]:[8,5,9,6,3,7,4])[j]+K[2];if(h>9)h-=7;put(G(f<0?'E260':'E262'),sp*(3.5+j*1.02),y+(8-h)*sp/2,sp)}}
   // names above the staff once there is room, beside the row before that
   c.globalAlpha=o*r.v;c.font=`600 ${n>.5||sp>5?14:11}px ${sans}`;c.fillStyle=colour(l.id);c.textAlign='left';const ny=lerp(y+2*sp+4,y-Math.max(10,sp*2.1),n);if(ny-lastY<11)continue;lastY=ny;c.lineWidth=4;c.strokeStyle=PAPER;c.lineJoin='round';c.strokeText(l.name,5,ny);c.fillText(l.name,5,ny)}}
 // ruler
 c.globalAlpha=.94;c.fillStyle=PAPER;if(a>.05){c.globalAlpha=.94*a;c.fillRect(0,0,W,26)}
 const w=barX(b0+1)-barX(b0),avg=(barX(Math.min(B.length,b1+1))-barX(b0))/(b1+1-b0),by=[1,2,5,10,20].find(s=>s*Math.min(w>0?avg:1e9,avg)>38)||20;c.textAlign='left'
 const said=[];if(sp>1.6)for(const [b,t,eq] of tempo){const i=b-1;if(i<b0||i>b1)continue;const x=barX(i)+26;c.globalAlpha=1;c.fillStyle=INK;c.font=`700 14px Baskerville,"Times New Roman",serif`;c.fillText(t,x,17);let e=x+(t?c.measureText(t).width+10:0);if(eq){e=equal(eq,e,16)}said.push([x-4,e+8])}
 c.font=`600 12px ${sans}`;c.fillStyle='#53615a'
 for(let b=b0;b<=b1;b++){if((b+1)%by&&!(b===0&&by<10))continue;const x=barX(b)+3;if(x<2||x>W-14||said.some(s=>x+20>s[0]&&x<s[1]))continue;c.globalAlpha=lerp(.8,1,a);c.fillText(b+1,x,17)}
 if(a<.75){c.globalAlpha=1-a/.75;c.fillStyle=INK;c.font=`600 ${innerWidth<760?12:14}px ${sans}`;places.forEach(([b,t],i)=>{const x=barX(b-1),y=H-8-(b===39?18:0);c.fillRect(x,y-12,1.5,b===39?14:H);c.fillText(t,x+5,y)})}
 c.globalAlpha=1
}
function equal([p,q],x,y){
 [p,q].forEach((s,i)=>{if(i){c.fillText('=',x,y);x+=14}for(let k=0;k<(parseInt(s)||1);k++){c.beginPath();c.ellipse(x+4,y-3,3.7,2.6,-.35,0,7);c.strokeStyle=INK;c.lineWidth=1.4;s.includes('h')?c.stroke():c.fill();c.beginPath();c.moveTo(x+7.4,y-4);c.lineTo(x+7.4,y-15);c.stroke();if(s.includes('.')){c.beginPath();c.arc(x+12,y-3,1.4,0,7);c.fill()}x+=11}x+=s.includes('.')?7:3});return x
}

/* ---------- hands */
function near(x,y,far){
 let best=null;const t0=timeAt(x-far),t1=timeAt(x+far),mine=new Set(state.shown())
 LN.forEach((l,i)=>{if(!mine.has(l.id))return;const r=rows[i];for(let z=seek(l.s,t0-l.long,n=>n.at);z<l.s.length&&l.s[z].at<t1;z++){const n=l.s[z],a=noteX(n),b=Math.max(a,endX(n)),dx=x<a-6?a-6-x:x>b?x-b:0,dy=Math.abs(noteY(n,r)-y),d=Math.hypot(dx,dy);if(d<far&&(!best||d<best.d))best={l,n,d}}})
 return best
}
const rowAt=y=>{let best=null;rows.forEach((r,i)=>{if(r.tv){const d=Math.abs(v.oy+(r.y+2)*v.sp-y);if(!best||d<best[0])best=[d,i]}});return best&&LN[best[1]]}
function attach(el){
 const again=el!==cv;cv=el;front=cv.getContext('2d');kept='';measure();if(!cam){arrange(true);cam={t:0,ry:0,sx:0,sy:0,sp:least()};whole()}
 if(!again)return
 const P=new Map();let start=null,wait=0,moved=false,tap=0,tx=0,ty=0,last=''
 const xy=e=>{const r=cv.getBoundingClientRect();return[e.clientX-r.left,e.clientY-r.top]}
 const sweep=([x,y],free)=>{view();const h=near(x,y,free?40:26),t=h&&!free?h.n.at:clamp(timeAt(x),0,T-.01);const k=h?h.l.id+h.n.i:'';if(k!==last||!k){last=k;if(h){glow=performance.now()+700;setTimeout(need,720)}state.touch(t,h&&[[h.l,h.n]])}else state.touch(t);need();return h}
 cv.onpointerdown=e=>{cv.setPointerCapture(e.pointerId);P.set(e.pointerId,xy(e));fly=null;held=performance.now()+4000;clearTimeout(wait)
  if(P.size===1){start=xy(e);moved=false;last='';const s=start;wait=setTimeout(()=>{if(P.size===1&&!moved){scrubbing=true;state.pause();sweep(s,true)}},260)}else{moved=true;scrubbing=false}}
 cv.onpointermove=e=>{const o=P.get(e.pointerId);if(!o)return;const p=xy(e);held=performance.now()+4000
  if(P.size===2){const other=[...P].find(([i])=>i!==e.pointerId)[1],d0=Math.hypot(o[0]-other[0],o[1]-other[1]),d1=Math.hypot(p[0]-other[0],p[1]-other[1]),m0=[(o[0]+other[0])/2,(o[1]+other[1])/2],m1=[(p[0]+other[0])/2,(p[1]+other[1])/2];hold(...m0);cam.sx=m1[0];cam.sy=m1[1];cam.sp=clamp(cam.sp*d1/Math.max(20,d0),least(),most());P.set(e.pointerId,p);return need()}
  if(scrubbing){P.set(e.pointerId,p);return sweep(p,true)}
  if(!moved&&Math.hypot(p[0]-start[0],p[1]-start[1])<8)return
  moved=true;clearTimeout(wait);cam.sx+=p[0]-o[0];cam.sy+=p[1]-o[1];P.set(e.pointerId,p);need()}
 const up=e=>{if(!P.delete(e.pointerId))return;clearTimeout(wait);if(scrubbing){scrubbing=false;state.done();return need()}
  if(moved||e.type==='pointercancel')return
  const p=xy(e),now=performance.now();view()
  if(now-tap<320&&Math.hypot(p[0]-tx,p[1]-ty)<30){tap=0;return zoom(cam.sp>=most()*.8?least()/cam.sp:v.a<.9?readable()/cam.sp:2.1,...p,700)}
  tap=now;tx=p[0];ty=p[1]
  if(v.a>.8&&p[0]<v.PL&&p[1]>26){const l=rowAt(p[1]);if(l)state.solo(l)}else sweep(p)}
 cv.onpointerup=up;cv.onpointercancel=up
 cv.onwheel=e=>{const r=cv.getBoundingClientRect(),d=e.deltaMode?16:1;held=performance.now()+4000;if(e.ctrlKey||e.metaKey){e.preventDefault();return zoom(Math.exp(-e.deltaY*d*.008),e.clientX-r.left,e.clientY-r.top)}
  view();const x=cam.sx,y=cam.sy;fly=null;cam.sx-=(e.shiftKey?e.deltaY:e.deltaX)*d;if(!e.shiftKey)cam.sy-=e.deltaY*d;view();if(Math.abs(cam.sx-x)+Math.abs(cam.sy-y)>.5)e.preventDefault();need()}
 cv.onkeydown=e=>{if(e.key==='+'||e.key==='='||e.key==='-'){e.preventDefault();e.stopPropagation();return zoom(e.key==='-'?1/1.6:1.6,W/2,H/2,350)}const s={ArrowRight:1,ArrowLeft:-1}[e.key];if(s){e.preventDefault();e.stopPropagation();state.nudge(s)}}
}
function measure(){if(!cv?.isConnected)return;const w=cv.clientWidth,h=cv.clientHeight,q=Math.min(2,devicePixelRatio||1);if(!w)return;if(cam&&W&&w!==W){const at0=cam.sp<=least()*1.02;cam.sx*=w/W;cam.sy*=h/H;W=w;H=h;if(at0)cam.sp=least();cam.sp=clamp(cam.sp,least(),most())}W=w;H=h;if(cv.width!==Math.round(W*q)||cv.height!==Math.round(H*q)){cv.width=Math.round(W*q);cv.height=Math.round(H*q)}}
/** Bring the moment into view without changing the size. */
function reveal(t,ms=350){if(!cam||!W)return;view();const x=xAt(t);if(x<v.PL||x>W-30)go({...cam,t,sx:Math.max(W*.3,v.PL+20)},ms);need()}
return{attach,load,need,arrange:()=>{arrange();need()},visit,whole,zoom:f=>{held=performance.now()+1200;zoom(f,Math.max(W*.4,60),H/2,420)},reveal,resize:()=>{measure();need()},
 get follow(){return held},free(){held=0},get window(){if(!cam||!W)return[0,T];view();return[Math.max(0,timeAt(v.a>.5?v.PL:0)),timeAt(W)]},get close(){return cam?Math.log(cam.sp/least())/Math.log(most()/least()):0},get info(){return{...v,cam,W,H,rowsH,eng:!!eng}}}
}
