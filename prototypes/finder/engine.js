/* The finder itself, no page in it. Every answer is a hint, never a door that shuts: a piece that disagrees with one answer only sinks a little.
   evidence: {k:'q', q, a} an answered question | {k:'words', text} | {k:'tap', gaps:[seconds]} | {k:'draw', line:[0..1]} | {k:'keys', notes:[midi]} | {k:'not', id} */
const near=(pairs,a,b)=>{for(const[x,y,v]of pairs)if((x===a&&y===b)||(x===b&&y===a))return v;return 0}
const best=(list,a,pairs,miss)=>Math.max(miss,...list.map(b=>a===b?1:near(pairs,a,b)))
const GROUP={pic:{water:['water','sea','river'],space:['space','stars'],war:['war','cannon','duel','fireworks'],wedding:['wedding'],church:['church','heaven','light','bells'],death:['death','fate'],love:['love','moon'],morning:['morning','spring'],storm:['storm','rain'],night:['night','moon','stars','candle'],magic:['magic'],horses:['horses'],party:['party','drinking','dinner','food','cafe'],dance:['dance','skating'],animals:['animals','birds','swan','bulls'],chase:['chase','hurry'],snow:['snow','christmas'],villain:['villain','blood'],desert:['desert','egypt','africa'],country:['countryside','garden','forest','mountain','tree','summer','nature','prairie'],children:['children','toy','sleep','mother'],sport:['sport'],comedy:['comedy','cartoon','clown','circus','barber'],king:['king','graduation'],spain:['spain','bulls'],city:['city','train','phone','work','museum'],goodbye:['goodbye','waiting','home','journey','letter','friends','forgiveness'],flying:['flying']},
 lead:{piano:['piano'],violin:['violin'],strings:['strings','violin'],low:['cello','bass'],brass:['brass','trumpet','horn'],wind:['flute','oboe','clarinet','bassoon','sax'],organ:['organ'],harp:['harp'],bells:['bells','celesta'],drums:['drums'],guitar:['guitar'],harpsichord:['harpsichord'],full:['full','brass','drums']}}
