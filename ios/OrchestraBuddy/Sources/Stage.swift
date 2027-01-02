import CoreGraphics
import Foundation

@inline(__always) func lerp(_ a: Double, _ b: Double, _ t: Double) -> Double { a + (b - a) * t }
@inline(__always) func clamp(_ v: Double, _ a: Double, _ b: Double) -> Double { max(a, min(b, v)) }
@inline(__always) func step(_ v: Double, _ a: Double, _ b: Double) -> Double { let t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t) }
private func ease(_ t: Double) -> Double { t < 0.5 ? 4 * t * t * t : 1 - pow(-2 * t + 2, 3) / 2 }

enum Look: Int, CaseIterable { case notes, both, ribbons }

/// The viewer: one camera, from the whole piece down to a single note. It follows stage.js of the web player, which decides how things look.
/// Far out it is a picture (time across, pitch up). Closer, every line slides to its own row as a ribbon. Closer still come the engraved notes.
/// The red line stays put and the music moves under it.
final class Stage {
    struct Row { var y = 0.0, target = 0.0, show = 0.0, wanted = 0.0, opacity = 0.0, up = -1, down = -1, words = 8.0 }
    struct Camera { var t, ry, sx, sy, sp: Double }
    struct View { var sp = 1.0, k = 1.0, a = 0.0, n = 0.0, left = 0.0, ox = 0.0, oy = 0.0, sign = 1.0 }
    private struct Flight { let from, to: Camera; let began, length: Double }

    static let colours: [String: Ink] = ["s": Ink(0xbe3b21), "w": Ink(0x17728a), "b": Ink(0xc27a0a), "t": Ink(0x182e2b), "v": Ink(0x6b559c)]
    private let unit = 40.0, light = 0.34
    private let left: Double

    let score: Score
    private let colour: [Ink]
    // what the page tells the viewer
    var pos = 0.0, on = false, wide = true, every = true, auto = true, dragging = false, still = false
    var look = Look.notes
    var front: Set<Int> = []
    var shown: [Bool]
    var glowUntil = 0.0
    /// The bar at the top (clock and battery) and the panel below, which the music keeps clear of.
    var safeTop = 0.0, foot = 202.0
    /// The camera cut-out beside a phone held sideways.
    var side = 0.0

    private(set) var W = 0.0, H = 0.0
    private(set) var rows: [Row]
    private(set) var rowsH = 1.0
    private(set) var v = View()
    var cam = Camera(t: 0, ry: 0, sx: 0, sy: 0, sp: 0)
    private var fly: Flight?
    private var squeezed = false
    private var names = 0.0

    init(score: Score) {
        self.score = score; left = score.bars[0].x
        colour = score.lines.map { Stage.colours[$0.kind]! }
        shown = score.lines.map { _ in true }
        rows = score.lines.map { _ in Row() }
    }
    func colour(_ i: Int) -> Ink { colour[i] }

    // MARK: sizes

    var phone: Bool { min(W, H) <= 500 || W <= 760 }
    /// A narrow page: the names are the short ones.
    private var brief: Bool { W <= 700 }
    var anchor: Double { W * (brief ? 0.36 : 0.38) }
    /// From the top: the buttons, the strip of tempo words and bar numbers, and below its edge the staves, which never run under either.
    private var ruler: Double { safeTop + 78 }
    private var head: Double { ruler + 6 }
    private var inset: Double { foot + 56 }
    private var bottom: Double { H - inset }
    private var fixed: Bool { every && !wide }
    var least: Double { (W - 16 - 2 * side) / (score.end - left) * unit }
    var most: Double { min(46, W / 9) }
    private var small: Double { phone ? 1.45 : 1.7 }
    private var readable: Double { phone ? 7.4 : 9 }
    private var steady: Double {
        let f = (bottom - head - 4) / rowsH, ribbons = look == .ribbons
        return clamp(ribbons ? f : max(f, phone ? 3.9 : 4.7), ribbons ? 1.35 : small, readable * 1.12)
    }
    /// More players on show than fit between the top and the panel.
    var tall: Bool { !wide && rowsH * cam.sp > bottom - head + 4 }

    func resize(_ w: Double, _ h: Double, now: Double) {
        guard w > 100, h > 100, w != W || h != H else { return }
        let first = W == 0, far = !first && cam.sp <= least * 1.02
        W = w; H = h; names = 0
        arrange(now: true)
        if first || far { wide ? whole(0, now: now) : visit(pos, 0, now: now) } else { cam.sp = clamp(cam.sp, least, most); if fixed { focus(pos, 0, now: now) } }
    }

    // MARK: rows

