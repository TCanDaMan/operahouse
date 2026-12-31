// Study mode sound: plays any bars of the note file, any lines, at any speed.
// Notes (data/*.json) know nothing about sounds; VOICES below maps lines to
// instruments, so better recordings can replace the samples later.
import { Orchestra } from './vendor/index.js';

// line -> instrument, stereo place (audience view), level
export const VOICES = {
  fl1: ['flute', -.15, .55], fl2: ['flute', -.1, .5], fl3: ['flute', -.05, .5],
  ob1: ['oboe', .1, .5], ob2: ['oboe', .15, .45], ob3: ['oboe', .2, .45], eh: ['oboe', .25, .55], // English horn: oboe stands in
  cl1: ['clarinet', -.2, .6], cl2: ['clarinet', -.15, .55], cl3: ['clarinet', -.1, .55],
  bn1: ['bassoon', .15, .55], bn2: ['bassoon', .2, .5], bn3: ['bassoon', .25, .5], cbn: ['bassoon', .3, .55],
  hn1: ['horn', -.45, 1.05], hn2: ['horn', -.4, .98], hn3: ['horn', -.35, 1.05], hn4: ['horn', -.3, .98], // 5 dB over where they were
  tp1: ['trumpet', .3, .55], tp2: ['trumpet', .35, .45], tp3: ['trumpet', .4, .45],
  tb1: ['trombone', .4, .5], tb2: ['trombone', .45, .5], tb3: ['trombone', .5, .55], tu: ['tuba', .55, .6],
  timp: ['timpani', 0, .6],
  vn1: ['violins', -.6, .76], vn2: ['violins', -.3, .68], va: ['violas', .2, .72], vc: ['celli', .45, .76], cb: ['basses', .65, .72], // 2 dB under where they were
};
const SPECIAL = { tr: { timpani: 'timpaniRoll' }, pizz: { celli: 'celliPizz', basses: 'celliPizz', violins: 'violinsPizz' } };
const loud = d => .28 + .64 * d; // marked level (0..1) to sampler velocity
// Horns carry over the strings, also at the same marking (Tyler, 2026-12-31): on top of the level above, dB added to a soft horn,
// and taken from a string player who has the very same notes as a horn.
const HORN = [[.36, 1], [.76, 0]], UNISON = -1.5;
const lift = d => { let k = 0; while (k < HORN.length - 2 && d > HORN[k + 1][0]) k++; const [a, b] = HORN[k], [c, e] = HORN[k + 1]; return b + (e - b) * Math.max(0, Math.min(1, (d - a) / (c - a))); };
const isHorn = l => /^hn\d/.test(l), isString = l => /^(vn|va|vc|cb)/.test(l);

export class StudySound {
  /** data: the parsed note file. base: folder of the samples. ctx: only for offline rendering. */
  constructor(data, base = 'samples/', ctx) {
    this.data = data; this.ctx = ctx || new AudioContext({ latencyHint: 'playback' });
    this.orch = new Orchestra(this.ctx, { baseUrl: base, limiter: true, maxVoices: 64, reverbSeconds: 2.9 });
    this.sound = 'orchestra'; this.speed = 1; this.on = new Set(data.lines.map(l => l.id));
    this.onPosition = null; this.onEnd = null; this.playing = false; this.voices = [];
    // beat <-> second at full speed, one tempo per bar
    let s = 0; this.bars = data.bars.map(b => { const o = { ...b, n: b.bar, sec: s, spb: 60 / b.quarterBpm }; s += b.time[0] * o.spb; return o; });
    this.endBeat = this.bars.at(-1).start + this.bars.at(-1).time[0]; this.endSec = s;
    this.notes = data.lines.flatMap(l => l.notes.filter(n => !n.tied).map(n => {
      const t = this.bars[n.bar - 1].start + n.beat, e = Math.min(t + n.sounds, this.endBeat);
      return { line: l.id, midi: n.midi, t, a: this.sec(t), z: this.sec(e), v: n.dyn, w: n.dynEnd ?? n.dyn, marks: n.marks || [] };
    })).sort((x, y) => x.a - y.a);
  }
  bar(beat) { let i = this.bars.length - 1; while (i && this.bars[i].start > beat + 1e-6) i--; return this.bars[i]; }
  sec(beat) { const b = this.bar(beat); return b.sec + (beat - b.start) * b.spb; }
  at(sec) { let i = this.bars.length - 1; while (i && this.bars[i].sec > sec + 1e-6) i--; const b = this.bars[i]; return { bar: b.n, beat: (sec - b.sec) / b.spb }; }

