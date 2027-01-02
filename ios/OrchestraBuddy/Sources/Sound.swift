import AVFoundation
import os
import QuartzCore

/// The recording, and each player's own line from the same recording. A held line plays over the rest, which gets softer.
/// All files share one clock, so they are started on the same sample.
final class Sound {
    enum Version: String, CaseIterable { case orchestra = "orchestra", piano = "piano" }

    private var engine = AVAudioEngine()
    /// The two nodes of one start. A stop leaves them to fade out and the next start takes another deck, so that neither cuts into a sounding wave. Each has readers of its own: the one that fades is still reading.
    private final class Deck {
        let main, later: AVAudioPlayerNode
        var file, laterFile: AVAudioFile?
        var free = true
        init(_ a: AVAudioPlayerNode, _ b: AVAudioPlayerNode) { main = a; later = b }
    }
    private var decks: [Deck] = [], deck = 0
    private var main: AVAudioPlayerNode { decks[deck].main }
    /// The music after the prelude's recording: the scene's own, in files of its own. See tools/scene.
    private var later: AVAudioPlayerNode { decks[deck].later }
    private var laterFile: AVAudioFile?
    private let seam: Score.Seam
    private var crossing: Timer?
    private struct Lead { let node: AVAudioPlayerNode; let feed: Feed; var gain: Float; var target: Float }
    private var leads: [String: Lead] = [:]
    private var idle: [AVAudioPlayerNode] = []
    private var tasters: [AVAudioPlayerNode] = []
    private var nextTaster = 0
    /// So many tastes sound at once.
    private let voices = 6
    private let reader = DispatchQueue(label: "sound.reader", qos: .userInitiated)
    private var tasterFiles: [String: AVAudioFile] = [:]
    private var file: AVAudioFile?
    private var from = 0.0, begun = 0.0
    /// Where `from` lies in the main node's own count of samples, and in the count that all nodes share.
    private var zero = 0 as AVAudioFramePosition, origin = 0 as AVAudioFramePosition
    private var pulse = Pulse()
    /// Sets nodes running. Each waits for the mixer's next piece (10 to 20 ms), too long for the main thread.
    private let keeper = DispatchQueue(label: "sound.keeper", qos: .userInitiated)
    /// Where the music was at the last look, for when the engine is gone before anyone asks.
    private var last = 0.0
    /// Counts what makes a taste on its way out of date.
    private var tastes = 0
    private var rest: DispatchWorkItem?
    private var mainGain: Float = 1
    private(set) var playing = false
    private(set) var version = Version.orchestra
    var interrupted: (() -> Void)?
    var ended: (() -> Void)?

    static func url(_ name: String) -> URL? {
        if let u = within(name) { return u }
        return folders.withLock { $0.values.lazy.map { $0.appending(path: name + ".m4a") }.first { FileManager.default.fileExists(atPath: $0.path) } }
    }
    private static func within(_ name: String) -> URL? {
        #if DEBUG || PROBE
        // for the tests: launched with `-bare YES`, the app has only what it has before anything was downloaded; with `-bare lossless`, all but lossless
        if let bare = UserDefaults.standard.string(forKey: "bare"), name.contains("/"), bare != "lossless" || name.hasPrefix("lossless/") { return nil }
        #endif
        for ext in ["m4a", "mp3"] { if let u = Bundle.main.url(forResource: name, withExtension: ext, subdirectory: "Audio") { return u } }
        return nil
    }
    /// Is this recording part of the app itself?
    static func inside(_ name: String) -> Bool { within(name) != nil }
    /// The folders of downloaded recordings. Read from the reader's thread too.
    private static let folders = OSAllocatedUnfairLock(initialState: [String: URL]())
    static func know(_ id: String, _ u: URL) { folders.withLock { $0[id] = u } }
    static func forget(_ id: String) { _ = folders.withLock { $0.removeValue(forKey: id) } }
    /// Does the music go on after the prelude?
    var goesOn: Bool { laterFile != nil }
    /// After a download or a removal: every file is looked for anew.
    func renew() { reader.async { [self] in tasterFiles = [:] }; use(version) }
    /// How long the recording is, with the last chord dying away.
    var length: Double {
        func seconds(_ f: AVAudioFile?) -> Double { f.map { Double($0.length) / $0.processingFormat.sampleRate } ?? 0 }
        return laterFile == nil ? seconds(file) : seam.cut + seconds(laterFile)
    }
    static func has(_ v: Version) -> Bool { url(v.rawValue) != nil }
    /// The same recordings with nothing thrown away, where they are on the device. The single lines stay as they are, and so does what has no lossless file. Takes effect with the next `use`.
    var lossless = false

