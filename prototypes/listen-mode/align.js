// Lines a recording up with a score. Works on a finished file (align) or live, frame by frame (Follower).
// The score is a list of {t: beat, d: beats, m: [midi...]}. Hidden state is (place in the score, tempo),
// plus "not started" and "past the end", so silence, applause and later music do not have to match.
export const SR = 11025, N = 4096, HOP = 1102, DT = HOP / SR;
const BPMS = Array.from({ length: 17 }, (_, i) => 16 * 1.115 ** i); // 16 to 91 beats a minute
const RES = 12;       // places per beat
const K = 9;          // how strongly a frame's pitches count
const FLOOR = 0.62;   // match a frame must beat to count as "our music"

const win = Float32Array.from({ length: N }, (_, i) => 0.5 - 0.5 * Math.cos(2 * Math.PI * i / N));
const re = new Float32Array(N), im = new Float32Array(N);
const cs = Float32Array.from({ length: N / 2 }, (_, i) => Math.cos(2 * Math.PI * i / N));
const sn = Float32Array.from({ length: N / 2 }, (_, i) => Math.sin(2 * Math.PI * i / N));
function fft() {
  for (let i = 1, j = 0; i < N; i++) { let b = N >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) { let t = re[i]; re[i] = re[j]; re[j] = t; } }
  for (let s = 2; s <= N; s <<= 1) for (let h = s >> 1, st = N / s, i = 0; i < N; i += s) for (let k = 0; k < h; k++) {
    const c = cs[k * st], w = -sn[k * st], a = i + k, b = a + h, x = re[b] * c - im[b] * w, y = re[b] * w + im[b] * c;
    re[b] = re[a] - x; im[b] = im[a] - y; re[a] += x; im[a] += y;
  }
}
// One frame to 120 pitch-class bins (10 per semitone) so tuning can be corrected afterwards.
export function fine(x, at) {
  let e = 0; im.fill(0);
  for (let i = 0; i < N; i++) { const v = x[at + i] || 0; re[i] = v * win[i]; e += v * v; }
  fft();
  const out = new Float32Array(121), mag = k => Math.hypot(re[k], im[k]);
  for (let k = Math.ceil(120 * N / SR); k < 1800 * N / SR; k++) {
    const a = mag(k - 1), b = mag(k), c = mag(k + 1);
    if (b < a || b < c) continue; // spectral peaks only: ignores hiss
    const f = (k + 0.5 * (a - c) / (a - 2 * b + c || 1)) * SR / N;
    let p = (69 + 12 * Math.log2(f / 440)) % 12;
    out[Math.floor(p * 10) % 120] += Math.sqrt(b) * (f > 900 ? 0.5 : 1);
  }
  out[120] = Math.sqrt(e / N);
  return out;
}
// cents: how far the recording sits from A=440. Old discs are often well off.
export function tuning(frames) {
  let x = 0, y = 0;
  for (const f of frames) for (let i = 0; i < 120; i++) { const w = f[i] * f[120], a = 2 * Math.PI * (i % 10 + 0.5) / 10; x += w * Math.cos(a); y += w * Math.sin(a); }
  return Math.atan2(y, x) / (2 * Math.PI) * 100;
}
function chroma(f, cents) {
  const c = new Float32Array(12);
  for (let i = 0; i < 120; i++) if (f[i]) { const p = (i + 0.5) / 10 - cents / 100, n = Math.round(p), d = p - n; c[(n + 12) % 12] += f[i] * Math.exp(-(d * d) / 0.06); }
  return unit(c);
}
function unit(c) { let s = 0; for (const v of c) s += v * v; s = Math.sqrt(s) || 1; return c.map(v => v / s); }

function model(score) {
  const beats = Math.max(...score.map(n => n.t + n.d)), start = Math.min(...score.map(n => n.t)), P = Math.ceil((beats - start) * RES), tpl = [];
  for (let p = 0; p < P; p++) {
    const b = start + (p + 0.5) / RES, c = new Float32Array(12);
    for (const n of score) { // a note rings on a little after its end, as it does in a hall
      const w = b >= n.t && b < n.t + n.d ? 1 : b >= n.t + n.d && b < n.t + n.d + 0.4 ? 0.3 : 0;
      if (w) for (const m of n.m) { c[m % 12] += w; c[(m + 7) % 12] += w * 0.35; c[(m + 4) % 12] += w * 0.12; }
    }
    tpl.push(unit(c));
  }
  return { start, P, tpl };
}
const T = BPMS.length, STAY = Math.log(0.86), MOVE = Math.log(0.07);
const score1 = (tpl, ch, quiet) => { if (quiet) return -0.5; let s = 0; for (let i = 0; i < 12; i++) s += tpl[i] * ch[i]; return K * (s - FLOOR); };

export function frames(x) { const out = []; for (let a = -N / 2; a < x.length - N / 2; a += HOP) out.push(fine(x, a)); return out; }

