/* The glossary: every known name or word in a text is lightly underlined. A mouse resting on it, or a tap, opens a card that says who or what it is.
   Entries: glossary.js. Small drawings: DRAW, below. The page with all of them: VIEWS.words. */
const KINDS=[['person','Characters'],['thing','Places and things'],['word','Ideas in the story'],['history','People and places behind it'],['music','Musical words'],['voice','Voices'],['instrument','Instruments']]
const G=Object.fromEntries(GLOSSARY.map(e=>[e.id,e])),FORM=new Map(GLOSSARY.flatMap(e=>e.f.map(f=>[f,e.id]))),ofLine=l=>GLOSSARY.find(e=>e.l?.includes(l))
const TERMS=new RegExp('(?<![\\wÀ-ÿ])('+[...FORM.keys()].sort((a,b)=>b.length-a.length).map(f=>f.replace(/[.*+?^${}()|[\]\\]/g,'\\$&').replace(/’/g,"['’]")).join('|')+")(?![\\wÀ-ÿ]|['’]s| (?:knights?|castle|tune|motif)\\b)",'g')
/* ---------- drawings, 64 by 64 */
const DRAW=(()=>{
 const ink='#182e2b',P=(d,f,s='')=>`<path d="${d}" fill="${f}"${s}/>`,L=(d,c=ink,w=2)=>P(d,'none',` stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"`),O=(x,y,r,f,s=r)=>`<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${s}" fill="${f}"/>`
 // a figure from the chest up: background, what is behind the head, robe, skin, what is in front
 const who=(bg,back,robe,front,skin='#efc7a2')=>P('M0 0H64V64H0Z',bg)+back+P('M6 66C7 50 18 45 32 45S57 50 58 66Z',robe)+P('M27 36H37V46Q32 51 27 46Z',skin)+O(32,28,9.5,skin,11.5)+O(28.4,28,1.1,ink)+O(35.6,28,1.1,ink)+L('M29.5 34Q32 35.4 34.5 34',ink,1.3)+front
 const beard=(c,n)=>P(`M22.5 29Q23 ${n-6} 32 ${n}Q41 ${n-6} 41.5 29Q39 34 35.5 33Q32 31.4 28.5 33Q25 34 22.5 29Z`,c),crown=P('M22 19L21 9L27 13.5L32 7L37 13.5L43 9L42 19Z','#e0a02f'),cap=(c,d='M21.5 28Q19 12 32 12.5T42.5 28Q40.5 20 32 20T21.5 28Z')=>P(d,c)
 const helm=(bg,robe,metal,plume)=>P('M0 0H64V64H0Z',bg)+P('M6 66C7 50 18 45 32 45S57 50 58 66Z',robe)+P('M32 15Q31 3 45 5Q38 8 37 16Z',plume)+P('M20 44V26Q20 13 32 13T44 26V44Q32 50 20 44Z',metal)+P('M22 25H42V29.5H22Z',ink)+L('M32 30V46',ink,1.6)+[26,38].map(x=>O(x,36,1,ink)+O(x,40,1,ink)).join('')
 return{
 parsifal:who('#dbe6cf',L('M52 6Q66 32 52 60','#7a4a24',3)+L('M52 6V60','#7a4a24',1),'#4f7d4b',cap('#7a4a24','M21.5 29Q17 15 26 13Q32 7 39 12.5Q47 15 42.5 29Q41.5 21 36 20Q30 23 25 20Q22 23 21.5 29Z')+L('M20 50Q32 58 44 50','#2f5a35',2)),
 amfortas:who('#f0d8c4','','#9c2b2b',cap('#4a2f22')+beard('#4a2f22',43)+crown+P('M12 58L46 47L50 52L15 65Z','#f7efe0')+O(37,53.5,3.4,'#c5281c',2.6),'#ecd0b8'),
 kundry:who('#e6d9e2',P('M32 8C14 8 14 26 11 40Q8 52 15 60L49 60Q56 52 53 40C50 26 50 8 32 8Z','#241a1c'),'#6d4a34',cap('#241a1c','M21 30Q19 11 32 11.5T43 30Q41 19 33 18Q25 20 21 30Z')+L('M18 54Q25 49 32 54T46 54','#c9a45c',2.6),'#dcae87'),
 gurnemanz:who('#d9e4e6',P('M18 46Q14 12 32 9T46 46Z','#8c6b45'),'#a9835a',beard('#b9b4a9',52)+L('M25 24.5H30M34 24.5H39','#b9b4a9',2)),
 klingsor:who('#d6d0e2',P('M12 50L15 20Q20 26 22 42ZM52 50L49 20Q44 26 42 42Z','#7c2f52'),'#3d2a55',cap('#17131f','M21.5 27Q20 12 32 12.5T42.5 27Q39 21 32 25Q25 21 21.5 27Z')+P('M29.5 36H34.5L32 45Z','#17131f')+L('M25 25L30 26.4M39 25L34 26.4','#17131f',1.8),'#e2cdb6'),
 titurel:who('#e3e2da',P('M16 48Q12 9 32 8T48 48Z','#c9c5b6'),'#d9d5c6',beard('#f6f3ea',57)+crown+L('M25 25H30M34 25H39','#f6f3ea',2),'#dcc6b0'),
 maidens:who('#dcead2',Array.from({length:9},(_,i)=>`<g transform="rotate(${i*40} 32 27)">${O(32,9,6.6,i%2?'#e98aa8':'#d9567f',10)}</g>`).join(''),'#5b9a55',cap('#b8622b')),
 herzeleide:who('#dbe3ec',P('M14 58Q14 9 32 9T50 58Z','#41648a'),'#41648a',cap('#6b4a30')+P('M20 30Q19 11 32 11T44 30L46 48Q42 40 42 27Q38 17 32 17T22 27Q22 40 18 48Z','#5b7fa6')),
 gamuret:helm('#eadfc6','#8a6a3a','#a7aeb0','#be3b21'),ferris:helm('#ddd6e4','#4a3a5e','#8b8f98','#3d2a55'),gawan:helm('#dbe6cf','#f1ece0','#b9c0c0','#3c7a34'),
 knights:helm('#e9e2cf','#be3b21','#c2c8c8','#f6f1e2'),
 squires:who('#ece2c8','','#f1ece0',cap('#a8713a','M21 31Q18 12 32 12T43 31L41 31Q41 23 39 21H25Q23 23 23 31Z')+L('M32 46V64','#be3b21',3)),
 grail:P('M0 0H64V64H0Z','#3a2030')+Array.from({length:12},(_,i)=>`<g transform="rotate(${i*30} 32 25)">${L('M32 6V1','#f2c25a',2)}</g>`).join('')+O(32,25,17,'#c5281c55')+P('M20 15H44Q44 34 34.5 36V46Q42 47 43 53H21Q22 47 29.5 46V36Q20 34 20 15Z','#e0a02f')+O(32,16,12,'#c5281c',3.2)+L('M24 21Q25 29 29 32','#fbe7b0',2),
 spear:P('M0 0H64V64H0Z','#f1e2c0')+L('M8 58L44 20','#7a4a24',4)+P('M40 24Q42 11 56 7Q53 21 41 25Z','#8f9a9c')+L('M42 22L54 9','#5f6b6d',1.4)+O(53,20,2,'#c5281c',2.8),
 castle:P('M0 0H64V64H0Z','#cfe0e2')+P('M0 50Q20 40 32 42T64 46V64H0Z','#5f8f63')+P('M14 26H22V48H14ZM42 26H50V48H42ZM22 30H42V48H22Z','#f2e7ca')+P('M12 26L18 13L24 26ZM40 26L46 13L52 26Z','#be3b21')+P('M23 30Q23 17 32 17T41 30Z','#d29b3a')+L('M32 17V11','#d29b3a',2)+P('M29 48V41Q32 36 35 41V48Z',ink),
 magiccastle:P('M0 0H64V64H0Z','#c9b8d6')+O(47,14,6,'#f6e7bd')+P('M20 64L23 16H39L42 64Z','#3d2a55')+P('M19 17V9H24V13H28.5V9H33.5V13H38V9H43V17Z','#3d2a55')+P('M29 34V27Q31 23 33 27V34Z','#f2c25a')+[8,16,46,55].map((x,i)=>L(`M${x} 64V${54-i%2*4}`,'#3c7a34',2)+O(x,53-i%2*4,4.4,i%2?'#e98aa8':'#d9567f')).join(''),
 swan:P('M0 0H64V64H0Z','#b9d6d8')+P('M0 46H64V64H0Z','#6fa3a8')+P('M10 45Q10 29 28 31Q40 32 38 23Q36 17 42 14Q50 11 51 19Q50 34 48 40Q44 52 28 51Q14 51 10 45Z','#fffdf6')+P('M50 17L58 20L50 21.5Z','#e0762f')+O(47,17.4,1,ink)+L('M16 42Q26 36 38 40','#c8cfca',2),
 dove:P('M0 0H64V64H0Z','#f3dc9c')+Array.from({length:9},(_,i)=>L(`M32 32L${32+44*Math.cos(i*.7)} ${32+44*Math.sin(i*.7)}`,'#fbeec4',3)).join('')+P('M32 48Q24 40 27 30Q12 30 5 15Q22 15 31 24Q32 18 32 18Q32 18 33 24Q42 15 59 15Q52 30 37 30Q40 40 32 48Z','#fffdf6')+O(32,45,3.4,'#fffdf6',4)+P('M31 48L32 52L33 48Z','#e0762f')+P('M27 24L32 13L37 24Z','#fffdf6'),
 balsam:P('M0 0H64V64H0Z','#ead0b4')+P('M27 12H37V24Q49 30 49 42T32 56T15 42T27 24Z','#8fb7b5')+P('M16 41Q24 37 32 41T48 41Q48 55 32 55T16 41Z','#b5760f')+P('M26 7H38V13H26Z','#7a4a24'),
 shrine:P('M0 0H64V64H0Z','#dcd3bd')+P('M12 28L32 12L52 28Z','#b5760f')+P('M14 28H50V54H14Z','#8a1c25')+P('M18 32H30.5V50H18ZM33.5 32H46V50H33.5Z','#d29b3a')+L('M32 12V5M29 8H35','#b5760f',2),
 goodfriday:P('M0 0H64V64H0Z','#f6e7bd')+O(48,15,7,'#eeb23c')+P('M0 40Q22 32 40 38T64 36V64H0Z','#8bb274')+[[10,'#d9567f'],[21,'#fffdf6'],[32,'#6b559c'],[43,'#fffdf6'],[54,'#d9567f']].map(([x,c],i)=>L(`M${x} 64V${49+i%2*4}`,'#3c7a34',2)+Array.from({length:5},(_,j)=>O(x+3.6*Math.cos(j*1.257),47+i%2*4+3.6*Math.sin(j*1.257),2.5,c)).join('')+O(x,47+i%2*4,1.8,'#eeb23c')).join('')}
})()
const small=id=>DRAW[id]?`<svg class="em" viewBox="0 0 64 64" aria-hidden="true">${DRAW[id]}</svg>`:''
/* ---------- marking the words of a text, each one once in a paragraph group */
const NOT='button,a,h1,h2,h3,b,[lang=de],.g,svg,canvas,input,label,dfn'
function gloss(root,own){
 const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.data.length>2&&!n.parentElement.closest(NOT)?1:2}),todo=[],seen=new Map();while(w.nextNode())todo.push(w.currentNode)
 for(const n of todo){const box=n.parentElement.closest('section,.card,dd,dl,#say,#gloss')||root,had=seen.get(box)||seen.set(box,new Set(own?[own]:[])).get(box);let last=0,f=null
  for(const m of n.data.matchAll(TERMS)){const id=FORM.get(m[1].replace(/'/g,'’'));if(had.has(id))continue;had.add(id);f??=document.createDocumentFragment();const s=document.createElement('span');s.className='g';s.dataset.g=id;s.tabIndex=0;s.setAttribute('role','button');s.setAttribute('aria-label',m[1]+', what is this?');s.textContent=m[1];f.append(n.data.slice(last,m.index),s);last=m.index+m[1].length}
  if(f){f.append(n.data.slice(last));n.replaceWith(f)}}
}
/* ---------- the card */
const goTo=(id,bar,ls=[])=>{shutCard();if($('shelf').hidden&&$('page').hidden){if(P.id===id){ls.forEach(l=>pins.add(l));lead();jump(bar);if(!P.s.on)go_();return}const t=[...trail];openAt(id,bar,ls);trail=t;bits();return}openAt(id,bar,ls)}
const hear=e=>e.at?`<button class="pill hot" data-hear="${e.at.join(':')}">${PLAY}${e.k==='person'&&e.at[2]?`Hear ${['maidens','knights','squires'].includes(e.id)?'the '+e.n:e.n}`:e.k==='instrument'?'Hear it play':'Hear it in the opera'}</button>`:''
let card=null,kept_=false,cardTimer=0
function shutCard(){clearTimeout(cardTimer);card=null;kept_=false;$('gloss').hidden=true}
function openCard(id,el,pin){
 clearTimeout(cardTimer);const e=G[id],c=$('gloss');if(card===id&&!c.hidden){kept_||=pin;return}
 card=id;kept_=pin;c.innerHTML=`<div class="gh">${small(id)}<h3>${e.n}</h3></div><p>${e.t}</p>${e.tune?`<button class="tl" data-tune="${e.tune}">${shape(e.tune)}${TUNES[e.tune][0]}</button>`:''}<div class="ga">${hear(e)}${$('find')&&!$('shelf').hidden?'':`<button class="textb" data-words="${id}">All names and words</button>`}</div>`;gloss(c,id);c.hidden=false
 const r=el.getClientRects()[0]||el.getBoundingClientRect(),w=c.offsetWidth,h=c.offsetHeight,up=r.top-h-10;c.style.left=Math.max(12,Math.min(innerWidth-w-12,r.left+r.width/2-w/2))+'px';c.style.top=Math.max(12,r.bottom+h+22<innerHeight?r.bottom+10:up>12?up:innerHeight-h-12)+'px'
}
function glossHands(){
 for(const id of['shelf','say','extra','page'])new MutationObserver(l=>{if(l.some(m=>[...m.addedNodes].some(n=>n.nodeType===1&&!n.classList.contains('g'))))gloss($(id))}).observe($(id),{childList:true,subtree:true})
 const target=e=>{const g=e.target.closest?.('.g');if(g)return[g.dataset.g,g,120];const b=e.target.closest?.('#pit button'),x=b&&ofLine(b.dataset.seat.split(' ')[0]);return x?[x.id,b,650]:null}
 let at_=[-1,-1];for(const t of['pointermove','pointerdown'])document.addEventListener(t,e=>{at_=[e.clientX,e.clientY]},{capture:true,passive:true})
 document.addEventListener('pointerover',e=>{const still=e.clientX===at_[0]&&e.clientY===at_[1];at_=[e.clientX,e.clientY];if(e.pointerType!=='mouse'||e.buttons||still)return // the page moved under a resting mouse
  ;if(e.target.closest?.('#gloss')&&!e.target.closest('.g')){clearTimeout(cardTimer);return}
  const t=target(e);clearTimeout(cardTimer);if(t&&!(t[1].closest('#gloss')))cardTimer=setTimeout(()=>t[1].isConnected?openCard(t[0],t[1],false):$('say').querySelector(`[data-g=${t[0]}]`)&&openCard(t[0],$('say').querySelector(`[data-g=${t[0]}]`),false),t[2]);else if(card&&!kept_)cardTimer=setTimeout(shutCard,260)})
 document.addEventListener('pointerdown',e=>{if(card&&!e.target.closest('#gloss,.g'))shutCard();else if(e.target.closest('#pit'))clearTimeout(cardTimer)},true)
 document.addEventListener('click',e=>{const g=e.target.closest('.g');if(g){e.stopPropagation();e.preventDefault();const same=card===g.dataset.g&&kept_;same?shutCard():openCard(g.dataset.g,g.closest('#gloss')?$('gloss'):g,true)}},true)
 document.addEventListener('keydown',e=>{const g=e.target.closest?.('.g');if(g&&(e.key==='Enter'||e.key===' ')){e.preventDefault();e.stopPropagation();openCard(g.dataset.g,g,true)}else if(e.key==='Escape'&&card){e.stopPropagation();shutCard()}},true)
 const act=e=>{const b=e.target.closest('[data-hear],[data-tune],[data-words]');if(!b)return;const d=b.dataset;if(d.hear){const[p,bar,l]=d.hear.split(':');return goTo(p,+bar,l?[l]:[])}
  shutCard();if(d.tune)visit_('motif:'+d.tune);else visit_('words:'+d.words)}
 $('gloss').onclick=act;$('shelf').addEventListener('click',e=>{if(e.target.closest('[data-hear],[data-tune]'))act(e);else if(e.target.closest('[data-who]')){const b=e.target.closest('[data-who]');openCard(b.dataset.who,b,true)}});$('shelf').addEventListener('scroll',()=>card&&shutCard(),{passive:true})
 $('shelf').addEventListener('input',e=>{if(e.target.id!=='find')return;const q=e.target.value.trim().toLowerCase();$('shelf').querySelectorAll('[data-e]').forEach(x=>{const g=G[x.dataset.e];x.hidden=!!q&&![g.n,...g.f].some(s=>s.toLowerCase().includes(q))&&!(q.length>3&&g.t.toLowerCase().includes(q))});let n=0;$('shelf').querySelectorAll('.wordset').forEach(s=>{s.hidden=!s.querySelector('[data-e]:not([hidden])');n+=!s.hidden});$('none').hidden=!!n})
}
/* ---------- the people on the opera's page, and the page of all entries */
const people=()=>`<div class="people">${['parsifal','amfortas','kundry','gurnemanz','klingsor','titurel','maidens','knights'].map(i=>`<button data-who="${i}">${small(i)}<b>${G[i].n}</b></button>`).join('')}</div><button class="textb" data-to="words:">All names and words</button>`
VIEWS.words=()=>`${head(titleOf(trail.at(-1)?.v||'parsifal'))}<h1>Names and words</h1><label class="find"><input id="find" type="search" placeholder="Find a name or a word" aria-label="Find a name or a word" autocomplete="off" spellcheck="false"></label><p id="none" class="lead" hidden>Nothing here has that name yet.</p>${KINDS.map(([k,t])=>`<section class="wordset"><h2>${t}</h2><div class="words_">${GLOSSARY.filter(e=>e.k===k).map(e=>`<div data-e="${e.id}">${small(e.id)}<div><h3>${e.n}</h3><p>${e.t}</p>${e.at||e.tune?`<div class="ga">${e.at?`<button class="chip" data-hear="${e.at.join(':')}">${PLAY}Hear it</button>`:''}${e.tune?`<button class="chip" data-tune="${e.tune}">${TUNES[e.tune][0]}</button>`:''}</div>`:''}</div></div>`).join('')}</div></section>`).join('')}`
