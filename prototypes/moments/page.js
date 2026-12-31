/* The page: the wall of pictures, one moment, the story, and the sound. Data comes from moments.json. */
{
const NAME = 'Orchestra Buddy' // the working title lives here only
const PLAYER = 'https://claude.ai/artifact/EJaNiBDXg8GRXPsQLZxYS9'
const $ = q => document.querySelector(q), $$ = q => [...document.querySelectorAll(q)]
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';')
const PLAY = '<svg viewBox="0 0 24 24"><path d="M6 3l15 9-15 9z"/></svg>', STOP = '<svg viewBox="0 0 24 24"><path d="M5 5h14v14H5z"/></svg>'
const COL = { triumphant: '#be3b21', angry: '#a5321c', scary: '#6b559c', grand: '#b5760f', happy: '#3c7a34', playful: '#b04a86', seductive: '#b04a86', tender: '#b04a86', longing: '#17728a', sad: '#17728a', dreamy: '#6b559c', peaceful: '#17728a', restless: '#8a5a3c' }
const PLAYERS = { violins: 'the violins', violas: 'the violas', celli: 'the cellos', flute: 'the flute', oboe: 'the oboe', clarinet: 'the clarinet', bassoon: 'the bassoon', horn: 'the horns', trumpet: 'the trumpet', tuba: 'the tuba', trombone: 'the trombones' }
// The pictures people are most likely to know come first. Anything not listed follows in the order of the file.
const FIRST = ['wagner-walkure-ride', 'strauss-zarathustra', 'mozart-figaro-sullaria', 'puccini-turandot-nessun-dorma', 'bizet-carmen-habanera', 'rossini-tell-finale', 'beethoven-sym5-1', 'delibes-lakme-flower', 'leoncavallo-pagliacci-vesti', 'beethoven-sym9-ode', 'rossini-barbiere-overture', 'saintsaens-organ', 'mascagni-cavalleria-intermezzo', 'mozart-zauberflote-rache', 'beethoven-sym7-2', 'offenbach-orphee-cancan', 'rossini-barbiere-largo', 'dvorak-sym9-largo', 'verdi-traviata-sempre', 'ponchielli-gioconda-hours', 'berlioz-fantastique-5', 'puccini-schicchi-babbino', 'verdi-rigoletto-donna', 'offenbach-hoffmann-barcarolle', 'mahler-sym5-4', 'wagner-lohengrin-bridal', 'rimsky-bumblebee', 'giordano-chenier-mamma', 'wagner-tristan-prelude', 'mozart-figaro-overture', 'mahler-sym2-5', 'puccini-butterfly-unbeldi']
const BIG = new Set(['wagner-walkure-ride', 'rossini-barbiere-overture', 'berlioz-fantastique-5'])
let ALL = [], shown = [], kind = 'all', from = 'all', here = null

$('#brand').textContent = NAME
{ // paper grain, made once
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), d = x.createImageData(128, 128); let s = 1923
  for (let i = 0; i < d.data.length; i += 4) { s = Math.imul(s, 1664525) + 1013904223 >>> 0; const v = 96 + (s >>> 24) * .25; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 150 }
  x.putImageData(d, 0, 0); document.documentElement.style.setProperty('--grain', `url(${c.toDataURL()})`)
}