    /// The bars the spacing is worked out for: the whole scene when everyone keeps one place, else those around the moment.
    var passage = 0..<0
    private var gaps: [[Int]: (gap: Double, words: Double)] = [:]
    /// The space two neighbours need between their staves over a passage: enough for what both have there, but for a rare bar, where a mark gives way instead (see fits).
    /// Under a singer it also holds the row of sung words; `words` is how far below the staff's top that row stands.
    private func apart(_ p: Int, _ k: Int) -> (gap: Double, words: Double) {
        let bars = passage.isEmpty ? 0..<score.bars.count : passage, key = [p, k, bars.lowerBound, bars.upperBound]
        if let g = gaps[key] { return g }
        let v = bars.map { (p < 0 ? 0 : score.lines[p].marksDown[$0]) + (k < 0 ? 0 : score.lines[k].marksUp[$0]) }.sorted()
        // the notes themselves never give way
        let notes = bars.map { (p < 0 ? 0 : score.lines[p].notesDown[$0]) + (k < 0 ? 0 : score.lines[k].notesUp[$0]) }.max() ?? 0
        func most(_ a: [Int]) -> Double { Double(a[Int(0.965 * Double(a.count - 1))]) / 2 }
        var g = (gap: max(most(v) + 0.8, Double(notes) / 2 + 0.4, 3.4), words: 0.0)
        if p >= 0, score.lines[p].sings {
            let under = max(most(bars.map { score.lines[p].notesDown[$0] }.sorted()) + 3, 4.2)
            g = (under + max(k < 0 ? 0 : most(bars.map { score.lines[k].marksUp[$0] }.sorted()), 1) + 1.1, 4 + under)
        }
        gaps[key] = g; return g
    }
    /// Is there room for a mark of line k at this height? Words give way first, to a neighbour's notes or marks; loudness only to a neighbour's notes.
    private func fits(_ k: Int, _ x: Double, _ y: Double, word: Bool = false) -> Bool {
        let j = y < 80 ? rows[k].up : rows[k].down
        guard !wide, j >= 0 else { return true }
        let l = score.lines[j], b = max(0, seek(score.bars, x) { $0.x } - 1)
        // nor does a mark go through the words sung above it
        if y < 80, l.sings, -y / unit + 0.5 + rows[j].words - 4 > rows[k].y - rows[j].y - 4 {
            let end = b + 1 < score.bars.count ? score.bars[b + 1].start : score.total, q = seek(l.sung, score.bars[b].start) { l.heads[$0.head].at }
            if q < l.sung.count, l.heads[l.sung[q].head].at < end { return false }
        }
        return y < 80 ? -y / unit + (word ? 1.5 : 0.9) + Double((word ? l.marksDown : l.notesDown)[b]) / 2 <= rows[k].y - rows[j].y - 4 + 0.1
            : (y - 160) / unit + 0.4 + Double((word ? l.marksUp : l.notesUp)[b]) / 2 <= rows[j].y - rows[k].y - 4 + 0.1
    }
    func arrange(now: Bool = false) {
        var y = 0.0, prev = -1
        for i in rows.indices {
            rows[i].up = -1; rows[i].down = -1
            if shown[i] {
                y = prev < 0 ? max(2, apart(-1, i).gap) : y + 4 + apart(prev, i).gap
                rows[i].up = prev; if prev >= 0 { rows[prev].down = i }
                if score.lines[i].sings { rows[i].words = apart(i, -1).words }
                prev = i
            }
            rows[i].target = y; rows[i].wanted = shown[i] ? 1 : 0
        }
        rowsH = prev < 0 ? 4 : y + 4 + apart(prev, -1).gap + 0.6; squeezed = false
        let fits = (bottom - head - 4) / small
        if !fixed, H > 0, auto, !wide, !dragging, rowsH > fits {
            squeezed = true; let q = fits / rowsH; rowsH = fits
            for i in rows.indices { rows[i].target *= q }
        }
        if now || still { for i in rows.indices { rows[i].y = rows[i].target; rows[i].show = rows[i].wanted } }
    }
    private func settle(_ dt: Double) -> Bool {
        var moving = false
        let q = 1 - pow(1 - 0.09, dt * 60), o = 1 - pow(1 - 0.12, dt * 60)
        for i in rows.indices {
            let a = rows[i].target - rows[i].y, b = rows[i].wanted - rows[i].show
            if abs(a) > 0.02 || abs(b) > 0.01 { rows[i].y += a * q; rows[i].show += b * o; moving = true }
            else { rows[i].y = rows[i].target; rows[i].show = rows[i].wanted }
        }
        return moving
    }

    // MARK: the camera