// Whole recording at once. Returns times[beat*RES] in seconds, and how good the match is.
export function align(x, score, shifts = [0, -1, 1]) {
  const fr = frames(x), { start, P, tpl } = model(score), cents = tuning(fr), peak = Math.max(...fr.map(f => f[120]));
  let best = null;
  for (const sh of shifts) {
    const S = P * T, n = fr.length, back = new Int8Array(S * n), from = new Uint8Array(S * n), enter = new Float64Array(n);
    let v = new Float64Array(S).fill(-1e9), w = new Float64Array(S), end = { s: -1e9 }, last = null;
    for (let i = 0; i < n; i++) {
      const ch = chroma(fr[i], cents + sh * 100), quiet = fr[i][120] < peak * 0.01;
      for (let t = 0; t < T; t++) {
        const step = BPMS[t] / 60 * DT * RES, lo = Math.floor(step), fr1 = step - lo, a = Math.log(1 - fr1 + 1e-9), b = Math.log(fr1 + 1e-9);
        for (let p = 0; p < P; p++) {
          let m = -1e9, bt = 0, bs = 0;
          for (let dt = -1; dt <= 1; dt++) { const q = t + dt; if (q < 0 || q >= T) continue; const c = dt ? MOVE : STAY;
            for (let j = 0; j < 2; j++) { const o = p - lo - j; if (o < 0) continue; const s = v[q * P + o] + c + (j ? b : a); if (s > m) { m = s; bt = dt; bs = lo + j; } } }
          if (p <= lo) { const s = -6 - 0.004 * i; if (s > m) { m = s; bs = -1; } } // start here, slight preference for early
          const k = t * P + p; w[k] = m + score1(tpl[p], ch, quiet); back[i * S + k] = bs; from[i * S + k] = t + bt;
        }
        const k = t * P + P - 1; for (let z = 0; z < 3; z++) if (w[k - z] > end.s) end = { s: w[k - z], i, t, p: P - 1 - z };
      }
      [v, w] = [w, v];
    }
    if (!best || end.s > best.s) {
      const path = []; let { i, t, p } = end;
      for (; i >= 0;) { path.push([i, p]); const k = i * S + t * P + p, bs = back[k], nt = from[k]; if (bs < 0) break; p -= bs; t = nt; i--; }
      path.reverse(); let sim = 0; for (const [i, p] of path) sim += score1(tpl[p], chroma(fr[i], cents + sh * 100), false) / K + FLOOR;
      best = { s: end.s, path, shift: sh, cents, match: sim / path.length };
    }
  }
  const { path } = best, time = beat => { // seconds at a beat
    const p = (beat - start) * RES; let j = path.findIndex(q => q[1] >= p); if (j < 0) j = path.length - 1;
    if (j < 1) return path[0][0] * DT; const [i0, p0] = path[j - 1], [i1, p1] = path[j];
    return (i0 + (p1 > p0 ? (p - p0) / (p1 - p0) : 0) * (i1 - i0)) * DT;
  };
  return { ...best, time };
}

// Live. Feed it one frame (a 'fine' result) per HOP; it keeps a belief about where we are.
class One {
  constructor(score, shift) { this.shift = shift * 100; Object.assign(this, model(score)); this.cur = new Float64Array(this.P * T); this.nxt = new Float64Array(this.P * T); this.reset(); }
  reset() { this.cur.fill(0); this.out = 1; this.seen = []; this.cents = 0; this.peak = 1e-4; this.lag = N / 2 / SR; this.fit = 0; }
  push(f) {
    const { P, tpl, cur, nxt } = this;
    this.peak = Math.max(this.peak * 0.9995, f[120]); const quiet = f[120] < this.peak * 0.03;
    if (!quiet) { this.seen.push(f); if (this.seen.length > 150) this.seen.shift(); if (this.seen.length > 8) this.cents = tuning(this.seen); }
    const ch = chroma(f, this.cents + this.shift), like = tpl.map(t => Math.exp(score1(t, ch, quiet)));
    nxt.fill(0); let sum = 0, gone = 0;
    for (let t = 0; t < T; t++) {
      const step = BPMS[t] / 60 * DT * RES, lo = Math.floor(step), fr = step - lo;
      for (let dt = -1; dt <= 1; dt++) { const q = t + dt; if (q < 0 || q >= T) continue; const c = dt ? 0.07 : 0.86;
        for (let o = 0; o < P; o++) { const v = cur[q * P + o] * c; if (v < 1e-12) continue;
          for (let j = 0; j < 2; j++) { const p = o + lo + j, m = v * (j ? fr : 1 - fr); if (p < P) nxt[t * P + p] += m; else gone += m; } } }
      for (let p = 0; p < 3; p++) nxt[t * P + p] += this.out * 0.02 / T / 3;                    // it may start at the top...
      for (let p = 0; p < P; p++) nxt[t * P + p] += this.out * 0.001 / T / P;                   // ...or anywhere, if we joined late
    }
    for (let t = 0; t < T; t++) for (let p = 0; p < P; p++) sum += nxt[t * P + p] *= like[p];
    this.out = this.out * 0.979 + gone + 1e-6; const z = sum + this.out;
    this.out /= z; this.fit = (this.fit || 0) * 0.998 + Math.log(z); const pos = new Float64Array(P); let tempo = 0;
    for (let t = 0; t < T; t++) for (let p = 0; p < P; p++) { const v = nxt[t * P + p] /= z; pos[p] += v; tempo += v * BPMS[t]; }
    this.cur = nxt; this.nxt = cur;
    const inside = 1 - this.out; let c = 0, med = 0; while (med < P && (c += pos[med]) < inside / 2) med++;
    let near = 0; for (let p = Math.max(0, med - RES); p < Math.min(P, med + RES); p++) near += pos[p];
    const bpm = tempo / (inside || 1);
    return { beat: this.start + med / RES + bpm / 60 * this.lag, bpm, sure: near };              // sure: chance we are within a beat
  }
}
// Old discs can play more than half a semitone off, so three pitches are followed at once and the best-fitting one answers.
export class Follower {
  constructor(score) { this.all = [0, -1, 1].map(s => new One(score, s)); }
  reset() { this.all.forEach(o => o.reset()); }
  get peak() { return this.all[0].peak; }
  push(f) { const r = this.all.map(o => o.push(f)); let b = 0; this.all.forEach((o, i) => { if (o.fit > this.all[b].fit + (b ? 0 : 1)) b = i; }); return { ...r[b], shift: this.all[b].shift }; }
}