// ---------------------------------------------------------------- sound
let orch, bus, perf, frame, busy = 0
{ // the samples travel as one file for each instrument (build.py); hand the sampler its single files out of those
  const real = window.fetch.bind(window), packs = {}
  window.fetch = async (u, o) => {
    const m = /audio\/samples\/(\w+)\/([^/]+\.mp3)$/.exec(String(u?.url || u)); if (!m) return real(u, o)
    const p = await (packs[m[1]] ||= real(`./audio/samples/${m[1]}.json`).then(r => { if (!r.ok) throw Error(m[1] + ' ' + r.status); return r.json() }).catch(e => { delete packs[m[1]]; throw e }))
    return new Response(Uint8Array.from(atob(p[m[2]]), c => c.charCodeAt(0)))
  }
}
async function sound(e, svg, btn, at = 0, off = []) {
  const mine = ++busy; quiet(); btn.classList.add('wait')
  try {
    if (!orch) { const { Orchestra } = await import('./audio/index.js'); const ctx = new (window.AudioContext || window.webkitAudioContext)(); orch = new Orchestra(ctx, { baseUrl: './audio/samples/', limiter: true }); bus = orch.bus({ gain: 1.9, reverb: .34 }) }
    orch.unlock?.(); orch.ctx.resume()
    const t = e.tune, lines = t.drawOnly ? [] : [{ by: t.by, notes: t.notes, lead: 1 }]
    for (const u of t.under || []) lines.push(u)
    await orch.load([...new Set(lines.map(l => l.by))])
    if (mine !== busy) return
    const parts = lines.map((l, k) => {
      let b = 0; const out = []
      l.notes.forEach(([m, d], i) => {
        // a sung phrase holds each note right into the next one; only a repeated note needs a gap to be heard again
        const next = l.notes[i + 1], same = next && next[0] === m, short = /Pizz|timpani|triangle|harp/.test(l.by)
        if (m != null) out.push([b, l.by === 'triangle' ? null : m, short ? Math.max(d, 1) : d * (same || !next ? .93 : 1.1)])
        b += d
      })
      return { instrument: l.by, name: 'p' + k, velocity: l.lead || t.drawOnly ? .78 : .42, notes: out }
    })
    perf = orch.play({ bpm: t.bpm, parts }, { out: bus, from: at }); perf.svg = svg; perf.btn = btn
    off.forEach(k => perf.part('p' + k)?.set(0))
    btn.classList.remove('wait'); btn.innerHTML = STOP; btn.setAttribute('aria-label', 'Stop')
    const total = t.notes.reduce((a, n) => a + n[1], 0), mark = [...svg.querySelectorAll('rect[data-b]')].map(r => [r, +r.dataset.b, +r.dataset.d]), me = perf
    const tick = () => { if (perf !== me) return; const p = me.position; for (const [r, b, d] of mark) r.classList.toggle('now', p >= b && p < b + d); if (p >= total || !me.playing) return quiet(); frame = requestAnimationFrame(tick) }
    tick()
  } catch (err) { console.error(err); btn.classList.remove('wait'); const p = btn.closest('.band,.panel')?.querySelector('p,.say'); if (p) p.textContent = 'The sound could not load. Check the connection and try again.' }
}
function quiet() { cancelAnimationFrame(frame); if (!perf) return; const p = perf; perf = null; try { p.stop(.5) } catch {} p.svg.querySelectorAll('.now').forEach(r => r.classList.remove('now')); p.btn.innerHTML = PLAY; p.btn.setAttribute('aria-label', 'Play') }

function ribbon(lines, w, h, pad = 8) { // lines: [{notes, cls, col}]
  const all = lines.flatMap(l => l.notes.filter(n => n[0] != null).map(n => n[0])), lo = Math.min(...all), hi = Math.max(...all), len = Math.max(...lines.map(l => l.notes.reduce((a, n) => a + n[1], 0)))
  const th = Math.max(5, Math.min(13, (h - 2 * pad) / (hi - lo + 1) * 1.5)), Y = m => pad + (hi - m) / Math.max(1, hi - lo) * (h - 2 * pad - th), X = b => b / len * w
  return lines.map(l => { let b = 0; return `<g class="${l.g || ''}">` + l.notes.map(([m, d]) => { const s = m == null ? '' : `<rect class="${l.cls || ''}" ${l.cls ? '' : `data-b="${b}" data-d="${d}"`} ${l.col ? `style="fill:${l.col}"` : ''} x="${X(b).toFixed(1)}" y="${Y(m).toFixed(1)}" width="${Math.max(2, X(d) - 1.5).toFixed(1)}" height="${(l.cls ? th * .6 : th).toFixed(1)}" rx="${(l.cls ? 2 : th / 2.6).toFixed(1)}"/>`; b += d; return s }).join('') + '</g>' }).join('')
}

