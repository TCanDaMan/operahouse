/* node prototypes/finder/test.cjs : simulated people with patchy, partly wrong memories. Prints how often the piece is found. */
const fs=require('fs'),path=require('path'),E=require('./engine.js'),P=JSON.parse(fs.readFileSync(path.join(__dirname,'pieces.json')))
let s=7;const R=()=>((s=Math.imul(s,1664525)+1013904223>>>0)/4294967296)
const place=(ev,p)=>{const r=E.rank(P,ev),v=r[P.indexOf(p)];return r.filter(x=>x>v).length+1}
function play(p,wrong,unsure,n){const ev=[];for(let i=0;i<n;i++){const q=E.nextQuestion(P,ev);if(!q)break;const Q=E.QUESTIONS[q.q];let a
  if(R()<unsure)a='?';else if(R()<wrong)a=q.opts[Math.floor(R()*q.opts.length)][0];else{const w=q.opts.map(o=>Q.fit(p,o[0])**2),none=q.more?.15:0,t=w.reduce((x,y)=>x+y,none);let x=R()*t;a='other';for(let j=0;j<w.length;j++){x-=w[j];if(x<=0){a=q.opts[j][0];break}}if(a==='other'&&!q.more)a=q.opts.at(-1)[0]}
  ev.push({k:'q',q:q.q,a,seen:q.opts.map(o=>o[0])})}return ev}
const table=(name,f)=>{const r=P.flatMap(p=>[0,1].map(()=>f(p))).filter(Boolean),c=n=>Math.round(100*r.filter(x=>x<=n).length/r.length)+'%';console.log(name.padEnd(52),'first',c(1),' top 3',c(3),' top 10',c(10))}
table('6 answers, all honest',p=>place(play(p,0,0,6),p))
table('10 answers, all honest',p=>place(play(p,0,0,10),p))
table('10 questions, 1 in 4 unsure, 1 in 6 wrong',p=>place(play(p,.17,.25,10),p))
const T=P.filter(p=>p.tune),tt=(name,f)=>{const r=T.flatMap(p=>[0,1,2].map(()=>f(p))),c=n=>Math.round(100*r.filter(x=>x<=n).length/r.length)+'%';console.log(name.padEnd(52),'first',c(1),' top 3',c(3),' top 10',c(10),' of',P.length)}
const G=()=>(R()+R()+R()+R()-2)*1.7
const gaps=(p,sd)=>{const o=E.sounding(p).on.slice(0,14),v=.75+R()*.6;return o.slice(1).map((x,i)=>Math.max(.05,(x[0]-o[i][0])*60/p.tune.bpm*v+G()*sd))}
tt('tapping, 40 ms unsteady, any speed',p=>place([{k:'tap',gaps:gaps(p,.04)}],p))
tt('tapping, 80 ms unsteady',p=>place([{k:'tap',gaps:gaps(p,.08)}],p))
const line=(p,sd)=>{const{on,len}=E.sounding(p),L=len*(.6+.4*R());let l=Array.from({length:32},(_,i)=>{let m=0;for(const x of on)if(x[0]<=(i+.5)/32*L)m=x[1];return m});const r=Math.max(...l)-Math.min(...l)||1;l=l.map(v=>v+G()*sd*r);return l.map((v,i)=>(v+(l[i-1]??v)+(l[i+1]??v))/3)}
tt('drawing, rough',p=>place([{k:'draw',line:line(p,.12)}],p))
tt('keys: other key, 1 wrong note in 8',p=>place([{k:'keys',notes:E.sounding(p).on.slice(0,8).map((x,i)=>x[1]+5+(i===3?2:0))}],p))
tt('drawing + 3 honest answers',p=>place([{k:'draw',line:line(p,.12)},...play(p,0,0,3)],p))
let bad=0
for(const[t,id]of Object.entries({'ness un dorma':'puccini-turandot-nessun-dorma','vinchero':'puccini-turandot-nessun-dorma','kill the wabbit':'wagner-walkure-ride','figaro figaro figaro':'rossini-barbiere-largo','apocalypse now':'wagner-walkure-ride','shawshank redemption':'mozart-figaro-sullaria','la dona e mobilay':'verdi-rigoletto-donna','froydah':'beethoven-sym9-ode','gopher tuna':'orff-carmina','british airways':'delibes-lakme-flower','oh mio bambino caro':'puccini-schicchi-babbino','lone ranger':'rossini-tell-finale','graduation':'elgar-pomp1','der hella raka':'mozart-zauberflote-rache','groundhog day':'rachmaninoff-paganini18','bugs bunny barber':'rossini-barbiere-overture','hippos dancing':'ponchielli-gioconda-hours','platoon':'barber-adagio','da da da dum':'beethoven-sym5-1','toreador':'bizet-carmen-toreador','casta deeva':'bellini-norma-casta','hallelujah':'handel-messiah-hallelujah','peter and the wolf':'prokofiev-peter','lacrimosa':'mozart-requiem-lacrimosa','a clown who is crying':'leoncavallo-pagliacci-vesti','clair de lune':'debussy-clair','ave maria':'schubert-ave','moldow':'smetana-moldau','space odyssey sunrise':'strauss-zarathustra','jaws':'dvorak-sym9-4'})){const p=P.find(x=>x.id===id),n=place([{k:'words',text:t}],p);if(n>2){bad++;const r=E.rank(P,[{k:'words',text:t}]);console.log('WORDS',t,'-> place',n,'; first is',P[r.indexOf(Math.max(...r))].name)}}
const r=E.fitsOf(P,{k:'words',text:'xylophone quux'}).every(v=>v===null);if(!r){bad++;console.log('nonsense words matched')}
console.log(bad?bad+' word tests failed':'all word tests pass');process.exit(bad?1:0)
