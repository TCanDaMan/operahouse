/* The viewer: one canvas and one camera, from the whole prelude down to a single note.
   Far out it is the drawn picture (time across, pitch up). Closer, every line slides to its own row as a ribbon.
   Closer still the engraved notes appear on the ribbons. Engraving: engraving.json, drawn beforehand by Verovio (engrave/). */
const Stage=({B,LN,T,colour,clefAt,keyOf,tempo,places,says,state,engraving='engraving.json',wash:tint,left=965,wide=144000,first=1,anchor=null,pad=0,light=.06,head=30,span=null,hands=null,act=null,fams=null,steady=null,room=null,near:close=null,ruler=0,short=null})=>{
const INK='#182e2b',PAPER='#fbf8f0',RED='#be3b21',SP=40,still=matchMedia('(prefers-reduced-motion:reduce)')
const lerp=(a,b,t)=>a+(b-a)*t,clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),ease=t=>t<.5?4*t*t*t:1-(-2*t+2)**3/2,step=(v,a,b)=>{const t=clamp((v-a)/(b-a),0,1);return t*t*(3-2*t)}
let cv,c,front,base=document.createElement('canvas'),back=base.getContext('2d'),kept='',seen_='',W=0,H=0,eng=null,asked=false,cam=null,fly=null,raf=0,rows=[],rowsH=1,noise=null,held=0,gen=0,scrubbing=false,glow=0,pull=1,pullT=1,lifted=-1
const U0=left