    private var spread: Double {
        let a = log(least * 1.35), b = log(clamp((bottom - 40) / rowsH, 0.8, 2.4))
        return step(log(cam.sp), a, max(a + 0.7, b))
    }
    /// Names have a column of their own at every width, so that none ever stands on the music.
    private func column(_ p: Painter?) -> Double {
        if names == 0, let p { names = (score.lines.map { p.width(brief ? $0.short : $0.name, .sans, brief ? 12 : 14) }.max() ?? 0) + (brief ? 13 : 20) }
        return names + side
    }
    private weak var painter: Painter?
    /// Clef and key grow with the staff only until the music beside them would reach the red line; from there on they stand on a small staff of their own, centred on the row, and the music's staff begins to the right of it.
    private func headWidth(_ n: Double) -> (wide: Double, sign: Double) {
        let b = score.bar(cam.t), gut = column(painter); var f = 0
        for (i, l) in score.lines.enumerated() where rows[i].wanted > 0 { f = max(f, abs(score.key(l, bar: b))) }
        let full = cam.sp * (4 + Double(f) * 1.05), room = min(full, max(40, anchor - gut - 42))
        return (gut + lerp(6, room, n), room / full)
    }
    private func ux(_ t: Double, _ a: Double) -> Double { lerp(left + t / score.total * (score.end - left), score.x(t), a) }
    func settleView() {
        let sp = cam.sp, k = sp / unit, a = spread, room = anchor * a
        let n = look == .ribbons ? 0 : a * step(sp, 2.9, 3.4), first = headWidth(n), pl = lerp(8 + side, first.wide + 10, a), u = ux(cam.t, a)
        let ox = clamp2(cam.sx - u * k, W - 8 - lerp(side, 0, a) - score.end * k - room, pl - left * k + room); cam.sx = ox + u * k
        let h = rowsH * sp, L = bottom
        var oy = cam.sy - cam.ry * sp
        oy = h <= L - head ? head + (L - head - h) / 2 : clamp(oy, L - h, head)
        cam.sy = oy + cam.ry * sp
        v = View(sp: sp, k: k, a: a, n: n, left: pl, ox: ox, oy: oy, sign: first.sign)
    }
    // the lower bound wins when the two cross, as in the web player
    private func clamp2(_ x: Double, _ a: Double, _ b: Double) -> Double { max(a, min(b, x)) }

    func xAt(_ t: Double) -> Double { v.ox + ux(t, v.a) * v.k }
    func timeAt(_ x: Double) -> Double {
        var a = 0.0, b = score.total
        for _ in 0..<30 { let m = (a + b) / 2; if xAt(m) < x { a = m } else { b = m } }
        return a
    }
    private func pitchY(_ m: Double) -> Double { bottom - 14 - (m - score.low) / (score.high - score.low) * (bottom - 20 - ruler) }
    private func noteX(_ n: Score.Note) -> Double { v.ox + lerp(left + n.at / score.total * (score.end - left), n.x, v.a) * v.k }
    private func endX(_ n: Score.Note) -> Double { v.ox + lerp(left + min(score.total, n.stop) / score.total * (score.end - left), n.end, v.a) * v.k }
    private func noteY(_ n: Score.Note, _ i: Int) -> Double { lerp(pitchY(n.midi), v.oy + (rows[i].y + n.y / unit) * v.sp, v.a) }

    var flying: Bool { fly != nil }
    func land() { fly = nil }
    private func go(_ to: Camera, _ length: Double, now: Double) {
        guard W > 0 else { return }
        if length == 0 || still { cam = to; fly = nil; return }
        settleView()
        let from = Camera(t: to.t, ry: to.ry, sx: xAt(to.t), sy: v.oy + to.ry * v.sp, sp: cam.sp)
        fly = Flight(from: from, to: to, began: now, length: length); cam = from
    }
    func whole(_ length: Double, now: Double) {
        go(Camera(t: pos, ry: rowsH / 2, sx: anchor, sy: H / 2, sp: least), length, now: now)
    }
    /// With everyone on show: scroll to where most of the music is just now.
    func focus(_ t: Double, _ length: Double = 0.7, now: Double) {
        guard W > 0, fixed else { return }
        let top = head, L = bottom - top, sp = auto ? steady : cam.sp
        var best = (-1.0, 0.0)
        let busy = score.lines.indices.filter { i in shown[i] && score.lines[i].notes.contains { $0.at < t + 16 && $0.stop > t } }
        for r in rows where r.wanted > 0 {
            let a = r.target - 3
            // clear of the button at the bottom that names the players below, sung words included
            let s = busy.reduce(0.0) { $0 + (rows[$1].target >= a + 2 && rows[$1].target + (score.lines[$1].sings ? rows[$1].words + 1 : 5) <= a + (L - 46) / sp ? (front.contains($1) ? 20 : score.lines[$1].sings ? 4 : 1) : 0) }
            if s > best.0 { best = (s, a) }
        }
        let fits = rowsH * sp <= L
        go(Camera(t: t, ry: fits ? rowsH / 2 : clamp(best.1, 0, rowsH - L / sp), sx: anchor, sy: fits ? top + L / 2 : top, sp: sp), length, now: now)
    }
    /// Fly to a moment, close enough to read the lines on show.
    func visit(_ t: Double, _ length: Double = 1.5, now: Double) {
        if fixed { return focus(t, length, now: now) }
        let fit = clamp((H - 34) / rowsH, min(4.6, readable), readable), fits = fit * rowsH < H
        go(Camera(t: t, ry: fits ? rowsH / 2 : 0, sx: anchor, sy: fits ? H / 2 : head, sp: fit), length, now: now)
    }
    /// Bring one player into the part of the page on show.
    func scroll(to i: Int, up: Bool, now: Double) {
        settleView()
        go(Camera(t: pos, ry: up ? rows[i].target + 6 : rows[i].target - 4, sx: cam.sx, sy: up ? bottom : head, sp: cam.sp), 0.6, now: now)
    }
    func size(by f: Double, around y: Double) {
        settleView(); fly = nil
        cam.ry = (y - v.oy) / v.sp; cam.sy = y; cam.sp = clamp(cam.sp * f, least, most)
    }