  load(onProgress) {
    const need = this.sound === 'piano' ? ['piano'] : [...new Set(Object.values(VOICES).map(v => v[0])), 'timpaniRoll', 'celliPizz', 'violinsPizz'];
    return this.orch.load(need, { onProgress });
  }
  bus(line, trem) {
    this.buses ??= {}; const k = line + (trem ? '~' : '');
    if (this.buses[k]) return this.buses[k];
    const v = VOICES[line], b = this.orch.bus({ gain: 1.6 * v[2] * this.level(line), reverb: .34, pan: v[1] }); let input = b.input;
    if (trem) { // bowed tremolo: a fast, slightly uneven flutter in level
      const g = this.ctx.createGain(); g.gain.value = .55; g.connect(b.input); input = g;
      for (const [f, d] of [[11.3 + Math.random(), .17], [7.1 + Math.random(), .06]]) { const o = this.ctx.createOscillator(), a = this.ctx.createGain(); o.frequency.value = f; a.gain.value = d; o.connect(a).connect(g.gain); o.start(); }
    }
    return this.buses[k] = { b, input, line };
  }
  level(line) { return this.on.has(line) ? 1 : 0; }
  /** Which lines are heard. Takes effect at once, also while playing. */
  setLines(ids) {
    this.on = new Set(ids);
    for (const x of Object.values(this.buses || {})) x.b.fade(1.6 * VOICES[x.line][2] * this.level(x.line), .06);
    if (this.sound === 'piano' && this.playing) this.replan();
  }
  setSpeed(v) { const p = this.playing && this.pos(); this.speed = v; if (this.playing) this.replan(p); }
  async setSound(s, onProgress) { if (s === this.sound) return; const was = this.playing, p = was && this.pos(); if (was) this.halt(); this.sound = s; await this.load(onProgress); if (was) { this.playing = true; this.replan(p); } }

  /** play(1, 6, { loop, lines, speed, from }) : from = { bar, beat } starts inside the passage. */
  async play(fromBar, toBar, o = {}) {
    this.halt();
    if (o.speed) this.speed = o.speed; if (o.lines) this.setLines(o.lines); this.loop = !!o.loop;
    const a = this.bars[fromBar - 1], z = this.bars[toBar - 1]; this.A = a.sec; this.Z = z.sec + z.time[0] * z.spb;
    this.ctx.resume(); await this.load(o.onProgress); this.playing = true;
    let p = o.from ? this.bars[o.from.bar - 1].sec + o.from.beat * this.bars[o.from.bar - 1].spb : this.A;
    this.replan(p >= this.A && p < this.Z ? p : this.A); this.frame();
  }
  stop() { const p = this.playing ? this.at(this.pos()) : null; this.halt(); return p; }
  halt() { this.playing = false; clearTimeout(this.timer); cancelAnimationFrame(this.raf); this.hush(); }
  hush(when = this.ctx.currentTime) { for (const v of this.voices) if (v.endTime > when) v.stop(when, .09); this.voices = []; }

