// The way in: what the web page says and draws, as one data file and pictures for the app. The web page's own files are the source; nothing is written twice.
//   node export.cjs WEB_ROOT ACTS_DIR SITE_DIR
// WEB_ROOT: a checkout of the web page's branch. ACTS_DIR: its act1.js, act2.js, act3.js (made by acts/build_act.py). SITE_DIR: what merged/build_site.py wrote, for the piano.
// Writes OrchestraBuddy/Resources/Library/: library.json, the pictures, and the seven tunes on the piano (Salamander Grand by Alexander Holm, CC BY 3.0; credited in the app).
const fs = require('fs'), path = require('path'), http = require('http'), { spawnSync } = require('child_process'), { chromium } = require('playwright')
const [web, acts, site] = process.argv.slice(2), design = path.join(web, 'prototypes/design'), out = path.resolve(__dirname, '../../OrchestraBuddy/Resources/Library')
fs.mkdirSync(out, { recursive: true });
const read = f => fs.readFileSync(f, 'utf8')
const shape = read(design + '/surface/surface.js').split('\n').find(l => l.startsWith('const shape='))
const code = [read(design + '/merged/art.js'), read(design + '/merged/about.js'), read(design + '/surface/where.js'), ...[1, 2, 3].map(n => read(`${acts}/act${n}.js`)),
  `const $=id=>document.getElementById(id),still={matches:true},depths=['','',''],mem={get:()=>'',set(){}},draw_=()=>'',PLAY='',BACK='',NAME='',lead=()=>{};let depth=0,P=null
   const pieces=[ACT1,ACT2,ACT3].map(a=>({id:a.id,name:a.name,sub:a.sub,act:{scenes:a.scenes,num:i=>i+1}}))`, shape, read(design + '/surface/glossary.js'), read(design + '/surface/front.js'), read(design + '/surface/gloss.js')].join('\n;')