    /// Left alone, the picture opens and closes so that everyone who is playing fits.
    private func fit(_ dt: Double) -> Bool {
        guard auto, !wide, !dragging else { return false }
        if fixed {
            let d = log(steady / cam.sp); if abs(d) < 0.004 { return false }
            cam.sp *= exp(still ? d : d * (1 - pow(0.94, dt * 60))); return true
        }
        let L = bottom, top = head, d = log(clamp((L - top - 4) / rowsH, small, readable * 1.12) / cam.sp)
        cam.ry = rowsH / 2; cam.sy = top + (L - top) / 2
        if abs(d) < 0.004 { return false }
        cam.sp *= exp(still ? d : d * (1 - pow(0.97, dt * 60))); return true
    }
    /// One frame further. True while something is still moving by itself.
    func advance(now: Double, dt: Double) -> Bool {
        guard W > 0 else { return false }
        var more = settle(dt)
        if let f = fly {
            let q = clamp((now - f.began) / f.length, 0, 1), e = ease(q)
            cam = Camera(t: f.to.t, ry: f.to.ry, sx: lerp(f.from.sx, f.to.sx, e), sy: lerp(f.from.sy, f.to.sy, e),
                         sp: exp(lerp(log(f.from.sp), log(f.to.sp), e)))
            if q < 1 { more = true } else { fly = nil }
        } else if fit(dt) { more = true }
        cam.t = pos; cam.sx = anchor
        return more || now < glowUntil
    }

    // MARK: finding things under a finger

    struct Hit { let line: Int; let note: Score.Note; let far: Double }
    func near(_ x: Double, _ y: Double, _ far: Double) -> Hit? {
        var best: Hit?; let t0 = timeAt(x - far), t1 = timeAt(x + far)
        for (i, l) in score.lines.enumerated() where shown[i] {
            var z = seek(l.notes, t0 - l.longest) { $0.at }
            while z < l.notes.count, l.notes[z].at < t1 {
                let n = l.notes[z], a = noteX(n), b = max(a, endX(n)), dx = x < a - 6 ? a - 6 - x : x > b ? x - b : 0
                let d = hypot(dx, noteY(n, i) - y)
                if d < far, d < best?.far ?? .infinity { best = Hit(line: i, note: n, far: d) }
                z += 1
            }
        }
        return best
    }
    private func row(at y: Double) -> (line: Int, far: Double)? {
        rows.indices.filter { rows[$0].wanted > 0 }.map { ($0, abs(v.oy + (rows[$0].y + 2) * v.sp - y)) }.min { $0.1 < $1.1 }
    }
    /// The line a finger rests on, with the note under it when there is one.
    func line(at x: Double, _ y: Double) -> (line: Int, hit: Hit?)? {
        settleView()
        if v.a > 0.85, let r = row(at: y), r.far < v.sp * 9 {
            let h = near(x, y, 60); return (r.line, h?.line == r.line ? h : nil)
        }
        return near(x, y, 70).map { ($0.line, $0) }
    }
    func name(at x: Double, _ y: Double) -> Int? {
        guard v.a > 0.8, x < v.left, y > ruler else { return nil }
        return row(at: y)?.line
    }
    /// Players who sound near the red line but outside the part of the page on show.
    func hidden() -> (above: [Int], below: [Int]) {
        guard tall, on else { return ([], []) }
        var up: [Int] = [], down: [Int] = []
        for (i, l) in score.lines.enumerated() where rows[i].wanted > 0 {
            let z = seek(l.notes, pos + 4.0001) { $0.at } - 1
            guard z >= 0, l.notes[z].stop >= pos - 2 else { continue }
            let y = v.oy + (rows[i].y + 2) * v.sp
            if y < head - 18 { up.append(i) } else if y > bottom { down.append(i) }
        }
        return (up.reversed(), down)
    }

    // MARK: drawing

    private struct Seen { let i: Int; let o: Double }
    private func inSight() -> [Seen] {
        var out: [Seen] = []
        for i in rows.indices {
            let o = lerp(shown[i] ? 1 : 0.25, rows[i].show, v.a) * (front.isEmpty || front.contains(i) ? 1 : 0.3)
            rows[i].opacity = o
            let y = v.oy + rows[i].y * v.sp
            if o > 0.01, v.a < 0.9 || y > -v.sp * 16 && y < H + v.sp * 16 { out.append(Seen(i: i, o: o)) }
        }
        return out
    }
    private var ribbonWidth: Double { max(2, lerp(2.8, max(1.6, v.sp * (look == .both ? lerp(0.95, 0.82, v.n) : 0.95)), v.a)) }