  // Played seconds run on from the anchor; a loop simply starts a new pass.
  pos() { const u = this.u0 + (this.ctx.currentTime - this.t0) * this.speed; const L = this.Z - this.A; return u < this.A ? this.A : this.loop ? this.A + (u - this.A) % L : Math.min(u, this.Z); }
  replan(p = this.pos()) {
    clearTimeout(this.timer); this.hush(); this.u0 = p; this.t0 = this.ctx.currentTime + .08; this.pass = 0; this.struck = new Map();
    this.i = this.notes.findIndex(n => n.a >= p - 1e-6); if (this.i < 0) this.i = this.notes.length;
    for (const n of this.notes) { if (n.a >= p - 1e-6) break; if (n.z > p + .05) this.sing(n, p, 0); }
    this.tick();
  }
  when(sec, pass) { return this.t0 + (sec + pass * (this.Z - this.A) - this.u0) / this.speed; }
  tick() {
    if (!this.playing) return;
    const ahead = this.ctx.currentTime + (document.hidden ? 1.8 : .5);
    for (let guard = 0; guard < 4000; guard++) {
      const n = this.notes[this.i];
      if (!n || n.a >= this.Z - 1e-6) {
        if (!this.loop) break;
        if (this.when(this.A, this.pass + 1) > ahead) break;
        this.pass++; this.i = this.notes.findIndex(x => x.a >= this.A - 1e-6);
        for (const x of this.notes) { if (x.a >= this.A - 1e-6) break; if (x.z > this.A + .05) this.sing(x, this.A, this.pass); }
        continue;
      }
      if (this.when(n.a, this.pass) > ahead) break;
      this.sing(n, n.a, this.pass); this.i++;
    }
    const now = this.ctx.currentTime; this.voices = this.voices.filter(v => v.endTime > now);
    if (!this.loop && now > this.when(this.Z, 0) + .1) { this.halt(); this.onEnd?.(); return; }
    this.timer = setTimeout(() => this.tick(), 90);
  }
  sing(n, start, pass) {
    const cut = Math.min(n.z, this.Z), at = this.when(start, pass), len = (cut - start) / this.speed; if (len <= 0.01) return;
    const f = (start - n.a) / (n.z - n.a || 1), v = loud(n.v + (n.w - n.v) * f), w = loud(n.w); let instrument, out, midi = n.midi;
    if (this.sound === 'piano') {
      if (!this.on.has(n.line)) return; // one hammer per key, however many players share the note
      const k = midi + '@' + at.toFixed(3); if (this.struck.has(k)) return; this.struck.set(k, 1); if (this.struck.size > 4000) this.struck.clear();
      this.keys ??= this.orch.bus({ gain: 1, reverb: .16 });
      const x = this.orch.note({ instrument: 'piano', midi, at, duration: len, velocity: v * .8, pan: Math.max(-.35, Math.min(.35, (midi - 62) / 70)), out: this.keys }); if (x) this.voices.push(x); return;
    }
    instrument = VOICES[n.line][0]; const trem = n.marks.includes('trem');
    for (const m of n.marks) instrument = SPECIAL[m]?.[instrument] || instrument;
    out = this.bus(n.line, trem); const db = isHorn(n.line) ? null : isString(n.line) && this.withHorn(n) ? UNISON : 0;
    const at2 = (x, d) => x * 10 ** ((db ?? lift(d)) / 40); // a sampler velocity counts twice in dB
    const x = this.orch.note({ instrument, midi, at, duration: Math.max(.09, len), velocity: at2(Math.min(1, v + (n.marks.includes('^') ? .06 : 0)), n.v + (n.w - n.v) * f), velocityEnd: at2(w, n.w), out: out.input }); if (x) this.voices.push(x);
  }
  /** Does a horn that is heard play the same pitch for most of this note? */
  withHorn(n) {
    for (let i = Math.max(0, this.i - 200), m; (m = this.notes[i]) && m.a < n.z; i++) if (m.midi === n.midi && isHorn(m.line) && this.level(m.line) && Math.min(m.z, n.z) - Math.max(m.a, n.a) > (n.z - n.a) / 2) return true;
    return false;
  }
  frame() { if (!this.playing) return; const p = this.pos(); this.onPosition?.({ ...this.at(p), sec: p }); this.raf = requestAnimationFrame(() => this.frame()); }
}

/** Renders bars to an AudioBuffer, faster than real time. */
export async function render(data, base, fromBar, toBar, o = {}) {
  const probe = new StudySound(data, base, new OfflineAudioContext(2, 1, 44100)); const a = probe.bars[fromBar - 1], z = probe.bars[toBar - 1];
  const speed = o.speed || 1, A = a.sec, Z = z.sec + z.time[0] * z.spb, ctx = new OfflineAudioContext(2, Math.ceil(((Z - A) / speed + 3) * 44100), 44100);
  const s = new StudySound(data, base, ctx); s.sound = o.sound || 'orchestra'; s.speed = speed; if (o.lines) s.on = new Set(o.lines);
  await s.load(); s.orch.maxVoices = Infinity; s.A = A; s.Z = Z; s.u0 = A; s.t0 = .1; s.struck = new Map();
  for (const n of s.notes) { if (n.a < A - 1e-6) { if (n.z > A + .05) s.sing(n, A, 0); } else if (n.a < Z - 1e-6) s.sing(n, n.a, 0); }
  return ctx.startRendering();
}
