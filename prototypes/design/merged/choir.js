/* A stand-in choir: a few saw-like voices per note, shaped by the vowel being sung. No recordings, so no words, only vowels.
   Choir.sing(ctx, out, {midi, at, dur, vowel, from, fresh, last, level, kind}) returns {endTime, stop} like the sampler's notes. */
const Choir=(()=>{
const F={e:[430,2250,3000],'@':[540,1600,2700],I:[440,2100,2900],a:[820,1250,2800],u:[340,760,2600],U:[450,950,2650],i:[310,2500,3200],E:[600,1950,2850],o:[400,760,2500],O:[580,950,2600],y:[310,1720,2250]}
const waves=new WeakMap(),wave=ctx=>{let w=waves.get(ctx);if(!w){const N=40,re=new Float32Array(N),im=new Float32Array(N);for(let h=1;h<N;h++)im[h]=h**-.95;w=ctx.createPeriodicWave(re,im);waves.set(ctx,w)}return w}
const hz=m=>440*2**((m-69)/12)
function sing(ctx,out,{midi,at,dur,vowel='a',from=null,fresh=true,last=true,level=.4,kind='women'}){
 const size={men:.88,women:1,boys:1.1,solo:.85,bass:.85}[kind],one=kind==='solo',v0=F[vowel[0]].map(f=>f*size),v1=F[vowel.at(-1)].map(f=>f*size),rel=last?.34:.09,end=at+dur+rel,env=ctx.createGain(),mix=ctx.createGain(),osc=[]
 // a new syllable starts from almost nothing; a new note on the same syllable just carries on
 const g=env.gain,top=.2+.8*level,atk=Math.min(fresh?.14:.07,dur*.5);g.setValueAtTime(0,at);g.linearRampToValueAtTime(top*.86,at+atk);g.linearRampToValueAtTime(top,at+Math.max(atk+.01,dur*.5));g.linearRampToValueAtTime(top*(last?.8:.9),at+Math.max(atk+.02,dur*.98));g.linearRampToValueAtTime(0,end)
 for(let c=0;c<3;c++){const b=ctx.createBiquadFilter(),k=ctx.createGain();b.type='bandpass';b.frequency.setValueAtTime(v0[c],at);b.Q.value=v0[c]/[95,130,190][c]*.8;k.gain.value=[1,.55,.34][c]
  if(vowel.length>1){const t=at+Math.max(dur*.4,dur-.34);b.frequency.setValueAtTime(v0[c],t);b.frequency.linearRampToValueAtTime(v1[c],at+dur)}
  mix.connect(b).connect(k).connect(env)}
 const low=ctx.createBiquadFilter(),lg=ctx.createGain();low.type='lowpass';low.frequency.value=900;lg.gain.value=.1;mix.connect(low).connect(lg).connect(env);env.connect(out)
 for(let i=0;i<(one?1:6);i++){const o=ctx.createOscillator(),k=ctx.createGain(),vib=ctx.createOscillator(),d=ctx.createGain(),t=at+Math.random()*.03;o.setPeriodicWave(wave(ctx));k.gain.value=one?.5:.16
  if(from){o.frequency.setValueAtTime(hz(from),at);o.frequency.exponentialRampToValueAtTime(hz(midi),at+.09)}else o.frequency.value=hz(midi)
  o.detune.value=one?0:(Math.random()-.5)*20;vib.frequency.value=4.8+Math.random();d.gain.setValueAtTime(3,at);d.gain.linearRampToValueAtTime(one?26:8+Math.random()*9,at+.5);vib.connect(d).connect(o.detune);o.connect(k).connect(mix);o.start(t);vib.start(at);o.stop(end+.05);vib.stop(end+.05);osc.push(o,vib)}
 const x={endTime:end,stop(when=ctx.currentTime,r=.09){g.cancelScheduledValues(when);g.setTargetAtTime(0,when,r/3);osc.forEach(o=>{try{o.stop(when+r*2)}catch{}});x.endTime=when+r*2}}
 osc[0].onended=()=>env.disconnect();return x
}
return{sing}
})()