    private func ribbon(_ p: Painter, _ i: Int, _ t0: Double, _ t1: Double, _ width: Double, _ c: Ink, _ glow: Painter.Glow? = nil) {
        let l = score.lines[i]; var z = seek(l.notes, t0 - l.longest) { $0.at }
        while z < l.notes.count, l.notes[z].at < t1 {
            let n = l.notes[z]; z += 1
            if n.stop < t0 { continue }
            let x = noteX(n), y = noteY(n, i)
            // in the picture of the whole piece, notes closer than this would run together into a solid block
            guard n.next >= 0, v.sp > 0.3, v.a > 0.5 || noteX(l.notes[n.next]) - x > 3 else {
                let xe = endX(n)
                p.level(x, max(x + 0.6, xe - min(6, (xe - x) * 0.2)), y, width, c, capLeft: !n.joined || v.sp <= 0.3, capRight: true, glow: glow); continue
            }
            let m = l.notes[n.next], x2 = noteX(m), w = min((x2 - x) * 0.55, max(5, v.sp * 2.4))
            p.level(x, x2 - w, y, width, c, capLeft: !n.joined, capRight: false, glow: glow)
            p.bend(x2 - w, y, x2, noteY(m, i), width, c, glow: glow)
        }
    }

    func draw(_ p: Painter, now: Double) {
        painter = p; p.tidy(); settleView()
        let sp = v.sp, a = v.a, n = v.n, k = v.k, ox = v.ox, oy = v.oy, seen = inSight()
        // the wash of colour behind the picture, paler behind the rows
        p.alpha = 1 - a * (1 - light)
        let x0 = xAt(0), x1 = xAt(score.total)
        p.rect(0, 0, max(0, x0), H, score.wash[0].1); p.rect(x1, 0, max(0, W - x1), H, score.wash.last!.1)
        for (s, e) in zip(score.wash, score.wash.dropFirst()) {
            let xs = lerp(x0, x1, s.0), xe = lerp(x0, x1, e.0)
            if xe > 0, xs < W { p.fade(xs, 0, xe - xs, H, s.1, 1, e.1, 1) }
        }
        p.alpha = lerp(0.5, 0.2, step(a, 0.3, 0.7)); p.grain(); p.alpha = 1

        let t0 = timeAt(-20), t1 = timeAt(W + 20), b0 = score.bar(t0), b1 = score.bar(t1), last = score.bars.count
        let barX: (Int) -> Double = { [self] i in i < last ? lerp(xAt(score.bars[i].start), ox + score.bars[i].x * k, a) : ox + score.end * k }
        // staves
        if a > 0.25, look != .ribbons {
            let w = max(0.5, sp * 0.11), l = max(0, barX(0)), r = min(W, ox + score.end * k)
            for s in seen where rows[s.i].show >= 0.05 {
                p.alpha = s.o * (a - 0.25) / 0.75 * step(sp, 1.8, 3.6); if p.alpha < 0.01 { continue }
                let y = oy + rows[s.i].y * sp
                for i in 0..<5 { p.line(l, y + Double(i) * sp, r, y + Double(i) * sp, w, .staff) }
                for b in b0...(b1 + 1) { p.line(barX(b), y, barX(b), y + 4 * sp, w, .staff) }
            }
        }
        if barX(b0 + 1) - barX(b0) > 12 {
            p.alpha = 0.16 * (look == .ribbons ? 1 : 1 - n)
            if p.alpha > 0.005 { for b in b0...(b1 + 1) { p.line(barX(b), ruler + 2, barX(b), H, 1, .ink) } }
        }
        // ribbons
        let width = ribbonWidth, rib = look == .both ? lerp(0.85, 0.24, n) : look == .ribbons ? 0.8 : lerp(0.85, 0, n)
        let all = !shown.contains(false)
        if rib > 0.01 {
            for pass in 0..<3 { for s in seen where pass == (front.contains(s.i) ? 2 : shown[s.i] ? 1 : 0) {
                p.alpha = rib * s.o * (all ? lerp(0.8, 1, a) : 1); ribbon(p, s.i, t0, t1, width, colour[s.i])
            } }
        }
        if n > 0.01 { for s in seen where rows[s.i].show >= 0.05 { engraved(p, s, t0, t1) } }
        for s in seen where score.lines[s.i].sings { sung(p, s, t0, t1, live: on || dragging || now < glowUntil) }
        sounding(p, seen, width, now)
        edges(p, seen, b0, b1, barX)
    }

