// The sound of a scene that has no recording yet: the web player's sampled instruments, written to files, all players together and each one alone.
//   node render.cjs ACT_DIR SITE_DIR OUT_DIR CUT_BAR LAST_BAR [ids...]
// ACT_DIR: what acts/build_act.py wrote (act1.js, act1-0.json ...). SITE_DIR: what merged/build_site.py wrote, with the harp of surface/samples in its manifest.
// The prelude's recording hands over at CUT_BAR (its concert ending begins there). The files start one bar earlier, in step with the recording, so that the two can cross.
const fs = require('fs'), path = require('path'), http = require('http'), { spawnSync } = require('child_process'), { chromium } = require('playwright')
const [act, site, out, a_, z_, ...only] = process.argv.slice(2), cutBar = +a_, first = cutBar - 1, last = +z_
const root = path.resolve(__dirname, '../../..'), name = path.basename(act)
const A = new Function(fs.readFileSync(`${act}/${name}.js`, 'utf8') + `;return ${name.toUpperCase()}`)(), B = A.bars, size = i => B[i][0] * 4 / B[i][1]
const pieces = A.pieces.map(([a, z], i) => [a, z, i]).filter(p => p[0] <= last && p[1] >= first).map(p => JSON.parse(fs.readFileSync(`${act}/${name}-${p[2]}.json`)))
const sings = new Set(A.groups.filter(g => !['piano', 'bells'].includes(g[0])).flatMap(g => g[3].split(' ')))

// seconds from the start of the files: the recording's own clock up to CUT_BAR, our speeds from there on
const js = fs.readFileSync(root + '/prototypes/design/surface/tape-data.js', 'utf8'), clock = new Function(js + ';return PRELUDE_CLOCK')(), cut = B[cutBar - 1][4]
const tape = q => { const i = Math.max(1, clock.findIndex(c => c[0] >= q)), [a, b] = [clock[i - 1], clock[i]]; return a[1] + (b[1] - a[1]) * (q - a[0]) / (b[0] - a[0]) }, zero = tape(B[first - 1][4])
const sec = []; let s = tape(cut) - zero; for (let i = cutBar - 1; i < last; i++) { sec[i] = s; s += size(i) * 60 / B[i][3] } const end = s, stopAt = B[last - 1][4] + size(last - 1)
const time = q => { if (q < cut - 1e-6) return tape(q) - zero; if (q >= stopAt - 1e-9) return end; let i = last - 1; while (i > cutBar - 1 && B[i][4] > q + 1e-6) i--; return sec[i] + (q - B[i][4]) * 60 / B[i][3] }

// notes by line: [bar, beat, length, pitch, step, flags, sounds, loudness, loudness at its end]
const lines = {}; for (const P of pieces) for (const id in P.lines) for (const n of P.lines[id].n) if (P.a - 1 + n[0] >= first) (lines[id] ??= []).push({ bar: P.a - 1 + n[0], beat: n[1], len: n[2], midi: n[3], f: n[5], sounds: n[6], v: n[7], w: n[8] ?? n[7], at: B[P.a + n[0] - 2][4] + n[1] })
// a note held over into CUT_BAR is written out again there
for (const l of Object.values(lines)) for (const n of l) if (n.at < cut - 1e-6 && n.at + n.sounds > cut && l.some(m => m.midi === n.midi && Math.abs(m.at - cut) < 1e-6 && !(m.f & 2))) n.sounds = cut - n.at
// the piano part, as struck() in full.js: tremolos struck note by note, one hammer for a key both hands share, everything else held by the pedal until the bass moves
const struck = id => {
  const R = lines.pianoR, L = lines.pianoL, keys = new Map, left = new Set(L), at = n => keys.get(n.at) || []
  for (const h of [L, R]) for (const n of h) (keys.get(n.at) || keys.set(n.at, []).get(n.at)).push(n)
  const bass = [...new Set([...B.map(b => b[4]), ...L.filter(n => n.f & 256 && n.len >= .25).map(n => n.at)])].sort((a, b) => a - b), next = t => bass.find(b => b > t) ?? stopAt, o = []
  for (const n of lines[id]) {
    if (id === 'pianoR' && n.sounds && at(n).some(m => left.has(m) && m.sounds && m.midi === n.midi)) continue
    const add = (t, d) => o.push({ ...n, at: n.at + t, sounds: d, f: 0 })
    if (n.f & 3072 || n.f & 8 && at(n).some(m => m.f & 1024)) { const u = B[n.bar - 1][3] > 90 ? .25 : .125, two = !(n.f & 2048); for (let t = n.f & 1024 ? u : 0; t < n.len - .01; t += two ? 2 * u : u) add(t, two ? u * 2 : u); continue }
    if (n.f & 8) { const pair = at(n).filter(m => m.f & 8), k = pair.indexOf(n), u = .125 * pair.length; for (let t = k * .125; t < n.len - .01; t += u) add(t, .25); continue }
    o.push(n.sounds ? { ...n, sounds: Math.max(n.sounds, next(n.at + .01) - n.at) } : n)
  }
  return o
}
const MARK = [[4, '^'], [8, 'trem'], [16, 'tr'], [32, 'pizz'], [4096, 'fp']]
const played = (id, l) => l.filter(n => !(n.f & 2) && n.sounds > 0).map(n => ({ line: id, midi: n.midi, t: n.at, a: time(n.at), z: time(Math.min(stopAt, n.at + n.sounds)), v: n.v, w: n.w, marks: MARK.filter(m => n.f & m[0]).map(m => m[1]) }))
const notes = Object.keys(lines).flatMap(id => played(id, /^piano/.test(id) ? struck(id) : lines[id])).sort((x, y) => x.a - y.a)

