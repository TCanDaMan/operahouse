import MediaPlayer
import Observation
import SwiftUI

/// Everything the buttons and the music share: where we are, who is in front, and how the page is shown.
@Observable final class Player {
    static let appName = "Orchestra Buddy"

    @ObservationIgnored let score: Score
    @ObservationIgnored let stage: Stage
    @ObservationIgnored let sound: Sound
    @ObservationIgnored let store = Store()
    @ObservationIgnored weak var surface: ScoreSurface?
    @ObservationIgnored private let kept = UserDefaults.standard
    @ObservationIgnored private var fresh = true
    @ObservationIgnored private var lastSlow = 0.0
    @ObservationIgnored private var hintTurn = 0

    // what the buttons show
    private(set) var playing = false
    private(set) var wide = true
    private(set) var knobX = 0.0
    private(set) var loud = 0.0
    private(set) var progress = 0.0
    private(set) var passage = 0
    private(set) var scene = 0
    /// Counts how often music was asked for that is not on the device: the page then shows what can be downloaded.
    private(set) var missed = 0
    private(set) var lights: [Float]
    private(set) var above: [Int] = []
    private(set) var below: [Int] = []
    private(set) var hint = ""
    private(set) var pins: Set<Int> = []
    private(set) var held: Set<Int> = []
    var every: Bool { didSet { kept.set(!every, forKey: "playing-now"); playersChanged() } }
    var look: Look { didSet { kept.set(look.rawValue, forKey: "look"); stage.look = look; stage.auto = true; surface?.need() } }
    var depth: Int { didSet { kept.set(depth, forKey: "depth") } }
    var piano = false { didSet { if piano != oldValue { let was = playing; stop(); sound.use(piano ? .piano : .orchestra); if was { start() } } } }

    /// Off until it is asked for: the full recording in lossless instead of 320 kbps.
    var lossless: Bool { didSet { if lossless != oldValue { kept.set(lossless, forKey: "lossless"); sound.lossless = lossless; if store.lossless.state == .here { let was = playing; stop(); sound.use(piano ? .piano : .orchestra); if was { start() } } } } }

    var front: Set<Int> { held.isEmpty ? pins : held }
    @ObservationIgnored var pos = 0.0 { didSet { pos = clamp(pos, 0, score.total - 0.01); stage.pos = pos } }

    init(score: Score) {
        self.score = score; stage = Stage(score: score); sound = Sound(seam: score.seam)
        lights = score.lines.map { _ in 0 }
        every = !kept.bool(forKey: "playing-now"); lossless = kept.bool(forKey: "lossless")
        look = kept.object(forKey: "look").flatMap { $0 as? Int }.flatMap(Look.init) ?? .both
        depth = min(2, max(0, kept.integer(forKey: "depth")))
        stage.look = look; stage.every = every
        if lossless { sound.lossless = true; sound.use(.orchestra) }
        sound.interrupted = { [weak self] in self?.halt() }
        sound.ended = { [weak self] in self?.finish() }
        remote()
        store.changed = { [weak self] gone in self?.stocked(gone) }
        store.look()
    }

    /// Lossless is fetched when it is chosen; until it is here 320 kbps plays. Without it, or after Cancel, the choice stands at 320 kbps.
    func quality(lossless on: Bool) { lossless = on; if on, store.lossless.standing == .away { store.fetch(store.lossless) } }

    // MARK: playing

    /// Recordings have come or gone. What plays from a file that is still there plays on, and the new ones are used from the next start.
    private func stocked(_ gone: Bool) { if gone { stop() }; stale = true; if playing { sound.join(); if sound.goesOn { sound.lean(ids(front)) } } else { restock() } }
    @ObservationIgnored private var stale = false
    private func restock() { if stale { stale = false; sound.renew() } }
    /// Without the scenes' recording the music ends with the prelude.
    private func time(_ s: Double) -> Double { score.time(seconds: sound.goesOn ? s : min(s, score.seam.cut - 0.01)) }