    private func engraved(_ p: Painter, _ s: Seen, _ t0: Double, _ t1: Double) {
        let l = score.lines[s.i], sp = v.sp, k = v.k, ox = v.ox, top = v.oy + rows[s.i].y * sp, u0 = (-30 - ox) / k, u1 = (W + 30 - ox) / k
        p.alpha = v.n * min(rows[s.i].show, s.o)
        func X(_ x: Double) -> Double { ox + x * k }
        func Y(_ y: Double) -> Double { top + y * k }
        func run<T>(_ a: [T], _ key: (T) -> Double, _ f: (T) -> Void) {
            var z = seek(a, u0 - 200, key); while z < a.count, key(a[z]) < u1 { f(a[z]); z += 1 }
        }
        let stem = max(0.6, sp * 0.11), flat = max(0.6, sp * 0.15), hair = max(0.6, sp * 0.1)
        run(l.stems, { $0.x0 }) { p.line(X($0.x0), Y($0.y0), X($0.x1), Y($0.y1), stem, .ink) }
        run(l.flats, { $0.x0 }) { p.line(X($0.x0), Y($0.y0), X($0.x1), Y($0.y1), flat, .ink) }
        for b in l.beams where b.x1 > u0 && b.x0 < u1 { p.beam(X(b.x0), Y(b.y0), X(b.x1), Y(b.y1), b.thick * k, .ink) }
        for c in l.slurs where c.z > u0 && c.a < u1 && c.p.count >= 14 {
            let q = c.p; func P(_ i: Int) -> (Double, Double) { (X(q[i]), Y(q[i + 1])) }
            p.slur(P(0), P(2), P(4), P(6), P(8), P(10), .ink)
        }
        run(l.dots, { $0.x0 }) { p.dot(X($0.x0), Y($0.y0), sp * 0.22, .ink) }
        for c in l.hairpins where c.z > u0 && c.a < u1 {
            let m = (c.p[1] + c.p[c.p.count - 1]) / 2
            if c.p.count == 6, sp < 3.1 || !fits(s.i, c.a, m) || !fits(s.i, c.z, m) { continue }
            for i in stride(from: 0, to: c.p.count - 3, by: 2) { p.line(X(c.p[i]), Y(c.p[i + 1]), X(c.p[i + 2]), Y(c.p[i + 3]), hair, .ink) }
        }
        run(l.marks, { $0.x }) { m in
            if m.x < left || score.loudness[m.glyph] && (sp < 3.1 || !fits(s.i, m.x, m.y)) { return }
            p.glyph(m.glyph, X(m.x), Y(m.y), sp, .ink)
        }
        var z = seek(l.heads, t0 - 1) { $0.at }
        while z < l.heads.count, l.heads[z].at < t1 { let h = l.heads[z]; p.glyph(h.glyph, X(h.x), Y(h.y), sp, .ink); z += 1 }
        // words keep the size they were engraved at, and are left out once that is too small to read
        if sp >= 4.4 {
            var ends: [Int: Double] = [:]
            for w in l.words where w.x > u0 - 900 && w.x < u1 && fits(s.i, w.x + 40, w.y, word: true) {
                let row = Int((w.y / 50).rounded()); if let e = ends[row], e > w.x { continue }
                p.text(w.s, .italic, sp * 2, X(w.x), Y(w.y), .ink); ends[row] = w.x + p.width(w.s, .italic, 20) * sp / 10 / k + 16
            }
        }
    }

    /// The sung words, in a row under each singer's staff. The syllable being sung is red.
    private func sung(_ p: Painter, _ s: Seen, _ t0: Double, _ t1: Double, live: Bool) {
        let l = score.lines[s.i], r = rows[s.i], sp = v.sp
        guard r.show >= 0.5, sp >= (front.contains(s.i) ? 1.5 : 3), v.a > 0.3 else { return }
        let size = clamp(sp * 1.95, 12, 24), row = v.oy + (r.y + r.words) * sp
        func X(_ h: Score.Head) -> Double { v.ox + lerp(left + h.at / score.total * (score.end - left), h.x + 24, v.a) * v.k }
        var lit = -1
        if live {
            var z = seek(l.notes, pos + 0.004) { $0.at } - 1
            while z >= 0, l.notes[z].at > pos - l.longest { if l.notes[z].stop > pos + 0.004 { lit = l.notes[z].head; break }; z -= 1 }
        }
        let dash = p.width("-", .serif, size)
        var end = -99.0, q = seek(l.sung, t0 - 4) { l.heads[$0.head].at }
        p.alpha = min(r.show, s.o)
        while q < l.sung.count {
            // a little past the edge, for the hyphen that leads there
            let w = l.sung[q], h = l.heads[w.head]; if h.at > t1 + 4 { break }
            let next = q + 1 < l.sung.count ? l.sung[q + 1] : nil, wide = p.width(w.text, .serif, size), y = lerp(row - sp * 2, row, v.a)
            var x = X(h) - wide / 2
            if q > 0, l.sung[q - 1].goesOn, end > -99 {
                // inside a word: a hyphen where one fits, else the syllables touch, so that it never looks like two words
                if x - end > dash + 3 { p.text("-", .serif, size, (end + x - dash) / 2, y, .ink) } else { x = end + 0.3 }
            } else { x = max(x, end + sp * 0.7) } // crowded words move along, none is ever left out
            p.text(w.text, .serif, size, x, y, lit >= w.head && lit < next?.head ?? .max ? .red : .ink)
            end = x + wide
            if !w.goesOn, w.over >= 0 {
                let to = X(l.heads[w.over]) + sp * 0.6
                if to - end > 8 { p.rect(end + 4, y, to - end - 4, 1, .ink); end = to }
            }
            q += 1
        }
    }

