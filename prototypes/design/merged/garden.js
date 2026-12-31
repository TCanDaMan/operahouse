/* Klingsor's garden, drawn and moved by the music. Everything on the canvas is a function of two numbers: where the music is (beats) and how far the garden has fallen (0 to 1), so scrubbing moves the dance backward as well as forward. No images. */
const Garden=(()=>{
let api=null,cv=null,c=null,W=0,H=0,u=1,layers={},fall=0,anim=0,raf=0,seen=true,last='',hits=[]
const INK='#3a1026',clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),mix=(a,b,t)=>a+(b-a)*t,ease=t=>{t=clamp(t);return t*t*(3-2*t)},span=(a,b)=>ease((fall-a)/(b-a))
const rng=s=>()=>((s=Math.imul(s,1664525)+1013904223>>>0)/4294967296)
const hex=v=>v[0]==='r'?v.match(/\d+/g).map(Number):[1,3,5].map(i=>parseInt(v.slice(i,i+2),16)),blend=(a,b,t)=>{const p=hex(a),q=hex(b);return'rgb('+p.map((v,i)=>Math.round(mix(v,q[i],t)))+')'}
// who dances: three soloists near Parsifal, the three chorus lines around them
const CAST=[]
;[['f1','#c9352f','#f4795a'],['f2','#e08a1e','#fbc765'],['f3','#fbe6cf','#ffffff']].forEach(([id,a,b],i)=>CAST.push({id,a,b,ring:.6,at:i*2.094+.9,size:1.12,solo:true,petals:8}))
;[['c1','#d8607a','#f7a3a4'],['c2','#8d2a50','#c4557c'],['c3','#5a2a63','#9563a3']].forEach(([id,a,b],i)=>{for(let k=0;k<4;k++)CAST.push({id,a,b,ring:1,at:(i+k*3)*Math.PI/6+.2,size:.88,petals:7})})

function layer(draw,seed){const q=Math.min(2,devicePixelRatio||1),l=document.createElement('canvas');l.width=Math.ceil(W*q);l.height=Math.ceil(H*q);const g=l.getContext('2d');g.scale(q,q);draw(g,rng(seed));return l}
function sprite(w,h,draw){const q=Math.min(2,devicePixelRatio||1)*1.4,l=document.createElement('canvas');l.width=Math.ceil(w*u*q);l.height=Math.ceil(h*u*q);const g=l.getContext('2d');g.scale(u*q,u*q);draw(g);const d=document.createElement('canvas');d.width=l.width;d.height=l.height;const e=d.getContext('2d');e.drawImage(l,0,0);e.globalCompositeOperation='source-atop';e.globalAlpha=.68;e.fillStyle='#a37c55';e.fillRect(0,0,d.width,d.height);return{l,d,w,h}}
const oval=(g,x,y,a,b,col,r=0)=>{g.beginPath();g.ellipse(x,y,a,b,r,0,7);g.fillStyle=col;g.fill()}
const path=(g,d,col,w)=>{const p=new Path2D(d);if(w){g.strokeStyle=col;g.lineWidth=w;g.stroke(p)}else{g.fillStyle=col;g.fill(p)}}

/* ---------- the still parts, printed once at the size of the frame */
function sky(g,r,dry){
 const s=g.createLinearGradient(0,0,0,H*.75);(dry?['#efe3c8','#ead3a9','#e2bd8c']:['#f6d9a6','#f0b48c','#d9808a']).forEach((v,i)=>s.addColorStop(i/2,v));g.fillStyle=s;g.fillRect(0,0,W,H)
 oval(g,W*.68,24*u,13*u,13*u,dry?'#f7eed8':'#fbe9c2')
 for(let i=0;i<5;i++){g.beginPath();g.arc(W*.68,24*u,(16+i*4.6)*u,0,7);g.strokeStyle=dry?'#fff4d955':'#fdeec488';g.lineWidth=.9;g.stroke()}
 for(let i=0;i<190;i++)oval(g,W*r(),r()*H*.6,r()*W*.1,r()**3*3+.2,'#fff1d12e')
 if(dry){ // bare hills
  for(const [y,a,col]of[[50,7,'#c99f78'],[55,5,'#b98d6c']]){let d=`M0 ${H}`,v=0;for(let x=0;x<=W+4;x+=4){v=v*.9+(r()-.5)*.6;d+=`L${x} ${(y-a*Math.sin(x/W*5+y)*.6+v)*u}`}path(g,d+`L${W} ${H}Z`,col)}
 }
}
function castle(g){
 const a='#8f4a61',b='#6b2c48',lit='#ffd48f',light='#c98379',x0=W/2
 g.save();g.translate(x0,62*u);g.scale(u,u);const half=W/2/u+6
 // a horseshoe arch: a circle that closes in below its middle, on straight sides
 const arch=(x,y,r,h,col)=>{g.beginPath();g.arc(x,y,r,Math.PI*.82,Math.PI*2.18);g.lineTo(x+r*.8,y+h);g.lineTo(x-r*.8,y+h);g.closePath();g.fillStyle=col;g.fill()}
 const dome=(x,y,r,col)=>{path(g,`M${x-r} ${y}C${x-r*1.35} ${y-r*.9} ${x-r*.35} ${y-r*1.25} ${x} ${y-r*2.1}C${x+r*.35} ${y-r*1.25} ${x+r*1.35} ${y-r*.9} ${x+r} ${y}Z`,col);g.fillStyle=col;g.fillRect(x-.25,y-r*2.1-3,.5,3.4)}
 const block=(x,y,w,h)=>{g.fillStyle=a;g.fillRect(x,y,w,h);g.fillStyle=light;g.fillRect(x,y,w*.16,h);g.fillStyle=b;g.fillRect(x+w*.8,y,w*.2,h);g.fillStyle=b;g.fillRect(x-.6,y-1,w+1.2,1.3)}
 const crown=(x,w,y)=>{g.fillStyle=a;for(let i=x;i<x+w-1;i+=2.6)path(g,`M${i} ${y}V${y-1.6}L${i+.9} ${y-2.6}L${i+1.8} ${y-1.6}V${y}Z`,a)}
 const tower=(x,w,h,r)=>{block(x-w/2,-h,w,h);dome(x,-h-1,r,b);g.save();g.globalAlpha=.6;dome(x-r*.3,-h-1,r*.42,light);g.restore();for(let y=-h+6;y<-14;y+=8)arch(x,y,1.25,3,lit)}
 tower(-half*.72,9,40,5.4);tower(-half*.3,7,33,4.2);tower(half*.46,11,45,6.6);tower(half*.82,8,34,4.8);tower(4,6,28,3.6)
 // terraces, stepping down to the garden
 block(-half,-24,half*2,24);crown(-half,half*2,-25)
 for(let x=-half+5;x<half;x+=9){arch(x,-17,2.5,6,b);arch(x,-16.8,1.7,5.8,(Math.round(x)%4)?'#4a1734':lit)}
 block(-half,-11,half*2,11);for(let x=-half+2;x<half;x+=6.4){arch(x,-6,2,6,b)}
 // flowers hanging over the walls
 const r=rng(77);for(let i=0;i<170;i++){const x=(r()*2-1)*half,y=r()<.5?-24:-11;oval(g,x,y+r()**2*7-1,1.4*r()+.5,1.1*r()+.4,['#34504a','#4a6b58','#c9352f','#f0a24a','#fbe1c4','#d8607a'][r()*6|0])}
 g.restore()
}
function floor(g,r,dry){
 const y=60*u,s=g.createLinearGradient(0,y,0,H);(dry?['#d8b184','#e6cb9d','#cfa777']:['#6f8a63','#b9b27c','#8a9a68']).forEach((v,i)=>s.addColorStop(i/2,v));path(g,`M0 ${y+2*u}Q${W/2} ${y-3*u} ${W} ${y+2*u}V${H}H0Z`,s)
 if(!dry){oval(g,W/2,78*u,Math.min(W*.47,104*u),18*u,'#f3cfa0');oval(g,W/2,78*u,Math.min(W*.45,99*u),16.6*u,'#f8dcb2')
  for(let i=0;i<240;i++){const a=r()*7,d=Math.sqrt(r());oval(g,W/2+Math.cos(a)*d*Math.min(W*.45,99*u),(78+Math.sin(a)*d*16)*u,r()*1.5*u,.25*u,'#d99c7055')}}
 else for(let i=0;i<90;i++){const x=r()*W,z=(64+r()**.8*36)*u;path(g,`M${x} ${z}q${r()*9*u} ${-1.2*u} ${(6+r()*16)*u} 0`,'#b68a5f77',.8)}
}
function grain(g,r){const q=g.canvas.width/W,im=g.createImageData(g.canvas.width,g.canvas.height),a=im.data;for(let i=0;i<a.length;i+=4){const v=r();a[i]=a[i+1]=a[i+2]=v>.5?255:40;a[i+3]=Math.abs(v-.5)*46}g.putImageData(im,0,0)}

/* ---------- plants: three leaves and two blossoms, used at many sizes */
let S={},plants=[]
function plantKit(){
 const leaf=(d,vein,a,b)=>sprite(30,60,g=>{g.translate(15,60);path(g,d,a);g.save();g.clip(new Path2D(d));g.fillStyle=b;g.fillRect(-15,-60,15,60);g.restore();path(g,vein,'#f3cfa066',.5)})
 const veins=(n,w,h)=>{let d=`M0 0Q1 ${-h/2} 0 ${-h}`;for(let i=1;i<n;i++){const y=-h*i/n,s=w*Math.sin(Math.PI*i/n);d+=`M0 ${y}l${s} ${-h/n*1.1}M0 ${y}l${-s} ${-h/n*1.1}`}return d}
 S.broad=leaf('M0 0C-20 -16 -15 -44 0 -59C15 -44 20 -16 0 0Z',veins(8,11,56),'#4f7560','#2f4f49')
 S.blade=leaf('M0 0C-9 -18 -7 -42 2 -59C8 -40 8 -18 0 0Z',veins(10,5,56),'#5e8463','#35584c')
 S.palm=sprite(60,60,g=>{g.translate(30,60);for(let i=-5;i<=5;i++){const a=i*.27,x=Math.sin(a)*52,y=-Math.cos(a)*54;path(g,`M0 0Q${x*.35-3} ${y*.72} ${x} ${y}Q${x*.55+3} ${y*.5} 0 0Z`,i%2?'#3d6354':'#2c4a46')}})
 const bloom=(n,a,b,heart,len)=>sprite(40,40,g=>{g.translate(20,20);for(const [col,k,o]of[[a,1,0],[b,.68,.5]])for(let i=0;i<n;i++){g.save();g.rotate((i+o)*2*Math.PI/n);path(g,`M0 0C${-6*k} ${-5*k} ${-5.4*k} ${-len*k} 0 ${-(len+2)*k}C${5.4*k} ${-len*k} ${6*k} ${-5*k} 0 0Z`,col);path(g,`M0 -2V${-len*.75*k}`,INK+'55',.4);g.restore()}oval(g,0,0,2.6,2.6,heart);for(let i=0;i<9;i++)oval(g,Math.cos(i*.7)*3.4,Math.sin(i*.7)*3.4,.55,.55,'#fbe6b0')})
 S.red=bloom(6,'#b52b30','#ef6d50',INK,16);S.gold=bloom(8,'#dc831d','#fbc765','#8d2a50',16);S.pale=bloom(5,'#f7d3bd','#fff3e2','#c9352f',16);S.plum=bloom(7,'#7a2350','#c4557c','#fbc765',15)
 const r=rng(5);plants=[];const half=W/2/u,edge=clamp(half/85,.6,1)
 // behind the dance: a hedge of leaves with blossoms as big as the dancers' heads
 for(let i=0;i<Math.round(half*2/7);i++){const x=(i*7+r()*5)-half;plants.push({x,y:66+r()*3,k:['broad','blade','palm'][r()*3|0],s:.26+r()*.24,t:(r()-.5)*.7,z:0,p:r()*7,b:r()});if(r()<.75)plants.push({x:x+r()*4,y:60-r()*13,k:['red','gold','pale','plum'][r()*4|0],s:.2+r()*.24,t:r()*7,z:0,p:r()*7,b:r(),f:true})}
 // in front, at both edges: larger than life
 for(const side of[-1,1])for(let i=0;i<7;i++){const x=side*(half-r()*half*.2+3-i*.6);plants.push({x,y:108-r()*4,k:['broad','palm','blade'][i%3],s:(.62+r()*.42)*edge,t:-side*(.12+r()*.55)*(i%4?1:-.4),z:2,p:r()*7,b:r()})}
 for(const side of[-1,1])for(let i=0;i<4;i++)plants.push({x:side*(half-3-r()*half*.16),y:92-(i*13+r()*7)*edge,k:['pale','red','gold','plum'][(i+(side>0?2:0))%4],s:(.62-i*.1+r()*.12)*edge,t:r()*7,z:2,p:r()*7,b:r(),f:true})
}
function plant(p,beat){
 const dry=clamp((fall-.42-p.b*.22)/.3),s=S[p.k];if(dry>=1&&p.z<2&&p.f)return
 const sway=Math.sin(beat*Math.PI*2/3+p.p)*.035*(1-dry);c.save()
 c.translate(W/2+p.x*u,(p.y+(p.f?dry*dry*(96-p.y+p.b*6):0))*u);c.rotate(p.t+sway+(p.f?dry*1.2:Math.sign(p.t||1)*dry*.9))
 const k=p.s*u*(p.f?1-dry*.55:1);c.scale(k*(1-dry*.5),k*(p.f?1-dry*.5:1-dry*.62));const o=p.z<2&&!p.f?1-dry*.4:1;for(const [l,a]of[[s.d,dry?o:0],[s.l,o*(1-dry)]])if(a){c.globalAlpha=a;c.drawImage(l,-s.w/2,p.f?-s.h/2:-s.h,s.w,s.h)}c.restore()
}

/* ---------- the dancers: gowns are blossoms, open while they sing */
const lineOf=id=>api.lines.find(l=>l.id===id)
function voice(id,t){
 const l=lineOf(id),s=l.s;let i=s.findLastIndex(n=>n.at<=t+1e-4);if(i<0)return{v:0}
 const n=s[i],end=n.at+n[8],v=t<end?clamp(.35+(t-n.at)*2.4):clamp(1-(t-end)/.9);return{v:v*(.65+n[9]*.7),n,l,singing:t<end}
}
function figure(x,y,k,d,o,spin,lean,face){
 const {a,b,petals:N}=d,h=11.5,rx=mix(4.6,8.6,o),ry=rx*.34,wither=clamp((fall-.4)/.3)
 c.save();c.translate(x,y);c.scale(k,k);const al=c.globalAlpha;c.globalAlpha=al*.2*(1-wither);oval(c,0,.6,rx*1.05,ry*.9,INK);c.globalAlpha=al
 c.scale(1-wither*.1,1-wither*.88);c.globalAlpha*=1-clamp((fall-.6)/.12);c.rotate(lean)
 const tint=v=>wither?blend(v,'#a98663',wither*.85):v,petal=i=>{
  const q=spin+i*2*Math.PI/N,cx=Math.cos(q),sy=Math.sin(q),tx=cx*rx,ty=sy*ry,w=(1.5+o*1.7)*(.55+.45*Math.abs(sy)),lift=o*1.6*(1-sy)*.5
  c.beginPath();c.moveTo(-.8,-h);c.bezierCurveTo(tx*.35-w*1.5,-h*.62,tx-w*1.7,ty-3-lift,tx+cx*1.1,ty-lift+.8);c.bezierCurveTo(tx+w*1.7,ty-3-lift,tx*.35+w*1.5,-h*.62,.8,-h);c.closePath()
  c.fillStyle=tint(sy<-.1?blend(a,INK,.38):blend(a,b,clamp(.25+sy*.35+o*.45)));c.fill();c.strokeStyle=INK+'66';c.lineWidth=.22;c.stroke()
  if(sy>0){c.beginPath();c.moveTo(cx*.3,-h+1.5);c.quadraticCurveTo(tx*.5,-h*.5,tx,ty-1.2-lift);c.strokeStyle=INK+'44';c.stroke()}}
 const ids=[...Array(N).keys()].sort((p,q)=>Math.sin(spin+p*2*Math.PI/N)-Math.sin(spin+q*2*Math.PI/N));ids.forEach(petal)
 // bodice, arms and head as one ink silhouette
 const up=mix(.15,1,o),sw=Math.sin(spin)*.8;c.lineCap='round';c.lineJoin='round';const limbs=(col,x)=>{c.fillStyle=c.strokeStyle=tint(col)
  c.beginPath();c.moveTo(-1.05,-h+.6);c.quadraticCurveTo(-1.1,-h-2,-1.75,-h-4.3);c.quadraticCurveTo(0,-h-5.3,1.75,-h-4.3);c.quadraticCurveTo(1.1,-h-2,1.05,-h+.6);c.closePath();c.fill();if(x){c.lineWidth=x;c.stroke()}
  c.lineWidth=.8+x;for(const s of[-1,1]){const ex=s*mix(4.6,4,up)+sw*.5,ey=-h+mix(-1.4,-6.2,up)+s*sw*.5,hx=s*mix(7.2,2.8,up)+sw,hy=-h+mix(-1.2,-12,up)+s*sw*.8;c.beginPath();c.moveTo(s*1.4,-h-4);c.quadraticCurveTo(ex,ey,hx,hy);c.stroke()}
  c.lineWidth=.9+x;c.beginPath();c.moveTo(0,-h-4);c.lineTo(sw*.1,-h-6);c.stroke();oval(c,sw*.2,-h-7.3,1.3+x/2,1.6+x/2,tint(col))}
 limbs('#274638',.5);limbs('#a8c186',0)
 path(c,`M-1.15 ${-h+.7}Q-1.2 ${-h-2} -1.9 ${-h-3.7}Q-.9 ${-h-4.6} 0 ${-h-3.6}Q.9 ${-h-4.6} 1.9 ${-h-3.7}Q1.2 ${-h-2} 1.15 ${-h+.7}Z`,tint(d.a));path(c,`M0 ${-h-3.6}Q.9 ${-h-4.6} 1.9 ${-h-3.7}Q1.2 ${-h-2} 1.15 ${-h+.7}H0Z`,tint(blend(d.a,INK,.3)))
 // petals for hair
 for(const [n,l,col]of[[7,2.5,blend(d.a,INK,.25)],[6,1.9,d.b]])for(let i=0;i<n;i++){const q=Math.PI+(i+.5)/n*Math.PI+face*.12;c.save();c.translate(sw*.2+face*.25,-h-7.7);c.rotate(q+Math.PI/2);path(c,`M-.5 0C-1.1 ${-l*.6} -.6 ${-l} 0 ${-l-.3}C.6 ${-l} 1.1 ${-l*.6} .5 0Z`,tint(col));c.restore()}
 c.restore()
}
function parsifal(x,y,k,look){
 const arm=span(.24,.32),up=arm;c.save();c.translate(x,y);c.scale(k,k);c.globalAlpha=.24;oval(c,0,.2,5,1.4,INK);c.globalAlpha=1;c.lineCap='round';c.lineJoin='round'
 c.strokeStyle='#22323a';c.lineWidth=1.7;c.beginPath();c.moveTo(-.9,-9);c.lineTo(-1.6,-.4);c.moveTo(.9,-9);c.lineTo(1.7,-.4);c.stroke();c.lineWidth=1.3;c.beginPath();c.moveTo(-1.6,-.3);c.lineTo(-2.9+look*.6,-.1);c.moveTo(1.7,-.3);c.lineTo(2.9+look*.6,-.1);c.stroke()
 path(c,'M-2.9 -16.6Q0 -18 2.9 -16.6L2.5 -11.5L3.5 -6.6Q0 -5.4 -3.5 -6.6L-2.5 -11.5Z','#f7efdc');path(c,'M.6 -17.3Q2 -17.2 2.9 -16.6L2.5 -11.5L3.5 -6.6Q2 -6 .8 -5.9Z','#cfc3a8');path(c,'M-2.6 -11.9H2.6V-11H-2.6Z','#8a4a2a')
 c.strokeStyle='#e9b48c';c.lineWidth=1.15;c.beginPath();c.moveTo(-2.7,-16);c.quadraticCurveTo(-4.4,-13,-3.8,-9.9);c.stroke()
 const hx=mix(3.8,4.6,up),hy=mix(-9.9,-22.4,up);c.beginPath();c.moveTo(2.7,-16);c.quadraticCurveTo(mix(4.4,5.6,up),mix(-13,-18.5,up),hx,hy);c.stroke()
 path(c,'M-3 -16.5Q-2.4 -17.2 -1.5 -17.3L-1.9 -14.3L-3.5 -13.7Z','#f7efdc');path(c,'M3 -16.5Q2.4 -17.2 1.5 -17.3L1.9 -14.3L3.7 -14Z','#cfc3a8')
 c.fillStyle='#e9b48c';c.fillRect(-.7,-18.6,1.4,2);oval(c,look*.25,-20.4,1.65,2,'#f0c09a');path(c,`M${-1.9+look*.1} -20C-2.4 -23.6 2.4 -23.6 ${1.9+look*.1} -20Q${1.3+look*.5} -21.8 ${look*.6} -21.6Q${-1.2+look*.5} -21.8 ${-1.9+look*.1} -20Z`,'#5a3018')
 c.restore();return[x+hx*k,y+hy*k]
}
function spear(px,py,hand){ // thrown from the tower, it stops above his head; he takes it and makes the sign of the cross
 if(fall<=.02)return
 const f=clamp((fall-.03)/.15),t=1-(1-f)**2,take=span(.24,.32),k=u*.95,sx=W/2+W*.22,sy=17*u
 let x=mix(sx,px,t),y=mix(sy,py-36*k,t)-Math.sin(t*Math.PI)*5*u,a=mix(2.6,3.14,t);x=mix(x,hand[0],take);y=mix(y,hand[1],take);a=mix(a,Math.PI*1.5,take)
 c.save();c.translate(x,y);c.rotate(a);c.scale(k,k);c.strokeStyle='#5a3018';c.lineWidth=.7;c.lineCap='round';c.beginPath();c.moveTo(-9,0);c.lineTo(9,0);c.stroke();path(c,'M8.6 -.4L9.6 -1.3L14 0L9.6 1.3L8.6 .4Z','#fdf6e2');path(c,'M8.6 0L14 0L9.6 1.3L8.6 .4Z','#c9a56a');c.restore()
 const s=clamp((fall-.33)/.06),z=clamp((fall-.38)/.06),o=1-span(.52,.7);if(s&&o){c.save();c.globalAlpha=o;c.lineCap='round';for(const [w,col]of[[3.2,'#fff3c855'],[1.2,'#fffbe9']]){c.strokeStyle=col;c.lineWidth=w*u;c.beginPath();c.moveTo(W/2,4*u);c.lineTo(W/2,mix(4,28,s)*u);if(z){c.moveTo(W/2-9*u,12*u);c.lineTo(W/2+mix(-9,9,z)*u,12*u)}c.stroke()}c.restore()}
}
// petals leave whoever sings: the higher the note, the higher they fly
function petals(t,where){
 for(const d of CAST){if(!d.solo&&d.at>1.9)continue
  const l=lineOf(d.id),from=where[d.id];for(const n of l.s){const age=t-n.at;if(age<0||age>7)continue
   const r=rng(n.i*97+d.id.charCodeAt(1)*7919);r();for(let i=0;i<(d.solo?4:3);i++){const p=from[Math.floor(r()*from.length)],a=age-r()*.5,top=((n[3]-58)/24*34+8)*(.7+r()*.5),dx=(r()-.5)*26,w=r()*7;if(a<0){r();continue}
    const rise=1-Math.exp(-a*1.5),y=p[1]-(13+top*rise-Math.max(0,a-1.2)**1.5*2.1)*u,x=p[0]+(dx*rise+Math.sin(a*1.7+w)*2.4)*u;c.save();c.translate(x,y);c.rotate(w+a*1.3);c.globalAlpha=clamp((7-a)/2)*(1-span(.4,.6));c.scale(1,.45+.5*Math.abs(Math.sin(a*2+w)));path(c,`M0 0C${-1.1*u} ${-.7*u} ${-.9*u} ${-2.2*u} 0 ${-2.5*u}C${.9*u} ${-2.2*u} ${1.1*u} ${-.7*u} 0 0Z`,r()<.5?d.b:d.a);c.restore()}}}
}
const fallen=[];{const r=rng(12);for(let i=0;i<46;i++)fallen.push([r()*2-1,68+r()*28,r()*7,.5+r()*.8,r()*4|0])}

function draw(){
 if(!cv||!W)return;const t=api.pos(),q=cv.width/W,key=[t.toFixed(3),fall.toFixed(4),api.front().join(),W,H].join('|');if(key===last)return;last=key
 c.setTransform(q,0,0,q,0,0);c.globalAlpha=1;const D=span(.45,.85),sink=span(.42,.86),quake=fall>.4&&fall<.88&&!still.matches?Math.sin(fall*420)*(1-Math.abs(fall-.64)/.24)*.9*u:0
 const put=(l,o=1,x=0,y=0)=>{if(o<=0)return;c.globalAlpha=o;c.drawImage(l,x,y,W,H);c.globalAlpha=1}
 put(layers.sky);put(layers.sky2,D)
 c.save();c.beginPath();c.rect(0,0,W,64*u);c.clip();if(sink<1){c.translate(W/2,62*u);c.rotate(sink*.05);c.translate(-W/2,-62*u);put(layers.castle,1,quake,sink*78*u)}c.restore()
 put(layers.floor);put(layers.floor2,D)
 plants.forEach(p=>p.z||plant(p,t))
 // place everyone on the floor, farthest first
 const RX=Math.min(W*.4,92*u),RY=13.5*u,cy=78*u,front=api.front(),where={},said=[],all=[];hits=[];const loud={};for(const id of ['f1','f2','f3','c1','c2','c3'])loud[id]=voice(id,t)
 const step=t%3,bob=still.matches?0:step<1?Math.sin(step*Math.PI)*-.9:Math.sin((step-1)/2*Math.PI)*1.5
 for(const d of CAST){const dir=d.solo?1:-1,g=d.at+dir*t*.105,rx=RX*(d.solo?.6:1),ry=RY*(d.solo?.66:1.08),x=W/2+Math.cos(g)*rx,y=cy+Math.sin(g)*ry,v=loud[d.id],near=1+Math.sin(g)*.13;all.push({y,draw(){
   const k=u*d.size*near*(W<520?.92:1.06),o=.16+.84*Math.min(1,v.v),dim=front.length&&!front.includes(d.id);c.save();if(dim)c.globalAlpha=.4
   figure(x,y-bob*u*(1-clamp(fall*3)),k,d,o,dir*t*Math.PI*2/6+d.at*3,Math.sin(t*Math.PI*2/3+d.at)*.05,Math.cos(g)>0?-1:1);c.restore()
   hits.push([x,y-9*k,k*9,d.id]);if(d.solo&&v.singing&&v.n&&fall<.3){let i=v.n.i;while(i>0&&!v.l.sy[i])i--;const y0=v.l.sy[i],s=y0&&(api.words[y0[2]%100]?.[0].replace(/[!,.]/g,'')||y0[0]);if(s)said.push(()=>{c.font=`italic ${Math.max(17,5.4*u)}px Baskerville,"Times New Roman",serif`;c.textAlign='center';c.lineJoin='round';c.lineWidth=5;c.strokeStyle='#fff6e3ee';c.fillStyle=INK;const X=clamp(x,34,W-34),Y=y-30*k;c.strokeText(s,X,Y);c.fillText(s,X,Y)})}}})
  ;(where[d.id]??=[]).push([x,y])}
 let hand=[0,0];const lead=['f1','f2','f3'].map(id=>[loud[id].v,where[id][0][0]]).sort((a,b)=>b[0]-a[0])[0],look=lead[0]>.05?clamp((lead[1]-W/2)/(RX*.4),-1,1):0,pk=u*1.4
 all.push({y:cy,draw(){const o=1-D*.75;for(const [y,a,e]of[[0,9.5,'#c98379'],[-2.2,7.4,'#dc9f8b']]){c.fillStyle=blend(e,'#c9a070',1-o);const Y=cy+y*u;c.fillStyle=blend(blend(e,'#c9a070',1-o),INK,.3);c.beginPath();c.ellipse(W/2,Y,a*u,a*.27*u,0,0,Math.PI);c.lineTo(W/2-a*u,Y-2.2*u);c.lineTo(W/2+a*u,Y-2.2*u);c.fill();oval(c,W/2,Y-2.2*u,a*u,a*.27*u,blend(e,'#c9a070',1-o))}hand=parsifal(W/2,cy-4*u,pk,look)}});all.sort((a,b)=>a.y-b.y).forEach(a=>a.draw())
 if(D)fallen.forEach(([x,y,a,s,k])=>{c.save();c.globalAlpha=D;c.translate(W/2+x*W/2,y*u);c.scale(1,.42);c.rotate(a);const f=S[['red','gold','pale','plum'][k]],z=.17*s*u;c.drawImage(f.d,-20*z,-20*z,40*z,40*z);c.restore()})
 petals(t,where);spear(W/2,cy-4*u,hand);plants.forEach(p=>p.z&&plant(p,t));said.forEach(f=>f())
 c.globalCompositeOperation='overlay';put(layers.grain,.55);c.globalCompositeOperation='source-over'
}
const still=matchMedia('(prefers-reduced-motion:reduce)')
function size(){
 if(!cv)return;const w=cv.clientWidth,h=cv.clientHeight;if(w<120||w===W&&h===H&&layers.sky)return;W=w;H=h;u=H/100;const q=Math.min(2,devicePixelRatio||1);cv.width=W*q;cv.height=H*q;c=cv.getContext('2d');last=''
 layers={sky:layer(sky,1923),sky2:layer((g,r)=>sky(g,r,true),41),castle:layer(castle,3),floor:layer(floor,8),floor2:layer((g,r)=>floor(g,r,true),9),grain:layer(grain,1923)};plantKit();draw()
}
const need=()=>{if(!raf&&seen)raf=requestAnimationFrame(()=>{raf=0;draw()})}
const SAY=[[.01,'The Flower Maidens dance around Parsifal. Move the slider to see how the garden ends.'],[.24,'Klingsor throws the spear at Parsifal. It stops in the air above his head.'],[.44,'Parsifal takes the spear and makes the sign of the cross with it.'],[.86,'The castle sinks as if in an earthquake, and the garden dries up.'],[2,'A desert is left, strewn with faded flowers.']]
const words=()=>SAY.find(s=>fall<s[0])[1]
function set(v){fall=clamp(v);const r=$('gfall');if(r){r.value=fall*1000;r.setAttribute('aria-valuetext',words())}const p=$('gsay');if(p&&p.textContent!==words())p.textContent=words();const b=$('gend');if(b)b.textContent=fall>=1||anim?'Back to the garden':'Show how it ends';need()}
function end(){if(anim||fall>=1){cancelAnimationFrame(anim);anim=0;return set(0)}if(still.matches)return set(1)
 let t0=0;const f0=fall,go=now=>{t0||=now;const v=f0+(now-t0)/11000;anim=v<1&&cv?.isConnected?requestAnimationFrame(go):0;set(v)};anim=requestAnimationFrame(go)}
const io=new IntersectionObserver(e=>{seen=e.at(-1).isIntersecting;if(seen)need()}),ro=new ResizeObserver(size)
return{
 html:()=>`<div class="garden"><canvas id="gcv" role="img" aria-label="Klingsor’s garden: a castle with domes and round arches, giant leaves and blossoms, and Flower Maidens in blossom gowns dancing around Parsifal."></canvas><p id="gsay" aria-live="polite">${words()}</p><div class="gend"><button class="circle hot" data-do="fplay"></button><input id="gfall" type="range" min="0" max="1000" value="${fall*1000}" aria-label="From garden to desert"><button class="pill line" id="gend">${fall>=1||anim?'Back to the garden':'Show how it ends'}</button></div></div>`,
 attach(a){api=a;cv=$('gcv');if(!cv)return;io.disconnect();ro.disconnect();W=0;c=cv.getContext('2d');io.observe(cv);ro.observe(cv);size()
  if($('gfall')){$('gfall').oninput=e=>{cancelAnimationFrame(anim);anim=0;set(e.target.value/1000)};$('gend').onclick=end}
  cv.onclick=e=>{const r=cv.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top,h=hits.map(([a,b,s,id])=>[Math.hypot(a-x,b-y)/s,id]).sort((a,b)=>a[0]-b[0])[0];if(h&&h[0]<1.25)api.lift(h[1])}},
 need,set,leave(){cancelAnimationFrame(anim);anim=0;fall=0}
}})()
