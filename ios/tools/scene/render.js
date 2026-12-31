// Runs in the page that render.cjs opens: the web player's sampled instruments, rendered instead of played.
import * as m from './sound/sound.js'
import { Orchestra } from './sound/vendor/index.js'
const S = m.StudySound.prototype
// One stretch: the notes that begin in it, with their whole tails. The stretches are added up afterwards, so there is no limiter here.
window.render = async (job, ids, piano) => {
  Object.assign(m.VOICES, job.voices)
  const notes = job.notes, rate = 48000
  const ctx = new OfflineAudioContext(2, Math.ceil(job.length * rate), rate)
  const s = new m.StudySound({ bars: [{ bar: 1, time: [1e6, 4], start: 0, quarterBpm: 60 }], lines: ids.map(id => ({ id, notes: [] })) }, 'sound/samples/', ctx)
  s.orch = new Orchestra(ctx, { baseUrl: 'sound/samples/', limiter: false, reverbSeconds: 2.9 })
  s.sound = piano ? 'piano' : 'orchestra'
  await s.orch.load(piano ? ['piano'] : job.need); s.orch.maxVoices = Infinity
  Object.assign(s, { A: 0, Z: job.length, u0: 0, t0: 0, struck: new Map, notes, i: 0 })
  notes.forEach((n, i) => {
    s.i = i
    if (piano || !n.marks.includes('fp')) return S.sing.call(s, n, n.a, 0)
    // fp: struck hard, soft at once (as in act.js)
    const g = ctx.createGain(), at = n.a + .12; g.gain.setValueAtTime(1, at); g.gain.setTargetAtTime(.5, at, .12)
    S.sing.call(Object.create(s, { bus: { value: (...b) => (g.connect(s.bus(...b).input), { input: g }) } }), { ...n, v: .74, w: .74 }, n.a, 0)
  })
  const b = await ctx.startRendering(), L = b.getChannelData(0), R = b.getChannelData(1), out = new Float32Array(L.length * 2)
  for (let i = 0; i < L.length; i++) { out[2 * i] = L[i]; out[2 * i + 1] = R[i] }
  await fetch('/save', { method: 'POST', body: out.buffer })
  return b.length / rate
}
window.ready = true
