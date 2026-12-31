import Foundation

/// The file made by tools/make_data.py: notes, engraving, clock and texts of one piece.
private struct Raw: Decodable {
    struct Bar: Decodable { let num, den, key: Int; let bpm, start, x: Double }
    struct Tempo: Decodable { let bar: Int; let text: String; let equal: [String]? }
    struct Glyph: Decodable { let name, path: String }
    struct Word: Decodable { let x, y: Double; let s: String }
    struct Clef: Decodable {
        let bar: Int, beat: Double, name: String
        init(from d: Decoder) throws {
            var c = try d.unkeyedContainer()
            bar = try c.decode(Int.self); beat = try c.decode(Double.self); name = try c.decode(String.self)
        }
    }
    struct Line: Decodable {
        let id, name, short, kind, clef: String
        let clefs: [Clef]
        let shifts: [[Int?]]
        let reach: [[Int]]
        let notes, glyphs, strokes, beams, slurs, hairpins, dots: [[Double]]
        let words: [Word]
        let sung: [Syllable]
    }
    struct Syllable: Decodable {
        let note: Int, text: String, goesOn: Bool, over: Int
        init(from d: Decoder) throws {
            var c = try d.unkeyedContainer()
            note = try c.decode(Int.self); text = try c.decode(String.self); goesOn = try c.decode(Bool.self); over = try c.decode(Int.self)
        }
    }
    struct Wash: Decodable {
        let at: Double, colour: UInt32
        init(from d: Decoder) throws {
            var c = try d.unkeyedContainer()
            at = try c.decode(Double.self); colour = UInt32(try c.decode(String.self), radix: 16) ?? 0xffffff
        }
    }
    struct Scene: Decodable { let bar: Int; let name: String; let lines: [String] }
    struct Seat: Decodable { let name: String; let lines: [String] }
    struct Place: Decodable { let bar: Int; let name: String }
    struct Passage: Decodable { let bar: Int; let name: String; let text: [String] }
    let title, work, composer, about: String
    let total, end: Double
    let seam: Score.Seam
    let wash: [Wash]
    let scenes: [Scene]
    let bars: [Bar]
    let map, clock: [[Double]]
    let tempo: [Tempo]
    let glyphs: [Glyph]
    let lines: [Line]
    let places: [Place]
    let passages: [Passage]
    let seats: [[Seat]]
}

/// What is wrong with a music file, and where.
struct Faulty: Error, CustomStringConvertible { let description: String }