// who plays what stands in actPiece() of surface.js: cellos for the low voices, violas for the tenors, a clarinet for the women
const women = /^(kun|kn[12])$/, at = { gur: 0, kun: .2, amf: -.15 }
const voices = { pianoR: ['piano', .1, .2], pianoL: ['piano', -.1, .2], bcl: ['clarinet', -.05, .6], tb4: ['trombone', .4, .55], hp: ['harp', -.45, .7] }
for (const id of sings) voices[id] = [women.test(id) ? 'clarinet' : 'celli', at[id] ?? (id.length * 7 + id.charCodeAt(id.length - 1)) % 9 / 12 - .33, 1.15]
const need = ['violins', 'violas', 'celli', 'basses', 'violinsPizz', 'celliPizz', 'flute', 'oboe', 'clarinet', 'bassoon', 'horn', 'trumpet', 'trombone', 'tuba', 'timpani', 'timpaniRoll', 'harp']
const orchestra = Object.keys(lines).filter(id => !/^piano/.test(id)), RATE = 48000

const jobs = [['orchestra', orchestra, false], ['piano', ['pianoR', 'pianoL', ...sings].filter(id => lines[id]), true], ...orchestra.map(id => ['lines/' + id, [id], false])].filter(j => !only.length || only.includes(j[0].replace('lines/', '')))
let save; const types = { '.js': 'text/javascript', '.json': 'application/json', '.html': 'text/html' }
const server = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0])
  if (u === '/save') { const c = []; q.on('data', d => c.push(d)).on('end', () => { save(Buffer.from(new Uint8Array(Buffer.concat(c)).buffer)); r.end() }); return }
  if (u === '/') { r.setHeader('content-type', 'text/html'); return r.end('<!doctype html><script type="module" src="/render.js"></script>') }
  const f = u === '/render.js' ? path.join(__dirname, 'render.js') : path.join(site, path.normalize(u)); if (!fs.existsSync(f)) { r.statusCode = 404; return r.end() }
  r.setHeader('content-type', types[path.extname(f)] || 'application/octet-stream'); fs.createReadStream(f).pipe(r)
}).listen(0, '127.0.0.1', async () => {
  fs.mkdirSync(out + '/lines', { recursive: true })
  const browser = await chromium.launch(); console.log(notes.length, 'notes,', end.toFixed(1), 's')
  for (const [file, ids, piano] of jobs) {
    const page = await browser.newPage(), t = Date.now(); page.on('console', m => console.log(m.text())); page.on('pageerror', e => { console.error(e); process.exit(1) })
    await page.goto(`http://127.0.0.1:${server.address().port}/`); await page.waitForFunction('window.ready')
    const mine = notes.filter(n => ids.includes(n.line)), sum = new Float32Array(Math.ceil((end + 5) * RATE) * 2)
    for (let from = 0; from < end; from += 40) {
      const some = mine.filter(n => n.a >= from && n.a < from + 40).map(n => ({ ...n, a: n.a - from, z: n.z - from })); if (!some.length) continue
      const pcm = new Promise(r => save = r); await page.evaluate(([j, i, p]) => render(j, i, p), [{ voices, need, notes: some, length: Math.max(...some.map(n => n.z)) + 4 }, ids, piano])
      const b = await pcm, f = new Float32Array(b.buffer, b.byteOffset, b.length >> 2), o = Math.round(from * RATE) * 2
      for (let i = 0; i < f.length && o + i < sum.length; i++) sum[o + i] += f[i]
    }
    await page.close()
    const e = spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'f32le', '-ar', RATE, '-ac', '2', '-i', '-', '-af', 'alimiter=limit=-1dB:level=0:attack=3:release=80', '-c:a', 'flac', '-sample_fmt', 's16', `${out}/${file}.flac`], { input: Buffer.from(sum.buffer), stdio: ['pipe', 'inherit', 'inherit'], maxBuffer: 1 << 30 })
    if (e.status) process.exit(1); console.log(file, ((Date.now() - t) / 1000).toFixed(0) + ' s')
  }
  await browser.close(); server.close()
})