/* ---------- where things are: time to engraved x, one entry per moment that has a note */
let at=[[0,U0],[T,wide]],XT=wide
const seek=(a,v,k)=>{let l=0,r=a.length;while(l<r){const m=l+r>>1;(k?k(a[m]):a[m])<v?l=m+1:r=m}return l}
const X=t=>{const i=clamp(seek(at,t,v=>v[0]),1,at.length-1),p=at[i-1],q=at[i];return p[1]+(q[1]-p[1])*(t-p[0])/(q[0]-p[0])}
function place(){
 LN.forEach((l,k)=>{const E=eng?.lines[k]
  l.n.forEach(n=>{const h=E?.h[n.i];n.x=h?h[1]+24:X(n.at);n.y0=h?h[2]:(8-n.h)*SP/2;n.y=n.y0-(n.b||0)*SP/2})
  l.s.forEach(n=>{const e=n.at+n[8];n.xe=X(Math.min(T,e))+(eng?14:0);n.nx=null})
  for(let i=0;i<l.s.length;i++){const n=l.s[i],e=n.at+n[8];let best=null;for(let j=i+1;j<l.s.length&&l.s[j].at<e+.03;j++){const m=l.s[j];if(Math.abs(m.at-e)<.03){const d=((m[7]^n[7])&384?50:0)+Math.abs(m[3]-n[3]);if(!best||d<best[0])best=[d,m]}}n.nx=best&&best[1]}
  l.long=l.s.reduce((m,n)=>Math.max(m,n[8]),0)
 })
}
/** How far one line's engraving reaches: each slur and beam from left to right, the staff up and down, where its words sit. */
function gauge(l,sings){
 for(const k of 'sbp')l[k].forEach(v=>{v.a=Infinity;v.z=-Infinity;for(let i=0;i<v.length;i+=2){v.a=Math.min(v.a,v[i]);v.z=Math.max(v.z,v[i])}})
 let a=0,b=160;const f=y=>{a=Math.min(a,y);b=Math.max(b,y)};l.h.forEach(v=>v&&f(v[2]));l.l.forEach(v=>{f(v[1]);f(v[3])});l.s.forEach(v=>{for(let i=1;i<v.length;i+=2)f(v[i])});l.g.forEach(v=>f(v[2]));l.t.forEach(v=>f(v[1]-20));l.up=-a/SP;l.dn=b/SP;if(sings){l.ly=Math.max(...l.h.filter(Boolean).map(v=>v[2]),...l.l.filter(w=>w[1]!==w[3]).map(w=>Math.max(w[1],w[3])),...l.b.map(w=>w.z===undefined?0:Math.max(...w.filter((_,i)=>i%2))),...l.s.map(w=>Math.max(...w.filter((_,i)=>i%2))-14))/SP+2.1;l.dn=Math.max(l.dn,l.ly+1)};return l
}
/* A long piece arrives in sections (act.js). The bars are known from the start; notes and engraving come and go around the moment being heard. */
const NONE={h:[],g:[],l:[],b:[],s:[],p:[],d:[],t:[],up:4,dn:6}
if(act)eng={glyphs:act.glyphs,bars:act.x.slice(),lines:LN.map(()=>NONE),gap:12}
function feed(lines,on,gap){
 eng.lines=lines.map(l=>l||NONE);eng.gap=gap||eng.gap;const m=new Map(act.xn.map((x,i)=>[B[i][4],x]));on.forEach(([t,x])=>m.set(t,x));let last=-1
 at=[...m,[T,act.x.at(-1)]].sort((a,b)=>a[0]-b[0]).filter(v=>v[1]>last&&(last=v[1],true)).map(([t,x])=>[t,x+24]);XT=act.x.at(-1)+20;gen++;place();arrange();need()
}
async function load(){
 if(asked||act)return;asked=true
 try{const r=await fetch(engraving);if(!r.ok)throw Error(r.status);const e=await r.json()
  e.lines.forEach((l,k)=>gauge(l,!!LN[k].sy))
  e.bars[0]=U0;XT=e.bars.at(-1)+20;at=[[0,e.at[0][0]?Math.min(e.at[0][1]-154,1127):e.at[0][1]],...e.at.filter(v=>v[0]>0),[T,e.bars.at(-1)]].map(([t,x])=>[t,x+24]);eng=e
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
function reach(k,z){ // how far a line goes above and below its staff between two moments: [up, down, where its words sit]
 const E=eng.lines[k],a=X(z[0])-60,b=X(z[1])+60;let u=0,d=160,w=0;const f=(y0,y1,s)=>{u=Math.min(u,y0);d=Math.max(d,y1);if(s)w=Math.max(w,y1)},on=x=>x>a&&x<b
 E.h.forEach(v=>v&&on(v[1])&&f(v[2]-20,v[2]+20,1));E.l.forEach(v=>on(v[0])&&v[1]!==v[3]&&f(Math.min(v[1],v[3]),Math.max(v[1],v[3]),1));E.g.forEach(v=>on(v[1])&&f(v[2]-24,v[2]+24));E.t.forEach(v=>on(v[0])&&f(v[1]-50,v[1]+8))
 for(const A of[E.s,E.b,E.p])for(const v of A)if(v.z>a&&v.a<b)for(let i=1;i<v.length;i+=2)f(v[i],v[i])
 return[-u/SP,d/SP]}
function arrange(now){
 const z=span&&eng&&span();if(z)return tight(z,now)
 if(close?.())return still_(now)
 const on=new Set(state.shown());let y=0,prev=-1
 rows=LN.map((l,k)=>{const r=rows[k]||{y:0,v:0,i:k},E=eng?.lines[k],show=on.has(l.id)
  if(show){if(prev<0)y=(E?.up??4)+3;else y+=act?9:eng&&prev===k-1?Math.max((eng.tops[k]-eng.tops[k-1])/SP,eng.lines[prev].ly?eng.lines[prev].ly+5.5:0):(eng?.lines[prev].dn??6)+(E?.up??4)+2.5;prev=k;r.ty=y}else r.ty=y
  r.tv=show?1:0;r.lift??=0;if(now||still.matches){r.y=r.ty;r.v=r.tv}return r})
 rowsH=y+(eng?.lines[Math.max(0,prev)].dn??6)+2
}
// everyone keeps one place for the whole scene, with room for the highest and lowest notes each player has in it
// as in a printed score, the singers stand just above the strings. The one who sings most in a scene is nearest to them
const sorted=()=>{const a=LN.map((_,i)=>i),s=a.filter(i=>LN[i].sings||LN[i].sy),o=a.filter(i=>!s.includes(i)),at=o.findIndex(i=>/^(vn1|piano)/.test(LN[i].id)),m=room?new Map(s.map(i=>[i,room(LN[i])])):null;if(m)s.sort((p,q)=>m.get(p)-m.get(q)||p-q);o.splice(at<0?o.length:at,0,...s);return o}
const inOrder=f=>{const out=[];for(const k of sorted())out[k]=f(LN[k],k);return out}
const fixed=()=>!!(steady&&room&&steady())
let skies=new Map(),skyGen='',gaps=new Map()
function sky(k){
 const l=LN[k],key=act?'':gen+!!eng;if(key!==skyGen){skyGen=key;skies.clear();gaps.clear()}if(skies.has(l.id))return skies.get(l.id)
 const o=act?act.reach?.[l.id]&&Sky.open(act.reach[l.id],B.length):eng&&Sky.add(Sky.make(B.length),eng.lines[k],eng.bars,eng.glyphs);skies.set(l.id,o||null);return o||null
}
// the space two neighbours need between their staves over a passage: enough for what both have there, but for a rare bar, where a mark gives way instead (see fits)
function apart_(p,k,a,z,words){
 const key=[p,k,a,z,words].join();if(gaps.has(key))return gaps.get(key);const P=p<0?null:sky(p),K=k<0?null:sky(k),v=[],w=[];for(let b=a;b<z;b++){v.push(((words?P?.d0[b]:P?.d1[b])||0)+(words?0:K?.u1[b]||0));w.push(K?.u1[b]||0)}
 const q=f=>f.sort((x,y)=>x-y)[Math.floor(.965*(f.length-1))]/2||0,need=words?Math.max(q(v)+2.3,3.6)+Math.max(q(w),1)+1.1:Math.max(q(v)+.8,3.4),r=[need,Math.max(q(v)+2.3,3.6)];gaps.set(key,r);return r
}
function still_(now){
 const on=new Set(state.shown()),[z0,z1]=room();sky(0);let y=0,prev=-1
 rows=inOrder((l,k)=>{const r=rows[k]||{y:0,v:0,i:k},show=on.has(l.id),s=prev>=0&&(LN[prev].sings||LN[prev].sy);if(show){y=prev<0?Math.max(2,apart_(-1,k,z0,z1)[0]):l.id==='pianoL'&&prev===k-1?y+(act?eng?.gap||12:eng?(eng.tops[k]-eng.tops[k-1])/SP:12):y+4+apart_(prev,k,z0,z1,s)[0]
   r.up=prev;if(prev>=0)rows[prev]&&(low_[prev]=k);if(l.sings||l.sy)r.wy=4+apart_(k,-1,z0,z1,true)[1];prev=k;r.ty=y}else r.ty=y
  r.tv=show?1:0;r.lift??=0;if(now||still.matches){r.y=r.ty;r.v=r.tv}return r})
 low_[prev]=-1;rowsH=prev<0?4:y+4+(LN[prev].sings||LN[prev].sy?rows[prev].wy-3:apart_(prev,-1,z0,z1)[0])+.6;squeezed=false
 const size=(H-inset()-val(head)-4)/small();if(!fixed()&&H>0&&state.auto?.()&&rowsH>size){squeezed=true;const q=size/rowsH;rowsH=size;rows.forEach(r=>{r.ty*=q;if(now||still.matches)r.y=r.ty})}
}
let low_=[]
// is there room for a mark of line k at this height? Words give way first, to a neighbour's notes or marks; loudness only to a neighbour's notes
function fits(k,x,y,word){
 if(!close?.())return true;const r=rows[k],b=Math.max(0,seek(eng.bars,x,v=>v)-1),j=y<80?r.up:low_[k];if(j===undefined||j<0||!rows[j]?.tv)return true;const S=sky(j);if(!S)return true
 return y<80?-y/SP+(word?1.5:.9)+S[word?'d1':'d0'][b]/2<=r.y-rows[j].y-4+.1:(y-160)/SP+.4+S[word?'u1':'u0'][b]/2<=rows[j].y-r.y-4+.1
}
// notes: large enough to read, and the page scrolls. Ribbons: everyone at once
const steadySp=()=>{const f=(H-inset()-val(head)-4)/rowsH;return clamp(state.look()===2?f:Math.max(f,innerWidth<=760?3.9:4.7),state.look()===2?1.35:small(),readable()*1.12)}
/** With everyone on show: scroll to where most of the music is just now. */
function focus(t,ms=700){
 if(!cam||!W||!fixed())return;const top=val(head),L=H-inset()-top,sp=state.auto?.()?steadySp():cam.sp,on=rows.map((r,i)=>[r,LN[i]]).filter(([r])=>r.tv),busy=on.filter(([,l])=>l.s.some(n=>n.at<t+16&&n.at+n[8]>t)),w=([,l])=>state.front().includes(l.id)?20:l.sings?4:1
 let best=[-1,0];for(const [r] of on){const a=r.ty-3,s=busy.reduce((s,o)=>s+(o[0].ty>=a+2&&o[0].ty+5<=a+L/sp?w(o):0),0);if(s>best[0])best=[s,a]}
 go({t,sx:anchor?anchor(W):cam.sx,sp,...rowsH*sp<=L?{ry:rowsH/2,sy:top+L/2}:{ry:clamp(best[1],0,rowsH-L/sp),sy:top}},ms)
}
// only as much room as the music on show needs, so that it can be drawn larger
function tight(z,now){
 const on=new Set(state.shown());let y=0,prev=-1,low=0
 rows=inOrder((l,k)=>{const r=rows[k]||{y:0,v:0,i:k},show=on.has(l.id);if(show){let[u,d]=reach(k,z);if(l.sy)d=Math.max(d+3.4,(eng.lines[k].ly??0)+1);y=prev<0?u+3.4:y+Math.max(low+u+1.6,8.5);
  // the two piano staves: as close as the notes allow, but exactly as engraved while a run crosses from one to the other
  if(prev===k-1&&l.id==='pianoL'){const g=act?eng.gap:(eng.tops[k]-eng.tops[k-1])/SP;y=u>=g-5||low>=g-1?rows_y+g:Math.min(y,rows_y+g)}prev=k;low=d;r.ty=y;rows_y=y}else r.ty=y;r.tv=show?1:0;r.lift??=0;if(now||still.matches){r.y=r.ty;r.v=r.tv}return r})
 rowsH=y+low+1.5
 // the whole orchestra at once: too many staves to read, so the ribbons move together until every player is on the page
 const room=(H-inset()-val(head)-4)/small();squeezed=!!state.auto?.()&&H>0&&rowsH>room;if(squeezed){const q=room/rowsH;rowsH=room;rows.forEach(r=>{r.ty*=q;if(now||still.matches)r.y=r.ty})}
}
let rows_y=0,squeezed=false;// the smallest size at which every player still has a row of its own
const small=()=>Math.max(innerWidth<=760?1.45:1.7,act?least()*1.36*Math.exp(.7):0)
function settle(){let go=false;const d=pullT-pull;if(Math.abs(d)>.003){pull=still.matches?pullT:pull+d*.13;go=true}else pull=pullT
 rows.forEach((r,i)=>{if(i!==lifted&&r.lift){r.lift*=.78;if(Math.abs(r.lift)<.03)r.lift=0;go=true}})
 for(const r of rows){const a=r.ty-r.y,b=r.tv-r.v;if(Math.abs(a)>.02||Math.abs(b)>.01){r.y+=a*(anchor?.09:.18);r.v+=b*(anchor?.12:.2);go=true}else{r.y=r.ty;r.v=r.tv}}return go}

/* ---------- the camera: one fixed point (time, row height) held at a place on the glass, and a size */
// the picture's pitch range: the prelude's, stretched where a score goes higher or lower
const ALL=act?[24,96]:LN.flatMap(l=>l.s.map(n=>n[3])),HI=Math.max(94,...ALL),LO=tint?Math.min(28,Math.min(...ALL)-5):28
const least=()=>(W-16)/(act?act.far:XT-U0)*SP,most=()=>Math.min(46,W/9)
const spread=()=>{if(T<90)return 1;const a=Math.log(least()*1.35),b=Math.log(clamp((H-inset()-40)/rowsH,.8,2.4));return step(Math.log(cam.sp),a,Math.max(a+.7,b))} // 0 picture, 1 rows
const headW=(n,sp)=>{let f=0;const b=state.bar(cam.t);LN.forEach((l,k)=>{if(rows[k].tv)f=Math.max(f,Math.abs(keyOf(l,b)))});return tagW()+lerp(tagW()?6:innerWidth<600?64:78,headSp(sp,f)*(4+f*1.05),n)}
// close in, the clef and key stop growing before they reach the line that stands still, and keep a small staff of their own
const headSp=(sp,f)=>anchor?Math.min(sp,(anchor(W)-tagW()-26)/(4+f*1.05)):sp
// names have a column of their own beside the staves where there is room for one
let tagKey='',tagW_=0
// (short forms as in a printed score where the screen is narrow, or the full name is too long)
const narrow=()=>W<=700,tagFont=()=>`600 ${narrow()?12:14}px "Helvetica Neue",Arial,sans-serif`
const tagOf=l=>{if(!short)return l.name;const s=short(l.name);return narrow()||(l.nw??=c.measureText(l.name).width)>124?s:l.name}
const tagW=()=>{if(!anchor||narrow()&&!short)return 0;const on=state.shown(),k=on.length+on[0]+on.at(-1)+narrow();if(k!==tagKey&&c){tagKey=k;c.font=tagFont();tagW_=Math.max(...on.map(id=>c.measureText(tagOf(LN.find(l=>l.id===id))).width))+(narrow()?13:20)}return tagW_}
const showNotes=(a,sp)=>state.look()===2||!eng?0:a*(anchor?step(sp,2.9,3.4):step(sp,2.2,3.8))
const val=f=>typeof f==='function'?f():f,inset=()=>val(pad),TOP=()=>val(ruler)
let v={}
function view(){
 const sp=cam.sp,k=sp/SP,a=spread(),room=anchor?a*W:0,apart=step(pull,.72,1),n=showNotes(a,sp)*apart,PL=lerp(8,headW(n,sp)+10,a*step(pull,.1,.5)),ux=t=>lerp(U0+t/T*(XT-U0),X(t),a)
 let ox=cam.sx-ux(cam.t)*k;ox=clamp(ox,W-8-XT*k-room,PL-U0*k+room);cam.sx=ox+ux(cam.t)*k
 const h=rowsH*sp,top=val(head),L=H-inset();let oy=cam.sy-cam.ry*sp;oy=h<=L-top?top+(L-top-h)/2:clamp(oy,L-h,top);cam.sy=oy+cam.ry*sp
 v={sp,k,a,n,PL,ox,oy,ux,apart,R:TOP()+26};if(pull<1)band();return v
}
const xAt=t=>v.ox+v.ux(t)*v.k,picY=m=>H-inset()-14-(m-LO)/(HI-LO)*(H-inset()-46-TOP())
// pulled by hand: 0 everyone on one shared pitch scale, .5 the four families, 1 each player's own row
const FAM=fams||[['Woodwinds','fl ob eh cl bn cbn'],['Brass','hn tp tb tu'],['Timpani','timp'],['Strings','vn va vc cb'],['Voices','alto ten boyS boyA tit'],['Piano','pianoR pianoL']],famOf=LN.map(l=>FAM.findIndex(f=>{const w=f[1].split(' ');return w.includes(l.id)||w.includes(l.id.replace(/\d/,''))}))
let bands=[]
function band(){
 const on=FAM.map((_,i)=>i).filter(f=>rows.some((r,i)=>r.tv&&famOf[i]===f)),span=on.map(f=>{let a=99,b=0;LN.forEach((l,i)=>{if(rows[i].tv&&famOf[i]===f)for(const n of l.s){a=Math.min(a,n[3]);b=Math.max(b,n[3])}});return[a,b]}),sum=span.reduce((t,s)=>t+s[1]-s[0]+5,0),free=H-inset()-34-TOP()-on.length*24;let y=30+TOP();bands=[]
 on.forEach((f,i)=>{const h=(span[i][1]-span[i][0]+5)/sum*free;bands[f]={y:y+20,h,lo:span[i][0],hi:span[i][1],top:y};y+=h+24})
}
const famY=(n,i)=>{const b=bands[famOf[i]];return b?b.y+(b.hi-n[3]+2)/(b.hi-b.lo+4)*b.h:picY(n[3])}
const noteX=n=>v.ox+lerp(U0+n.at/T*(XT-U0),n.x,v.a)*v.k,endX=n=>v.ox+lerp(U0+Math.min(T,n.at+n[8])/T*(XT-U0),n.xe,v.a)*v.k
const noteY=(n,r)=>{const row=v.oy+(r.y+r.lift+n.y/SP)*v.sp,p=picY(n[3]);if(pull>=1)return lerp(p,row,v.a);const f=famY(n,r.i);return lerp(p,pull<.5?lerp(p,f,ease(pull*2)):lerp(f,row,ease(pull*2-1)),v.a)}
const timeAt=x=>{let a=0,b=T;for(let i=0;i<30;i++){const m=(a+b)/2;xAt(m)<x?a=m:b=m}return a}
function hold(x,y){view();const t=clamp(timeAt(x),0,T-.01);let ry=(y-v.oy)/v.sp
 if(v.a<.6||pull<.9){const h=near(x,y,60);const k=h?LN.indexOf(h.l):rows.findIndex(r=>r.tv);ry=h?rows[k].ty+h.n.y/SP:rows[Math.max(0,k)].ty+2}
 cam={t,ry,sx:x,sy:y,sp:cam.sp}}
function zoom(f,x=W/2,y=H/2,ms=0){hold(x,y);const sp=clamp(cam.sp*f,least(),most());if(ms)go({...cam,sp},ms);else{fly=null;cam.sp=sp;need()}}
function go(to,ms){
 if(!W)return;if(still.matches)ms=0;view()
 // aim at the target's own point, from wherever that point is now
 const from={t:to.t,ry:to.ry,sp:cam.sp,sx:xAt(to.t),sy:v.oy+to.ry*v.sp};if(!ms){cam=to;fly=null;return need()}
 fly={from,to,t0:performance.now(),ms};cam={...from};need()
}
const readable=()=>innerWidth<=760?7.4:9
function whole(ms=0){go({t:act?state.pos():T/2,ry:rowsH/2,sx:W/2,sy:H/2,sp:least()},ms)}
/** Fly to a moment, close enough to read the lines on show. */
function visit(t,ms=1500,sp){
 if(fixed())return focus(t,ms)
 const n=rows.filter(r=>r.tv).length,fit=(H-34)/rowsH;sp??=n===rows.length?Math.max(.9,fit):clamp(fit,Math.min(4.6,readable()),readable())
 const y=sp*rowsH<H?H/2:30;go({t,ry:sp*rowsH<H?rowsH/2:0,sx:Math.max(W*.3,110),sy:y,sp},ms)
}

/* ---------- drawing */
// a slower device draws a little less finely while the music moves, and in full again once it rests
let moved_=false,run_=[],coarse=0,easy=0,lastF=0,rest=0;const FINE=[1,.75,.6],dots=()=>Math.max(1,Math.min(2,devicePixelRatio||1)*FINE[easy])
function pace(now,moving){
 clearTimeout(rest);if(moving){const d=now-lastF;if(lastF&&d<250)run_.push(d);if(run_.length>=24){const m=run_.sort((a,b)=>a-b)[12];run_=[];if(m>27&&coarse<2&&dots()>1)coarse++}}else run_=[];lastF=now
 const e=moving?coarse:easy;if(e!==easy){easy=e;measure()}if(easy)rest=setTimeout(()=>{run_=[];lastF=0;easy=0;measure();need()},220)
}
const need=()=>{if(!raf&&cv)raf=requestAnimationFrame(frame)}
function frame(now){
 raf=0;if(!cv?.isConnected||!W)return
 let more=settle()
 if(fly){const q=clamp((now-fly.t0)/fly.ms,0,1),e=ease(q),f=fly.from,to=fly.to;cam={t:to.t,ry:to.ry,sp:Math.exp(lerp(Math.log(f.sp),Math.log(to.sp),e)),sx:lerp(f.sx,to.sx,e),sy:lerp(f.sy,to.sy,e)};if(q<1)more=true;else fly=null}
 else if(anchor&&fit()){more=true}
 else if(!anchor&&state.on()&&now>held){const p=state.pos();view();const x=xAt(p),aim=Math.max(W*.33,v.PL+30);cam={...cam,t:p,sx:x+(aim-x)*.09,sy:cam.sy};more=true}
 if(anchor){cam.t=state.pos();cam.sx=anchor(W)} // the music moves under a line that stays put
 pace(now,moved_);const was=seen_;draw();moved_=was!==seen_;state.drawn?.(v);if(more||state.on())need()
}
// left alone, the picture opens and closes so that everyone who is playing fits
function fit(){if(state.auto?.()&&fixed()){const d=Math.log(steadySp()/cam.sp);if(Math.abs(d)<.004)return false;cam.sp*=Math.exp(still.matches?d:d*.06);return true}if(!state.auto?.()){if(squeezed)arrange();return false}const L=H-inset(),top=val(head),t=clamp((L-top-4)/rowsH,small(),readable()*1.12),d=Math.log(t/cam.sp);cam.ry=rowsH/2;cam.sy=top+(L-top)/2;if(Math.abs(d)<.004)return false;cam.sp*=Math.exp(still.matches?d:d*.03);return true}
function wash(){
 const g=c.createLinearGradient(xAt(0),0,xAt(T),0);(tint||[[0,'#f9e8c4'],[.17,'#f6dcaf'],[.2,'#ccd2d0'],[.32,'#c3ccd0'],[.36,'#f8ebc6'],[.62,'#fbe6b4'],[.7,'#e7d3c4'],[1,'#d9d8d2']]).forEach(([a,b])=>g.addColorStop(a,b))
 c.globalAlpha=1-v.a*(1-light);c.fillStyle=g;c.fillRect(0,0,W,H)
 c.globalAlpha=1
}
// the grain of the paper lies behind the canvas, so it costs nothing while the music moves
function paper(){
 noise??=[.5,.2].map(f=>{const o=document.createElement('canvas');o.width=o.height=160;const k=o.getContext('2d'),im=k.createImageData(160,160);let s=7;for(let i=0;i<im.data.length;i+=4){s=Math.imul(s,1664525)+1013904223>>>0;im.data[i]=im.data[i+1]=im.data[i+2]=s>>>31?255:0;im.data[i+3]=(s>>>8)%34*f}k.putImageData(im,0,0);return`${PAPER} url(${o.toDataURL()})`})
 const f=noise[+(v.a>.5)];if(cv.paper!==f){cv.paper=f;cv.style.background=f}
}
function ribbon(l,r,t0,t1,upto){
 const s=l.s;c.beginPath();for(let i=seek(s,t0-l.long,n=>n.at);i<s.length&&s[i].at<t1;i++){const n=s[i];if(n.at+n[8]<t0)continue
  const x=noteX(n),y=noteY(n,r),m=n.nx,xe=endX(n);c.moveTo(x,y)
  if(!m){c.lineTo(Math.max(x+.6,xe-Math.min(6,(xe-x)*.2)),y);continue}
  const x2=noteX(m),w=Math.min((x2-x)*.55,Math.max(5,v.sp*2.4));c.lineTo(x2-w,y);if(v.sp>.3){const y2=noteY(m,r);c.bezierCurveTo(x2-w*.45,y,x2-w*.55,y2,x2,y2)}}
 c.stroke()
}
function draw(){
 view();const {sp,k,a,n,PL,ox,oy}=v,q=dots(),key=[sp,ox,oy,W,H,q,!!eng,gen,state.look(),state.shown().length,state.shown()[0],pull,...rows.map(r=>r.v+r.y+r.lift*7),state.front().join(''),state.ver()].join()
 // while the camera moves the page is painted straight away; once it rests, the still part is kept and only what sounds is painted again
 paper();const moved=key!==seen_;seen_=key;c=front
 if(moved)paintScore(q)
 else{if(key!==kept){kept=key;c=back;if(base.width!==cv.width||base.height!==cv.height){base.width=cv.width;base.height=cv.height}paintScore(q);c=front}c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.clearRect(0,0,cv.width,cv.height);c.drawImage(base,0,0);c.setTransform(q,0,0,q,0,0)}
 paintNow()
}
const ribW=look=>Math.max(2,lerp(2.8,Math.max(1.6,v.sp*(look===1?lerp(.95,.82,v.n):.95)),v.a))
function paintScore(q){
 const {sp,k,a,n,PL,ox,oy}=v;c.setTransform(q,0,0,q,0,0);c.globalAlpha=1;c.clearRect(0,0,W,H);wash()
 const t0=timeAt(-20),t1=timeAt(W+20),u0=(-30-ox)/k,u1=(W+30-ox)/k,b0=state.bar(t0),b1=state.bar(t1),look=state.look(),mine=new Set(state.shown()),every=mine.size===LN.length
 c.lineCap='round';c.lineJoin='round'
 const barX=i=>i<B.length?lerp(xAt(B[i][4]),ox+(eng?eng.bars[i]:X(B[i][4]))*k,a):ox+XT*k
 const seen=inSight(mine)
 // staves
 const gap=sp*4*a;if(a>.25&&look!==2){c.strokeStyle='#7d8b83';c.lineWidth=Math.max(.5,sp*.11);
  for(const [,r] of seen){if(r.v<.05)continue;c.globalAlpha=v.apart*r.o*(a-.25)/.75*step(sp,1.8,3.6);if(c.globalAlpha<.01)continue;c.beginPath();const ry=r.y+r.lift;for(let i=0;i<5;i++){const y=oy+(ry+i)*sp;c.moveTo(Math.max(0,barX(0)),y);c.lineTo(Math.min(W,ox+XT*k),y)}for(let b=b0;b<=b1+1;b++){const x=barX(b);c.moveTo(x,oy+ry*sp);c.lineTo(x,oy+(ry+4)*sp)}c.stroke()}}
 if(barX(b0+1)-barX(b0)>12){c.globalAlpha=.16*(look===2?1:1-n);c.strokeStyle=INK;c.lineWidth=1;c.beginPath();for(let b=b0;b<=b1+1;b++){c.moveTo(barX(b),v.R+2);c.lineTo(barX(b),H)}c.stroke()}
 // a part of the act that is not typed yet: striped, with its name, so nobody takes the two sides for neighbours
 if(act)for(const s of act.scenes){if(s.ok||s.a-1>b1||s.z-1<b0)continue;const x0=Math.max(-20,barX(s.a-1)),x1=Math.min(W+20,barX(s.z)),m=(Math.max(x0,PL)+x1)/2;c.save();c.beginPath();c.rect(x0,v.R,x1-x0,H);c.clip();c.globalAlpha=1;c.fillStyle=PAPER;c.fillRect(x0,v.R,x1-x0,H);c.globalAlpha=.13;c.strokeStyle=INK;c.lineWidth=1.5;c.beginPath();const o=((ox%22)+22)%22;for(let x=Math.floor((x0-H)/22)*22+o;x<x1;x+=22){c.moveTo(x,H);c.lineTo(x+H,0)}c.stroke()
  c.globalAlpha=1;const y=v.R+(H-v.R-inset())*.45,w=x1-Math.max(x0,PL);if(w>150){c.textAlign='center';c.fillStyle=PAPER;c.fillRect(m-Math.min(w,330)/2,y-40,Math.min(w,330),74);c.fillStyle=INK;c.font=`${Math.min(27,w/11)}px Baskerville,"Times New Roman",serif`;c.fillText(s.name,m,y-8,w-20);c.font='15px "Helvetica Neue",Arial,sans-serif';c.fillText('Not ready yet',m,y+17,w-20);c.textAlign='left'}c.restore()}
 // ribbons
 const wide=ribW(look),rib=look===1?lerp(.85,.24,n):look===2?.8:lerp(.85,0,n)
 if(rib>.01)for(const pass of [0,1,2])for(const [l,r] of seen){if(pass!==(state.front().includes(l.id)?2:mine.has(l.id)?1:0))continue
  c.strokeStyle=colour(l.id);c.globalAlpha=rib*r.o*(every?lerp(.8,1,a):1);c.lineWidth=wide;ribbon(l,r,t0,t1)}
 // where Wagner had the notes you have bent
 if(rib>.1){c.setLineDash([2,5]);c.strokeStyle=INK;c.lineWidth=1.6;for(const [l,r] of seen)for(let z=seek(l.s,t0-l.long,w=>w.at);z<l.s.length&&l.s[z].at<t1;z++){const w=l.s[z];if(!w.b)continue;const y=noteY({3:w.m0,y:w.y0},r);c.globalAlpha=.6*r.o;c.beginPath();c.moveTo(noteX(w),y);c.lineTo(endX(w),y);c.stroke()}c.setLineDash([])}
 // the engraved notes
 if(n>.01&&eng)for(const [l,r,i] of seen){if(r.v<.05)continue
  const E=eng.lines[i],Y=y=>oy+(r.y+r.lift)*sp+y*k,Q=x=>ox+x*k;c.globalAlpha=n*Math.min(r.v,r.o)
  const run=(arr,j,f)=>{for(let z=seek(arr,u0-200,w=>w[j]);z<arr.length&&arr[z][j]<u1;z++)f(arr[z])}
  c.strokeStyle=c.fillStyle=INK;c.lineCap='butt'
  c.lineWidth=Math.max(.6,sp*.11);c.beginPath();run(E.l,0,w=>{if(w[1]!==w[3]){c.moveTo(Q(w[0]),Y(w[1]));c.lineTo(Q(w[2]),Y(w[3]))}});c.stroke()
  c.lineWidth=Math.max(.6,sp*.15);c.beginPath();run(E.l,0,w=>{if(w[1]===w[3]){c.moveTo(Q(w[0]),Y(w[1]));c.lineTo(Q(w[2]),Y(w[3]))}});c.stroke()
  c.beginPath();for(const w of E.b)if(w.z>u0&&w.a<u1){c.moveTo(Q(w[0]),Y(w[1]));for(let z=2;z<w.length;z+=2)c.lineTo(Q(w[z]),Y(w[z+1]));c.closePath()}
  for(const w of E.s)if(w.z>u0&&w.a<u1){c.moveTo(Q(w[0]),Y(w[1]));for(let z=2;z+5<w.length;z+=6)c.bezierCurveTo(Q(w[z]),Y(w[z+1]),Q(w[z+2]),Y(w[z+3]),Q(w[z+4]),Y(w[z+5]))}
  run(E.d,0,w=>{c.moveTo(Q(w[0])+sp*.22,Y(w[1]));c.arc(Q(w[0]),Y(w[1]),sp*.22,0,7)});c.fill()
  c.lineWidth=Math.max(.6,sp*.1);c.beginPath();for(const w of E.p)if(w.z>u0&&w.a<u1&&!(w.length===6&&(anchor&&sp<3.1||!fits(i,w.a,(w[1]+w[5])/2)||!fits(i,w.z,(w[1]+w[5])/2)))){c.moveTo(Q(w[0]),Y(w[1]));for(let z=2;z<w.length;z+=2)c.lineTo(Q(w[z]),Y(w[z+1]))}c.stroke()
  run(E.g,1,w=>{if(w[1]<U0)return;if(Sky.LOUD(eng.glyphs[w[0]][0])&&(anchor&&sp<3.1||!fits(i,w[1],w[2])))return;put(w[0],Q(w[1]),Y(w[2]),sp)})
  for(let z=seek(l.n,t0-1,w=>w.at);z<l.n.length&&l.n[z].at<t1;z++){const m=l.n[z],w=E.h[m.i];if(!w)continue;if(!m.b){put(w[0],Q(w[1]),Y(w[2]),sp);continue}const was=c.globalAlpha;c.globalAlpha=was*.22;put(w[0],Q(w[1]),Y(w[2]),sp);c.globalAlpha=was;mine_(l,m,w,E,Q,Y,sp)}
  // words keep the size they were engraved at, and are left out once that is too small to read
  if(sp>=4.4||!anchor){c.font=`italic ${anchor?sp*2:Math.max(11,sp*2)}px Baskerville,"Times New Roman",serif`;c.textAlign='left';c.textBaseline='alphabetic';const ends=new Map();for(const w of E.t)if(w[0]>u0-900&&w[0]<u1&&fits(i,w[0]+40,w[1],1)){const y=Math.round(w[1]/50);if(ends.get(y)>w[0])continue;c.fillText(w[2],Q(w[0]),Y(w[1]));ends.set(y,w[0]+c.measureText(w[2]).width/k+16)}}
  c.lineCap='round'
 }
 sung(seen,t0,t1);names(seen,b0,b1,barX,t0)
}
// the sung words: under each singer's staff, or under the ribbon once the lines are gathered
const wordY=(l,n,r,i)=>lerp(noteY(n,r)+Math.max(18,v.sp*2.4),v.oy+(r.y+r.lift+(close?.()&&r.wy||(eng?.lines[i].ly??8)))*v.sp,v.a*step(pull,.6,1)),wordFont=()=>`${clamp(v.sp*1.95,12,24)}px Baskerville,"Times New Roman",serif`
function sung(seen,t0,t1,now){
 const row=step(pull,.6,1)
 for(const [l,r,i] of seen){if(!l.sy||r.v<.5||v.sp<(state.front().includes(l.id)?1.5:3)||row<.5&&seen.some(([m],j)=>m.sy&&seen[j][2]<i))continue
  let end=-99;c.textAlign='center';c.font=wordFont();const ks=Object.keys(l.sy).map(Number)
  for(let q=0;q<ks.length;q++){const n=l.n[ks[q]],[s,on,w]=l.sy[ks[q]];if(n.at<t0-4||n.at>t1)continue
   const y=wordY(l,n,r,i),wd=c.measureText(s).width,pick=state.wordOn()===w,lit=now!==undefined,gap=q&&l.sy[ks[q-1]][1]?1:v.sp*.7,x=Math.max(noteX(n),end+gap+wd/2) // crowded words move along, none is ever left out
   if(lit){end=x+wd/2;if(now===ks[q]){c.globalAlpha=1;c.fillStyle=RED;c.fillText(s,x,y)}}else{c.globalAlpha=Math.min(r.v,r.o);c.fillStyle=pick?'#6b559c':INK;if(pick)c.fillRect(x-wd/2-2,y+4,wd+4,2.5);c.fillText(s,x,y);end=x+wd/2}
   const m=l.n[ks[q+1]];if(on&&m){const x2=noteX(m)-c.measureText(l.sy[ks[q+1]][0]).width/2;if(!lit&&x2-end>v.sp*.9)c.fillText('-',(end+x2)/2,y)}
   else if(row>.5){const z=l.me.filter(j=>j>ks[q]&&(q===ks.length-1||j<ks[q+1])).at(-1);if(z!==undefined){const x2=noteX(l.n[z])+v.sp*.6;if(x2-end>8){if(!lit)c.fillRect(end+4,y,x2-end-4,1);end=x2}}}
  }}
 c.textAlign='left'
}
function wordAt(x,y){let best=null;view();LN.forEach((l,i)=>{if(!l.sy||!rows[i].tv||v.sp<1.5)return;for(const k in l.sy){const n=l.n[k],dx=Math.abs(noteX(n)-x),dy=Math.abs(wordY(l,n,rows[i],i)-5-y);if(dy<13&&dx<26&&(!best||dx<best[0]))best=[dx,l.sy[k][2]]}});return best&&best[1]}
// a note you have moved: in the player's colour, its stem stretched, with the ledger lines and accidental it needs
function mine_(l,m,w,E,Q,Y,sp){
 const col=colour(l.id),y=w[2]-m.b*SP/2,h=m.h+m.b;c.strokeStyle=col;c.lineWidth=Math.max(.8,sp*.13)
 for(let z=seek(E.l,w[1]-6,q=>q[0]);z<E.l.length&&E.l[z][0]<w[1]+54;z++){const q=E.l[z];if(q[0]!==q[2]||Math.abs(q[0]-w[1])>6&&q[0]<w[1]+40||Math.min(q[1],q[3])-14>w[2]||Math.max(q[1],q[3])+14<w[2])continue;c.beginPath();c.moveTo(Q(q[0]),Y(w[2]));c.lineTo(Q(q[0]),Y(y));c.stroke();break}
 c.beginPath();for(let s=-2;s>=h;s-=2){c.moveTo(Q(w[1]-14),Y((8-s)*SP/2));c.lineTo(Q(w[1]+62),Y((8-s)*SP/2))}for(let s=10;s<=h;s+=2){c.moveTo(Q(w[1]-14),Y((8-s)*SP/2));c.lineTo(Q(w[1]+62),Y((8-s)*SP/2))}c.stroke()
 put(w[0],Q(w[1]),Y(y),sp,col);if(m.acc&&G(m.acc)>=0)put(G(m.acc),Q(w[1])-sp*1.25,Y(y),sp,col)
}
const inSight=mine=>LN.map((l,i)=>[l,rows[i],i]).filter(([l,r])=>{const fr=state.front(),o=lerp(mine.has(l.id)?1:.25,r.v,v.a)*(!fr.length||fr.includes(l.id)||lifted===r.i?1:.3);r.o=o;const y=v.oy+(r.y+r.lift)*v.sp;return o>.01&&(v.a<.9||pull<1||y>-v.sp*16&&y<H+v.sp*16)})
// what is sounding: a light that runs along each ribbon with the red line and fades behind it, under the ink of the notes; the notehead turns red and back again
const glows=new Map(),beats=(s,p)=>s*B[state.bar(p)][3]/60
function paintNow(){
 const {sp,k,a,n,PL,ox,oy}=v,p=state.pos(),look=state.look(),live=state.on()||scrubbing||performance.now()<glow,wide=ribW(look),seen=live?inSight(new Set(state.shown())):[],px=xAt(p)
 c.save();c.beginPath();c.rect(a>.5?PL:0,v.R,W,H);c.clip();c.lineCap=c.lineJoin='round'
 if(live){
  if(n<.9||look){const tail=clamp(sp*13,70,230),t0=timeAt(px-tail);c.save();c.beginPath();c.rect(px-tail,v.R,tail,H);c.clip();c.globalCompositeOperation='multiply';c.lineWidth=wide
   for(const [l,r] of seen){let g=glows.get(l.id);if(!g||g.x!==px||g.t!==tail){const f=c.createLinearGradient(px-tail,0,px,0),q=colour(l.id);f.addColorStop(0,q+'00');f.addColorStop(.55,q+'70');f.addColorStop(1,q+'ff');glows.set(l.id,g={x:px,t:tail,f})}c.globalAlpha=r.o*lerp(1,.62,n);c.strokeStyle=g.f;ribbon(l,r,t0,p+.001)}
   c.restore()}
  if(n>.01&&eng){const rise=beats(.05,p),fall=beats(.22,p);for(const [l,r,i] of seen)for(let z=seek(l.s,p-l.long-fall,w=>w.at);z<l.s.length&&l.s[z].at<=p+.004;z++){const w=l.s[z],end=w.at+w[8],on=end>p+.004;if(end+fall<p)continue
   const h=eng.lines[i].h[w.i];c.globalAlpha=r.o*n*(on?clamp(.35+(p-w.at)/rise,0,1):1-(p-end)/fall);if(h)put(h[0],ox+h[1]*k,oy+(r.y+r.lift)*sp+(h[2]-(w.b||0)*SP/2)*k,sp,RED)
   if(on&&l.sy){let q=w.i;while(q>0&&!l.sy[q])q--;c.save();sung([[l,r,i]],timeAt(-20),w.at+1,q);c.restore();c.lineCap='round'}}}}
 const pk=state.bending()&&state.pick();if(pk){const r=rows[LN.indexOf(pk.l)];if(r.v>.5){c.globalAlpha=.9;c.strokeStyle=colour(pk.l.id);c.lineWidth=2;c.beginPath();c.arc(noteX(pk.n)+(n>.5?0:4),noteY(pk.n,r),Math.max(11,sp*1.15),0,7);c.stroke()}}
 // playhead
 c.globalAlpha=px<PL-4&&a>.5?0:1;c.strokeStyle=RED;c.lineWidth=2;c.beginPath();c.moveTo(px,v.R);c.lineTo(px,H);c.stroke();c.restore()
}
function names(seen,b0,b1,barX,t0){
 const {sp,a,n,PL,oy,ox,k}=v,sans='"Helvetica Neue",Arial,sans-serif',gut=tagW()
 if(a>.3&&pull>.1){const o=(a-.3)/.7*step(pull,.1,.5),f=c.createLinearGradient(PL-6,0,PL+12,0);f.addColorStop(0,PAPER);f.addColorStop(1,'#fbf8f000');c.globalAlpha=o;c.fillStyle=f;c.fillRect(0,v.R,PL+12,H)
  const bar=state.bar(Math.max(0,timeAt(PL+4)));let lastY=-99,most_=0;LN.forEach((l,k)=>{if(rows[k].tv)most_=Math.max(most_,Math.abs(keyOf(l,bar)))});const hs=headSp(sp,most_)
  for(const [l,r,i] of anchor?[...seen].sort((a,b)=>a[1].y-b[1].y):seen){if(r.v<.3||v.apart<.02)continue;const y=oy+(r.y+r.lift)*sp,dim=Math.max(.45,r.o),hy=y+2*(sp-hs)
   if(n>.01){c.globalAlpha=o*n*r.v;c.strokeStyle='#7d8b83';c.lineWidth=Math.max(.5,hs*.11);c.beginPath();for(let j=0;j<5;j++){c.moveTo(gut,hy+j*hs);c.lineTo(hs<sp?PL-8:PL+2,hy+j*hs)}c.stroke()
    const cf=clefAt(l,bar+1,Math.max(0,timeAt(PL+4)-B[bar][4])),K={treble:['E050',3,0],bass:['E062',1,-2],alto:['E05C',2,-1],tenor:['E05C',1,1],treble8:['E052',3,0]}[cf];if(K)put(G(K[0]),gut+hs*.5,hy+K[1]*hs,hs);else{c.fillStyle=INK;c.fillRect(gut+hs*1.1,hy+hs,hs*.45,hs*2);c.fillRect(gut+hs*1.95,hy+hs,hs*.45,hs*2)}
    const f=keyOf(l,bar);for(let j=0;j<Math.abs(f);j++){let h=(f<0?[4,7,3,6,2,5,1]:[8,5,9,6,3,7,4])[j]+K[2];if(h>9)h-=7;put(G(f<0?'E260':'E262'),gut+hs*(3.5+j*1.02),hy+(8-h)*hs/2,hs)}}
   // names above the staff once there is room, beside the row before that
   c.globalAlpha=o*r.v*v.apart*dim;c.font=gut?tagFont():`600 ${n>.5||sp>5?14:11}px ${sans}`;c.fillStyle=colour(l.id);c.textAlign='left';const ny=gut?y+2*sp+(narrow()?4:5):lerp(y+2*sp+4,y-Math.max(anchor?5:10,sp*(anchor?1.1:2.1)),n),nx=anchor?8:5;if(anchor)c.fillRect(0,y,3,4*sp);if(ny-lastY<11)continue;lastY=ny;c.lineWidth=4;c.strokeStyle=PAPER;c.lineJoin='round';const tag=gut?tagOf(l):l.name;c.strokeText(tag,nx,ny);c.fillText(tag,nx,ny)}}
 // family names while the strands are half apart
 const fo=a*step(pull,.22,.45)*(1-step(pull,.58,.8));if(fo>.01){c.font=`600 14px ${sans}`;c.textAlign='left';bands.forEach((b,f)=>{if(!b)return;c.globalAlpha=fo;c.fillStyle=['#17728a','#c27a0a',INK,RED,'#6b559c',INK][f%6];c.lineWidth=4;c.strokeStyle=PAPER;c.strokeText(FAM[f][0],8,b.top+15);c.fillText(FAM[f][0],8,b.top+15)})}
 // ruler
 c.globalAlpha=.94;c.fillStyle=PAPER;if(a>.05){c.globalAlpha=(TOP()?1:.94)*a;c.fillRect(0,0,W,v.R)}
 const w=barX(b0+1)-barX(b0),avg=(barX(Math.min(B.length,b1+1))-barX(b0))/(b1+1-b0),by=[1,2,5,10,20].find(s=>s*Math.min(w>0?avg:1e9,avg)>38)||20;c.textAlign='left'
 const said=[];if(sp>1.6)for(const [b,t,eq] of tempo){const i=b-1;if(i<b0||i>b1)continue;const x=Math.max(barX(i)+26,said.length?said.at(-1)[1]+4:-1e9);c.globalAlpha=1;c.fillStyle=INK;c.font=`700 14px Baskerville,"Times New Roman",serif`;c.fillText(t,x,v.R-9);let e=x+(t?c.measureText(t).width+10:0);if(eq){e=equal(eq,e,v.R-10)}said.push([x-4,e+8])}
 c.font=`600 12px ${sans}`;c.fillStyle='#53615a'
 for(let b=b0;b<=b1;b++){const no=act?act.num(b):b+first;if(no===null||no%by&&!(no===1&&by<10))continue;const x=barX(b)+3;if(x<2||x>W-14||said.some(s=>x+20>s[0]&&x<s[1]))continue;c.globalAlpha=lerp(.8,1,a);c.fillText(no,x,v.R-9)}
 if(a<.75){c.globalAlpha=1-a/.75;c.fillStyle=INK;c.font=`600 ${innerWidth<760?12:14}px ${sans}`;const ends=[];places.forEach(([b,t])=>{const x=barX(b-1);let j=0;while(ends[j]>x-6)j++;ends[j]=x+5+c.measureText(t).width;const y=H-inset()-8-j*18;c.fillRect(x,y-12,1.5,14+j*18);c.fillText(t,x+5,y)})}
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
// for bending: the notehead nearest the finger, or the ribbon under it
function grabAt(x,y){
 if(v.n<.5)return near(x,y,30);let best=null;const t0=timeAt(x-40),t1=timeAt(x+40);LN.forEach((l,i)=>{const r=rows[i];if(r.tv)for(let z=seek(l.n,t0,n=>n.at);z<l.n.length&&l.n[z].at<=t1;z++){const n=l.n[z],d=Math.hypot(noteX(n)-x,noteY(n,r)-y);if(d<32&&(!best||d<best.d))best={l,n,d}}})
 // a tied notehead belongs to the note that began it
 if(best&&!best.n[8]){const {l,n}=best;best.n=l.s.findLast(m=>m.at<n.at&&m.m0===n.m0&&m.at+m[8]>n.at-.02)}return best?.n?best:null
}
const rowAt=y=>{let best=null;rows.forEach((r,i)=>{if(r.tv){const d=Math.abs(v.oy+(r.y+2)*v.sp-y+(v.n>.5?v.sp*1.2:0));if(!best||d<best[0])best=[d,i]}});return best&&LN[best[1]]}
function attach(el){
 const again=el!==cv;cv=el;front=cv.getContext('2d');kept='';measure();if(!cam){arrange(true);cam={t:0,ry:0,sx:0,sy:0,sp:least()};whole()}
 if(!again)return
 if(hands)return hands(inner,cv)
 const P=new Map();let start=null,way=0,wait=0,grab=null,moved=false,tap=0,tx=0,ty=0,last=''
 const xy=e=>{const r=cv.getBoundingClientRect();return[e.clientX-r.left,e.clientY-r.top]}
 const sweep=([x,y],free)=>{view();const h=near(x,y,free?40:26),t=h&&!free?h.n.at:clamp(timeAt(x),0,T-.01);const k=h?h.l.id+h.n.i:'';if(k!==last||!k){last=k;if(h){glow=performance.now()+700;setTimeout(need,720)}state.touch(t,h&&[[h.l,h.n]])}else state.touch(t);need();return h}
 cv.onpointerdown=e=>{cv.setPointerCapture(e.pointerId);P.set(e.pointerId,xy(e));fly=null;held=performance.now()+4000;clearTimeout(wait)
  if(P.size===1){start=xy(e);moved=false;last='';way=0;view();const s=start;if(v.a>.8&&pull>=.95&&s[0]<v.PL&&s[1]>v.R){const l=rowAt(s[1]);lifted=l?LN.indexOf(l):-1;return}if(state.bending()){const h=grabAt(...s);if(h){grab={...h,b:h.n.b||0,px:Math.max(cam.sp/2,e.pointerType==='touch'?9:6)};state.bend(h.l,h.n,grab.b,true);return}}wait=setTimeout(()=>{if(P.size===1&&!moved){scrubbing=true;state.pause();sweep(s,true)}},260)}else{moved=true;scrubbing=false;lifted=-1;grab=null;way=0}}
 cv.onpointermove=e=>{const o=P.get(e.pointerId);if(!o)return;const p=xy(e);held=performance.now()+4000
  if(P.size===2){const other=[...P].find(([i])=>i!==e.pointerId)[1],d0=Math.hypot(o[0]-other[0],o[1]-other[1]),d1=Math.hypot(p[0]-other[0],p[1]-other[1]),m0=[(o[0]+other[0])/2,(o[1]+other[1])/2],m1=[(p[0]+other[0])/2,(p[1]+other[1])/2]
   // two fingers up and down part the strands; any other pinch changes the size
   P.set(e.pointerId,p);if(!way){way={x:Math.abs(o[0]-other[0]),y:Math.abs(o[1]-other[1])}}
   if(!way.kind){const ax=Math.abs(Math.abs(p[0]-other[0])-way.x),ay=Math.abs(Math.abs(p[1]-other[1])-way.y);if(Math.max(ax,ay)<12)return;view();way.kind=v.a>.6&&ay>ax*2.2&&Math.abs(p[1]-other[1])+way.y>Math.abs(p[0]-other[0])?'pull':'size'}
   if(way.kind==='pull'){setPull(pull+(Math.abs(p[1]-other[1])-Math.abs(o[1]-other[1]))/(H*.55),true);return}
   hold(...m0);cam.sx=m1[0];cam.sy=m1[1];cam.sp=clamp(cam.sp*d1/Math.max(20,d0),least(),most());return need()}
  if(grab){moved=true;P.set(e.pointerId,p);const b=clamp(grab.b+Math.round((start[1]-p[1])/grab.px),-7,7);if(b!==(grab.n.b||0))state.bend(grab.l,grab.n,b);return}
  if(lifted>=0){if(Math.abs(p[1]-start[1])>6)moved=true;rows[lifted].lift=(p[1]-start[1])/cam.sp;P.set(e.pointerId,p);return need()}
  if(scrubbing){P.set(e.pointerId,p);return sweep(p,true)}
  if(!moved&&Math.hypot(p[0]-start[0],p[1]-start[1])<8)return
  moved=true;clearTimeout(wait);cam.sx+=p[0]-o[0];cam.sy+=p[1]-o[1];P.set(e.pointerId,p);need()}
 const up=e=>{if(!P.delete(e.pointerId))return;clearTimeout(wait);if(grab){grab=null;return need()}if(lifted>=0){const i=lifted,far=Math.abs(rows[i].lift)*cam.sp;lifted=-1;need();if(moved){if(far>22)state.lift(LN[i]);return}}
  if(way?.kind==='pull'&&P.size===0)setPull([0,.5,1].reduce((m,s)=>Math.abs(s-pull)<Math.abs(m-pull)?s:m));if(scrubbing){scrubbing=false;state.done();return need()}
  if(moved||e.type==='pointercancel')return
  const p=xy(e),now=performance.now();view()
  if(now-tap<320&&Math.hypot(p[0]-tx,p[1]-ty)<30){tap=0;return zoom(cam.sp>=most()*.8?least()/cam.sp:v.a<.9?readable()/cam.sp:2.1,...p,700)}
  tap=now;tx=p[0];ty=p[1]
  if(v.a>.8&&p[0]<v.PL&&p[1]>v.R){const l=rowAt(p[1]);if(l)state.front().includes(l.id)?state.lift(l):state.solo(l)}else{const w=wordAt(...p);w===null?sweep(p):state.word(w)}}
 cv.onpointerup=up;cv.onpointercancel=up
 cv.onwheel=e=>{const r=cv.getBoundingClientRect(),d=e.deltaMode?16:1;held=performance.now()+4000;if(e.ctrlKey||e.metaKey){e.preventDefault();return zoom(Math.exp(-e.deltaY*d*.008),e.clientX-r.left,e.clientY-r.top)}
  view();const x=cam.sx,y=cam.sy;fly=null;cam.sx-=(e.shiftKey?e.deltaY:e.deltaX)*d;if(!e.shiftKey)cam.sy-=e.deltaY*d;view();if(Math.abs(cam.sx-x)+Math.abs(cam.sy-y)>.5)e.preventDefault();need()}
 cv.onkeydown=e=>{if(state.bending()&&state.key(e.key)){e.preventDefault();e.stopPropagation();return}if(e.key==='+'||e.key==='='||e.key==='-'){e.preventDefault();e.stopPropagation();return zoom(e.key==='-'?1/1.6:1.6,W/2,H/2,350)}const s={ArrowRight:1,ArrowLeft:-1}[e.key];if(s){e.preventDefault();e.stopPropagation();state.nudge(s)}}
}
const inner={get v(){return v},get cam(){return cam},get W(){return W},get H(){return H},view,need,near,grabAt,rowAt,wordAt,xAt,timeAt,least,most,setPull,readable,noteX,noteY,rows:()=>rows,land(){fly=null},glow(ms){glow=performance.now()+ms;setTimeout(need,ms+20)},size(f,y=H/2){view();fly=null;const ry=(y-v.oy)/v.sp;cam={...cam,ry,sy:y,sp:clamp(cam.sp*f,least(),most())};need()}}
function setPull(p,now){pullT=clamp(p,0,1);if(now)pull=pullT;held=performance.now()+800;state.pulled(pullT);need()}
function measure(){if(!cv?.isConnected)return;const w=cv.clientWidth,h=cv.clientHeight,q=dots();if(w<120)return/* a passing 16 px layout would divide by zero */;if(cam&&W&&w!==W){const at0=cam.sp<=least()*1.02;cam.sx*=w/W;cam.sy*=h/H;W=w;H=h;if(at0)cam.sp=least();cam.sp=clamp(cam.sp,least(),most())}W=w;H=h;if(cv.width!==Math.round(W*q)||cv.height!==Math.round(H*q)){cv.width=Math.round(W*q);cv.height=Math.round(H*q)}}
/** Bring the moment into view without changing the size. */
function reveal(t,ms=350){if(!cam||!W)return;view();const x=xAt(t);if(x<v.PL||x>W-30)go({...cam,t,sx:Math.max(W*.3,v.PL+20)},ms);need()}
return{inner,go,attach,load,feed,gauge,need,pull:setPull,get pulled(){return pullT},rowOf:i=>rows[i].y+rows[i].lift,arrange:()=>{arrange();need()},visit,focus,get tall(){return !!cam&&rowsH*cam.sp>H-inset()-val(head)+4},whole,zoom:f=>{held=performance.now()+1200;zoom(f,Math.max(W*.4,60),H/2,420)},reveal,resize:()=>{measure();need()},
 get follow(){return held},free(){held=0},get window(){if(!cam||!W)return[0,T];view();return[Math.max(0,timeAt(v.a>.5?v.PL:0)),timeAt(W)]},get close(){return cam?Math.log(cam.sp/least())/Math.log(most()/least()):0},get info(){return{...v,cam,W,H,rowsH,eng:!!eng}}}
}