const inGroup=(q,p,a)=>GROUP[q][a].some(x=>p[q].includes(x))
/* rate: how often a person can answer it at all. fit(p,a): how readily someone who has this piece in mind would give this answer, 0 to 1. */
const QUESTIONS={
 sung:{ask:'Was anyone singing?',rate:.95,opts:[['none','No, only instruments'],['woman','A woman'],['man','A man'],['two','Two or three voices'],['choir','A choir'],['some','Someone, not sure who']],
  fit:(p,a)=>{const s=p.sung;if(a==='none')return s.length?(p.words?.2:.4):1;if(!s.length)return .05;if(a==='some')return 1;const w=s.map(x=>x==='women'?'two':x==='men'?'choir':x);return w.includes(a)||s.includes(a==='woman'?'women':'men')?1:best(w,a,[['two','choir',.35],['two','woman',.4],['two','man',.4],['man','choir',.2],['woman','choir',.2]],.08)}},
 speed:{ask:'How fast was it?',rate:.92,opts:[['slow','Slow'],['walking','Walking pace'],['fast','Fast'],['changes','It kept changing']],
  fit:(p,a)=>best([p.speed],a,[['slow','walking',.4],['walking','fast',.4],['changes','fast',.5],['changes','slow',.25],['changes','walking',.35]],.06)},
 mood:{ask:'How did it feel?',rate:.92,show:8,opts:[['tender','Tender'],['sad','Sad'],['happy','Happy'],['angry','Angry'],['triumphant','Triumphant'],['scary','Scary'],['dreamy','Dreamy'],['playful','Playful'],['funny','Funny'],['grand','Grand'],['restless','Restless'],['peaceful','Peaceful'],['longing','Full of longing'],['seductive','Seductive']],
  fit:(p,a)=>best(p.mood,a,[['tender','peaceful',.5],['tender','longing',.5],['sad','longing',.55],['happy','playful',.6],['funny','playful',.7],['angry','scary',.6],['angry','restless',.5],['triumphant','grand',.65],['triumphant','happy',.5],['dreamy','peaceful',.6],['scary','restless',.4],['grand','scary',.25],['seductive','playful',.4],['seductive','longing',.4],['sad','tender',.4],['sad','peaceful',.3],['dreamy','tender',.4]],.08)},
 medium:{ask:'Where did you hear it?',rate:.8,opts:[['film','In a film'],['tv','On television'],['cartoon','In a cartoon'],['advert','In an advert'],['sport','At a match or the Olympics'],['wedding','At a wedding'],['church','In church'],['christmas','Around Christmas'],['live','At a concert or the opera'],['phone','On hold, or a ringtone']],
  fit:(p,a)=>{const m=p.seen.map(s=>s.medium);if(a==='live')return p.sung.length?.5:.45;if(a==='phone')return p.pic.includes('phone')?1:.06;if(['wedding','church','christmas'].includes(a))return p.pic.includes(a)||(a==='christmas'&&p.aka.some(x=>/christmas/.test(x)))?1:.05
   if(a==='sport')return m.includes('sport')||p.pic.includes('sport')?1:.05;return best(m,a,[['film','cartoon',.5],['film','tv',.5],['tv','cartoon',.6],['tv','advert',.55],['tv','event',.5]],a==='cartoon'?(p.pic.includes('cartoon')?.9:.12):.22)}},
 pic:{ask:'What did it make you picture?',rate:.75,show:8,opts:[['water','Water'],['space','Space'],['war','A battle'],['wedding','A wedding'],['church','A church'],['death','A funeral'],['love','Two people in love'],['morning','Morning'],['storm','A storm'],['night','Night'],['magic','Magic'],['horses','Horses'],['party','A party'],['dance','Dancing'],['animals','Animals or birds'],['chase','A chase'],['snow','Snow'],['villain','A villain'],['desert','A desert'],['country','Countryside'],['children','Childhood'],['sport','Sport'],['comedy','Slapstick'],['king','A king or queen'],['spain','Spain'],['city','A city'],['goodbye','A goodbye'],['flying','Flying']],
  fit:(p,a)=>inGroup('pic',p,a)?1:.1},
 lead:{ask:'Which instrument stood out?',rate:.65,opts:[['piano','Piano'],['violin','One violin'],['strings','Lots of strings'],['low','Cello'],['brass','Trumpets or horns'],['wind','Flute, oboe or clarinet'],['organ','Organ'],['harp','Harp'],['bells','Bells or tinkling'],['drums','Drums'],['guitar','Guitar'],['full','Everyone at once']],
  fit:(p,a)=>inGroup('lead',p,a)?1:a==='full'&&p.loud!=='quiet'?.45:a==='strings'&&p.lead.includes('cello')?.4:.09},
 lang:{ask:'Which language was it?',rate:.6,needs:e=>e.some(x=>x.q==='sung'&&x.a!=='none'),opts:[['it','Italian'],['de','German'],['fr','French'],['en','English'],['la','Latin'],['ru','Russian or Czech']],
  fit:(p,a)=>!p.lang.length?.15:a==='ru'?(p.lang.some(l=>['ru','cs','pl'].includes(l))?1:.05):best(p.lang,a,[['it','la',.4],['it','fr',.25],['de','ru',.2],['fr','de',.12]],.06)},
 loud:{ask:'Loud or quiet?',rate:.85,opts:[['quiet','Quiet'],['loud','Loud'],['grows','It grew and grew']],fit:(p,a)=>best([p.loud],a,[['quiet','grows',.45],['loud','grows',.5]],.08)},
 beat:{ask:'What would you do to it?',rate:.6,opts:[['march','March'],['waltz','Waltz'],['gallop','Gallop'],['rocking','Rock a baby'],['dance','Dance'],['float','Float']],
  fit:(p,a)=>p.beat==='-'?.3:best([p.beat],a,[['waltz','rocking',.4],['waltz','dance',.6],['march','gallop',.35],['gallop','dance',.4],['rocking','float',.6],['march','dance',.3]],.1)},
 era:{ask:'Which picture suits it?',rate:.6,opts:[['old','Candles and wigs'],['romantic','Velvet and gaslight'],['modern','Neon and concrete']],fit:(p,a)=>best([p.era],a,[['old','romantic',.45],['romantic','modern',.45]],.12)}}