    func toggle() { playing ? stop() : { if wide { dive() }; start() }() }
    func start() {
        if pos >= score.total - 0.1 { pos = 0 }
        if !sound.goesOn, score.seconds(pos) >= score.seam.cut - 0.05 { missed += 1; return }
        guard sound.play(from: score.seconds(pos), front: ids(front)) else { say("The sound could not start. Tap to try again.", 5); return }
        playing = true; stage.on = true; fresh = false; quiet()
        UIApplication.shared.isIdleTimerDisabled = true
        card(); surface?.need()
    }
    func stop() {
        guard playing else { return }
        // no frames are drawn while the screen is locked, so the place is taken from the sound
        pos = time(sound.place)
        sound.stop(); playing = false; stage.on = false; restock()
        UIApplication.shared.isIdleTimerDisabled = false
        card(); surface?.need()
    }
    /// Counts every stop that a hand moving through the music must not undo.
    @ObservationIgnored private(set) var halts = 0
    /// Headphones pulled out, a call, or pause on the lock screen: stop, and stay stopped when the finger leaves the glass.
    private func halt() { halts += 1; stop() }
    /// The notes are over before the hall is: the last chord rings out.
    private func finish() {
        guard playing else { return }
        let all = sound.goesOn; stop()
        if all { pos = score.total } else if sound.goesOn { pos = score.time(seconds: score.seam.cut); start(); return }  // the rest came in the meantime
        card()
    }
    /// Called before every frame.
    func tick(now: Double, dt: Double) {
        if playing {
            let s = sound.heard
            // the act came while the prelude played, and could not line up behind it (Sound.join): it takes over where the prelude's recording would turn to its concert ending
            if stale, !sound.goesOn, store.act.state == .here, s >= score.seam.fade[0] - 0.3 { stop(); start(); return regroup() }
            if s >= (sound.goesOn ? max(score.lastSecond, sound.length) : sound.length) { finish() } else { pos = time(s) }
            sound.settle(dt)
        }
        regroup()
    }
    /// Called after every frame, for the parts that ride along with the music.
    func drawn(now: Double) {
        let x = clamp(stage.xAt(pos), 34, max(34, stage.W - 34)); if abs(x - knobX) > 0.2 { knobX = x }
        guard now - lastSlow > 0.05 || !playing else { return }
        lastSlow = now
        let p = pos / score.total; if abs(p - progress) > 0.0004 { progress = p }
        let bar = score.bar(pos) + 1, i = score.passages.lastIndex { $0.bar <= bar } ?? 0; if i != passage { passage = i }
        let n = score.scene(bar: bar - 1); if n != scene { scene = n }
        var next = [Float](repeating: 0, count: score.lines.count), most: Float = 0
        if playing || stage.dragging {
            for (i, l) in score.lines.enumerated() {
                let z = OrchestraBuddy.seek(l.notes, pos + 0.0101) { $0.at } - 1
                if z >= 0, l.notes[z].stop > pos { next[i] = ((0.45 + Float(l.notes[z].loud) * 0.7) * 12).rounded() / 12; most = max(most, Float(l.notes[z].loud)) }
            }
        }
        if next != lights { lights = next }
        let m = playing ? (Double(most) * 20).rounded() / 20 : 0; if m != loud { loud = m }
        let h = stage.hidden(); if h.above != above { above = h.above }; if h.below != below { below = h.below }
    }