    init(seam: Score.Seam) {
        self.seam = seam; build()
        let hear = NotificationCenter.default
        hear.addObserver(forName: AVAudioSession.interruptionNotification, object: nil, queue: .main) { [weak self] n in
            if n.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt == AVAudioSession.InterruptionType.began.rawValue { self?.interrupted?() }
        }
        hear.addObserver(forName: AVAudioSession.routeChangeNotification, object: nil, queue: .main) { [weak self] n in
            // headphones pulled out: stop, as every player does
            if n.userInfo?[AVAudioSessionRouteChangeReasonKey] as? UInt == AVAudioSession.RouteChangeReason.oldDeviceUnavailable.rawValue { self?.interrupted?() }
        }
        hear.addObserver(forName: .AVAudioEngineConfigurationChange, object: nil, queue: .main) { [weak self] n in
            if let self, n.object as? AVAudioEngine === engine, playing { interrupted?() }
        }
        // the system's audio service was started anew: nothing made before works any more
        hear.addObserver(forName: AVAudioSession.mediaServicesWereResetNotification, object: nil, queue: .main) { [weak self] _ in
            guard let self else { return }
            interrupted?(); hush(); silence(); build()
        }
    }
    private func add(_ f: AVAudioFormat?) -> AVAudioPlayerNode { let n = AVAudioPlayerNode(); engine.attach(n); engine.connect(n, to: engine.mainMixerNode, format: f); return n }
    private func build() {
        engine = AVAudioEngine()
        let two = AVAudioFormat(standardFormatWithSampleRate: 48000, channels: 2)
        decks = (0..<3).map { _ in Deck(add(two), add(two)) }; deck = 0; leads = [:]; fading = []
        #if PROBE
        // the tape runs at the recordings' rate, whatever the loudspeaker's is, and nobody near the Mac has to listen
        let mute = AVAudioMixerNode(); engine.attach(mute); mute.outputVolume = 0
        engine.connect(engine.mainMixerNode, to: mute, format: two); engine.connect(mute, to: engine.outputNode, format: two)
        #endif
        pulse = Pulse(); engine.attach(pulse.node); engine.connect(pulse.node, to: engine.mainMixerNode, format: two)
        idle = (0..<5).map { _ in add(two) }; tasters = (0..<2 * voices).map { _ in add(two) }
        reader.async { [self] in tasterFiles = [:] }
        use(version)
    }
    private func scenes(_ v: Version) -> AVAudioFile? { ((lossless ? Sound.url("lossless/scene/\(v.rawValue)") : nil) ?? Sound.url("scene/\(v.rawValue)")).flatMap { try? AVAudioFile(forReading: $0) } }
    func use(_ v: Version) {
        guard let u = (lossless ? Sound.url("lossless/\(v.rawValue)") : nil) ?? Sound.url(v.rawValue), let f = try? AVAudioFile(forReading: u) else { return }
        version = v; file = f; laterFile = scenes(v)
        for d in decks { d.file = nil; d.laterFile = nil }  // a new download has the old one's name
        load()
    }
    /// Gets the deck ready for the next start.
    private func load() {
        func own(_ have: AVAudioFile?, _ f: AVAudioFile?) -> AVAudioFile? {
            if have?.url == f?.url { return have }
            return decks.contains { $0.file === f || $0.laterFile === f } ? f.flatMap { try? AVAudioFile(forReading: $0.url) } : f
        }
        let d = decks[deck]; d.file = own(d.file, file); d.laterFile = own(d.laterFile, laterFile)
        for (n, f) in [(d.main, file), (d.later, laterFile)] { if let f { fit(n, f.processingFormat) } }
    }
    /// Opening a long recording takes a while, so the next deck's files are opened while this one plays.
    private func look() {
        let d = decks[(deck + 1) % decks.count], one = file?.url, two = laterFile?.url
        if d.file?.url == one, d.laterFile?.url == two { return }
        reader.async {
            let a = one.flatMap { try? AVAudioFile(forReading: $0) }, b = two.flatMap { try? AVAudioFile(forReading: $0) }
            DispatchQueue.main.async { [self] in if decks[deck] !== d, file?.url == one, laterFile?.url == two { d.file = a; d.laterFile = b } }
        }
    }
    private func fit(_ n: AVAudioPlayerNode, _ f: AVAudioFormat) { if n.outputFormat(forBus: 0) != f { n.stop(); engine.disconnectNodeOutput(n); engine.connect(n, to: engine.mainMixerNode, format: f) } }

