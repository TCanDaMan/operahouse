/* The whole prelude: every line of the orchestra as notation, ribbons, picture and sound. Uses helpers from index.html at call time. */
const FULL=(()=>{
const B=SCORE.bars,LN=SCORE.lines,T=B.at(-1)[4]+B.at(-1)[0]*4/B.at(-1)[1]
const COL={s:'#be3b21',w:'#17728a',b:'#c27a0a',t:'#182e2b'}
const SEC=[['timp','Timpani','t','timp'],['tp','Trumpets','b','tp1 tp2 tp3'],['tb','Trombones','b','tb1 tb2 tb3'],['tu','Tuba','b','tu'],
 ['hn','Horns','b','hn1 hn2 hn3 hn4'],['cl','Clarinets','w','cl1 cl2 cl3'],['bn','Bassoons','w','bn1 bn2 bn3'],['cbn','Contra','w','cbn'],
 ['fl','Flutes','w','fl1 fl2 fl3'],['ob','Oboes','w','ob1 ob2 ob3'],['eh','Eng. horn','w','eh'],
 ['vn1','Violins 1','s','vn1'],['vn2','Violins 2','s','vn2'],['va','Violas','s','va'],['vc','Cellos','s','vc'],['cb','Basses','s','cb']].map(([id,name,f,l])=>({id,name,f,lines:l.split(' ')}))
const ROWS=[[0,4],[4,8],[8,11],[11,16]]
const byId=Object.fromEntries(LN.map(l=>[l.id,l])),secOf=id=>SEC.find(s=>s.lines.includes(id)),col=id=>COL[secOf(id).f]
LN.forEach(l=>{l.by={};l.n.forEach((n,i)=>{n.i=i;n.at=B[n[0]-1][4]+n[1];(l.by[n[0]]??=[]).push(n)});l.rb={};l.r.forEach(x=>(l.rb[x[0]]??=[]).push(x));l.s=l.n.filter(n=>n[8])})
const barLen=i=>B[i][0]*4/B[i][1],barAt=t=>{let i=B.findLastIndex(b=>b[4]<=t+1e-6);return Math.max(0,i)}
const PLACES=[[1,'Tune'],[20,'Shadow'],[39,'Grail'],[44,'Faith'],[78,'Hope?']]
let sel=new Set(['vn1']),one=0,mix=0,piano=false,slow=false,pos=0,on=false,raf=0,layout=null,win=[0,0],queue=[],qi=0,t0=0,p0=0
const lines=()=>SEC.filter(s=>sel.has(s.id)).flatMap(s=>sel.size===1&&one?[s.lines[one-1]]:s.lines).filter(Boolean)
const title=()=>{const s=SEC.filter(s=>sel.has(s.id));return s.length>2?s.length+' sections':s.map(s=>s.name).join(' and ')}

/* ---------- time: beats to seconds, following each bar's own tempo */
const sec=[0];B.forEach((b,i)=>sec.push(sec[i]+barLen(i)*60/b[3]))
const toSec=t=>{const i=barAt(t);return sec[i]+(t-B[i][4])*60/B[i][3]},toBeat=s=>{let i=sec.findLastIndex(v=>v<=s+1e-9);i=Math.min(B.length-1,Math.max(0,i));return B[i][4]+(s-sec[i])*B[i][3]/60}

/* ---------- the picture of the whole prelude */
function paint(cv){
 const W=cv.clientWidth,H=cv.clientHeight;if(!W)return
 const q=Math.min(2,devicePixelRatio||1),c=cv.getContext('2d');cv.width=W*q;cv.height=H*q;c.scale(q,q)
 const g=c.createLinearGradient(0,0,W,0);[[0,'#f9e8c4'],[.17,'#f6dcaf'],[.2,'#ccd2d0'],[.32,'#c3ccd0'],[.36,'#f8ebc6'],[.62,'#fbe6b4'],[.7,'#e7d3c4'],[1,'#d9d8d2']].forEach(([a,b])=>g.addColorStop(a,b));c.fillStyle=g;c.fillRect(0,0,W,H)
 const X=t=>t/T*W,Y=m=>H-20-(m-28)/(94-28)*(H-30),me=new Set(view==='full'?lines():[]);c.lineCap='round'
 for(const pass of [0,1])for(const l of LN){const mine=me.has(l.id);if(!!pass!==mine)continue
  c.strokeStyle=col(l.id);c.globalAlpha=me.size?(mine?.95:.2):.5;c.lineWidth=mine?3.2:2
  c.beginPath();for(const n of l.s){const y=Y(n[3]);c.moveTo(X(n.at)+.6,y);c.lineTo(Math.max(X(n.at)+1,X(n.at+n[8])-.8),y)}c.stroke()}
 c.globalAlpha=1
 const im=c.getImageData(0,0,cv.width,cv.height),a=im.data;let s=7;for(let i=0;i<a.length;i+=4){s=Math.imul(s,1664525)+1013904223>>>0;const v=(s/4294967296-.5)*22;a[i]+=v;a[i+1]+=v;a[i+2]+=v}c.putImageData(im,0,0)
}
function map(){
 return `<div class="fmap" data-map role="slider" tabindex="0" aria-label="Bar" aria-valuemin="1" aria-valuemax="${B.length}" aria-valuenow="${barAt(pos)+1}"><canvas aria-hidden="true"></canvas>${PLACES.map(([b,n])=>`<span style="left:${B[b-1][4]/T*100}%${b===39?';bottom:21px':''}">${n}</span>`).join('')}<i></i></div>`
}
function wire(){
 const m=document.querySelector('[data-map]');if(!m)return
 paint(m.querySelector('canvas'))
 let down=false;const go=e=>{const r=m.getBoundingClientRect(),t=Math.max(0,Math.min(T-.01,(e.clientX-r.left)/r.width*T));if(view!=='full')return open(barAt(t)+1);seek(B[barAt(t)][4])}
 m.onpointerdown=e=>{down=true;if(view==='full')try{m.setPointerCapture(e.pointerId)}catch{}go(e)};m.onpointermove=e=>{if(down&&view==='full')go(e)};m.onpointerup=m.onpointercancel=()=>down=false
 m.onkeydown=e=>{const k={ArrowRight:1,ArrowLeft:-1,PageDown:8,PageUp:-8}[e.key];if(!k&&e.key!=='Enter')return;e.preventDefault();e.stopPropagation();if(view!=='full')return open(1);seek(B[Math.max(0,Math.min(B.length-1,barAt(pos)+k))][4])}
}

/* ---------- notation */
const BOT={treble:30,alto:24,tenor:22,bass:18},KS={treble:0,alto:-1,tenor:1,bass:-2}
const CLEF={
 treble:(x,y,k)=>`<path transform="translate(${x} ${y}) scale(${k})" d="M23 8c-15 10 -23 -11 -11 -12c9 0 7 11 1 10M23 8C32 0 8 -54 20 -64C38 -41 -4 -30 6 -12C13 2 36 -9 26 -22C18 -31 6 -19 17 -13" fill="none" stroke="currentColor" stroke-width="2.6"/>`,
 bass:(x,y,k)=>`<g transform="translate(${x} ${y}) scale(${k})"><circle cx="7" cy="-36" r="4.2"/><path d="M4 -37C5 -52 27 -52 26 -33C25 -18 14 -8 2 -2C13 -11 19 -21 19 -34C19 -48 8 -47 6 -38Z"/><circle cx="32" cy="-42" r="2.3"/><circle cx="32" cy="-30" r="2.3"/></g>`,
 c:(x,y,k)=>`<g transform="translate(${x} ${y}) scale(${k})"><path d="M3 -24h4v48h-4zM10 -24h1.6v48h-1.6z"/><path d="M12 0C18 -3 17 -7 20 -7C31 -4 32 -25 20 -24C15 -23 14 -18 17 -16M12 0C18 3 17 7 20 7C31 4 32 25 20 24C15 23 14 18 17 16" fill="none" stroke="currentColor" stroke-width="3"/><circle cx="17" cy="-17" r="2.6"/><circle cx="17" cy="17" r="2.6"/></g>`}
const AC=['','♭','♮','♯','♭♭','𝄪'],base=v=>parseInt(v),flags=v=>({8:1,16:2,32:3})[base(v)]||0,dots=v=>v.split('.').length-1
const keySig=(l,i)=>l.shift===null?0:B[i][2]+l.shift
const clefAt=(l,bar,beat)=>l.cl.findLast(c=>c[0]<bar||c[0]===bar&&c[1]<=beat+.002)?.[2]||l.clef
LN.forEach(l=>{l.n.forEach(n=>n.h=n[4]-BOT[clefAt(l,n[0],n[1])]);l.cc=l.cl.filter(c=>c[0]>1);l.div=n=>n[7]&384;l.sl.forEach(v=>{const a=l.n[v[0]],b=l.n[v[1]];v.ns=l.n.slice(v[0],v[1]+1).filter(n=>!l.div(n)||l.div(n)===l.div(a)||l.div(n)===l.div(b));v.up=l.div(a)?l.div(a)===128:v.ns.some(n=>n.h>=4)})})
function barTicks(i,ls,first){
 const m=new Map();for(const l of ls){for(const n of l.by[i+1]||[]){const k=n[1];m.set(k,Math.max(m.get(k)||0,n[5]?1:0))}if(l.by[i+1])for(const x of l.rb[i+1]||[])if(!m.has(x[1]))m.set(x[1],0)}
 const cl=new Set();for(const l of ls)for(const c of l.cc)if(c[0]===i+1&&(c[1]||!first)){cl.add(c[1]);if(!m.has(c[1]))m.set(c[1],0)}
 if(!m.size)m.set(0,0)
 const t=[...m.keys()].sort((a,b)=>a-b),g=S().g;let x=g*2.2;const at=[]
 t.forEach((k,j)=>{if(m.get(k))x+=g*1.6;if(cl.has(k))x+=g*(k?4.6:3);at.push([k,x]);const d=(t[j+1]??barLen(i))-k;x+=Math.max(g*2.35,g*(1.2+3.9*Math.sqrt(d)))})
 return{at,w:Math.max(x,g*9)}
}
const S=()=>innerWidth<=760?{g:5,k:.83}:{g:5.6,k:.93}
function plan(W,ls){
 const {g}=S(),sys=[],head=i=>g*7+Math.max(...ls.map(l=>Math.abs(keySig(l,i))))*g*1.35+g
 let i=win[0];const many=ls.length>2?1:ls.length>1?2:3
 while(i<B.length&&sys.length<many){const h=head(i)+(i===0||timeNew(i)?g*4:0);let w=h,bars=[];while(i<B.length){const b=barTicks(i,ls,!bars.length),extra=bars.length&&timeNew(i)?g*4:0;if(bars.length&&w+b.w+extra>W-4)break;if(bars.length&&B[i][2]!==B[i-1][2])break;bars.push({i,...b,extra});w+=b.w+extra;i++}sys.push({bars,h,w})}
 win=[win[0],i-1];return sys
}
const timeNew=i=>i===0||B[i][0]!==B[i-1][0]
function stave(l,s,y,W,xs){
 const {g,k}=S(),a=s.bars[0].i,z=s.bars.at(-1).i,cf=clefAt(l,a+1,0),Y=n=>y-n.h*g,c=col(l.id)
 let o='',u='';const line=(d,w=1,extra='')=>`<path d="${d}" fill="none" stroke="currentColor" stroke-width="${w}" ${extra}/>`
 for(let i=0;i<5;i++)o+=`<path d="M0 ${y-i*2*g}H${W}" stroke="#7d8b83"/>`
 o+=cf==='treble'?CLEF.treble(0,y,k):cf==='bass'?CLEF.bass(0,y,k):CLEF.c(2,y-(cf==='alto'?4:6)*g,k)
 const f=keySig(l,a),fl=[4,7,3,6,2,5,1],sh=[8,5,9,6,3,7,4]
 for(let i=0;i<Math.abs(f);i++){let h=(f<0?fl[i]:sh[i])+KS[cf];if(h>9)h-=7;o+=`<text x="${g*6.4+i*g*1.35}" y="${y-h*g+g*.8}" font-size="${g*3.5}">${f<0?'♭':'♯'}</text>`}
 const ferm=[],pts=[],nb={},box=[],over=(p,q)=>box.filter(v=>v[0]<q&&v[1]>p),topAt=(p,q)=>Math.min(y-8*g,...over(p,q).map(v=>v[2]));let trip=0
 box.push([0,g*6,y-(cf==='treble'?11:9)*g,y])
 s.bars.forEach((b,bi)=>{
  const x0=xs[bi],xAt=t=>{let p=b.at.find(v=>Math.abs(v[0]-t)<.002);return x0+(p?p[1]*b.sc:0)},num=b.i+1,ns=l.by[num]||[]
  if(timeNew(b.i))[B[b.i][0],B[b.i][1]].forEach((v,j)=>o+=`<text class="meter" x="${x0-g*1.2}" y="${y-(j?0:4)*g-g*.15}" text-anchor="middle" style="font-size:${g*4.4}px">${v}</text>`)
  o+=`<path d="M${x0+b.w*b.sc} ${y}V${y-8*g}" stroke="#7d8b83"/>`
  for(const v of l.cc)if(v[0]===num&&(v[1]||bi)){const x=xAt(v[1])-g*((ns.some(n=>Math.abs(n[1]-v[1])<.002&&n[5])?3.4:1.4)+4.2),q=k*.78;o+=v[2]==='treble'?CLEF.treble(x,y,q):v[2]==='bass'?CLEF.bass(x,y-g,q):CLEF.c(x,y-(v[2]==='alto'?4:6)*g,q)}
  for(const v of l.fm)if(v[0]===num)ferm.push(ns.length?xAt(v[1]):x0+b.w*b.sc/2)
  if(!ns.length){o+=`<rect x="${x0+b.w*b.sc/2-g*1.2}" y="${y-6*g}" width="${g*2.4}" height="${g}"/>`;return}
  const div=ns.some(n=>n[7]&384)
  if(!div)for(const r of l.rb[num]||[]){const x=xAt(r[1]),v=base(r[2])
   if(v<=2)o+=`<rect x="${x-g*1.1}" y="${y-(v===1?6:5)*g}" width="${g*2.2}" height="${g}"/>`
   else if(v===4)o+=line(`M${x-g*.5} ${y-6.4*g}l${g} ${1.6*g}q${-1.2*g} ${g} ${.2*g} ${2.2*g}q${-1.5*g} ${-.4*g} ${-.5*g} ${1.2*g}`,2)
   else for(let q=0;q<flags(r[2]);q++)o+=`<circle cx="${x-g*.4-q*g*.3}" cy="${y-(5.2-q*2)*g}" r="${g*.42}"/>`+line(`M${x-g*.4-q*g*.3} ${y-(5.2-q*2)*g}q${g} ${g*.7} ${g*1.4} ${-g*.3}`,1.3)+(q?'':line(`M${x+g} ${y-5.6*g}L${x} ${y-(1.4-(flags(r[2])-1)*-1)*g}`,1.3))
   if(dots(r[2]))o+=`<circle cx="${x+g*1.9}" cy="${y-5*g}" r="${g*.3}"/>`}
  for(const voice of div?[128,256,0]:[-1]){
   const vs=voice<0?ns:ns.filter(n=>(n[7]&384)===voice);if(!vs.length)continue
   // beams: neighbours inside one beat
   const groups=[];let cur=null;for(const n of vs){const u=n[7]&64?2/3:1,bt=Math.floor(n[1]/u+1e-3),ok=flags(n[6])&&cur&&cur.bt===bt&&cur.ns.at(-1)!==n&&Math.abs(cur.ns.at(-1)[1]+cur.ns.at(-1)[2]-n[1])<.01;if(ok)cur.ns.push(n);else{cur={bt,ns:[n]};groups.push(cur)}if(!flags(n[6]))cur=null}
   for(const G of groups){
    const q=G.ns,mean=q.reduce((a,n)=>a+n.h,0)/q.length,dn=voice===256?true:voice===128?false:mean>=4,s1=dn?1:-1,ys=q.map(Y),hx=g*1.08
    let tip=dn?Math.max(...ys)+g*6:Math.min(...ys)-g*6;if(q.length===1){tip=ys[0]+s1*g*6.6;if(dn&&tip<y-4*g)tip=y-4*g;if(!dn&&tip>y-4*g)tip=y-4*g}
    const beam=q.length>1
    q.forEach((n,j)=>{
     const x=xAt(n[1]),cy=ys[j],h=n.h,sx=x-s1*hx,v=base(n[6]);let e=''
     for(let d=-2;d>=h;d-=2)e+=line(`M${x-g*1.9} ${y-d*g}H${x+g*1.9}`);for(let d=10;d<=h;d+=2)e+=line(`M${x-g*1.9} ${y-d*g}H${x+g*1.9}`)
     e+=`<ellipse cx="${x}" cy="${cy}" rx="${g*1.15}" ry="${g*.8}" transform="rotate(-20 ${x} ${cy})" ${v<=2?'fill="#fffdf6" stroke="currentColor" stroke-width="2"':''}/>`
     if(n[5])e+=`<text x="${x-g*(n[5]===4?5:3.2)}" y="${cy+g*.95}" font-size="${g*3.5}">${AC[n[5]]}</text>`
     for(let d=0;d<dots(n[6]);d++)e+=`<circle cx="${x+g*(2+d*.9)}" cy="${cy-(h%2?0:g*.5)}" r="${g*.32}"/>`
     if(v>1)e+=line(`M${sx} ${cy}V${tip}`,1.3)
     if(beam&&j<q.length-1){const x2=xAt(q[j+1][1])-s1*hx,m=Math.min(flags(n[6]),flags(q[j+1][6]));for(let b=0;b<m;b++)e+=line(`M${sx-.6} ${tip-s1*b*g*1.15}H${x2+.6}`,g*.68)}
     if(beam)for(let b=0;b<flags(n[6]);b++)if(!(j<q.length-1&&b<flags(q[j+1][6]))&&!(j&&b<flags(q[j-1][6])))e+=line(`M${sx} ${tip-s1*b*g*1.15}h${j?-g*1.6:g*1.6}`,g*.68)
     if(!beam)for(let b=0;b<flags(n[6]);b++)e+=line(`M${sx} ${tip-s1*b*g*1.3}q${g*.4} ${-s1*g*1.4} ${g*1.4} ${-s1*g*2.3}q${g*.6} ${-s1*g} 0 ${-s1*g*2}`,1.6)
     if(n[7]&8||n[7]&16&&v>4)for(let b=0;b<3;b++)e+=line(`M${(v===1?x:sx)-g} ${(v===1?cy+s1*g*3:(cy+tip)/2)+b*g-g+g*.4}l${g*2} ${-g*.8}`,g*.5)
     if(n[7]&16&&!(n[7]&2))e+=`<text class="dyn" x="${x-g}" y="${Math.min(y-8*g,cy)-g*2.4}" style="font-size:${g*2.8}px">tr</text>`
     if(n[7]&4)e+=line(`M${x-g*.8} ${Math.min(y-8*g,cy-g,dn?1e9:tip)-g*.9}l${g*.8} ${-g*1.5}l${g*.8} ${g*1.5}`,1.6)
     if(n[7]&32)e+=`<text class="dyn" x="${x-g}" y="${Math.min(y-8*g,cy)-g*2}" style="font-size:${g*2.4}px">pizz.</text>`
     if(n[7]&1){const nx=l.n.slice(n.i+1,n.i+80).find(m=>m[7]&2&&m[3]===n[3]&&Math.abs(m.at-n.at-n[2])<.02);const same=nx&&nx[0]===num?xAt(nx[1]):nx&&nx[0]<=z+1?(()=>{const q=s.bars.findIndex(v=>v.i===nx[0]-1),p=s.bars[q]?.at.find(v=>Math.abs(v[0]-nx[1])<.002);return p?xs[q]+p[1]*s.bars[q].sc:W})():W-3,w=-s1*g*1.5;e+=line(`M${x+g*.6} ${cy+w}Q${(x+same)/2} ${cy+w*2.1} ${same-g*.6} ${cy+w}`,1.4)}
     o+=`<g fill="currentColor" stroke-width="0" data-f="${l.id}:${n.i}">${e}</g>`;if(voice!==256)pts.push([x,cy,n.at,n[2]])
     const te=v>1?tip:cy,mark=n[7]&36||n[7]&16&&!(n[7]&2),t0=Math.min(cy-g,te)
     nb[n.i]={x,cy,up:Math.min(cy-g*1.5,te-g*.7),dn:Math.max(cy+g*1.5,te+g*.7)};box.push([x-g*2,x+g*2,mark?Math.min(y-8*g,t0)-g*4.6:t0,Math.max(cy+g,te)])
    })
    if(beam&&/t/.test(q[0][6])&&trip++<2){const a=xAt(q[0][1]),b=xAt(q[Math.min(2,q.length-1)][1]);o+=`<text class="dyn" x="${(a+b)/2-s1*hx}" y="${tip+s1*g*2+(dn?g:0)}" text-anchor="middle" style="font-size:${g*2.3}px">3</text>`}
   }}
 })
 // slurs: raised until they clear the notes they cover
 const A1=a+1,Z1=z+1
 for(const v of l.sl){
  const f=l.n[v[0]],e=l.n[v[1]];if(f[0]>Z1||e[0]<A1)continue
  const ns=v.ns.map(n=>nb[n.i]).filter(Boolean);if(!ns.length)continue
  const s1=v.up?-1:1,edge=q=>v.up?q.up:q.dn,p=nb[v[0]],q=nb[v[1]],x1=p?p.x:xs[0]-g,x2=q?q.x:W-3;if(x2-x1<g)continue
  const y1=p?edge(p):edge(ns[0]),y2=q?edge(q):edge(ns.at(-1)),sh=Math.min(.22,g*6/(x2-x1)),bx=x1+(x2-x1)*sh,cx=x2-(x2-x1)*sh,pt=(t,A,B,C,D)=>(1-t)**3*A+3*t*(1-t)**2*B+3*t*t*(1-t)*C+t**3*D
  let hgt=Math.min(g*4,g+(x2-x1)*.09);for(let i=0;i<16;i++){if(ns.every(m=>{if(m.x<=x1+g||m.x>=x2-g)return true;const t=(m.x-x1)/(x2-x1),yy=pt(t,y1,y1+s1*hgt,y2+s1*hgt,y2);return v.up?yy<=m.up+g*.3:yy>=m.dn-g*.3}))break;hgt+=g*.7}
  const c1=y1+s1*hgt,c2=y2+s1*hgt;o+=`<path d="M${x1} ${y1}C${bx} ${c1} ${cx} ${c2} ${x2} ${y2}C${cx} ${c2+s1*g*.5} ${bx} ${c1+s1*g*.5} ${x1} ${y1}Z" fill="currentColor" stroke="currentColor" stroke-width=".7"/>`
  for(let i=0;i<8;i++){const t=(i+.5)/8,yy=pt(t,y1,c1,c2,y2)+s1*g*.4;box.push([x1+(x2-x1)*i/8,x1+(x2-x1)*(i+1)/8,Math.min(yy,y),Math.max(yy,y)])}
 }
 for(const x of ferm){const q=topAt(x-g*2,x+g*2)-g*1.2;o+=line(`M${x-g*1.9} ${q}A${g*1.9} ${g*1.9} 0 0 1 ${x+g*1.9} ${q}`,1.7)+`<circle cx="${x}" cy="${q-g*.4}" r="${g*.4}"/>`;box.push([x-g*2,x+g*2,q-g*2.2,y])}
 for(const v of l.w)if(v[0]>=A1&&v[0]<=Z1){const w=v[2].length*g*1.25,x=Math.min(W-w,xOf(s,xs,B[v[0]-1][4]+v[1])-g),q=topAt(x,x+w)-g*1.1;o+=`<text class="dyn" x="${x}" y="${q}" style="font-size:${g*2.5}px">${v[2]}</text>`;box.push([x,x+w,q-g*2.4,y])}
 // dynamics and hairpins, under the lowest note of the system
 const low=Math.max(y+g*3,...box.map(v=>v[3]+g))+g*2,X=t=>xOf(s,xs,t),t1=B[z][4]+barLen(z),ds=l.d.map(d=>[B[d[0]-1][4]+d[1],d[2]])
 ds.forEach(([t,m],i)=>{const hair=m==='<'||m==='>',end=hair?Math.min(t1,ds[i+1]?.[0]??t+4,t+8):t;if(end<B[a][4]||t>=t1)return
  if(!hair){if(t>=B[a][4])o+=`<text class="dyn" x="${X(t)-g}" y="${low+g*.9}" style="font-size:${g*3}px">${m}</text>`;return}
  const x=X(Math.max(t,B[a][4]))+(ds[i-1]&&Math.abs(ds[i-1][0]-t)<.3?g*3.4:0),x2=X(end)-g*1.4;if(x2>x+4)o+=line(m==='<'?`M${x2} ${low-g*.7}L${x} ${low}L${x2} ${low+g*.7}`:`M${x} ${low-g*.7}L${x2} ${low}L${x} ${low+g*.7}`,1)})
 if(look===1){let d='',run=0;pts.forEach((p,i)=>{const q=pts[i-1];if(q&&p[2]-q[2]-q[3]<.02){const m=(q[0]+p[0])/2;d+=`C${m} ${q[1]} ${m} ${p[1]} ${p[0]} ${p[1]}`}else d+=`${q?`H${q[0]+3}`:''}M${p[0]} ${p[1]}h.1`});u=`<path d="${d}" fill="none" stroke="${c}" stroke-width="${g*3.4}" stroke-linecap="round" stroke-linejoin="round" opacity=".28"/>`}
 const wy=topAt(0,l.name.length*9+6)-g*2
 return{svg:u+o+`<text class="who" x="2" y="${wy}" fill="${c}">${l.name}</text>`,top:Math.min(wy-13,...box.map(v=>v[2])),bot:low+g*1.4}
}
// how the pulse carries over: old notes = new notes
function tempoMark(bar,x,y,W){
 const t=SCORE.tempo.find(v=>v[0]===bar);if(!t)return ''
 x=Math.max(0,Math.min(x,W-t[1].length*7.6-(t[2]?90:0)))
 let o=t[1]?`<text class="tempo" x="${x}" y="${y}">${t[1]}</text>`:'';x+=t[1].length*7.6+(t[1]?8:0)
 t[2]?.forEach((c,i)=>{if(i){o+=`<text class="tempo" x="${x}" y="${y}">=</text>`;x+=14}
  for(let k=0;k<(parseInt(c)||1);k++){o+=`<g transform="translate(${x+4} ${y-3})"><ellipse rx="3.8" ry="2.7" transform="rotate(-20)" ${c.includes('h')?'fill="none" stroke="currentColor" stroke-width="1.5"':''}/><path d="M3.4 0V-12" stroke="currentColor" stroke-width="1.2"/>${c.includes('.')?'<circle cx="7.5" cy="0" r="1.3"/>':''}</g>`;x+=11}x+=c.includes('.')?6:2})
 return o
}
const SAYS={'Sehr langsam':'very slow','Wie vorher':'as before','Etwas zurückhaltend':'holding back a little','Sehr gehalten':'very sustained','Etwas gedehnt':'stretched a little','ten.':'held for its full length','ausdrucksvoll':'with expression','sehr gehalten':'very sustained','sehr ausdrucksvoll':'with great expression','sehr getragen':'solemn and very sustained','get.':'the section divides','Dämpfer weg':'mutes off','mit Dämpfer':'with mutes','sehr zart':'very tender','weich':'soft and gentle'}
function wordsHere(){
 const el=$('fwords');if(!el)return
 const inn=b=>b>win[0]&&b<=win[1]+1,w=[...new Set([...SCORE.tempo.filter(t=>t[1]&&inn(t[0])).map(t=>t[1]),...lines().flatMap(id=>byId[id].w.filter(v=>inn(v[0])).map(v=>v[2]))])]
 el.hidden=look===2||!w.length;el.innerHTML=w.map(t=>`<i lang="de">${t}</i> ${SAYS[t]||''}`).join('; ')
}
function xOf(s,xs,t){
 let q=s.bars.findLastIndex(b=>B[b.i][4]<=t+1e-6);if(q<0)q=0
 const b=s.bars[q],u=t-B[b.i][4],p=[...b.at.map(v=>[v[0],v[1]*b.sc]),[barLen(b.i),b.w*b.sc]];let j=p.findLastIndex(v=>v[0]<=u+1e-6);if(j<0)return xs[q]+p[0][1]
 const n=p[j+1];return xs[q]+(n?p[j][1]+(n[1]-p[j][1])*(u-p[j][0])/(n[0]-p[j][0]):p[j][1])
}
function draw(){
 const el=$('fstaff');if(!el)return
 drawIt(el);wordsHere()
}
function drawIt(el){
 const box=el.parentElement,ls=lines().map(id=>byId[id]);let W=box.clientWidth
 if(look===2)return roll(el,W,ls)
 const {g}=S(),sys=plan(W,ls);W=Math.max(W,...sys.map(s=>s.w));layout={kind:'staff',rows:[]}
 let y=0,o=''
 for(const s of sys){
  const free=W-s.w,sum=s.bars.reduce((a,b)=>a+b.w,0),stretch=Math.min(1+free/sum,1.9);let x=s.h;const xs=s.bars.map(b=>{x+=b.extra;const v=x;b.sc=stretch;x+=b.w*stretch;return v})
  const SW=Math.max(x,s.h),top=y+=s.bars.some(b=>SCORE.tempo.some(t=>t[0]===b.i+1))?18:0;y+=g*2.4
  y+=g*1.2;ls.forEach(l=>{const v=stave(l,s,0,SW,xs);y-=v.top;o+=`<g transform="translate(0 ${y})">${v.svg}</g>`;y+=v.bot+g})
  s.bars.forEach((b,j)=>o+=`<text class="num" x="${xs[j]+(timeNew(b.i)?g*2:2)}" y="${top+12}">${b.i+1}</text>`+tempoMark(b.i+1,xs[j]+(timeNew(b.i)?g*2:2),top-6,SW))
  layout.rows.push({s,xs,top,bottom:y,t0:B[s.bars[0].i][4],t1:B[s.bars.at(-1).i][4]+barLen(s.bars.at(-1).i)});y+=8
 }
 el.setAttribute('viewBox',`0 0 ${W} ${y}`);el.style.width=W+'px';el.style.height=y+'px';el.innerHTML=o+'<path id="fnow" stroke="#be3b21" stroke-width="2"/>'
 sweepF()
}
function roll(el,W,ls){
 const n=innerWidth<=760?4:8,H=300;win=[win[0],Math.min(B.length-1,win[0]+n-1)]
 const a=B[win[0]][4],b=B[win[1]][4]+barLen(win[1]),X=t=>(t-a)/(b-a)*W,all=ls.flatMap(l=>l.s.filter(n=>n.at+n[8]>a&&n.at<b).map(n=>[l,n])),ms=all.map(v=>v[1][3]),lo=Math.min(...ms,60)-2,hi=Math.max(...ms,67)+2,Y=m=>22+(hi-m)/(hi-lo)*(H-34)
 let o='';for(let i=win[0];i<=win[1];i++)o+=`<path d="M${X(B[i][4])} 0V${H}" stroke="#d7d7c9"/><text class="num" x="${X(B[i][4])+4}" y="12">${i+1}</text>`
 const w=Math.max(4,Math.min(9,(H-34)/(hi-lo)*.9))
 ls.forEach((l,k)=>{const v=l.s.filter(n=>n.at+n[8]>a&&n.at<b);let d='';v.forEach((n,i)=>{const x=X(Math.max(a,n.at)),x2=X(Math.min(b,n.at+n[8])),y=Y(n[3]),m=v[i+1],j=m&&Math.abs(m.at-n.at-n[8])<.02&&m.at<b,c=Math.min(8,(x2-x)*.4),cut=Math.min(3,(x2-x)*.3);const p=v[i-1],joined=p&&Math.abs(n.at-p.at-p[8])<.02&&p.at+p[8]>a;d+=(joined?'':`M${x} ${y}`)+`H${j?x2-c:x2-cut}`+(j?`C${x2} ${y} ${x2} ${Y(m[3])} ${x2+Math.min(8,(X(Math.min(b,m.at+m[8]))-x2)*.4)} ${Y(m[3])}`:'')});o+=`<path d="${d}" fill="none" stroke="${col(l.id)}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" opacity="${ls.length>1?.5:.8}"/>`})
 o+=all.map(([l,n])=>`<path class="fr" data-f="${l.id}:${n.i}" d="M${X(Math.max(a,n.at))} ${Y(n[3])}H${X(Math.min(b,n.at+n[8]))-2}" stroke="${col(l.id)}" stroke-width="${w+5}" stroke-linecap="round" fill="none"/>`).join('')
 if(!all.length)o+=`<text x="${W/2}" y="${H/2}" text-anchor="middle" class="who" fill="#53615a">Resting here</text>`
 layout={kind:'roll',a,b,W,H};el.setAttribute('viewBox',`0 0 ${W} ${H}`);el.style.width=W+'px';el.style.height=H+'px';el.innerHTML=o+'<path id="fnow" stroke="#be3b21" stroke-width="2"/>';sweepF()
}
function tAt(e){
 const r=$('fstaff').getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;if(layout.kind==='roll')return layout.a+x/layout.W*(layout.b-layout.a)
 const w=layout.rows.find(v=>y<v.bottom+4)||layout.rows.at(-1);let a=w.t0,b=w.t1;for(let i=0;i<22;i++){const m=(a+b)/2;xOf(w.s,w.xs,m)<x?a=m:b=m}return a
}
function touch(){
 const el=$('fstaff');let down=false,last='';const hit=e=>{const t=tAt(e)+.03,ns=lines().map(id=>[byId[id],byId[id].s.findLast(n=>n.at<=t&&n.at+n[8]>t)]).filter(v=>v[1]),k=ns.map(v=>v[0].id+v[1].i).join();if(!k||k===last)return;last=k;if(!rec)wake();ns.forEach(([l,n])=>pluck(l.id,n[3]));lightUp(ns.map(([l,n])=>l.id+':'+n.i))}
 el.onpointerdown=e=>{if(on)stop();down=true;last='';pos=Math.max(0,tAt(e));sweepF();hit(e)};el.onpointermove=e=>{if(down){pos=Math.max(0,tAt(e));sweepF();hit(e)}};el.onpointerup=el.onpointerleave=el.onpointercancel=()=>{down=false;bits()}
}
const lightUp=ids=>{const s=new Set(ids);document.querySelectorAll('#fstaff [data-f]').forEach(n=>n.classList.toggle('sounding',s.has(n.dataset.f)))}

/* ---------- sound: recorded instruments (sound/, made by build_site.py); the simple synth below is the stand-in when they are missing */
let actx,rec=null,getting=null,noRec=false,loading='',tok=0
const hear=()=>{const m=lines();return mix===0?LN.map(l=>l.id):mix===1?m:LN.map(l=>l.id).filter(id=>!m.includes(id))}
function studyData(){
 const MK=[[4,'^'],[8,'trem'],[16,'tr'],[32,'pizz']]
 return{bars:B.map((b,i)=>({bar:i+1,time:[barLen(i),4],start:b[4],quarterBpm:b[3]})),
  lines:LN.map(l=>({id:l.id,notes:l.n.map(n=>({bar:n[0],beat:n[1],midi:n[3],sounds:n[8],dyn:n[9],dynEnd:n[10]??n[9],tied:!!(n[7]&2),marks:MK.filter(m=>n[7]&m[0]).map(m=>m[1])}))}))}
}
// Call from a tap, so that the browser lets the sound out.
function recorded(){
 actx??=new (window.AudioContext||window.webkitAudioContext)({latencyHint:'playback'});actx.resume()
 return getting??=import('./sound/sound.js').then(m=>{
  rec=new m.StudySound(studyData(),'sound/samples/',actx);rec.voicing=m.VOICES
  rec.onPosition=e=>{if(!on||loading)return;pos=Math.max(floor,Math.min(T-.001,B[e.bar-1][4]+e.beat));const b=barAt(pos);if(b<win[0]||b>win[1])page(b);sweepF()}
  rec.onEnd=()=>{stop();pos=0;page(0);bits()}
  return rec
 }).catch(e=>{getting=null;throw e})
}
let floor=0
function start(){
 halt();const my=++tok;on=true;floor=pos;loading='Loading';bits()
 recorded().then(async r=>{
  r.sound=piano?'piano':'orchestra'
  await r.load((a,b)=>{if(my===tok){loading=`Loading ${Math.round(a/b*100)}%`;bits()}})
  if(my!==tok)return
  if(!r.orch.has(piano?'piano':'violins'))throw Error('no samples')
  const i=barAt(pos);await r.play(i+1,B.length,{lines:hear(),speed:slow?.65:1,from:{bar:i+1,beat:pos-B[i][4]}})
  if(my!==tok){if(!on)r.halt();return}
  loading='';noRec=false;said();bits()
 }).catch(e=>{if(my!==tok)return;console.warn('recorded instruments unavailable',e);loading='';on=false;noRec=true;said();synth()})
}
const credit=()=>noRec?'The recorded instruments did not load, so these are simple stand-in sounds. Press play to try again.':'Orchestra: Versilian Studios Chamber Orchestra 2. The oboe stands in for the English horn, the bassoon for the contrabassoon. Piano: Salamander Grand by Alexander Holm, <a href="https://creativecommons.org/licenses/by/3.0/" target="_blank" rel="noopener">CC BY 3.0</a>.'
const said=()=>{const c=$('fcred');if(c)c.innerHTML=credit()}
/** Sound a touched note with the recorded instrument once it is here; the synth answers until then. */
function pluck(id,m){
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
 if(piano)return note('piano',m,t,Math.max(.25,d),dest,v*.9)
 const k=id.replace(/\d/,'');if(!V[k])V[k]=VO[k]||(k==='cbn'?V.bn:k==='cb'?V.vc:k==='va'?V.vn:V.br);note(k,m,t,d,dest,v)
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
  if(now>=total){stop();pos=0;page(0);return}
  pos=Math.max(0,toBeat(now));const b=barAt(pos);if(b<win[0]||b>win[1])page(b)
  sweepF();raf=requestAnimationFrame(tick)
 }
 tick();bits()
}
function stop(){const was=on;on=false;tok++;loading='';rec?.halt();cancelAnimationFrame(raf);if(was){halt();bits()}}
function seek(t){const w=on;if(w)stop();pos=Math.max(0,Math.min(T-.01,t));const b=barAt(pos);if(b<win[0]||b>win[1])page(b);sweepF();bits();if(w)start()}
function page(b){win=[Math.max(0,b),0];draw()}

/* ---------- the view */
let lastBar=-1
function sweepF(){
 const l=$('fnow');if(!l||!layout)return
 let x,y1,y2;if(layout.kind==='roll'){x=(pos-layout.a)/(layout.b-layout.a)*layout.W;y1=0;y2=layout.H}else{const w=layout.rows.find(v=>pos>=v.t0-1e-6&&pos<v.t1);if(w){x=xOf(w.s,w.xs,pos);y1=w.top+12;y2=w.bottom-4;const box=$('fstaff').parentElement;if(on&&box.scrollWidth>box.clientWidth+2)box.scrollLeft=x-box.clientWidth*.4}}
 l.setAttribute('d',x===undefined?'':`M${x} ${y1}V${y2}`)
 const m=document.querySelector('.fmap i');if(m)m.style.left=pos/T*100+'%'
 const now=[];for(const s of SEC){let loud=0;for(const id of s.lines){const n=byId[id].s.findLast(n=>n.at<=pos+1e-3);if(n&&n.at+n[8]>pos+1e-3){loud=Math.max(loud,.35+n[9]*.75);now.push(id+':'+n.i)}}const b=document.querySelector(`[data-do="fsec:${s.id}"]`);if(b)b.style.setProperty('--on',Math.min(1,loud))}
 if(on)lightUp(now)
 const b=barAt(pos);if(b!==lastBar){lastBar=b;const p=$('fbar');if(p)p.textContent='Bar '+(b+1);document.querySelector('[data-map]')?.setAttribute('aria-valuenow',b+1)}
}
function bits(){
 const t=$('fplay');if(t){t.innerHTML=icon(on?'pause':'play');t.setAttribute('aria-label',on?'Pause':'Play')}
 const p=$('fbar');if(p)p.textContent=loading||'Bar '+(barAt(pos)+1);lastBar=barAt(pos)
}
function parts(){const s=SEC.find(s=>sel.has(s.id));return sel.size===1&&s.lines.length>1?tabs(['All',...s.lines.map((_,i)=>s.id==='tb'&&i===2?'Bass':String(i+1))],one,'fone','Which player'):''}
function nextIn(){const ls=lines();let t=Infinity;for(const id of ls){const l=byId[id];if(l.s.some(n=>n.at<=pos+.01&&n.at+n[8]>pos+.01))return null;const n=l.s.find(n=>n.at>pos);if(n)t=Math.min(t,n.at)}return t===Infinity?null:t}
function html(){
 return `<div class="full"><div class="between fhead"><button class="crumb" data-do="home">${icon('back')} Parsifal</button><div class="looks">${tabs(['Notes','Both','Ribbons'],look,'look','How to see the music')}</div></div>
 ${map()}
 <div class="between fwho"><h2>${title()}</h2>${parts()}</div>
 <div class="fbox"><svg id="fstaff" role="img" aria-label="${title()}, their own written part"></svg></div><p class="fwords" id="fwords" hidden></p>
 <div class="ftrans"><span id="fbar"></span>${ib('rewind','fpage:-1','Earlier')}<button id="fplay" class="circle hot" data-do="fplay"></button>${ib('forward','fpage:1','Later')}<button class="fslow" data-do="fslow" aria-pressed="${slow}">Slower</button></div>
 <div class="fmix">${tabs(['Everyone','Just mine','Without mine'],mix,'fmix','Who to hear')}<button class="pill line" data-do="fpiano" aria-pressed="${piano}">On piano</button><button class="pill line" data-do="fnext">Next entrance</button></div>
 <div class="pit" role="group" aria-label="The orchestra. Choose whose part to see.">${ROWS.map(([a,b])=>`<div>${SEC.slice(a,b).map(s=>`<button data-do="fsec:${s.id}" aria-pressed="${sel.has(s.id)}" style="--c:${COL[s.f]}"><i>${'<b></b>'.repeat(s.lines.length)}</i>${s.name}</button>`).join('')}</div>`).join('')}</div>
 <p class="hint">Seats light up as they play. Tap one to see that part, or <button class="link" data-do="fmulti" aria-pressed="${multi}">${multi?'go back to one at a time':'compare several'}</button>.</p><p class="fcred" id="fcred">${credit()}</p></div>`
}
let multi=false
function after(){if(view==='full'){bits();draw();touch()}wire()}
function open(bar=1,s){halt();if(s){sel=new Set([s]);one=0}view='full';pos=B[bar-1][4];win=[bar-1,0];render();scrollTo(0,0);$('app').focus({preventScroll:true})}
function act(cmd,arg){
 const i=+arg,redo=()=>{const y=scrollY;render();scrollTo(0,y);document.querySelector(`[data-do="${cmd}${arg===undefined?'':':'+arg}"]`)?.focus({preventScroll:true})},again=f=>{const w=on;if(w)stop();f();redo();if(w)start()},
  // with recorded sound these change while the music keeps going
  live=f=>{if(!on||!rec?.playing)return again(f);f();redo();rec.setLines(hear());const v=slow?.65:1;if(v!==rec.speed)rec.setSpeed(v)}
 switch(cmd){
  case 'full':open(i||1);break
  case 'fsit':open(1,arg);break
  case 'fplay':on?stop():start();break
  case 'fpage':{const n=win[1]-win[0]+1;if(i>0)seek(B[Math.min(B.length-1,win[1]+1)][4]);else{const w=on;if(w)stop();page(Math.max(0,win[0]-n));pos=B[win[0]][4];sweepF();bits();if(w)start()}break}
  case 'fslow':live(()=>slow=!slow);break
  case 'fmix':live(()=>mix=i);break
  case 'fpiano':again(()=>piano=!piano);break
  case 'fone':live(()=>one=i);break
  case 'fmulti':multi=!multi;if(!multi)sel=new Set([[...sel][0]]);redo();break
  case 'fsec':live(()=>{one=0;if(multi){if(sel.has(arg)&&sel.size>1)sel.delete(arg);else sel.add(arg)}else sel=new Set([arg])});break
  case 'fnext':{const t=nextIn();let q=t;if(q===null){q=Infinity;for(const id of lines()){const l=byId[id];let end=pos;for(const n of l.s)if(n.at>end+1.9){q=Math.min(q,n.at);break}else if(n.at+n[8]>end)end=n.at+n[8]}}if(q<T)seek(B[barAt(q)][4]);break}
  default:return false}
 return true
}
return{html,after,act,open,stop,draw,map,wire,get on(){return on},toggle:()=>act('fplay')}
})()