    /// What is sounding: a light that runs along each ribbon with the red line and fades behind it, under the ink of the notes.
    /// The notehead turns red and back again. This is the look Tyler approved; keep it as it is.
    private func sounding(_ p: Painter, _ seen: [Seen], _ width: Double, _ now: Double) {
        let sp = v.sp, a = v.a, n = v.n, px = xAt(pos), edge = a > 0.5 ? v.left : 0
        if on || dragging || now < glowUntil {
            if n < 0.9 || look != .notes {
                let tail = clamp(sp * 13, 70, 230), t0 = timeAt(px - tail), x = max(edge, px - tail)
                p.layer(clip: CGRect(x: x, y: ruler, width: max(0, px - x), height: H - ruler), multiply: true)
                let glow = Painter.Glow(x0: px - tail, x1: px - tail * 0.45, x2: px)
                for s in seen { p.alpha = s.o * lerp(1, 0.62, n); ribbon(p, s.i, t0, pos + 0.001, width, colour[s.i], glow) }
            }
            if n > 0.01 {
                p.layer(clip: CGRect(x: edge, y: ruler, width: W, height: H))
                let beat = score.bars[score.bar(pos)].bpm / 60, rise = 0.05 * beat, fall = 0.22 * beat
                for s in seen {
                    let l = score.lines[s.i], top = v.oy + rows[s.i].y * sp
                    var z = seek(l.notes, pos - l.longest - fall) { $0.at }
                    while z < l.notes.count, l.notes[z].at <= pos + 0.004 {
                        let w = l.notes[z]; z += 1
                        if w.stop + fall < pos { continue }
                        let sounds = w.stop > pos + 0.004, h = l.heads[w.head]
                        p.alpha = s.o * n * (sounds ? clamp(0.35 + (pos - w.at) / rise, 0, 1) : 1 - (pos - w.stop) / fall)
                        p.glyph(h.glyph, v.ox + h.x * v.k, top + h.y * v.k, sp, .red)
                    }
                }
            }
        }
        p.layer(clip: CGRect(x: edge, y: ruler, width: W, height: H))
        p.alpha = px < v.left - 4 && a > 0.5 ? 0 : 1
        p.line(px, ruler, px, H, 2, .red)
        p.layer(); p.alpha = 1
    }