    // All nodes run all the time, in silence. Told to play when the music starts, each would wait for the mixer's next piece, the last of many would be told long after the start,
    // and what should have sounded before that is cut off. Running already, each gets its music with its place counted in samples, and nobody can be late.

    /// Has this node begun to count? Just after the engine slept, the last count is from before.
    private func count(_ n: AVAudioPlayerNode) -> (at: AVAudioTime, own: AVAudioTime)? {
        guard let r = n.lastRenderTime, r.isSampleTimeValid, r.isHostTimeValid, let p = n.playerTime(forNodeTime: r), p.isSampleTimeValid,
              abs(now() - AVAudioTime.seconds(forHostTime: r.hostTime)) < 0.5 else { return nil }
        return (r, p)
    }
    private func run(_ n: AVAudioPlayerNode) {
        for _ in 0..<2 where engine.isRunning {
            if !n.isPlaying { n.play() }
            for _ in 0..<60 { if count(n) != nil { return }; usleep(1000) }
            n.stop()
        }
    }
    private var round: DispatchWorkItem?
    /// Sets everyone running who is not: one at a time with a pause between, as a start in the meantime has to wait for the one in hand.
    private func runAll() {
        round?.cancel()
        let w = DispatchWorkItem { [weak self] in
            guard let self, engine.isRunning, let n = (decks.filter(\.free).flatMap { [$0.main, $0.later] } + idle + tasters).first(where: { !$0.isPlaying }) else { return }
            let e = engine
            keeper.async { if e.isRunning { n.play() }; DispatchQueue.main.async { self.runAll() } }
        }
        round = w; DispatchQueue.main.asyncAfter(deadline: .now() + 0.05, execute: w)
    }
    /// Where `from` lies in this node's own count.
    private func start(of n: AVAudioPlayerNode) -> AVAudioFramePosition {
        guard let c = count(n) else { return 0 }
        if c.own.sampleRate == main.outputFormat(forBus: 0).sampleRate { return origin + c.own.sampleTime - c.at.sampleTime }
        return c.own.sampleTime + AVAudioFramePosition(((begun - AVAudioTime.seconds(forHostTime: c.at.hostTime)) * c.own.sampleRate).rounded())
    }
    /// The recording from here on, with a soft edge: begun at full loudness in the middle of a wave, it would click. At its very beginning it starts as it is.
    /// The first tenth of a second is read here, so that the rest has time to come from the disk.
    private func ready(_ f: AVAudioFile, _ frame: AVAudioFramePosition, to end: AVAudioFramePosition) -> (AVAudioPlayerNode, AVAudioFramePosition) -> Void {
        let soft = Feed.soft(f), n = min(Feed.head(f), end - frame), b = Feed.piece(f, from: frame, count: n) { frame == 0 ? 1 : Feed.rise($0 - frame, soft) }
        return { node, at in
            func time(_ i: AVAudioFramePosition) -> AVAudioTime { AVAudioTime(sampleTime: i, atRate: f.processingFormat.sampleRate) }
            let got = b.map { AVAudioFramePosition($0.frameLength) } ?? 0
            if let b, got > 0 { node.scheduleBuffer(b, at: time(at)) }
            if end > frame + got { node.scheduleSegment(f, startingFrame: frame + got, frameCount: AVAudioFrameCount(end - frame - got), at: time(at + got)) }
        }
    }
    @discardableResult private func wake() -> Bool {
        doze()
        if engine.isRunning { return true }
        let s = AVAudioSession.sharedInstance()
        do {
            try s.setCategory(.playback, mode: .default); try s.setPreferredIOBufferDuration(0.01); try s.setActive(true)
            engine.prepare(); try engine.start(); return true
        } catch { print("sound:", error); return false }
    }
    /// Half a minute after the last sound the engine goes to sleep: running on in silence costs battery.
    private func doze() {
        rest?.cancel()
        let w = DispatchWorkItem { [weak self] in if let self, !playing { keeper.sync {}; engine.pause() } }  // nobody may be set running while it pauses
        rest = w; DispatchQueue.main.asyncAfter(deadline: .now() + 30, execute: w)
    }
    /// Opens the way to the loudspeaker ahead of time, so the first tap sounds at once.
    func warm() { if wake() { runAll() } }