    #if PROBE
    /// For measuring only: launched with `-probe-from 620`, it plays by itself from there, with `-probe-line cl1` (or `hn1,tb1`) in front, or with `-probe-piano YES` the piano version.
    func probe() {
        guard kept.object(forKey: "probe-from") != nil else { return }
        DispatchQueue.main.asyncAfter(deadline: .now() + 2) { [self] in
            piano = kept.bool(forKey: "probe-piano"); pos = score.time(seconds: kept.double(forKey: "probe-from")); dive()
            if let ids = kept.string(forKey: "probe-line")?.split(separator: ",").map(String.init) { pin(score.lines.indices.filter { ids.contains(score.lines[$0].id) }) }
            if kept.bool(forKey: "probe-join") { sound.alone(); DispatchQueue.main.asyncAfter(deadline: .now() + 4) { [self] in sound.join() } }  // the scenes arrive four seconds later
            sound.mark("start"); start()
            // `-probe-seeks 300,6392` jumps there, one every 1.7 seconds (or `-probe-pace 0.05`), and then stops; `-probe-tastes YES` moves through the music by hand after that
            let to = kept.string(forKey: "probe-seeks")?.split(separator: ",").compactMap { Double($0) } ?? []
            // `-probe-sleep YES` stops after three seconds, lets the engine go to sleep and starts again
            if kept.bool(forKey: "probe-sleep") {
                DispatchQueue.main.asyncAfter(deadline: .now() + 3) { [self] in stop() }
                DispatchQueue.main.asyncAfter(deadline: .now() + 36) { [self] in pos = score.time(seconds: 405.3); sound.mark("start"); start() }
            }
            guard !to.isEmpty else { return }
            let pace = kept.object(forKey: "probe-pace") == nil ? 1.7 : kept.double(forKey: "probe-pace")
            for (i, t) in to.enumerated() { DispatchQueue.main.asyncAfter(deadline: .now() + pace * Double(i + 1)) { [self] in sound.mark("seek"); seek(score.time(seconds: t)) } }
            DispatchQueue.main.asyncAfter(deadline: .now() + pace * Double(to.count) + 1.7) { [self] in
                sound.mark("stop"); stop()
                guard kept.bool(forKey: "probe-tastes") else { return }
                let ids = (kept.string(forKey: "probe-line") ?? "vn1,va1,vc1").split(separator: ",").map(String.init), at = score.seconds(pos)
                for i in 0..<30 { DispatchQueue.main.asyncAfter(deadline: .now() + 1 + 0.1 * Double(i)) { [self] in for id in ids { sound.taste(id, at: at + 0.1 * Double(i), for: 0.45, loud: 0.6) } } }
            }
        }
    }
    #endif

    // MARK: which players are on the page

    private func ids(_ s: Set<Int>) -> [String] { s.map { score.lines[$0].id } }
    @ObservationIgnored private var around: [Bool] = []
    /// What the answer below depends on. It is worked out again only when one of these changes.
    private struct Asked: Equatable { let block, scene: Int; let wide, every, phone: Bool; let pins, front: Set<Int> }
    @ObservationIgnored private var asked: Asked?
    /// All players: everyone this scene needs. Playing now: whoever plays in these four bars or the next one. The page changes only where four new bars begin, and someone who has stopped stays for four more.
    func regroup() {
        if !held.isEmpty, held.allSatisfy({ stage.shown[$0] }) { return }
        let bar = score.bar(pos), scene = score.scene(bar: bar), passage = stage.passage
        let ask = Asked(block: bar & ~3, scene: scene, wide: wide, every: every, phone: stage.phone, pins: pins, front: front)
        if ask == asked { return }
        asked = ask
        var want = [Bool](repeating: true, count: score.lines.count)
        if !wide, every {
            want = score.scenes[scene].has.enumerated().map { $1 || front.contains($0) || pins.contains($0) }
            stage.passage = score.bars(ofScene: scene)
        } else if !wide {
            if !pins.isEmpty { want = want.indices.map { front.contains($0) || pins.contains($0) } }
            else {
                let b = score.bar(pos) & ~3, a = score.bars[b].start, z = score.bars[min(score.bars.count - 1, b + (stage.phone ? 4 : 5))].start + 0.01
                let keep = score.bars[max(0, b - 4)].start
                want = score.lines.enumerated().map { i, l in
                    let since = around.isEmpty || !around[i] ? a : keep
                    return front.contains(i) || l.notes.contains { $0.at < z && $0.stop > since }
                }
                if !want.contains(true) { want = around.isEmpty ? want.indices.map { $0 < 2 } : around }
                around = want
            }
        }
        // the space between the rows follows the music, also when the players stay the same
        if !every, !wide { let b = bar & ~3; stage.passage = max(0, b - 4)..<min(score.bars.count, b + 13) }
        if want != stage.shown || stage.passage != passage {
            stage.shown = want; stage.arrange()
            // a new scene has its own rows: go where the music is
            if every, !wide, stage.passage != passage, !passage.isEmpty { stage.focus(pos, stage.dragging ? 0 : 0.9, now: CACurrentMediaTime()) }
            surface?.need()
        }
    }
    private func playersChanged() {
        stage.every = every; stage.auto = true; around = []; asked = nil
        if wide { dive() } else { regroup(); stage.arrange(); stage.visit(pos, 0.7, now: CACurrentMediaTime()) }
        surface?.need()
    }
    func hold(_ lines: Set<Int>) { guard lines != held else { return }; held = lines; lead() }
    func pin(_ lines: [Int]) {
        if lines.allSatisfy(pins.contains) { pins.subtract(lines) } else { pins.formUnion(lines) }
        lead()
        let names = pins.sorted().map { score.lines[$0].name }
        say(names.isEmpty ? "Everyone is equal again." : names.formatted(.list(type: .and)) + " in front. Tap again to put " + (names.count > 1 ? "them" : "it") + " back.", 3.6)
    }
    private func lead() { stage.front = front; sound.lean(ids(front)); regroup(); surface?.need() }

