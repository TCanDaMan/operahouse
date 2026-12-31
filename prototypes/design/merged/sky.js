/* How far a line's engraving reaches above and below its staff, bar by bar, in half staff spaces: notes alone, and with its marks (words above the staff, loudness and swells below).
   The viewer keeps staves far enough apart with it, and leaves out a mark that would land on a neighbour. Runs in the page and, for the acts, ahead of time (surface/acts/reach.cjs). */
const Sky={
 LOUD:k=>/^E52/.test(k),
 make:n=>({u0:new Uint8Array(n),u1:new Uint8Array(n),d0:new Uint8Array(n),d1:new Uint8Array(n)}),
 /** E: the engraving of one line; x: where each bar begins; off: added to every x of E; glyphs: names by number */
 add(o,E,x,glyphs,off=0){
  const n=o.u0.length,bar=v=>{let a=0,b=n-1;while(a<b){const m=a+b+1>>1;x[m]<=v?a=m:b=m-1}return a}
  const put=(x0,x1,y0,y1,mark)=>{const u=Math.min(60,Math.ceil(-y0/20)),d=Math.min(60,Math.ceil((y1-160)/20));for(let b=bar(x0+off),z=bar(x1+off);b<=z;b++){if(u>0){if(u>o.u1[b])o.u1[b]=u;if(!mark&&u>o.u0[b])o.u0[b]=u}if(d>0){if(d>o.d1[b])o.d1[b]=d;if(!mark&&d>o.d0[b])o.d0[b]=d}}}
  E.h?.forEach(v=>v&&put(v[1],v[1],v[2]-20,v[2]+20));E.l?.forEach(v=>put(Math.min(v[0],v[2]),Math.min(v[0],v[2]),Math.min(v[1],v[3]),Math.max(v[1],v[3])))
  E.g?.forEach(v=>{const k=glyphs[v[0]][0],m=Sky.LOUD(k);if(/^E0[56]/.test(k))return;put(v[1],v[1]+(m?50:0),v[2]-(m?40:22),v[2]+(m?12:22),m)})
  for(const v of E.b||[]){let a=1e9,z=-1e9,p=1e9,q=-1e9;for(let i=0;i<v.length;i+=2){a=Math.min(a,v[i]);z=Math.max(z,v[i]);p=Math.min(p,v[i+1]);q=Math.max(q,v[i+1])}put(a,z,p,q)}
  for(const v of E.s||[]){const y=[v[1],...[3,5].map(i=>v[1]+.75*(v[i]-v[1])),v[7]].filter(q=>q!==undefined);put(Math.min(v[0],v[6]??v[0]),Math.max(v[0],v[6]??v[0]),Math.min(...y),Math.max(...y))}
  for(const v of E.p||[]){let a=1e9,z=-1e9,p=1e9,q=-1e9;for(let i=0;i<v.length;i+=2){a=Math.min(a,v[i]);z=Math.max(z,v[i]);p=Math.min(p,v[i+1]);q=Math.max(q,v[i+1])}put(a,z,p,q,1)}
  E.d?.forEach(v=>put(v[0],v[0],v[1]-9,v[1]+9));E.t?.forEach(v=>put(v[0],v[0]+v[2].length*34,v[1]-62,v[1]+16,1));return o
 },
 // as short text, only where there is something: [first bar, characters, ...]
 pack(o){const n=o.u0.length,out=[];let run='',a=0,gap=0;const f=v=>String.fromCharCode(48+v);for(let b=0;b<=n;b++){const s=b<n&&(o.u1[b]||o.d1[b])?f(o.u0[b])+f(o.u1[b])+f(o.d0[b])+f(o.d1[b]):'';if(s){if(!run)a=b;else run+='0000'.repeat(gap);gap=0;run+=s}else if(run&&(++gap>5||b===n)){out.push(a,run);run='';gap=0}}return out},
 open(p,n){const o=Sky.make(n);for(let i=0;i<p.length;i+=2)for(let j=0;j<p[i+1].length;j+=4){const b=p[i]+j/4,c=k=>p[i+1].charCodeAt(j+k)-48;o.u0[b]=c(0);o.u1[b]=c(1);o.d0[b]=c(2);o.d1[b]=c(3)}return o}
}
if(typeof module!=='undefined')module.exports=Sky