    private func now() -> Double { CACurrentMediaTime() }
    private func host(_ t: Double) -> AVAudioTime { AVAudioTime(hostTime: AVAudioTime.hostTime(forSeconds: t)) }

    func play(from second: Double, front: [String]) -> Bool {
        guard wake() else { return false }
        #if PROBE
        record()
        #endif
        empty(after: 0.05)  // in quick succession the nodes come round sooner, so that they do not pile up
        silence(); hush()
        guard let f = decks[deck].file else { return false }
        let rate = f.processingFormat.sampleRate, frame = AVAudioFramePosition(max(0, second) * rate)
        // the recording goes on into its concert ending, so it is stopped once it has faded
        let goal = laterFile == nil ? f.length : min(f.length, AVAudioFramePosition((seam.fade[1] + 0.2) * rate))
        guard frame < goal || laterFile != nil && second < length else { return false }
        from = Double(frame) / rate; last = from
        // opening and reading the files of many players takes a while, so the start is set once they are ready
        let lines = feeds(version == .orchestra ? front : [], from)
        let first = frame < goal ? ready(f, frame, to: goal) : nil
        var then: ((AVAudioPlayerNode, AVAudioFramePosition) -> Void)?, wait = 0 as AVAudioFramePosition
        if let l = decks[deck].laterFile {
            // counted in samples: by the machine's clock the two would drift apart over ten minutes
            let r = l.processingFormat.sampleRate, skip = AVAudioFramePosition(max(0, from - seam.cut) * r)
            if skip < l.length { then = ready(l, skip, to: l.length); wait = AVAudioFramePosition((max(0, seam.cut - from) * r).rounded()) }
        }
        let nodes = lines.map { _ in node() }, soon = from > seam.cut - 1
        run(main); if soon { run(later) }; nodes.forEach(run)
        begun = pulse.next(after: 0.008 + 0.002 * Double(nodes.count), from: now())
        guard let c = count(main) else { nodes.forEach { idle.append($0) }; return false }
        zero = c.own.sampleTime + AVAudioFramePosition(((begun - AVAudioTime.seconds(forHostTime: c.at.hostTime)) * rate).rounded())
        origin = zero + c.at.sampleTime - c.own.sampleTime
        decks[deck].free = false; playing = true
        first?(main, zero)
        if soon { then?(later, start(of: later) + wait) }
        for ((id, f), n) in zip(lines, nodes) { lead(id, f, n) }
        #if PROBE
        told = (begun - now()) * 1000; seen = (begun - AVAudioTime.seconds(forHostTime: c.at.hostTime)) * 1000
        #endif
        settle(1)
        if !soon { run(later); then?(later, start(of: later) + wait) }
        look(); runAll()
        // frames stop when the app is in the background; the crossing must not
        crossing = Timer(timeInterval: 0.02, repeats: true) { [weak self] _ in self?.beat() }
        RunLoop.main.add(crossing!, forMode: .common)
        return true
    }
    /// The scenes' recording came while the prelude plays: it lines up behind it, and nothing stops. Not with players in front (their own lines would end with the prelude), nor once the concert ending has begun.
    func join() {
        guard playing, engine.isRunning, laterFile == nil, leads.isEmpty, position(at: now()) < seam.fade[0] - 0.5, let l = scenes(version) else { return }
        fit(later, l.processingFormat); run(later); later.volume = mainGain
        ready(l, 0, to: l.length)(later, start(of: later) + AVAudioFramePosition(((seam.cut - from) * l.processingFormat.sampleRate).rounded()))
        laterFile = l; decks[deck].laterFile = l; look()
    }
    /// Fifty times a second while the music plays, also when the screen is locked.
    private func beat() {
        cross()
        guard engine.isRunning else { return }
        last = heard; let t = position(at: now())
        for l in leads.values { l.feed.fill(l.node, to: t + 10) }
        if last >= length { ended?() }
    }
    /// The prelude's recording turns to its concert ending exactly at the cut, where the scene's recording begins: so the one is taken down just before.
    private func cross() {
        var a: Float = 1
        if laterFile != nil {
            let q = clamp((position(at: now()) - seam.fade[0]) / (seam.fade[1] - seam.fade[0]), 0, 1)
            a = Float(cos(q * .pi / 2))
        }
        main.volume = mainGain * a; later.volume = mainGain
    }
    func stop() { silence(); doze() }
    /// Tastes still sounding, or still being read, are over.
    private func hush() { tastes += 1; for n in tasters { n.volume = 0 } }
    #if PROBE
    /// For measuring only: everything sent to the loudspeaker, in Documents/heard.caf, to hold against the recordings.
    private var tape: AVAudioFile?
    private func record() {
        guard tape == nil else { return }
        let m = engine.mainMixerNode, f = m.outputFormat(forBus: 0)
        tape = try? AVAudioFile(forWriting: URL.documentsDirectory.appending(path: "heard.caf"), settings: f.settings)
        m.installTap(onBus: 0, bufferSize: 4096, format: f) { [weak self] b, t in
            guard let self, let tape else { return }
            if t.isHostTimeValid { taped = Double(tape.length) / f.sampleRate - AVAudioTime.seconds(forHostTime: t.hostTime) }
            try? tape.write(from: b)
        }
    }
    private var taped = 0.0, told = 0.0, seen = 0.0
    /// As if the scenes were not there yet.
    func alone() { laterFile = nil; decks.forEach { $0.laterFile = nil } }
    /// What was asked for, and when by the tape's own clock, in Documents/edges.txt.
    func mark(_ what: String) { let t = now(); DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { [self] in
        let u = URL.documentsDirectory.appending(path: "edges.txt"), old = (try? String(contentsOf: u, encoding: .utf8)) ?? ""
        try? (old + String(format: "%@ %.4f start %.1f ms after, set %.1f ms early, %.1f ms past the last piece, %d nodes\n", what, t + taped, (begun - t) * 1000, told, seen, engine.attachedNodes.count)).write(to: u, atomically: true, encoding: .utf8)
    } }
    #endif
    private func silence() {
        crossing?.invalidate(); crossing = nil
        guard playing else { return }
        playing = false
        for l in leads.values { retire(l.node) }
        leads = [:]
        let d = decks[deck]; fade([d.main, d.later]) { d.free = true }
        // the next free one; stops in quick succession may need one more
        let next = (1..<decks.count).map { (deck + $0) % decks.count }.first { decks[$0].free }
        if let next { deck = next } else { let f = d.main.outputFormat(forBus: 0); decks.append(Deck(add(f), add(f))); deck = decks.count - 1 }
        load()
    }
    /// Nodes going down to nothing, and what to do once they are there.
    private var fading: [(since: Double, nodes: [AVAudioPlayerNode], then: () -> Void)] = []
    /// Down to nothing within the next piece the mixer makes, and emptied once that has surely been heard. Pieces are up to a tenth of a second long while the screen is locked.
    private func fade(_ nodes: [AVAudioPlayerNode], then: @escaping () -> Void) {
        for n in nodes { n.volume = 0 }
        fading.append((now(), nodes, then))
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.12) { [weak self] in self?.empty(after: 0.12) }
    }
    private func empty(after t: Double) {
        while let f = fading.first, now() - f.since >= t {
            fading.removeFirst()
            for n in f.nodes { n.stop() }
            f.then()
        }
        runAll()
    }
    private func retire(_ n: AVAudioPlayerNode) { fade([n]) { [weak self] in self?.idle.append(n) } }
    /// Where the recording is at a moment of the machine's clock.
    private func position(at t: Double) -> Double {
        if playing, let c = count(main) { return from + Double(c.own.sampleTime - zero) / c.own.sampleRate + (t - AVAudioTime.seconds(forHostTime: c.at.hostTime)) }
        return from + (t - begun)
    }
    /// What is being heard right now, in seconds: the way to the loudspeaker (longer over Bluetooth) is taken off.
    var heard: Double { max(from, position(at: now() - AVAudioSession.sharedInstance().outputLatency)) }

    /// The same, also just after the engine was taken away.
    var place: Double { engine.isRunning ? heard : last }

    /// These lines come forward; the rest goes back.
    func lean(_ ids: [String]) {
        guard playing else { return }
        let want = version == .orchestra ? ids : []
        for (id, l) in leads where !want.contains(id) && l.target > 0 { leads[id]!.target = 0 }
        for id in want where leads[id] != nil { leads[id]!.target = 1 }
        // open first, then set the start: the files of many players take a while
        let new = feeds(want.filter { leads[$0] == nil }, nil)
        for (id, f) in new { let n = node(); run(n); f.start(position(at: now() + 0.06)); lead(id, f, n) }
    }
    /// The lines of these players, opened side by side, and read from this moment on.
    private func feeds(_ ids: [String], _ second: Double?) -> [(String, Feed)] {
        var out = [Feed?](repeating: nil, count: ids.count)
        out.withUnsafeMutableBufferPointer { b in
            nonisolated(unsafe) let b = b
            DispatchQueue.concurrentPerform(iterations: ids.count) { i in b[i] = feed(ids[i]); if let second { b[i]?.start(second) } }
        }
        return zip(ids, out).compactMap { id, f in f.map { (id, $0) } }
    }
    private func feed(_ id: String) -> Feed? {
        let one = Sound.line(id), two = Sound.line(id, later: true)
        return one == nil && two == nil ? nil : Feed(one, two, seam: laterFile == nil ? nil : seam)
    }
    /// As many players as are asked for: there is always a node, a new one if need be.
    private func node() -> AVAudioPlayerNode { idle.popLast() ?? add(AVAudioFormat(standardFormatWithSampleRate: 48000, channels: 2)) }
    private func lead(_ id: String, _ f: Feed, _ n: AVAudioPlayerNode) {
        if n.outputFormat(forBus: 0) != f.format { fit(n, f.format); run(n) }
        n.volume = 0
        f.second = from - Double(start(of: n)) / f.format.sampleRate; f.fill(n, to: from + 1)  // the rest follows with the next beat: nothing may delay the start
        leads[id] = Lead(node: n, feed: f, gain: 0, target: 1)
    }
    private static func line(_ id: String, later: Bool = false) -> AVAudioFile? {
        (later ? url("scene/lines/\(id)") : url("lines/\(id)") ?? url(id)).flatMap { try? AVAudioFile(forReading: $0) }
    }
    /// Called every frame: loudness moves in small steps, never with a click.
    func settle(_ dt: Double) {
        let q = Float(1 - exp(-dt / 0.07)), forward = leads.values.contains { $0.target > 0 }
        mainGain += ((forward ? 0.3 : 1) - mainGain) * q; cross()
        for (id, l) in leads {
            let g = l.gain + (l.target - l.gain) * q; leads[id]!.gain = g; l.node.volume = g * 0.95
            if l.target == 0, g < 0.01 { retire(l.node); leads[id] = nil }
        }
    }
    /// A short taste of one player's line, for touching a note or moving through the music by hand.
    func taste(_ id: String, at second: Double, for length: Double, loud: Float = 0.8) {
        guard wake(), version == .orchestra else { return }
        let turn = tastes, node = tasters[nextTaster]; nextTaster = (nextTaster + 1) % tasters.count
        tasters[(nextTaster + voices - 1) % tasters.count].volume = 0  // the oldest makes room, and has faded long before its turn comes
        let after = second >= seam.cut && laterFile != nil, key = after ? id + ", later" : id, begin = after ? second - seam.cut : second
        reader.async { [self] in
            if tasterFiles[key] == nil { tasterFiles[key] = Sound.line(id, later: after) }
            guard let f = tasterFiles[key] else { return }
            let rate = f.processingFormat.sampleRate, frame = AVAudioFramePosition(max(0, begin - 0.01) * rate), n = AVAudioFrameCount(length * rate)
            guard frame + AVAudioFramePosition(n) < f.length, let b = AVAudioPCMBuffer(pcmFormat: f.processingFormat, frameCapacity: n) else { return }
            f.framePosition = frame
            guard (try? f.read(into: b, frameCount: n)) != nil, let d = b.floatChannelData else { return }
            let count = Int(b.frameLength), rise = Int(rate * 0.012), fall = min(count / 2, Int(rate * 0.18))
            for c in 0..<Int(f.processingFormat.channelCount) {
                for i in 0..<min(rise, count) { d[c][i] *= Float(i) / Float(rise) }
                for i in 0..<fall { d[c][count - 1 - i] *= Float(i) / Float(fall) }
            }
            DispatchQueue.main.async { [self] in
                guard turn == tastes, engine.isRunning, b.format.channelCount == node.outputFormat(forBus: 0).channelCount, b.format.sampleRate == node.outputFormat(forBus: 0).sampleRate else { return }
                node.volume = loud; node.scheduleBuffer(b, at: nil, options: .interrupts); if !node.isPlaying { node.play() }
            }
        }
    }
}