extension Raw {
    /// Everything the app takes for granted later on, looked at once, so that a faulty file gives a message and not a crash.
    func check() throws {
        func must(_ ok: Bool, _ what: @autoclosure () -> String) throws { if !ok { throw Faulty(description: what()) } }
        func rising(_ a: [[Double]]) -> Bool { a.count > 1 && a.allSatisfy { $0.count == 2 } && zip(a, a.dropFirst()).allSatisfy { $0[0] < $1[0] } }
        let ids = Set(lines.map(\.id)), known = 1...max(1, bars.count)
        try must(!bars.isEmpty && total > 0 && end > bars[0].x, "no bars, or no length")
        try must(rising(map) && rising(clock), "the tables of places and times must rise")
        try must(zip(clock, clock.dropFirst()).allSatisfy { $0[1] < $1[1] }, "the seconds must rise")
        try must(ids.count == lines.count && !lines.isEmpty, "two players share one id")
        try must(Set(glyphs.map(\.name)).count == glyphs.count, "a sign is there twice")
        try must(seam.fade.count == 2 && seam.fade[0] < seam.fade[1], "the crossing needs a beginning and an end")
        try must(scenes.first?.bar == 1 && scenes.allSatisfy { known.contains($0.bar) && ids.isSuperset(of: $0.lines) }, "scenes: a bar or a player that is not there")
        try must(passages.first?.bar == 1 && passages.allSatisfy { known.contains($0.bar) && $0.text.count == 3 }, "passages: three texts each, the first at bar 1")
        try must(places.allSatisfy { known.contains($0.bar) } && tempo.allSatisfy { known.contains($0.bar) }, "a place or tempo at a bar that is not there")
        for s in seats.joined() { try must(!s.lines.isEmpty && ids.isSuperset(of: s.lines), "seat \(s.name): a player that is not there") }
        for l in lines {
            func ok(_ o: Bool, _ what: String) throws { try must(o, "\(l.id): \(what)") }
            func sign(_ d: Double) -> Bool { d >= 0 && Int(d) < glyphs.count }
            try ok(Stage.colours[l.kind] != nil, "unknown family \(l.kind)")
            try ok(!l.shifts.isEmpty && l.shifts.allSatisfy { $0.count == 2 }, "key")
            try ok(l.reach.count == 4 && l.reach.allSatisfy { $0.count == bars.count }, "reach, one number for every bar")
            for (i, n) in l.notes.enumerated() { try ok(n.count == 8 && sign(n[3]) && n[6] < Double(l.notes.count) && (i == 0 || l.notes[i - 1][0] <= n[0]), "note \(i)") }
            try ok(l.glyphs.allSatisfy { $0.count == 3 && sign($0[0]) }, "signs")
            try ok(l.strokes.allSatisfy { $0.count == 4 } && l.beams.allSatisfy { $0.count == 5 } && l.dots.allSatisfy { $0.count == 2 }, "strokes, beams or dots")
            try ok((l.slurs + l.hairpins).allSatisfy { !$0.isEmpty && $0.count % 2 == 0 }, "slurs or hairpins")
            try ok(l.sung.allSatisfy { l.notes.indices.contains($0.note) && $0.over < l.notes.count }, "sung words")
        }
    }
}

/// First index whose key is not below v. The list is sorted by that key.
@inline(__always)
func seek<T>(_ a: [T], _ v: Double, _ key: (T) -> Double) -> Int {
    var l = 0, r = a.count
    while l < r { let m = (l + r) >> 1; if key(a[m]) < v { l = m + 1 } else { r = m } }
    return l
}

/// One piece of music. Times are quarter notes from the start; x and y are engraving units, 40 to a staff space.
final class Score {
    struct Bar { let num, den, key: Int; let bpm, start, x: Double }
    struct Head { let at, x, y: Double; let glyph: Int }
    struct Note {
        let at, len: Double
        let midi: Double
        let x, end, y: Double
        let head: Int
        let loud: Double
        var next = -1
        var joined = false
        var stop: Double { at + len }
    }
    struct Curve { let p: [Double]; let a, z: Double }
    struct Stroke { let x0, y0, x1, y1: Double }
    struct Mark { let glyph: Int; let x, y: Double }
    struct Beam { let x0, y0, x1, y1, thick: Double }
    struct Word { let x, y: Double; let s: String }
    struct Tempo { let bar: Int; let text: String; let equal: [String]? }
    struct Place { let bar: Int; let name: String }
    struct Passage { let bar: Int; let name: String; let text: [String] }
    /// One syllable of the sung text under its note. `over`: the last note it is held over.
    struct Syllable { let head: Int; let text: String; let goesOn: Bool; let over: Int }
    /// A part of the piece, with the players and singers it needs.
    struct Scene { let bar: Int; let name: String; let has: [Bool] }
    /// Where the recording hands over to the sampled instruments, in seconds. Their files begin at `start`; the two cross between the ends of `fade`; a single line changes over at `line`.
    struct Seam: Decodable { let start, cut: Double; let fade: [Double]; let line: Double }
    struct Seat: Identifiable { let id: String; let name: String; let lines: [Int] }

