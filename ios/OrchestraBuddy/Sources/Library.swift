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

    let composer: Composer
    let places: [Place]
    let acts: [Act]
    let tunes: [Tune]
    let contours: [String: [Double]]
    let paths: [Path]

    var span: Double { places.reduce(0) { $0 + $1.wide } }
    func act(_ id: String) -> Act? { acts.first { $0.id == id } }
    func tune(_ id: String) -> Tune? { tunes.first { $0.id == id } }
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

enum Stop: Hashable { case opera, act(String), tune(String), path(Int) }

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

    /// The music in the app so far is the first act up to the last bar of the score.
    func plays(_ act: String, _ bar: Int) -> Bool { act == "act1" && bar >= 1 && bar <= player.score.bars.count }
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