/* ---------- words: spelt by ear, in any language */
const plain=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ß/g,'ss').replace(/['’]/g,'').replace(/[^a-z0-9]+/g,' ').trim()
const ear=s=>plain(s).split(' ').map(w=>w.replace(/ph/g,'f').replace(/sch|sh/g,'s').replace(/tch|ch|ck|q|c(?![eiy])/g,'k').replace(/th/g,'t').replace(/gn|ny/g,'n').replace(/gli/g,'li').replace(/c/g,'s').replace(/z/g,'s').replace(/w/g,'v').replace(/y|ie|ee|ea/g,'i').replace(/oo|ou/g,'u').replace(/h/g,'').replace(/(.)\1+/g,'$1')).filter(Boolean).join(' ')
const DULL=new Set('the a an of in on it is was from and to song music opera film movie one with that at for by la le il el de der die das i du no my you me piece tune classical theme thing sounding'.split(' '))
function edit(a,b,free){let p=Array.from({length:b.length+1},(_,j)=>free?0:j);for(let i=1;i<=a.length;i++){const r=[i];for(let j=1;j<=b.length;j++)r[j]=Math.min(p[j]+1,r[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));p=r}return free?Math.min(...p):p[b.length]}
const alike=(a,b)=>a===b?1:a.length>3&&b.startsWith(a)?.92:Math.max(0,1-edit(a,b)/Math.max(a.length,b.length))
function shelf(p){
 if(p._w)return p._w
 const f=[[p.name,1],[p.words||'',1],...p.aka.map(a=>[a,1]),...p.seen.map(s=>[s.title,.98]),[p.composer,.9],[p.work,.9],[p.workEn||'',.9],[p.about,.6],[p.where||'',.4]].filter(x=>x[0])
 return p._w=f.map(([t,w])=>{const e=ear(t);return{w,toks:e.split(' '),run:e.replace(/ /g,'')}})}
function words(p,text){
 const e=ear(text);if(!e)return 0;let q=plain(text).split(' ').filter(w=>!DULL.has(w)).map(ear).filter(Boolean);if(!q.length)q=e.split(' ');const run=e.replace(/ /g,'');let top=0
 const all=shelf(p),each=q.map(w=>Math.max(0,...all.map(f=>f.w*Math.max(0,...f.toks.map(t=>alike(w,t))))))   // each word may be at home in a different place: a film and a singer
 const good=each.map(v=>v<.62?0:v);top=good.reduce((a,v,i)=>a+v*q[i].length,0)/q.reduce((a,w)=>a+w.length,0)*.95
 if(run.length>4)for(const f of all)if(f.w>.7&&f.run.length>=run.length*.6)top=Math.max(top,f.w*(1-1.5*edit(run,f.run,true)/run.length))            // words run together or split in the wrong place
 return top}

/* ---------- tunes */
const sounding=p=>{if(p._t)return p._t;let t=0;const o=[];for(const[m,d]of p.tune.notes){if(m!==null)o.push([t,m]);t+=d}return p._t={on:o,len:t}}
const START=6 // a memory may begin a few notes in
/** Tapping: the pattern of long and short, at any speed. A missed or an extra tap costs a little. */
function tapFit(p,gaps){
 const on=sounding(p).on,T=on.slice(1).map((n,i)=>n[0]-on[i][0]);if(T.length<3)return null;let low=9;const beat=60/p.tune.bpm,n=gaps.length,m=T.length
 for(let k=-9;k<=9;k++){const s=beat*2**(k/9),c=Array.from({length:n+1},()=>Array(m+1).fill(99));for(let j=0;j<=Math.min(START,m-1);j++)c[0][j]=j?.25:0
  for(let i=1;i<=n;i++)for(let j=1;j<=m;j++){const d=(a,b)=>Math.min(1.2,Math.abs(Math.log(a/(b*s))));c[i][j]=Math.min(c[i-1][j-1]+d(gaps[i-1],T[j-1]),j>1?c[i-1][j-2]+d(gaps[i-1],T[j-1]+T[j-2])+.4:99,i>1?c[i-2][j-1]+d(gaps[i-1]+gaps[i-2],T[j-1])+.5:99)}
  low=Math.min(low,Math.min(...c[n].map((v)=>v))/n+Math.abs(k)*.006)
 }return Math.exp(-low*7)}
/** Drawing: only the shape counts, not the size. */
const level=l=>{const m=l.reduce((a,b)=>a+b,0)/l.length,s=Math.sqrt(l.reduce((a,b)=>a+(b-m)**2,0)/l.length);return s<1e-6?l.map(()=>0):l.map(v=>(v-m)/s)}
function drawFit(p,line){
 const{on,len}=sounding(p),N=line.length,A=level(line);let low=9;if(new Set(on.map(x=>x[1])).size<2)return null
 for(const part of[.35,.5,.65,.8,1]){const L=len*part;if(on.filter(x=>x[0]<L).length<4)continue
  const B=level(Array.from({length:N},(_,i)=>{const t=(i+.5)/N*L;let m=on[0][1];for(const x of on)if(x[0]<=t)m=x[1];return m}))
  let r=Array(N+1).fill(99);r[0]=0;for(let i=1;i<=N;i++){const q=Array(N+1).fill(99);for(let j=Math.max(1,i-5);j<=Math.min(N,i+5);j++)q[j]=Math.abs(A[i-1]-B[j-1])+Math.min(r[j-1],r[j]+.12,q[j-1]+.12);r=q}
  low=Math.min(low,r[N]/N)}
 return Math.exp(-low*4)}
/** Picking it out on keys: the steps between notes, in any key. A wrong note costs less when it goes the right way. */
function keysFit(p,ns){
 const on=sounding(p).on.map(x=>x[1]),a=ns.slice(1).map((v,i)=>v-ns[i]),b=on.slice(1).map((v,i)=>v-on[i]);let r=Array.from({length:b.length+1},(_,j)=>j<=START?(j?.3:0):99)
 for(let i=1;i<=a.length;i++){const q=[i*1.1];for(let j=1;j<=b.length;j++){const x=a[i-1],y=b[j-1],d=x===y?0:Math.sign(x)===Math.sign(y)?Math.min(.75,.22*Math.abs(x-y)):1;q[j]=Math.min(r[j-1]+d,r[j]+1,q[j-1]+1)}r=q}
 return Math.exp(-Math.min(...r)/a.length*5)}

/* ---------- putting it together */
const KIND={tap:[tapFit,'gaps'],draw:[drawFit,'line'],keys:[keysFit,'notes']}
/** How well one piece of evidence fits every piece, 0 to 1; null where it says nothing. */
function fits(P,e){
 if(e.k==='not')return P.map(p=>p.id===e.id?0:null)
 if(e.k==='q')return e.a==='?'?P.map(()=>null):P.map(p=>e.a==='other'?1-Math.max(...e.seen.map(a=>QUESTIONS[e.q].fit(p,a)))*.85:QUESTIONS[e.q].fit(p,e.a))
 if(e.k==='words'){const s=P.map(p=>words(p,e.text)),m=Math.max(...s);return m<.55?P.map(()=>null):s.map(v=>v>=m-.02?Math.max(.8,v):v*.8)}
 const[f,k]=KIND[e.k];return P.map(p=>p.tune?f(p,e[k]):null)}
const POWER={q:1,words:4.5,tap:1.6,draw:1.3,keys:2.4}
const cache=new Map()
function fitsOf(P,e){const k=JSON.stringify(e)+P.length;let v=cache.get(k);if(!v)cache.set(k,v=fits(P,e));return v}
function rank(P,E){
 const w=P.map(p=>Math.log(1+.25*Math.min(4,p.seen.length)))
 for(const e of E){const f=fitsOf(P,e),pw=POWER[e.k]||1,known=f.filter(v=>v!==null);if(!known.length)continue
  const mid=e.k==='not'?1:[...known].sort((a,b)=>b-a)[Math.floor(known.length*.12)]||.02      // a piece whose tune we do not have: treated like a fair match, neither winner nor loser
  f.forEach((v,i)=>{if(e.k==='not'){if(v===0)w[i]=-99}else w[i]+=pw*Math.log(Math.max(.03,v??mid*.75))})}
 const m=Math.max(...w),s=w.map(v=>Math.exp(v-m)),t=s.reduce((a,b)=>a+b,0);return s.map(v=>v/t)}
const bits=pr=>-pr.reduce((a,v)=>a+(v>0?v*Math.log2(v):0),0)
/** The question that is likely to tell most, given what is known, with the options worth showing. */
function nextQuestion(P,E,pr=rank(P,E)){
 const asked=new Set(E.filter(e=>e.k==='q').map(e=>e.q)),H=bits(pr);let top=null
 for(const[q,Q]of Object.entries(QUESTIONS)){if(asked.has(q)||(Q.needs&&!Q.needs(E)))continue
  let opts=Q.opts.map(o=>{const f=P.map(p=>Q.fit(p,o[0]));return{o,f,m:f.reduce((a,v,i)=>a+v*pr[i],0)}})
  if(Q.show){const gain=x=>{const hit=x.f.reduce((a,v,i)=>a+(v>.8?pr[i]:0),0);return hit*(1-hit)};opts=opts.map(x=>({...x,g:gain(x)})).sort((a,b)=>b.g-a.g).slice(0,Q.show);opts.sort((a,b)=>Q.opts.indexOf(a.o)-Q.opts.indexOf(b.o))}
  const sum=P.map((_,i)=>opts.reduce((a,x)=>a+x.f[i],Q.show?.25:0));let left=0
  for(const x of opts){const j=pr.map((v,i)=>v*x.f[i]/sum[i]),t=j.reduce((a,b)=>a+b,0);if(t>1e-9)left+=t*bits(j.map(v=>v/t))}
  if(Q.show){const j=pr.map((v,i)=>v*.25/sum[i]),t=j.reduce((a,b)=>a+b,0);left+=t*bits(j.map(v=>v/t))}
  const g=(H-left)*Q.rate;if(!top||g>top.g)top={q,g,ask:Q.ask,opts:opts.map(x=>x.o),more:!!Q.show}}
 return top}
/** Like it: shares most of what people remember. */
function kin(P,p,n=4){return P.filter(q=>q!==p&&q.name!==p.name).map(q=>[q,q.mood.filter(x=>p.mood.includes(x)).length*2+q.pic.filter(x=>p.pic.includes(x)).length+(q.speed===p.speed)+(q.beat===p.beat)+(q.era===p.era)+(!q.sung.length===!p.sung.length)*2+(q.composer===p.composer?-1:0)]).sort((a,b)=>b[1]-a[1]).slice(0,n).map(x=>x[0])}
const API={QUESTIONS,rank,nextQuestion,fitsOf,bits,kin,sounding,words,ear}
if(typeof module!=='undefined')module.exports=API;else globalThis.ENGINE=API