    final class Line {
        /// `short`: as printed in orchestral scores, for narrow screens.
        let id, name, short, kind, clef: String
        let clefs: [(bar: Int, beat: Double, name: String)]
        /// How a line writes its key: steps added to the key from a bar on, or none for one that writes no key signature.
        let shifts: [(bar: Int, by: Int?)]
        /// How far the engraving reaches above and below the staff in each bar, in half staff spaces: notes alone, and with words and loudness marks.
        fileprivate(set) var notesUp: [Int]
        let marksUp, notesDown, marksDown: [Int]
        var heads: [Head] = []
        var notes: [Note] = []
        var longest = 0.0
        let marks: [Mark], stems: [Stroke], flats: [Stroke], beams: [Beam], slurs: [Curve], hairpins: [Curve]
        let dots: [Stroke], words: [Word], sung: [Syllable]
        var sings: Bool { !sung.isEmpty }
        fileprivate init(_ r: Raw.Line) {
            id = r.id; name = r.name; short = r.short; kind = r.kind; clef = r.clef; shifts = r.shifts.map { ($0[0] ?? 1, $0[1]) }
            clefs = r.clefs.map { ($0.bar, $0.beat, $0.name) }
            notesUp = r.reach[0]; marksUp = r.reach[1]; notesDown = r.reach[2]; marksDown = r.reach[3]
            marks = r.glyphs.map { Mark(glyph: Int($0[0]), x: $0[1], y: $0[2]) }
            let all = r.strokes.map { Stroke(x0: $0[0], y0: $0[1], x1: $0[2], y1: $0[3]) }
            stems = all.filter { $0.y0 != $0.y1 }; flats = all.filter { $0.y0 == $0.y1 }
            beams = r.beams.map { Beam(x0: $0[0], y0: $0[1], x1: $0[2], y1: $0[3], thick: $0[4]) }
            let curve: ([Double]) -> Curve = { p in
                let xs = stride(from: 0, to: p.count, by: 2).map { p[$0] }
                return Curve(p: p, a: xs.min()!, z: xs.max()!)
            }
            slurs = r.slurs.map(curve); hairpins = r.hairpins.map(curve)
            dots = r.dots.map { Stroke(x0: $0[0], y0: $0[1], x1: 0, y1: 0) }
            words = r.words.map { Word(x: $0.x, y: $0.y, s: $0.s) }
            sung = r.sung.map { Syllable(head: $0.note, text: $0.text, goesOn: $0.goesOn, over: $0.over) }
        }
        func clef(bar: Int, beat: Double) -> String {
            clefs.last { $0.bar < bar || $0.bar == bar && $0.beat <= beat + 0.002 }?.name ?? clef
        }
    }

    let title, work, composer, about: String
    let total, end: Double
    let seam: Seam
    /// The colours behind the picture of the whole piece, by place from 0 to 1.
    let wash: [(Double, Ink)]
    /// The pitches the picture of the whole piece has room for.
    let low, high: Double
    let scenes: [Scene]
    let bars: [Bar]
    let lines: [Line]
    let glyphs: [(name: String, path: String)]
    /// Which glyphs are loudness marks.
    let loudness: [Bool]
    let tempo: [Tempo]
    let places: [Place]
    let passages: [Passage]
    let seats: [[Seat]]
    private let map, clock: [(Double, Double)]
    private let glyphIndex: [String: Int]