// ---------------------------------------------------------------- the wall
const media = { all: () => true, films: s => s.medium === 'film' || s.medium === 'cartoon', tv: s => s.medium === 'tv' || s.medium === 'advert', other: s => /sport|event|song/.test(s.medium) }
const plain = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[’']/g, '').toLowerCase()
function wall() {
  const words = plain($('#find').value).split(/\s+/).filter(Boolean)
  shown = ALL.filter(e => (kind === 'all' || (kind === 'opera') === (e.kind === 'opera')) && (from === 'all' || e.seen.some(media[from])) && words.every(w => e.text.includes(w)))
  const whole = !words.length && from === 'all'
  $('#wall').innerHTML = shown.map(e => {
    // under a filter or a search, the picture is captioned with the use that matched
    const s = (words.length && e.seen.find(s => words.every(w => plain(s.title).includes(w)))) || (from !== 'all' && e.seen.find(media[from])) || e.seen[0]
    return `<button class="tile${whole && kind === 'all' && BIG.has(e.id) ? ' big' : ''}" data-id="${e.id}"><span class="pic grain">${scene(e.id)}${e.tune ? `<span class="go">${PLAY}</span>` : ''}</span><strong>${esc(s ? s.title : e.name)}</strong><span class="of">${s ? esc(e.name) + ', ' : ''}${esc(e.composer.split(' ').pop())}</span></button>`
  }).join('')
  $('#none').hidden = !!shown.length; $('#none').textContent = shown.length ? '' : 'Nothing here matches that. Try the name of a film, a singer’s words or a composer.'
}
function seg(id, list, now, pick) {
  $(id).innerHTML = list.map(([k, t]) => `<button data-k="${k}" aria-pressed="${k === now}">${t}</button>`).join('')
  $(id).onclick = ev => { const b = ev.target.closest('button'); if (!b) return; $$(id + ' button').forEach(x => x.setAttribute('aria-pressed', x === b)); pick(b.dataset.k); wall() }
}
seg('#kind', [['all', 'All'], ['opera', 'Opera'], ['orchestra', 'Symphony']], kind, k => kind = k)
seg('#from', [['all', 'Anywhere'], ['films', 'Films'], ['tv', 'TV'], ['other', 'Sport, songs']], from, k => from = k)
$('#find').oninput = wall
let last
$('#wall').onclick = ev => { const b = ev.target.closest('.tile'); if (b) { last = b.dataset.id; location.hash = b.dataset.id; show(b.dataset.id, true) } }

// ---------------------------------------------------------------- one moment
function show(id, sing) {
  const e = ALL.find(x => x.id === id), box = $('#one')
  if (here === id && !box.hidden) return
  busy++; quiet(); here = e ? id : null; box.hidden = !e; document.body.classList.toggle('open', !!e)
  if (!e) { if (last) $(`.tile[data-id="${last}"]`)?.focus({ preventScroll: true }); return }
  const c = COL[e.mood[0]] || '#be3b21', t = e.tune, p = e.place
  const kindName = { opera: 'opera', symphony: 'symphony', orchestral: 'tone poem' }[e.kind]
  box.style.setProperty('--c', c)
  box.innerHTML = `<div class="wrap"><nav><button data-do="back"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg>All moments</button><button data-do="-1" aria-label="Previous moment"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button><button data-do="1" aria-label="Next moment"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button></nav>
<div class="top"><div class="pic grain">${scene(e.id)}</div><div><h2 id="oneName" tabindex="-1">${esc(e.name)}</h2><p class="from">From <i>${esc(e.work)}</i>${e.workEn && e.workEn !== e.work ? ` (${esc(e.workEn)})` : ''}, ${/^[aeiou]/.test(kindName) ? 'an' : 'a'} ${kindName} by ${esc(e.composer)}, ${e.year}</p>${e.words ? `<p class="words" lang="${e.lang}">${esc(e.words)}<small lang="en">${esc(e.means)}</small></p>` : ''}</div></div>
${t ? `<div class="band"><button class="play" aria-label="Play">${PLAY}</button><svg class="tune" viewBox="0 0 900 150" preserveAspectRatio="none" role="img" aria-label="The tune drawn as notes. Tap to play from there.">${ribbon([{ notes: t.notes }, ...(t.drawOnly ? [] : (t.under || []).map(u => ({ notes: u.notes, cls: 'u' })))].reverse(), 900, 150)}</svg><p>Played here by ${t.drawOnly ? 'a small orchestra' : PLAYERS[t.by] || t.by}${e.words && !t.drawOnly ? ', in place of the voice' : ''}. ${t.checked ? (new URL(t.checked).pathname === '/' ? `Notes read from a score on ${esc(new URL(t.checked).hostname.replace('www.', ''))}.` : `Notes read from <a href="${esc(t.checked)}">a score</a>.`) : 'Notes from memory, not yet checked against a score.'}</p></div>` : `<div class="band mute"><p>No tune here yet. The notes still have to be read from a score.</p></div>`}
<div class="two"><div>${e.seen.length ? `<h3>Where you may have heard it</h3><ul class="uses">${e.seen.map(s => `<li><b>${esc(s.title)}</b>${s.year ? `<em>${s.year}</em>` : ''}<p>${esc(s.what)}</p>${s.src.map((u, i) => `<a href="${esc(u)}">Source${s.src.length > 1 ? ' ' + (i + 1) : ''}: ${esc(new URL(u).hostname.replace(/^(www|en)\./, ''))}</a>`).join(' ')}</li>`).join('')}</ul>` : `<h3>Where you may have heard it</h3><p>Weddings, adverts, New Year’s concerts. We have no single source for one yet.</p>`}</div>
<div><h3>Where it comes from</h3>${p ? `<div class="map" aria-hidden="true">${Array.from({ length: p.of }, (_, i) => `<div class="${i + 1 === p.n ? 'in' : ''}"><span>${p.of === 1 ? 'One act' : p.of > 5 ? '' : i + 1 === p.n ? (p.unit === 'Movement' && p.of > 3 ? 'Mvt' : p.unit) + ' ' + (i + 1) : i + 1}</span>${i + 1 === p.n ? `<i style="left:${4 + p.spot * 92}%"></i>` : ''}</div>`).join('')}</div>` : ''}<p><b>${esc(e.where)}</b></p><p class="about">${esc(e.about)}</p>${e.more ? `<p class="more">${esc(e.more)}</p>` : ''}${e.open ? `<a class="pill" href="${PLAYER}">Open it in the player</a>` : ''}</div></div></div>`
  box.scrollTop = 0; $('#oneName').focus({ preventScroll: true })
  const btn = box.querySelector('.play'), svg = box.querySelector('.tune')
  if (btn) {
    btn.onclick = () => perf || btn.classList.contains('wait') ? (busy++, btn.classList.remove('wait'), quiet()) : sound(e, svg, btn)
    svg.onclick = ev => { const r = svg.getBoundingClientRect(), len = t.notes.reduce((a, n) => a + n[1], 0), x = (ev.clientX - r.left) / r.width * len; let b = 0, at = 0; for (const n of t.notes) { if (b <= x) at = b; b += n[1] } sound(e, svg, btn, at) }
    if (sing) sound(e, svg, btn)
  }
}
$('#one').onclick = ev => { const d = ev.target.closest('[data-do]')?.dataset.do; if (!d) return; if (d === 'back') return back(); const l = shown.some(e => e.id === here) ? shown : ALL, i = l.findIndex(e => e.id === here), n = l[(i + +d + l.length) % l.length]; last = n.id; location.replace('#' + n.id); show(n.id, true) }
const back = () => { const y = scrollY; show(null); try { history.replaceState(null, '', location.pathname + location.search) } catch { location.hash = '' } scrollTo(0, y) }
addEventListener('keydown', ev => { if ($('#one').hidden) return; if (ev.key === 'Escape') back(); if (ev.key === 'ArrowRight') $('#one [data-do="1"]').click(); if (ev.key === 'ArrowLeft') $('#one [data-do="-1"]').click(); if (ev.key === 'Tab') { const f = [...$('#one').querySelectorAll('button,a')], a = document.activeElement; if (ev.shiftKey && (a === f[0] || a.id === 'oneName')) { ev.preventDefault(); f.at(-1).focus() } else if (!ev.shiftKey && a === f.at(-1)) { ev.preventDefault(); f[0].focus() } } })
addEventListener('hashchange', () => show(location.hash.slice(1)))

// ---------------------------------------------------------------- the story
document.querySelectorAll('[data-words]').forEach(p => { p.textContent = WORDS.can[p.dataset.words] })
$('#stops').innerHTML = STORY.map(s => `<article class="stop"><div class="pic grain">${scene(s.id)}</div><h3>${esc(s.when)}<small>${esc(s.where)}</small></h3><p>${esc(WORDS.story[s.id])}</p>${s.src.map((u, i) => `<a href="${esc(u)}">Source${s.src.length > 1 ? ' ' + (i + 1) : ''}</a>`).join('')}</article>`).join('')
const slide = d => { const w = $('.stop').offsetWidth + 18; $('#stops').scrollBy({ left: d * w, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }) }
$('.arrows').onclick = ev => { const b = ev.target.closest('button'); if (b) slide(+b.dataset.by) }
$('#stops').onkeydown = ev => { if (ev.key === 'ArrowRight') { ev.preventDefault(); slide(1) } if (ev.key === 'ArrowLeft') { ev.preventDefault(); slide(-1) } }

// ---------------------------------------------------------------- things to try
function duet() {
  const e = ALL.find(x => x.id === 'delibes-lakme-flower'), svg = $('#duet'), off = new Set(), C = ['#be3b21', '#17728a']
  svg.innerHTML = ribbon([{ notes: e.tune.under[0].notes, col: C[1], g: 'v1' }, { notes: e.tune.notes, col: C[0], g: 'v0' }], 640, 230, 14)
  $('#voices').innerHTML = `<button class="play" aria-label="Play">${PLAY}</button>` + ['Lakmé', 'Mallika'].map((n, i) => `<button data-v="${i}" aria-pressed="true" style="--v:${C[i]}">${n}</button>`).join('')
  const both = { ...e, tune: { ...e.tune, notes: e.tune.notes } }, btn = $('#voices .play')
  $('#voices').onclick = ev => {
    const b = ev.target.closest('button'); if (!b) return
    if (b === btn) return perf || btn.classList.contains('wait') ? (busy++, btn.classList.remove('wait'), quiet()) : sound(both, svg, btn, 0, [...off])
    const i = +b.dataset.v, on = off.has(i); on ? off.delete(i) : off.add(i)
    b.setAttribute('aria-pressed', on); svg.querySelector('.v' + i).classList.toggle('off', !on)
    if (perf?.svg === svg) perf.part('p' + i)?.fade(on ? 1 : 0, .3); else sound(both, svg, btn, 0, [...off])
  }
}
{
  const V = { trained: 'M40 200C80 120 110 84 150 82S230 150 290 176 370 88 412 86 470 180 520 226 580 252 610 256', plain: 'M40 200C80 120 110 84 150 82S230 150 290 184 370 212 412 224 470 240 520 250 580 258 610 260' }
  $('#peak').innerHTML = [['trained', 'Opera singer'], ['plain', 'Everyday voice']].map(([k, n]) => `<button data-k="${k}" aria-pressed="${k === 'trained'}" style="--v:#be3b21">${n}</button>`).join('')
  const draw = k => $('#curve').innerHTML = `<path d="M40 180C80 100 120 62 170 60S290 104 360 158 520 236 610 250V264H40Z" fill="#17728a" opacity=".32"/><path d="${V[k]}" fill="none" stroke="#be3b21" stroke-width="6" stroke-linecap="round"/><path d="M40 264H610" stroke="#182e2b" stroke-width="1.5"/><g fill="#182e2b"><text x="40" y="288">low</text><text x="412" y="288" text-anchor="middle">2,000 to 3,000 hertz</text><text x="610" y="288" text-anchor="end">high</text><text x="60" y="48" fill="#17728a">orchestra</text>${k === 'trained' ? '<text x="412" y="66" text-anchor="middle" fill="#be3b21">the voice comes through here</text>' : '<text x="430" y="150" fill="#be3b21">the voice is covered</text>'}<text x="610" y="20" text-anchor="end" fill="#4c5a54">a sketch, not a measurement</text></g>`
  draw('trained'); $('#peak').onclick = ev => { const b = ev.target.closest('button'); if (!b) return; $$('#peak button').forEach(x => x.setAttribute('aria-pressed', x === b)); draw(b.dataset.k) }
}
function crowd() {
  const c = $('#crowd'), w = c.clientWidth; if (!w || c.wide === w) return; c.wide = w
  const cols = w < 480 ? 24 : 30, rows = Math.ceil(383 / cols), s = w / cols, h = rows * s * 1.5 + 6, r = Math.min(2, devicePixelRatio || 1); c.style.height = h + 'px'; c.width = w * r; c.height = h * r
  const x = c.getContext('2d'); x.scale(r, r)
  for (let i = 0; i < 383; i++) { const a = (i % cols + .5) * s, b = (Math.floor(i / cols) + 1) * s * 1.5, k = s * .0195, up = i % 7 === 3 && i < 238; x.fillStyle = i < 238 ? ['#be3b21', '#d9603f', '#a5321c'][i * 5 % 3] : ['#17728a', '#2d5f80'][i % 2]; x.beginPath(); x.arc(a, b - 47 * k, 7.500 * k, 0, 7); x.fill(); x.beginPath(); if (i < 238 && i % 2) { x.moveTo(a - 5 * k, b - 37 * k); x.lineTo(a + 5 * k, b - 37 * k); x.lineTo(a + 15 * k, b); x.lineTo(a - 15 * k, b) } else { x.roundRect(a - 9 * k, b - 38 * k, 18 * k, 22 * k, 5 * k); x.rect(a - 7 * k, b - 18 * k, 5.500 * k, 18 * k); x.rect(a + 1.500 * k, b - 18 * k, 5.500 * k, 18 * k) } x.fill(); if (up) { x.lineWidth = 4 * k; x.strokeStyle = x.fillStyle; x.beginPath(); x.moveTo(a - 5 * k, b - 34 * k); x.lineTo(a - 15 * k, b - 52 * k); x.moveTo(a + 5 * k, b - 34 * k); x.lineTo(a + 15 * k, b - 52 * k); x.stroke() } }
}
const watch = new ResizeObserver(crowd); watch.observe($('#crowd').parentElement)

fetch('moments.json').then(r => r.json()).then(list => {
  const rank = id => { const i = FIRST.indexOf(id); return i < 0 ? 999 : i }
  ALL = list.map((e, i) => ({ ...e, i, text: plain([e.name, ...e.aka, e.work, e.workEn, e.composer, e.words, ...e.seen.map(s => s.title + ' ' + s.what)].join(' ')) })).sort((a, b) => rank(a.id) - rank(b.id) || a.i - b.i)
  wall(); duet()
  const t = ALL.filter(e => e.tune), k = t.filter(e => e.tune.checked).length
  $('#credits').textContent = `${ALL.length} passages. ${t.length} have a tune: ${k} read from a score, ${t.length - k} from memory. The marks inside an act or movement are placed by eye. All pictures are drawn in code. The words are written by Gemini Neon and checked against the sources. The sound is the free tiny-orchestra sample set, and instruments play the sung lines.`
  show(location.hash.slice(1))
}).catch(e => { console.error(e); $('#none').hidden = false; $('#none').textContent = 'The list could not load. Reload the page to try again.' })
}