/// The mixer makes the sound in pieces of 10 to 90 ms, each a little before it is heard. This silent source notes when, so that a start can take the first piece that is still to be made.
private final class Pulse {
    /// The last piece: when it was made, when it is heard, how long it is. Written by the mixer's thread, which must never wait.
    private final class Notes { let at = UnsafeMutablePointer<Double>.allocate(capacity: 3); init() { at.initialize(repeating: 0, count: 3) }; deinit { at.deallocate() } }
    private let notes = Notes()
    let node: AVAudioSourceNode
    init() {
        let notes = notes
        node = AVAudioSourceNode(format: AVAudioFormat(standardFormatWithSampleRate: 48000, channels: 2)!) { silent, t, count, out in
            notes.at[0] = CACurrentMediaTime(); notes.at[1] = AVAudioTime.seconds(forHostTime: t.pointee.mHostTime); notes.at[2] = Double(count) / 48000
            silent.pointee = true
            for b in UnsafeMutableAudioBufferListPointer(out) { if let d = b.mData { memset(d, 0, Int(b.mDataByteSize)) } }
            return noErr
        }
    }
    /// When the first piece is heard that will be made after this much work.
    func next(after work: Double, from now: Double) -> Double {
        let made = notes.at[0], heard = notes.at[1], long = notes.at[2], past = now - made
        guard long > 0.001, past < 0.5, abs(heard - made) < 0.5 else { return now + 0.045 }
        return heard + long * (((past + work) / long).rounded(.down) + 1) + 0.0002
    }
}

