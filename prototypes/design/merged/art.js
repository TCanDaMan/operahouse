/* The drawn pictures: the castle by the lake, the opera from left to right, and the small prints. No image files. */
// Print the landscape at the size of its frame. All layers use the same seeded ink grain.
function illustrate(canvas){
 const w=canvas.clientWidth,h=canvas.clientHeight
 if(!w||!h||canvas.size===w+','+h)return
 canvas.size=w+','+h
 const scale=Math.min(2,Math.max(1.5,devicePixelRatio))
 canvas.width=Math.ceil(w*scale);canvas.height=Math.ceil(h*scale)
 const c=canvas.getContext('2d',{willReadFrequently:true})
 c.scale(canvas.width/w,canvas.height/h)
 let seed=1923
 const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
 const box=(x,y,b,d,col)=>{c.fillStyle=col;c.fillRect(x,y,b,d)}
 const oval=(x,y,r,s,col)=>{c.beginPath();c.ellipse(x,y,r,s,0,0,7);c.fillStyle=col;c.fill()}
 function draw(p,col,l=0){
   if(typeof p==='string')p=new Path2D(p)
   else if(Array.isArray(p)){let q=new Path2D();for(let i=0;i<p.length;i+=2)q.lineTo(p[i],p[i+1]);p=q}
   if(l){c.lineWidth=l;c.strokeStyle=col;c.stroke(p)}else{c.fillStyle=col;c.fill(p)}
 }
 const gradient=(x,y,u,v,...colors)=>{const g=c.createLinearGradient(x,y,u,v);colors.forEach((col,i)=>g.addColorStop(i/(colors.length-1),col));return g}
 function pine(x,y,a,col){
   const tip=y-a,b=a*(.09+.08*rand()),p=[x,tip]
   for(let j=1;j<=28;j++){let t=j/28;p.push(x+b*(.4+.6*rand())*t**.7,tip+t*a,x+b*t*.25,tip+t*a-a*.04*rand())}
   for(let j=28;j>=1;j--){let t=j/28;p.push(x-b*(.4+.6*rand())*t**.7,tip+t*a,x-b*t*.25,tip+t*a-a*.04*rand())}
   draw(p,col)
 }
 function landscape(){
  const tall=w<h*1.7, compact=h<230&&!tall
  const lake=h*(tall?.86:.79),sunX=w*(tall?.42:.615),sunY=h*(tall?.64:.395),r=Math.min(h*.208,w*.167)
  box(0,0,w,h,gradient(0,0,0,lake,'#d7d8bd','#fae4bb','#f8c790'))
  for(let j=0;j<360;j++) {
    let x=w*rand(),y=rand()*lake
    oval(x,y,rand()*w*.15,rand()**4*5+.2,'#ffefd522')
  }
  for(let j=1;j<4;j++){c.beginPath();c.arc(sunX,sunY,r*(1+j*.135),0,7);c.strokeStyle='#fdf1c69e';c.lineWidth=.85;c.stroke()}
  oval(sunX,sunY,r,r,gradient(0,sunY-r,0,sunY+r,'#e4512f','#ff9151'))
  for(let j=0;j<80;j++)oval(sunX+(rand()-.5)*r*3,sunY+r*rand(),rand()*r,.75*rand(),'#ffedc84d')
  const ridge=(pts,x)=>{
    let f=x*(pts.length-1),i=Math.min(Math.floor(f),pts.length-2)
    return pts[i]+(pts[i+1]-pts[i])*(f-i)
  }
  function hills(heights,col,trees,rough=1){
   const pts=[0,lake],gap=2
   let jitter=0
   for(let i=0;i<=w+gap;i+=gap){
    let x=Math.min(1,i/w),v=ridge(heights,x)
    jitter=.85*jitter+(rand()-.5)*rough*3
    const y=lake-v*h*(tall?.64:1)+Math.min(1,v*12)*(jitter+rough*(Math.sin(i/7)*1.6+Math.cos(i/14)*2.1))
    pts.push(i,y)
    if(trees&&v>.015)pine(i,y+3,trees*(.18+rand()**2)*Math.min(1,v*7)+4,col)
   }
   pts.push(w+gap,lake)
   draw(pts,col)
  }
  hills([0,0,0,.03,.17,.23,.3,.39,.32,.46,.35,.27,.19,.27,.35,.48,.53,.6,.66,.54,.49],gradient(0,0,0,lake,'#778b88','#d9b790'),0,2)
  hills([.2,.13,.08,.18,.12,.19,.3,.25,.36,.31,.2,.17,.1,.08,.14,.21,.32,.36,.41,.54,.63],gradient(0,h*.25,0,lake,'#658287','#dfc398'),0,1.8)
  hills([0,.05,.14,.18,.22,.28,.33,.22,.19,.13,.09,.06,.04,.1,.14,.24,.21,.35,.49,.43,.53],gradient(0,h*.42,0,lake,'#41666c','#9da797'),h*.035,1.4)
  hills([.25,.24,.19,.13,.14,.12,.16,.19,.12,.1,.055,.035,.015,0,.04,.07,.18,.16,.24,.28,.4],gradient(0,h*.61,0,lake,'#325860','#809588'),h*.046)
  const cx=w*(tall?.735:.8),base=lake-h*(tall?.18:.34),unit=h*(tall?.00175:.0029)
  c.save();c.translate(cx,base);c.scale(unit,unit)
  // The citadel
  const wall='#204249',lit='#dba76b',roof='#12353e'
  function tower(x,y,b,a,spire){
    const top=y-a
    box(x,top,b,a,wall);box(x,top,b*.32,a,'#977e5f')
    box(x-1,top-2,b+2,4,roof)
    if(spire){
      draw([x-2,top-2,x+b*.5,top-spire,x+b+2,top-2],roof)
      draw([x-1,top-2,x+b*.5,top-spire,x+b*.27,top-2],'#96684f')
      box(x+b/2-.35,top-spire-6,.7,7,roof)
    }else for(let i=0;i<b;i+=4)box(x+i,top-4,2,3,wall)
    for(let yy=top+5;yy<y-5;yy+=10)for(let xx=x+3;xx<x+b-2;xx+=4)box(xx,yy,1.3,rand()*3+2,rand()>.74?lit:roof)
  }
  tower(-49,4,16,33,19);tower(-33,3,46,47,0);tower(10,4,24,61,26)
  tower(-9,-18,16,63,41);tower(-21,-15,9,46,31);tower(4,-29,8,42,23)
  tower(-3,7,29,48,0);tower(-36,7,12,54,28);tower(30,6,9,47,22)
  tower(-53,10,9,30,15);tower(-26,6,20,29,0);tower(-14,5,10,38,20);tower(22,4,12,31,14)
  draw([-70,24,-53,-2,-25,-6,0,-4,31,-10,48,2,67,29],roof)
  c.restore()
  const land=gradient(0,base,0,lake,'#173742','#254852','#3e6464')
  const hill=[cx-122*unit,lake,cx-80*unit,base+39*unit,cx-57*unit,base+4*unit,cx-26*unit,base-3*unit,cx+44*unit,base-2*unit,cx+113*unit,lake]
  draw(hill,land)
  for(let i=0;i<300;i++){
    let x=rand()*168-86,y=Math.max(0,Math.abs(x)-39)*1.26+rand()*42
    const X=cx+x*unit,Y=base+y*unit
    if(Y<lake)draw([X,Y,X+rand()*unit*4,Y+unit*6,X-unit*6,Math.min(lake,Y+rand()*48*unit)],x<0&&rand()<.54?'#f8b97e4d':'#112f3a66')
  }
  hills(tall?[0,0,0,0,0,0,.04,.09,.16,.18,.27,.19,.31,.4,.49]:[0,0,0,0,0,0,0,0,0,0,0,0,0,.03,.1,.16,.22,.26,.34,.46,.55],land,h*.09)
  for(let i=0;i<8;i++){
    const x=sunX-r*(.74+rand()*1.24),y=sunY-r*(.38+rand()*.82),b=r*(.045+rand()*.06)
    draw('M'+x+' '+y+'q'+b+' 0 '+b*1.3+' '+b*.54+'q'+b*.15+' '+-b*.68+' '+b+' '+-b*.89,'#183b3d',1.3)
  }
  // Ripples break the reflection into narrow, uneven bands.
  box(0,lake,w,h-lake,gradient(0,lake,0,h,'#fbd79f','#7b9a92'))
  const copy=document.createElement('canvas');copy.width=canvas.width;copy.height=canvas.height;copy.getContext('2d').drawImage(canvas,0,0)
  c.save();c.translate(0,2*lake);c.scale(1,-1);c.globalAlpha=.66
  for(let y=0;y<h-lake;y+=1.5)c.drawImage(copy,0,(lake-y-2)*scale,canvas.width,2*scale,(rand()-.5)*y*.42,lake-y-2,w,2)
  c.restore()
  for(let i=0;i<w*2;i++){
   let x=rand()*w,y=lake+rand()*(h-lake),b=rand()**2*w*.065
   box(x-b/2,y,b,rand()*1.35,Math.abs(x-sunX)<r*(.1+rand()*.6)?rand()>.5?'#ffe3a1':'#ff9254':'#fff0c762')
  }
  const dark='#102f37'
  for(const side of [1,-1]){
   c.save();if(side===-1){c.translate(w,0);c.scale(-1,1)}
   const len=side===1?w*(tall?.31:.48):w*(tall?.37:.29)
   for(let i=0;i<180;i++){
    let d=rand(),x=len*d,y=h*(.66+.33*d)+rand()*h*.095
    box(x,y,8,h,dark);pine(x,y+5,h*(.01+(.1+rand()**3*.44)*(1-d)**1.8),dark)
   }
   draw([0,h*.65,len,h,0,h],dark);c.restore()
  }
  if(tall)box(0,0,w,h,gradient(0,h*.37,0,h*.58,'#f9ecd0','#faeacc96','#ffedcf00'))
  else box(0,0,w,h,gradient(w*.06,0,w*(compact?.67:.55),0,'#f8ebcf','#f8ebcfef','#faeaccac','#ffedcf00'))
 }
 function linocut(n){
  const bases=['#f5bb95','#b5d4cd','#f4d48d','#cbc5dd','#f3b9af'],inks=['#a92e1e','#144d53','#854325','#443e66','#8d2431']
  const bg=bases[n],ink=inks[n],cream='#fff1cb'
  box(0,0,w,h,bg)
  c.save();c.scale(w/220,h/190)
  c.beginPath();c.rect(0,0,220,140);c.clip()
  c.translate(110,72)
  if(n===0){
   c.rotate(-.32)
   function ticket(color,detail){
    const path='M-69 -34H69V-8a8 8 0 0 0 0 16V34H-69V8a8 8 0 0 0 0-16Z'
    draw(path,color)
    draw('M-60 -15V-26H60V-15M-60 15V26H60V15',detail,1)
    for(let x of [-47,47]) for(let y=-34;y<34;y+=6)box(x,y,1,3,detail)
    for(let j=0;j<20;j++){c.rotate(Math.PI/10);draw([0,-4,-2,-12,0,-22,2,-12],detail)}
    for(let x of [-32,32])draw([x,-6,x+1.5,-1.5,x+6,0,x+1.5,1.5,x,6,x-1.5,1.5,x-6,0,x-1.5,-1.5],detail)
   }
   c.save();c.rotate(.44);c.translate(6,1);ticket('#cd5230',ink);c.restore()
   c.translate(-5,-5);ticket(ink,cream)
  }
  if(n===1){
   oval(-25,-16,39,39,'#ffdfaa')
   for(let j=0;j<20;j++)box(-92+rand()*148,25+rand()*30,rand()*42,1,ink)
   draw('M-79 0Q-58 12 -53 10Q-94 -29 -88 -49Q-48 -39 -19 -17Q10 4 29 10Q41 14 40 -1C39 -16 24 -29 34 -43Q45 -59 61 -39L71 -27L53 -31Q30 -45 49 -13Q77 28 23 32Q-39 35 -79 0',cream)
   draw('M-79 0 Q-35 29 12 25Q-45 28 -79 0M-88 -49Q-54 -25 -32 -3Q-64 -28 -88 -49M-79 -29Q-42 -3 -20 4Q-42 0 -79 -29M-64 -9Q-39 6 -4 12Q-35 11 -64 -9M32 -38Q29 -25 40 -12Q24 -29 32 -38M-67 24Q20 41 77 21Q30 45 -67 24',ink)
   oval(52,-41,2,2,ink);draw([57,-42,73,-26,57,-31],ink)
   for(let i=0;i<10;i++)box(-50+rand()*70,37+rand()*14,rand()*55,1.6,cream)
  }
  if(n===2){
   // A bass trombone, about 1.45 units to the centimetre: slide in front, bell loop behind the player.
   c.rotate(-.4);c.translate(2,11)
   c.lineCap='round';c.lineJoin='round'
   const brass='#e79139',tube=(d,b=5)=>{for(const [l,col] of [[b,ink],[b-2,brass],[.8,cream]])draw(d,col,l)}
   // Two valves' worth of extra tubing, wrapped inside the bell loop
   tube('M-64 2V-3Q-64 -7 -68 -7H-93A5 5 0 0 1 -93 -17H-57Q-52 -17 -52 -12V2',4)
   tube('M-48 2V-5Q-48 -9 -44 -9H-37Q-33 -9 -33 -5V2',4)
   // Inner slide tubes, then the wider outer slide with its crook
   tube('M-26 2H0M-26 15H0',3.6)
   tube('M-10 2H80A6.5 6.5 0 0 1 80 15H-10',5.4)
   // Slide receiver back through the valves, round the tuning slide, into the bell
   tube('M-24 2H-76A13.5 13.5 0 0 1 -76 -25H-40',5.4)
   draw('M-46 -28.2C-22 -29 -4 -31 8 -45V-5C-4 -19 -22 -21 -46 -21.8Z',ink)
   draw('M-46 -26.8C-20 -27.6 -4 -30 6.5 -41V-9C-4 -20 -20 -22.4 -46 -23.2Z',brass)
   draw('M-44 -26C-20 -26.6 -5 -29 5.5 -37.5C-3 -27 -20 -25.2 -44 -25Z',cream)
   oval(8,-25,4.6,20.5,ink);oval(8.7,-25,2.9,17.6,'#542f24')
   // Tuning slide ferrules, braces, receiver
   for(const [x,y] of [[-73,2],[-73,-25],[-27,2],[-27,15],[-10,2],[-10,15],[76,2],[76,15]])box(x-2,y-3.6,4,7.2,ink)
   for(const [x,y,a] of [[-23,2,13],[-6,2,13],[-29,-23,25],[-79,-25,27]])box(x-1.2,y,2.4,a,ink)
   // Rotary valves
   for(const x of [-58,-40]){oval(x,2,7.6,7.6,ink);oval(x,2,5.6,5.6,brass);oval(x,2,2.2,2.2,ink);box(x-.7,-3,1.4,5,ink)}
   draw('M-61 9L-66 16M-55 9L-59 17',ink,1.8)
   // Mouthpiece, and the water key at the crook
   draw('M-27 12.6L-38 13.4Q-41 9.6 -48 9.6V20.4Q-41 20.4 -38 16.6L-27 17.4Z',ink);draw('M-29 14.5L-38 14.8Q-41 12 -46 11.6',cream,1)
   draw('M78 19L70 21',ink,2)
  }
  if(n===3){
   c.translate(0,-3)
   for(let j=0;j<64;j++){
    c.rotate(Math.PI/32)
    let s=1+.32*Math.sin(Math.PI*j/32)**2
    draw([0,30*s,0,(j%2?55:63)*s],ink,j%4?.8:2)
   }
   draw('M-75 0Q0 -72 75 0Q0 72 -75 0',ink)
   draw('M-66 0Q0 -58 66 0Q0 58 -66 0',cream)
   oval(0,0,29,29,ink);oval(0,0,21,21,'#77739e');oval(0,0,15,15,ink)
   draw([7,-20,10,-10,19,-8,10,-6,7,4,4,-6,-5,-8,4,-10],cream)
  }
  if(n===4){
   draw('M-83 54V-8A83 54 0 0 1 83 -8V54Z',ink)
   oval(0,10,31,31,'#e66a4b')
   for(let s of [-1,1]){
    c.save();c.scale(s,1)
    draw('M0 -64Q4 -10 54 19Q37 31 31 56H90V-64Z',bg)
    for(let j=0;j<6;j++){
     const x=j*15
     draw('M'+x+' -55Q'+ (x+6)+' 0 59 18Q'+(x+26)+' 49 '+(43+j*8)+' 54L'+(32+j*8)+' 54Q'+(x+18)+' 49 56 18Q'+x+' 0 '+(x-5)+' -55','#bb3840')
    }
    draw([44,19,80,13,80,17,44,22],cream);c.restore()
   }
   for(let j=0;j<4;j++)box(-73,41+j*6,146,2,bg)
  }
  c.restore()
 }

 // The whole opera as one country. Left to right is the order of the evening.
 function panorama(){
  const total=SCENES.reduce((a,s)=>a+s.w,0),X=[0];SCENES.forEach(s=>X.push(X.at(-1)+s.w/total*w))
  const mid=i=>(X[i]+X[i+1])/2,span=i=>X[i+1]-X[i],floor=h*.8
  const across=cols=>{const g=c.createLinearGradient(0,0,w,0);cols.forEach((col,i)=>{g.addColorStop((X[i]+span(i)*.35)/w,col);g.addColorStop((X[i]+span(i)*.65)/w,col)});return g}
  box(0,0,w,h,across(['#e9b27c','#f7dcae','#f3c78f','#3d4164','#e79c8b','#f5e6b7','#f9d58c']))
  box(0,0,w,floor,gradient(0,0,0,floor,'#fff3d600','#fff3d622','#fff0c98c'))
  for(let i=0;i<240;i++)oval(w*rand(),floor*rand(),rand()*90,rand()**3*4+.3,'#fff2d41c')
  const sun=(x,y,q,a,b)=>{for(let j=1;j<4;j++){c.beginPath();c.arc(x,y,q*(1+j*.16),0,7);c.strokeStyle='#fff3cf80';c.lineWidth=1;c.stroke()}oval(x,y,q,q,gradient(0,y-q,0,y+q,a,b))}
  sun(X[1]+span(1)*.3,floor-h*.17,h*.1,'#e4512f','#ff9d5c')
  sun(X[5]+span(5)*.6,floor-h*.25,h*.13,'#fff6d8','#ffd077')
  oval(X[3]+span(3)*.8,h*.42,h*.05,h*.05,'#f6e7bd');oval(X[3]+span(3)*.8-h*.022,h*.41,h*.046,h*.046,'#41456a')
  for(let i=0;i<34;i++)oval(X[3]+span(3)*rand(),h*.5*rand(),1,1,'#fff0c9')
  function ridge(base,amp,step,cols,rough,trees=()=>0){
   const p=[0,h];let a=rand()*9,b=rand()*9,j=0
   for(let x=0;x<=w+3;x+=3){
    j=.86*j+(rand()-.5)*rough
    const y=base-amp*(.5+.32*Math.sin(x/step+a)+.24*Math.sin(x/step*2.3+b))+j;p.push(x,y)
    const t=trees(x);if(t&&rand()<.55)pine(x,y+4,t*(.35+rand()),cols[1])
   }
   p.push(w+3,h);draw(p,across(cols))
  }
  const inScene=(x,i,e=0)=>x>X[i]-e&&x<X[i+1]+e
  ridge(floor-h*.02,h*.27,95,['#c88d6a','#a9b09a','#c99a72','#565679','#c97f7c','#b9c39a','#dcae6c'],3.4)
  ridge(floor+h*.01,h*.17,70,['#9b5a48','#7d968c','#a87a5c','#3f4166','#a65d6c','#93ad84','#b98a55'],2.6,x=>inScene(x,1)?h*.05:0)
  // Forest and its lake
  const fx=mid(1),lakeY=floor+h*.03
  ridge(floor+h*.05,h*.07,48,['#5a2b2d','#2d5a58','#6b4a40','#25284b','#79374f','#5f8f63','#7d5a38'],2,x=>inScene(x,1,-6)&&Math.abs(x-fx)>span(1)*.24?h*.2:0)
  c.save();c.beginPath();c.ellipse(fx,lakeY+h*.055,span(1)*.3,h*.05,0,0,7);c.clip()
  box(X[1],lakeY,span(1),h*.12,gradient(0,lakeY,0,lakeY+h*.11,'#fbdca6','#7ba39a'))
  for(let i=0;i<70;i++)box(fx+(rand()-.5)*span(1)*.6,lakeY+rand()*h*.11,rand()*34,1,rand()>.5?'#fff3cf':'#4d7f7c');c.restore()
  c.save();c.translate(fx+4,lakeY+h*.035);c.scale(h/900,h/900)
  draw('M-79 0Q-58 12 -53 10Q-94 -29 -88 -49Q-48 -39 -19 -17Q10 4 29 10Q41 14 40 -1C39 -16 24 -29 34 -43Q45 -59 61 -39L71 -27L53 -31Q30 -45 49 -13Q77 28 23 32Q-39 35 -79 0','#fff6de')
  draw('M-79 0 Q-35 29 12 25Q-45 28 -79 0M-88 -49Q-54 -25 -32 -3Q-64 -28 -88 -49M-64 -9Q-39 6 -4 12Q-35 11 -64 -9','#2b5553');draw([57,-42,73,-26,57,-31],'#c5502f');c.restore()
  // The temple, twice: shut in on itself, then open
  function temple(x,open){
   const u=h/400,y=floor+h*.06,wall=open?'#fff0cd':'#8a5a46',dark=open?'#d59b52':'#5d342f',lit='#ffe7a8'
   c.save();c.translate(x,y);c.scale(u,u)
   if(open)for(let i=0;i<26;i++){c.save();c.translate(0,-88);c.rotate((i-12.5)*.12);draw([-1.2,-46,0,-120-34*(i%2),1.2,-46],'#fff6d8c0');c.restore()}
   draw([-104,14,-84,-6,84,-6,104,14],dark)
   box(-74,-66,148,62,wall);box(-74,-66,148,5,dark)
   for(const s of [-1,1]){box(s*66-9,-92,18,90,wall);box(s*66-9,-92,5,90,dark);draw([s*66-12,-92,s*66,-116,s*66+12,-92],dark);box(s*66-2,-82,4,10,lit)}
   box(-40,-84,80,20,wall);for(let i=0;i<9;i++)box(-37+i*8.6,-81,3.4,12,i%2&&!open?dark:lit)
   draw('M-44 -84C-44 -128 -14 -136 0 -140C14 -136 44 -128 44 -84Z',open?'#e9b25d':'#6d3f36')
   for(let i=-3;i<4;i++)draw('M'+i*13+' -84Q'+i*11+' -122 0 -139',open?'#fff0cd':'#a9745a',1.2)
   box(-1,-156,2,18,dark)
   for(const s of [-1,1])for(let i=0;i<2;i++)draw('M'+(s*(36+i*17)-5)+' -4V-34a5 6 0 0 1 10 0V-4Z',dark)
   draw('M-23 -4V-36C-23 -62 23 -62 23 -36V-4Z',lit);draw('M-23 -4V-36C-23 -62 23 -62 23 -36V-4',dark,3)
   draw('M-9 -38H9Q9 -24 2 -22V-13H7V-9H-7V-13H-2V-22Q-9 -24 -9 -38Z','#b5381f')
   if(open){c.translate(48,-150);c.scale(.75,.75);draw('M-30 -8Q-12 -16 -2 -2Q8 -22 28 -22Q18 -6 10 2Q6 12 -8 11L-20 17L-14 7Q-20 0 -30 -8Z','#fffaf0');draw('M-30 -8Q-12 -16 -2 -2Q8 -22 28 -22',dark,1.2)}
   c.restore()
  }
  temple(mid(2),false)
  // Klingsor's tower leans, because nothing here is quite straight
  const kx=mid(3),ku=h/400
  c.save();c.translate(kx,floor+h*.05);c.scale(ku,ku)
  const crag=[-74,30];for(let i=0;i<=20;i++)crag.push(-62+i*6.2,-58*Math.sin(Math.PI*(i+1)/22)-rand()*16);crag.push(76,30);draw(crag,'#191b37')
  for(const [x,b,a,l] of [[-34,15,58,-.07],[-16,20,96,.05],[6,16,74,.1],[24,12,50,-.05]]){
   c.save();c.translate(x,-44);c.rotate(l);box(0,-a,b,a+14,'#14162f');box(0,-a,b*.28,a+14,'#4c4b77')
   draw([-3,-a,b/2,-a-b*1.7,b+3,-a],'#14162f');for(let y=-a+8;y<-6;y+=15)if(rand()>.25)box(b*.45,y,3,6,'#ffbf5e');c.restore()
  }
  c.restore()
  // Flowers that are too big to be trusted
  for(let i=0;i<30;i++){
   const x=X[4]+span(4)*(.04+.92*((i*.618)%1)),y=floor+h*(.1+.02*(i%4)),a=h*(.09+.17*rand()),q=h*(.022+.028*rand()),col=['#c23a35','#fbe1c4','#8d2a50','#f0a24a'][i%4]
   draw('M'+x+' '+y+'q'+(rand()-.5)*22+' '+-a/2+' 0 '+-a,'#34504a',2.2)
   for(const s of [-1,1])draw('M'+x+' '+(y-a*.35)+'q'+s*14+' '+-12+' '+s*22+' 2q'+-s*14+' 8 '+-s*22+' -2','#4a6b58')
   c.save();c.translate(x,y-a);c.rotate(rand()*3);for(let k=0;k<7;k++){c.rotate(Math.PI*2/7);c.beginPath();c.ellipse(0,-q*.95,q*.46,q,0,0,7);c.fillStyle=col;c.fill();draw([0,-q*.3,0,-q*1.5],'#5a1e3a55',1)}
   oval(0,0,q*.42,q*.42,'#5a1e3a');oval(0,0,q*.2,q*.2,'#ffd77f');c.restore()
  }
  // Good Friday meadow and the spear, planted
  for(let i=0;i<420;i++){const x=X[5]+span(5)*rand(),y=floor+h*(.02+.18*rand());oval(x,y,1.2+rand()*1.6,1.2+rand()*1.6,['#fff8e2','#f3b54a','#d2553a','#d9e6b4'][i%4])}
  const sx=X[5]+span(5)*.36,sy=floor+h*.08
  draw([sx-1.6,sy,sx-1.6,sy-h*.3,sx+1.6,sy-h*.3,sx+1.6,sy],'#5b3524');draw([sx,sy-h*.385,sx+7,sy-h*.33,sx+2,sy-h*.3,sx-2,sy-h*.3,sx-7,sy-h*.33],'#fff8e2');draw([sx,sy-h*.385,sx+7,sy-h*.33,sx+2,sy-h*.3],'#a8b3a4')
  c.save();c.translate(sx+h*.075,sy+2);c.scale(h/400,h/400);draw('M-15 0Q-14 -26 -4 -31Q6 -32 10 -14L17 0Z','#233c46');oval(-3,-37,6,7,'#233c46');draw('M-5 -24L-22 -20','#233c46',4);c.restore()
  const tx=X[5]+span(5)*.84;draw([tx-4,sy+4,tx-2,sy-h*.14,tx+2,sy-h*.14,tx+4,sy+4],'#5b3524');for(let i=0;i<170;i++){const a=rand()*7,d=rand()**.5*h*.09;oval(tx+Math.cos(a)*d*1.2,sy-h*.19+Math.sin(a)*d,3+rand()*4,2+rand()*3,['#6d9560','#93b277','#fff2dc','#4c7a56'][i%4])}
  temple(mid(6),true)
  // Ground, dark enough to carry the names
  ridge(h*.94,h*.05,60,['#4b1719','#12383a','#3b211f','#12142c','#4c1735','#23523f','#5b3a1c'],1.6)
  // House curtain, drawn back
  const cw=span(0)
  for(let i=0;i<9;i++){const a=i/9*cw,b=(i+1.25)/9*cw,y=h,sw=Math.sin(i)*3
   draw('M'+a+' 0H'+b+'Q'+(b*.9+sw)+' '+h*.55+' '+b*.86+' '+y+'H'+a*.86+'Q'+(a*.9+sw)+' '+h*.55+' '+a+' 0Z',gradient(a,0,b,0,'#6f141d','#c23a35','#8a1c25'))}
  draw('M0 0H'+cw*1.12+'V16'+Array.from({length:5},()=>'q'+-cw*.112+' 22 '+-cw*.224+' 0').join('')+'Z','#8a1c25')
  box(0,0,cw*1.12,5,'#e0a14b')
 }
 if(canvas.dataset.art==='hero')landscape();else if(canvas.dataset.art==='pan')panorama();else linocut(+canvas.dataset.art)
 const pixels=c.getImageData(0,0,canvas.width,canvas.height),a=pixels.data
 for(let i=0;i<a.length;i+=4){
   let v=(rand()-.5)*34+(rand()-.5)*12
   a[i]+=v;a[i+1]+=v;a[i+2]+=v
 }
 c.putImageData(pixels,0,0)
}
