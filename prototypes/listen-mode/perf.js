// Three made-up performances of bars 1 to 6. warp maps a beat to seconds.
import {TUNE} from './score.js';
const curve=f=>{const a=[0];for(let i=0;i<24*48;i++)a.push(a[i]+60/f(i/48)/48);return b=>{const x=Math.min(b*48,a.length-1),i=Math.floor(x);return a[i]+(a[i+1]===undefined?0:(x-i)*(a[i+1]-a[i]))}};
const s=Math.sin;
export const PERF={
 broad:{lead:2.2,warp:curve(b=>34+5*s(b*.7)-(b>12&&b<13?9:0)-(b>19?7:0)),inst:['violins','celli','clarinet','bassoon']},
 moving:{lead:1.1,warp:curve(b=>56+7*s(b*.55+1)+(b>12&&b<15?6:0)-(b>20?10:0)),inst:['violins','celli','clarinet','bassoon']},
 disc:{lead:3.4,warp:curve(b=>46+6*s(b*.9+2)-(b>7&&b<9?10:0)),inst:['violins','clarinet','bassoon','oboe']}};
export async function render(Orchestra,name,sr=44100){const p=PERF[name],o=new Orchestra(new OfflineAudioContext(1,1,sr),{baseUrl:new URL('samples/',import.meta.url).href});await o.load([...p.inst,'violas','trombone']);
 const at=b=>p.lead+p.warp(b),parts=p.inst.map((instrument,i)=>({instrument,gain:instrument==='violins'?1:.7,notes:TUNE.map(([t,d,m])=>[at(t),m,at(t+d)-at(t)+.08,.3+.35*s(Math.PI*Math.min(1,t/17))])}));
 // what follows in the opera: a soft A-flat haze, so the end is not just silence
 const e=at(22),h=[];for(let i=0;i<28;i++)h.push([e+.4+i*.25,[56,60,63,68,72,75,80][i%7],.6,.25]);parts.push({instrument:'violas',notes:h},{instrument:'trombone',notes:[[e+.3,51,7,.2],[e+.3,56,7,.2],[e+.3,60,7,.2]]});
 return {buf:await o.render({bpm:60,parts,lengthBeats:e+8},{tail:1,sampleRate:sr}),onsets:TUNE.map(n=>at(n[0]))}}