/// One player's line on its way to the loudspeaker, a few seconds ahead of the music.
/// Reading a line straight through, Apple's decoder silently skips packets it dislikes, and the line creeps ahead of the orchestra (up to a tenth of a second),
/// or goes silent for good. A jump always lands right. So the line is read in short pieces, each with its own place in time, from two readers in turn:
/// one reader alone would see nothing to jump over.
/// A player has one file from the recording and one for the music after it, or only one of the two.
private final class Feed {
    private struct Run { let readers: [AVAudioFile]; let zero: Double; var at, end: AVAudioFramePosition; var turn = 0; var falls = AVAudioFramePosition.max
        /// The prelude's line is taken down like the prelude's recording: cut off while it sounds, it would click.
        func fall(_ i: AVAudioFramePosition) -> Double { i < falls ? 1 : cos(Double(i - falls) / Double(end - falls) * .pi / 2) }
    }
    let format: AVAudioFormat
    private let one, two: [AVAudioFile], seam: Score.Seam?
    private var runs: [Run] = [], head: AVAudioPCMBuffer?
    /// The moment of the recording at which the node began to count.
    var second = 0.0

    init?(_ one: AVAudioFile?, _ two: AVAudioFile?, seam: Score.Seam?) {
        guard let f = one ?? two else { return nil }
        func pair(_ f: AVAudioFile?) -> [AVAudioFile] { f.map { [$0, (try? AVAudioFile(forReading: $0.url)) ?? $0] } ?? [] }
        format = f.processingFormat; self.one = pair(one); self.two = seam == nil ? [] : pair(two); self.seam = seam
    }
    /// Reads the beginning, from this moment on: soft, unless it is the beginning of the recording.
    func start(_ s: Double) {
        runs = []; head = nil
        func run(_ r: [AVAudioFile], _ a: Double, _ z: Double, zero: Double) {
            guard let f = r.first else { return }
            let rate = f.processingFormat.sampleRate
            runs.append(Run(readers: r, zero: zero, at: AVAudioFramePosition(max(0, a - zero) * rate), end: z.isFinite ? min(f.length, AVAudioFramePosition((z - zero) * rate)) : f.length))
        }
        if let seam {
            if s < seam.fade[1], let f = one.first {
                run(one, s, seam.fade[1], zero: 0); runs[0].falls = AVAudioFramePosition(seam.fade[0] * f.processingFormat.sampleRate)
            }
            run(two, max(s, seam.cut), .infinity, zero: seam.cut)
        } else { run(one, s, .infinity, zero: 0) }
        guard let r = runs.first, r.at > 0, r.at < r.end, r.zero + Double(r.at) / format.sampleRate < s + 0.01 else { return }
        let soft = Feed.soft(r.readers[0]), n = r.at < r.falls ? min(Feed.head(r.readers[0]), min(r.falls, r.end) - r.at) : r.end - r.at
        head = Feed.piece(r.readers[1], from: r.at, count: n) { Feed.rise($0 - r.at, soft) * r.fall($0) }
    }
    /// How long a soft edge is: 15 ms.
    static func soft(_ f: AVAudioFile) -> AVAudioFramePosition { AVAudioFramePosition(f.processingFormat.sampleRate * 0.015) }
    /// As much is read before the start.
    static func head(_ f: AVAudioFile) -> AVAudioFramePosition { AVAudioFramePosition(f.processingFormat.sampleRate * 0.1) }
    static func rise(_ i: AVAudioFramePosition, _ n: AVAudioFramePosition) -> Double { i >= n ? 1 : 0.5 - 0.5 * cos(Double(i) / Double(n) * .pi) }
    /// A piece of a recording with a loudness for every sample.
    static func piece(_ r: AVAudioFile, from at: AVAudioFramePosition, count: AVAudioFramePosition, gain: (AVAudioFramePosition) -> Double) -> AVAudioPCMBuffer? {
        guard count > 0, let b = AVAudioPCMBuffer(pcmFormat: r.processingFormat, frameCapacity: AVAudioFrameCount(count)) else { return nil }
        r.framePosition = at
        guard (try? r.read(into: b, frameCount: AVAudioFrameCount(count))) != nil, let d = b.floatChannelData else { return nil }
        for i in 0..<Int(b.frameLength) { let g = Float(gain(at + AVAudioFramePosition(i))); for c in 0..<Int(b.format.channelCount) { d[c][i] *= g } }
        return b
    }
    /// Hands over the pieces that begin before this moment of the recording.
    func fill(_ node: AVAudioPlayerNode, to limit: Double) {
        while var r = runs.first {
            let rate = r.readers[0].processingFormat.sampleRate
            if r.at >= r.end { runs.removeFirst(); continue }
            if r.zero + Double(r.at) / rate >= limit { return }
            let shift = AVAudioFramePosition(((r.zero - second) * rate).rounded()), time = AVAudioTime(sampleTime: r.at + shift, atRate: rate)
            if let b = head, b.frameLength > 0 { head = nil; node.scheduleBuffer(b, at: time); r.at += AVAudioFramePosition(b.frameLength); runs[0] = r; continue }
            let n = min(AVAudioFramePosition(rate * 2), (r.at < r.falls ? min(r.falls, r.end) : r.end) - r.at)
            if r.at < r.falls { node.scheduleSegment(r.readers[r.turn], startingFrame: r.at, frameCount: AVAudioFrameCount(n), at: time) }
            // read by a reader of its own, as the others may be busy
            else if let f = try? AVAudioFile(forReading: r.readers[0].url), let b = Feed.piece(f, from: r.at, count: n, gain: r.fall) { node.scheduleBuffer(b, at: time) }
            r.at += n; r.turn = 1 - r.turn; runs[0] = r
        }
    }
}