    private func edges(_ p: Painter, _ seen: [Seen], _ b0: Int, _ b1: Int, _ barX: (Int) -> Double) {
        let sp = v.sp, a = v.a, n = v.n, pl = v.left, gut = column(p), small = sp * v.sign
        if a > 0.3 {
            let o = (a - 0.3) / 0.7
            p.alpha = o; p.rect(0, ruler, pl - 6, H, .paper); p.fade(pl - 6, ruler, 18, H, .paper, 1, .paper, 0)
            let t = max(0, timeAt(pl + 4)), bar = score.bar(t); var lastY = -99.0
            for s in seen.sorted(by: { rows[$0.i].y < rows[$1.i].y }) where rows[s.i].show >= 0.3 {
                let l = score.lines[s.i], r = rows[s.i], y = v.oy + r.y * sp
                if n > 0.01 {
                    p.alpha = o * n * r.show
                    let first = y + 2 * (sp - small), end = lerp(pl + 2, pl - 10, clamp((1 - v.sign) / 0.08, 0, 1))
                    for j in 0..<5 { p.line(gut, first + Double(j) * small, end, first + Double(j) * small, max(0.5, small * 0.11), .staff) }
                    let (sign, at, shift): (String, Double, Int) = switch l.clef(bar: bar + 1, beat: t - score.bars[bar].start) {
                    case "bass": ("E062", 1, -2)
                    case "alto": ("E05C", 2, -1)
                    case "tenor": ("E05C", 1, 1)
                    case "treble8": ("E052", 3, 0)
                    case "drum": ("", 0, 0)
                    default: ("E050", 3, 0)
                    }
                    if sign.isEmpty { for x in [1.1, 1.9] { p.rect(gut + x * small, first + small, 0.45 * small, 2 * small, .ink) } }
                    else if let g = score.glyph(sign) { p.glyph(g, max(gut + small * 0.5, 5), first + at * small, small, .ink) }
                    let f = score.key(l, bar: bar)
                    if f != 0, let g = score.glyph(f < 0 ? "E260" : "E262") {
                        for j in 0..<min(7, abs(f)) {
                            var h = (f < 0 ? [4, 7, 3, 6, 2, 5, 1] : [8, 5, 9, 6, 3, 7, 4])[j] + shift; if h > 9 { h -= 7 }
                            p.glyph(g, gut + small * (3.5 + Double(j) * 1.02), first + Double(8 - h) * small / 2, small, .ink)
                        }
                    }
                }
                p.alpha = o * r.show * max(0.45, s.o)
                p.rect(side, y, 3, 4 * sp, colour[s.i])
                // a name stands whole between the strip and the overview, on its own staff, or not at all
                let mid = y + 2 * sp + (brief ? 4 : 5), ny = clamp(mid, ruler + 14, H - foot - 35)
                if abs(ny - mid) > max(0, 2 * sp - 5) || ny - lastY < 11 { continue }
                lastY = ny; p.text(brief ? l.short : l.name, .sans, n > 0.5 || sp > 5 ? (brief ? 12 : 14) : 11, side + 8, ny.rounded(), colour[s.i], halo: true)
            }
        }
        // the ruler: tempo words and bar numbers
        p.alpha = 1; p.rect(0, 0, W, ruler, .paper)
        let base = ruler - 9, w = barX(b0 + 1) - barX(b0), avg = (barX(min(score.bars.count, b1 + 1)) - barX(b0)) / Double(b1 + 1 - b0)
        let by = [1, 2, 5, 10, 20, 50, 100].first { Double($0) * min(w > 0 ? avg : 1e9, avg) > 38 } ?? 100
        var said: [(Double, Double)] = []
        if sp > 1.6 {
            p.alpha = 1
            for t in score.tempo where t.bar - 1 >= b0 && t.bar - 1 <= b1 {
                let x = max(barX(t.bar - 1) + 26, said.last.map { $0.1 + 4 } ?? -1e9)
                p.text(t.text, .bold, 14, x, base, .ink)
                var e = x + (t.text.isEmpty ? 0 : p.width(t.text, .bold, 14) + 10)
                if let q = t.equal { e = equal(p, q, e, base - 1) }
                said.append((x - 4, e + 8))
            }
        }
        p.alpha = lerp(0.8, 1, a); var free = -1e9
        for b in b0...b1 {
            let no = b + 1; if no % by != 0, !(no == 1 && by < 10) { continue }
            let x = barX(b) + 3; if x < max(2, free) || x > W - 14 || said.contains(where: { x + 20 > $0.0 && x < $0.1 }) { continue }
            p.text("\(no)", .sans, 12, x, base, .quiet); free = x + p.width("\(no)", .sans, 12) + 4
        }
        if a < 0.75 {
            p.alpha = 1 - a / 0.75; let size = phone ? 12.0 : 14.0
            // from the right: a name that would touch later ones stands above them, so no upright runs through a name
            var placed: [(x: Double, from: Double, to: Double, j: Int)] = []
            func place(_ name: String, _ x: Double, _ from: Double, _ to: Double, _ j: Int, short: Bool = false) {
                placed.append((x, from, to, j)); let y = bottom - 8 - Double(j) * 18
                p.rect(x, y - 12, 1.5, 14 + (short ? 0 : Double(j) * 18), .ink); p.text(name, .sans, size, from, y, .ink)
            }
            var late: [(name: String, x: Double, from: Double, to: Double)] = []
            // the passages by name where there are few, else the scenes: a whole act of names would stand in front of the music
            let scenes = phone || score.places.filter { (0..<W).contains(barX($0.bar - 1)) }.count > 12
            for s in (scenes ? score.scenes.map { Score.Place(bar: $0.bar, name: $0.name) } : score.places).reversed() {
                let x = barX(s.bar - 1), wide = p.width(s.name, .sans, size)
                if x < W, x + 5 + wide > W - 6, xAt(score.total) <= W { late.append((s.name, x, x - 5 - wide, x - 5)); continue }
                place(s.name, x, x + 5, x + 5 + wide, placed.filter { $0.x < x + 11 + wide }.map { $0.j + 1 }.max() ?? 0)
            }
            // no room before the edge: the name stands left of its upright, above the others there, and the upright stays short so that it runs through none of them
            for s in late {
                let j = placed.filter { $0.x < s.to + 6 && $0.x > s.from - 4 || $0.from < s.to + 6 && $0.to > s.from - 4 }.map { $0.j + 1 }.max() ?? 0
                place(s.name, s.x, s.from, s.to, j, short: true)
            }
        }
        p.alpha = 1
    }
    /// "Three quarters equal two quarters", in small notes.
    private func equal(_ p: Painter, _ q: [String], _ x: Double, _ y: Double) -> Double {
        var x = x
        for (i, s) in q.enumerated() {
            if i > 0 { p.text("=", .bold, 14, x, y, .ink); x += 14 }
            for _ in 0..<(s.first?.wholeNumberValue ?? 1) {
                if s.contains("h") { p.line(x + 2.6, y - 2.5, x + 5.4, y - 3.5, 5.8, .ink, round: true); p.line(x + 2.6, y - 2.5, x + 5.4, y - 3.5, 2.8, .paper, round: true) }
                else { p.line(x + 2.6, y - 2.5, x + 5.4, y - 3.5, 5.2, .ink, round: true) }
                p.line(x + 7.4, y - 4, x + 7.4, y - 15, 1.4, .ink)
                if s.contains(".") { p.dot(x + 12, y - 3, 1.4, .ink) }
                x += 11
            }
            x += s.contains(".") ? 7 : 3
        }
        return x
    }
}