    // MARK: going in and out

    func setWide(_ w: Bool) { guard w != wide else { return }; wide = w; stage.wide = w; around = []; asked = nil; regroup(); stage.arrange() }
    func dive() { stage.auto = true; setWide(false); stage.visit(pos, 1.5, now: CACurrentMediaTime()); surface?.need() }
    func out() { pins = []; lead(); stage.auto = true; setWide(true); stage.whole(1.3, now: CACurrentMediaTime()); surface?.need() }
    /// In from a page, at one bar, with these players in front.
    func enter(bar: Int, lines: [String]) {
        stop(); held = []; pins = Set(score.lines.indices.filter { lines.contains(score.lines[$0].id) })
        pos = score.bars[max(0, min(score.bars.count - 1, bar - 1))].start; stage.auto = true; setWide(false); lead(); stage.visit(pos, 0, now: CACurrentMediaTime()); start()
    }
    /// After a pinch: far enough out is the whole piece, far enough in is the page.
    func pinched() {
        let sp = stage.cam.sp, lo = stage.least
        if wide ? sp > lo * 2.4 : sp < lo * 1.5 { setWide(!wide) }
        if sp <= lo * 1.05 { stage.auto = true }
        surface?.need()
    }
    func seek(_ t: Double, resume: Bool = true) {
        let was = playing && resume; stop(); pos = t; regroup(); if was { start() }; card(); surface?.need()
    }
    /// After a jump: the page goes to whoever plays there.
    func arrive() { if every, !wide { stage.focus(pos, 0.7, now: CACurrentMediaTime()); surface?.need() } }
    func show(_ i: Int, up: Bool) { stage.scroll(to: i, up: up, now: CACurrentMediaTime()); surface?.need() }
    /// A tap on the music.
    func tap(x: Double) {
        if playing { return stop() }
        let t = stage.timeAt(x)
        if wide { pos = t; dive() } else if abs(x - stage.xAt(pos)) > 90, !fresh { pos = t; regroup() }
        start()
    }

    // MARK: hints

    func say(_ s: String, _ seconds: Double) {
        hintTurn += 1; let turn = hintTurn; hint = s
        DispatchQueue.main.asyncAfter(deadline: .now() + seconds) { [weak self] in if self?.hintTurn == turn { self?.hint = "" } }
    }
    func quiet() { if !hint.isEmpty { hintTurn += 1; hint = "" } }

    // MARK: the lock screen

    private func remote() {
        let c = MPRemoteCommandCenter.shared()
        c.playCommand.addTarget { [weak self] _ in self?.start(); return .success }
        c.pauseCommand.addTarget { [weak self] _ in self?.halt(); return .success }
        c.togglePlayPauseCommand.addTarget { [weak self] _ in if self?.playing == true { self?.halt() } else { self?.toggle() }; return .success }
        c.changePlaybackPositionCommand.addTarget { [weak self] e in
            guard let self, let e = e as? MPChangePlaybackPositionCommandEvent else { return .commandFailed }
            self.seek(self.score.time(seconds: e.positionTime)); self.arrive(); return .success
        }
    }
    private func card() {
        MPNowPlayingInfoCenter.default().nowPlayingInfo = [
            MPMediaItemPropertyTitle: "\(score.work): \(score.title)", MPMediaItemPropertyArtist: score.composer,
            MPMediaItemPropertyPlaybackDuration: max(score.lastSecond, sound.length), MPNowPlayingInfoPropertyElapsedPlaybackTime: score.seconds(pos),
            MPNowPlayingInfoPropertyPlaybackRate: playing ? 1.0 : 0.0]
        MPNowPlayingInfoCenter.default().playbackState = playing ? .playing : .paused
    }
}
