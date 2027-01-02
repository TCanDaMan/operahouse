import AVFoundation
import Observation
import SwiftUI

/// What there is to find: composers, the opera with its places, acts, tunes and listening paths. Made by tools/library from the web page's own lists.
struct Library: Decodable {
    struct Composer: Decodable { let name, text: String }
    /// One of the places in the drawing of the whole opera.
    struct Place: Decodable { let short: String; let wide: Double; let title, text, act: String; let scenes: [Int]; let tunes: [String] }
    struct Act: Decodable, Identifiable { let id, name: String; let scenes: [Scene] }
    struct Scene: Decodable { let name: String; let from, to: Int; let text: String }
    struct Spot: Decodable { let act: String; let scene, bar: Int }
    struct Tune: Decodable, Identifiable {
        let id, name, text, tint: String
        /// [beat, length, pitch]
        let notes: [[Double]]
        /// What is said about it in the prelude, for the three levels.
        let prelude: [String]
        let spots: [Spot]
        var colour: Ink { Ink(UInt32(tint, radix: 16) ?? 0x182e2b) }
    }
    struct Row: Decodable { let name, meta: String; let act: String?; let bar: Int?; let lines: [String]?; let tune: String? }
    struct Link: Decodable { let name, url: String }
    struct Part: Decodable { let title, text: String; let rows: [Row]; let link: Link? }
    struct Path: Decodable { let name: String; let parts: [Part] }
    struct Kind: Decodable { let id, name: String }
    /// A name or word and what it means. `forms`: how it stands in a text.
    struct Entry: Decodable, Identifiable {
        struct At: Decodable { let act: String; let bar: Int; let line: String? }
        let id, kind, name, text, hear: String
        let forms: [String]
        let at: At?
        let tune: String?
        let drawn: Bool
        /// How well it answers a search: 2 by its name, 1 by its text, 0 not at all.
        func answers(_ asked: String) -> Int {
            let q = asked.trimmingCharacters(in: .whitespaces)
            return q.isEmpty || ([name] + forms).contains { $0.localizedStandardContains(q) } ? 2 : q.count > 3 && text.localizedStandardContains(q) ? 1 : 0
        }
    }

    let composer: Composer
    let places: [Place]
    let acts: [Act]
    let tunes: [Tune]
    let contours: [String: [Double]]
    let paths: [Path]
    let kinds: [Kind]
    let entries: [Entry]
    /// The entries shown as a row of portraits.
    let people: [String]
    /// Finds every form of every entry, the longest first.
    let terms: String

    var span: Double { places.reduce(0) { $0 + $1.wide } }
    func act(_ id: String) -> Act? { acts.first { $0.id == id } }
    func tune(_ id: String) -> Tune? { tunes.first { $0.id == id } }
    func entry(_ id: String) -> Entry? { entries.first { $0.id == id } }
    /// The text with a dotted line under the first place of each known name or word, but for the entry the text belongs to.
    func marked(_ text: String, own: String? = nil) -> AttributedString {
        var out = AttributedString(), had: Set<String> = own.map { [$0] } ?? [], last = text.startIndex
        guard let find = Library.finder(terms) else { return AttributedString(text) }
        for m in find.matches(in: text, range: NSRange(text.startIndex..., in: text)) {
            guard let r = Range(m.range, in: text), let e = entries.first(where: { $0.forms.contains(text[r].replacingOccurrences(of: "'", with: "’")) }), had.insert(e.id).inserted else { continue }
            out += AttributedString(text[last..<r.lowerBound])
            var w = AttributedString(text[r]); w.link = URL(string: "word://\(e.id)"); w.swiftUI.foregroundColor = .ink; w.swiftUI.underlineStyle = Text.LineStyle(pattern: .dot, color: .dim)
            out += w; last = r.upperBound
        }
        return out + AttributedString(text[last...])
    }
    private static var found: (String, NSRegularExpression)?
    private static func finder(_ p: String) -> NSRegularExpression? {
        if let f = found, f.0 == p { return f.1 }
        guard let r = try? NSRegularExpression(pattern: p) else { return nil }
        found = (p, r); return r
    }
    /// Where a bar stands in the drawing, from 0 to 1.
    func along(_ id: String, _ bar: Int) -> Double? {
        var x = 0.0
        for p in places {
            if p.act == id, let a = act(id), let i = p.scenes.first, let j = p.scenes.last, a.scenes.indices.contains(i), a.scenes.indices.contains(j) {
                let from = a.scenes[i].from, to = a.scenes[j].to
                if bar >= from, bar <= to { return (x + Double(bar - from) / Double(to - from + 1) * p.wide) / span }
            }
            x += p.wide
        }
        return nil
    }
}

enum Stop: Hashable { case opera, words, act(String), tune(String), path(Int) }

/// Going from place to place, into the music, and back to where you were.
@Observable final class Guide {
    @ObservationIgnored let library: Library
    @ObservationIgnored let player: Player
    var path: [Stop] = [.opera]
    /// The player is on the glass, over the page it was opened from.
    var open = false
    /// The place in the drawing whose card shows. There is always one, so the drawing explains itself.
    var place = 0
    var lit: String?
    private(set) var ringing: String?
    /// The bar where the music was left, or none.
    private(set) var left: Int?
    @ObservationIgnored private var bell: AVAudioPlayer?
    @ObservationIgnored private var turn = 0

    init?(player: Player) {
        guard let u = Bundle.main.url(forResource: "library", withExtension: "json"), let l = try? JSONDecoder().decode(Library.self, from: Data(contentsOf: u)) else { return nil }
        library = l; self.player = player
        let b = UserDefaults.standard.integer(forKey: "left"); left = b > 1 && b <= player.score.bars.count ? b : nil
    }

    enum Reach { case here, away, none }
    /// The music in the app so far is the first act up to the last bar of the score. All of it but the prelude is downloaded.
    func reach(_ act: String, _ bar: Int) -> Reach {
        guard act == "act1", bar >= 1, bar <= player.score.bars.count else { return .none }
        return player.score.seconds(player.score.bars[bar - 1].start) < player.score.seam.cut - 0.05 || player.store.act.state == .here ? .here : .away
    }
    func enter(_ bar: Int, lines: [String] = []) { hush(); player.enter(bar: bar, lines: lines); open = true }
    /// Back from the player to the page.
    func close() {
        player.stop(); open = false
        let b = player.score.bar(player.pos) + 1; left = b > 1 && player.pos < player.score.total - 1 ? b : nil
        UserDefaults.standard.set(left ?? 0, forKey: "left")
    }

    /// A tune by itself, on the piano.
    func ring(_ id: String) {
        hush()
        guard let u = Bundle.main.url(forResource: "tune-\(id)", withExtension: "m4a"), let p = try? AVAudioPlayer(contentsOf: u) else { return }
        try? AVAudioSession.sharedInstance().setCategory(.playback, mode: .default); try? AVAudioSession.sharedInstance().setActive(true)
        guard p.play() else { return }
        bell = p; ringing = id; let mine = turn
        DispatchQueue.main.asyncAfter(deadline: .now() + p.duration) { [weak self] in if self?.turn == mine { self?.hush() } }
    }
    func hush() { turn += 1; bell?.stop(); bell = nil; if ringing != nil { ringing = nil } }
    /// The beat of the tune that sounds now.
    var beat: Double { bell.map { ($0.currentTime - 0.08) / 0.62 } ?? -1 }
}