    init(url: URL) throws {
        let r = try JSONDecoder().decode(Raw.self, from: Data(contentsOf: url)); try r.check()
        title = r.title; work = r.work; composer = r.composer; about = r.about; seam = r.seam; wash = r.wash.map { ($0.at, Ink($0.colour)) }; total = r.total; end = r.end
        let pitches = r.lines.flatMap { $0.notes.filter { $0[1] > 0 }.map { $0[2] } }
        low = min(28, (pitches.min() ?? 28) - 1); high = max(94, (pitches.max() ?? 94) + 1)
        bars = r.bars.map { Bar(num: $0.num, den: $0.den, key: $0.key, bpm: $0.bpm, start: $0.start, x: $0.x) }
        glyphs = r.glyphs.map { ($0.name, $0.path) }
        loudness = r.glyphs.map { $0.name.hasPrefix("E52") }
        glyphIndex = Dictionary(uniqueKeysWithValues: r.glyphs.enumerated().map { ($1.name, $0) })
        map = r.map.map { ($0[0], $0[1]) }; clock = r.clock.map { ($0[0], $0[1]) }
        tempo = r.tempo.map { Tempo(bar: $0.bar, text: $0.text, equal: $0.equal) }
        places = r.places.map { Place(bar: $0.bar, name: $0.name) }
        passages = r.passages.map { Passage(bar: $0.bar, name: $0.name, text: $0.text) }
        lines = r.lines.map(Line.init)
        scenes = r.scenes.map { s in Scene(bar: s.bar, name: s.name, has: r.lines.map { s.lines.contains($0.id) }) }
        let index = Dictionary(uniqueKeysWithValues: r.lines.enumerated().map { ($1.id, $0) })
        seats = r.seats.map { $0.map { s in Seat(id: s.name, name: s.name, lines: s.lines.compactMap { index[$0] }) } }
        for (line, raw) in zip(lines, r.lines) {
            // [at, sounding length, pitch, glyph, x, y, index of the note it runs into, loudness]
            var place = [Int](repeating: -1, count: raw.notes.count)
            for (i, n) in raw.notes.enumerated() {
                line.heads.append(Head(at: n[0], x: n[4], y: n[5], glyph: Int(n[3])))
                guard n[1] > 0 else { continue }
                place[i] = line.notes.count
                line.notes.append(Note(at: n[0], len: n[1], midi: n[2], x: n[4] + 24,
                                       end: Score.along(map, min(total, n[0] + n[1])) + 14, y: n[5], head: i, loud: n[7]))
            }
            for (i, n) in raw.notes.enumerated() where place[i] >= 0 && n[6] >= 0 {
                let to = place[Int(n[6])]
                line.notes[place[i]].next = to
                if to >= 0 { line.notes[to].joined = true }
            }
            // fermatas (E4C0) and trills (E566) stand taller than the reach counts them
            for m in line.marks where ["E4C0", "E566"].contains(glyphs[m.glyph].name) && m.y < 80 {
                let b = max(0, seek(bars, m.x + 0.5) { $0.x } - 1); line.notesUp[b] = max(line.notesUp[b], Int(((60 - m.y) / 20).rounded(.up)))
            }
            line.longest = line.notes.map(\.len).max() ?? 0
        }
    }

    /// Straight lines between the points of a sorted table.
    private static func along(_ a: [(Double, Double)], _ v: Double) -> Double {
        let i = max(1, min(a.count - 1, seek(a, v) { $0.0 })), p = a[i - 1], q = a[i]
        return p.1 + (q.1 - p.1) * (v - p.0) / (q.0 - p.0)
    }
    func x(_ t: Double) -> Double { Score.along(map, t) }
    func seconds(_ t: Double) -> Double { Score.along(clock, t) }
    func time(seconds s: Double) -> Double {
        let i = max(1, min(clock.count - 1, seek(clock, s) { $0.1 })), p = clock[i - 1], q = clock[i]
        return min(total, max(0, p.0 + (q.0 - p.0) * (s - p.1) / (q.1 - p.1)))
    }
    var lastSecond: Double { clock.last!.1 }
    /// The bar at a moment, counted from 0.
    func bar(_ t: Double) -> Int { max(0, seek(bars, t + 1e-6) { $0.start } - 1) }
    func key(_ line: Line, bar: Int) -> Int { ((line.shifts.last { $0.bar <= bar + 1 } ?? line.shifts[0]).by).map { bars[bar].key + $0 } ?? 0 }
    func scene(bar: Int) -> Int { scenes.lastIndex { $0.bar <= bar + 1 } ?? 0 }
    /// The bars of a scene, counted from 0.
    func bars(ofScene i: Int) -> Range<Int> { scenes[i].bar - 1..<(i + 1 < scenes.count ? scenes[i + 1].bar - 1 : bars.count) }
    func glyph(_ name: String) -> Int? { glyphIndex[name] }
}