const server = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]); if (u === '/') { r.setHeader('content-type', 'text/html'); return r.end('<!doctype html><div id="shelf"></div>') }
  const f = path.join(site, path.normalize(u)); if (!fs.existsSync(f)) { r.statusCode = 404; return r.end() }
  r.setHeader('content-type', { '.js': 'text/javascript', '.json': 'application/json' }[path.extname(f)] || 'application/octet-stream'); fs.createReadStream(f).pipe(r)
}).listen(0, '127.0.0.1', async () => {
  const browser = await chromium.launch(), page = await browser.newPage({ deviceScaleFactor: 2 }); page.on('pageerror', e => { console.error(e); process.exit(1) })
  await page.goto(`http://127.0.0.1:${server.address().port}/`); await page.addScriptTag({ content: code })
  const data = await page.evaluate(() => {
    const act = id => id === 'prelude' ? 'act1' : id
    const spot = to => { const [k, id, bar, ls] = to.split(':'); return k === 'at' ? { act: act(id), bar: +bar, lines: ls ? ls.split(',') : [] } : { tune: id } }
    const paths = PATHS.map((name, i) => {
      const d = document.createElement('div'); d.innerHTML = VIEWS.path(i)
      return { name, parts: [...d.querySelectorAll('section')].map(s => ({ title: s.querySelector('h2').textContent, text: s.querySelector('.lead').textContent,
        rows: [...s.querySelectorAll('button')].map(b => ({ name: b.children[1].textContent, meta: b.querySelector('.range')?.textContent || '', ...spot(b.dataset.to) })),
        link: (a => a && { name: a.textContent, url: a.href })(s.querySelector('a')) || null })) }
    })
    return {
      composer: { name: 'Richard Wagner', text: (d => (d.innerHTML = VIEWS.home(), d.querySelector('.lead').textContent))(document.createElement('div')) },
      places: DRAWN.map(d => ({ short: d.k, wide: d.w, title: d.t, text: d.s, act: d.id, scenes: d.of, tunes: d.m })),
      acts: pieces.map(p => ({ id: p.id, name: p.name, scenes: p.act.scenes.map(s => ({ name: s.name, from: s.a, to: s.z, text: WHERE[p.id]?.[s.name]?.t || '' })) })),
      tunes: Object.entries(TUNES).map(([id, [name, text, notes]]) => {
        const at = { open: 1, grail: 39, faith: 44 }[id], a = at && ABOUT.prelude.find(p => p[0] === at)
        return { id, name, text, tint: TINTS[id].slice(1), notes, prelude: a ? a.slice(2, 5) : [],
          spots: pieces.flatMap(p => p.act.scenes.flatMap((s, i) => (WHERE[p.id]?.[s.name]?.u || []).filter(u => u[2] === id).map(u => ({ act: p.id, scene: i, bar: s.a + u[0] - 1 })))) }
      }), contours: CONTOUR, paths,
      kinds: KINDS.map(([id, name]) => ({ id, name })), terms: TERMS.source,
      people: (d => (d.innerHTML = people(), [...d.querySelectorAll('[data-who]')].map(b => b.dataset.who)))(document.createElement('div')),
      entries: GLOSSARY.map(e => ({ id: e.id, kind: e.k, name: e.n, text: e.t, forms: e.f, tune: e.tune || null, at: e.at ? { act: e.at[0], bar: e.at[1], line: e.at[2] || null } : null,
        hear: (d => (d.innerHTML = hear(e), d.textContent))(document.createElement('div')), drawn: e.id in DRAW }))
    }
  })
  fs.writeFileSync(out + '/library.json', JSON.stringify(data))
  for (const [name, art, w, h] of [['hero-tall', 'hero', 430, 520], ['hero-wide', 'hero', 1040, 400], ['story', 'pan', 1360, 384], ...[0, 1, 2, 3, 4].map(i => ['path-' + i, i, 330, 285])]) {
    const jpg = await page.evaluate(([art, w, h]) => { const c = document.createElement('canvas'); c.dataset.art = art; c.style.cssText = `width:${w}px;height:${h}px;position:absolute`; document.body.append(c); illustrate(c); const u = c.toDataURL('image/jpeg', .8); c.remove(); return u.split(',')[1] }, [art, w, h])
    fs.writeFileSync(`${out}/${name}.jpg`, Buffer.from(jpg, 'base64'))
  }
  for (const e of data.entries.filter(e => e.drawn)) {
    const png = await page.evaluate(async id => { const i = new Image(), c = document.createElement('canvas'); i.src = 'data:image/svg+xml,' + encodeURIComponent(small(id).replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" width="288" height="288" ')); await i.decode(); c.width = c.height = 288; c.getContext('2d').drawImage(i, 0, 0); return c.toDataURL().split(',')[1] }, e.id)
    fs.writeFileSync(`${out}/portrait-${e.id}.png`, Buffer.from(png, 'base64'))
  }
  for (const t of data.tunes) {
    const pcm = await page.evaluate(async notes => {
      const { Orchestra } = await import('/sound/vendor/index.js'), beat = .62, end = Math.max(...notes.map(([t, d]) => t + d)) * beat + 2.5
      const ctx = new OfflineAudioContext(2, Math.ceil(end * 48000), 48000), o = new Orchestra(ctx, { baseUrl: 'sound/samples/', limiter: false, reverbSeconds: 2.9 }); await o.load(['piano'])
      const out = o.bus({ gain: 1, reverb: .16 }); for (const [t, d, m] of notes) o.note({ instrument: 'piano', midi: m, at: .08 + t * beat, duration: d * beat * 1.05, velocity: .62, out })
      const b = await ctx.startRendering(), L = b.getChannelData(0), R = b.getChannelData(1), a = new Int16Array(L.length * 2); let top = 0
      for (let i = 0; i < L.length; i++) top = Math.max(top, Math.abs(L[i]), Math.abs(R[i]))
      for (let i = 0; i < L.length; i++) { a[2 * i] = L[i] / top * 16000; a[2 * i + 1] = R[i] / top * 16000 }
      let s = ''; const u = new Uint8Array(a.buffer); for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(s)
    }, t.notes)
    const e = spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 's16le', '-ar', '48000', '-ac', '2', '-i', '-', '-c:a', 'aac', '-b:a', '128k', '-aac_pns', '0', '-aac_tns', '0', '-aac_is', '0', '-movflags', '+faststart', `${out}/tune-${t.id}.m4a`], { input: Buffer.from(pcm, 'base64'), stdio: ['pipe', 'inherit', 'inherit'] }); if (e.status) process.exit(1)
  }
  await browser.close(); server.close()
})
