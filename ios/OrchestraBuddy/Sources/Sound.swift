import AVFoundation
import os
import QuartzCore

/// The recording, and each player's own line from the same recording. A held line plays over the rest, which gets softer.
/// All files share one clock, so they are started on the same sample.
final class Sound {
    enum Version: String, CaseIterable { case orchestra = "orchestra", piano = "piano" }

    private var engine = AVAudioEngine()
    private var main = AVAudioPlayerNode()
    /// The music after the prelude's recording: the scene's own, in files of its own. See tools/scene.
    private var later = AVAudioPlayerNode()
    private var laterFile: AVAudioFile?
    private let seam: Score.Seam
    private var crossing: Timer?
    private struct Lead { let node: AVAudioPlayerNode; let feed: Feed; var gain: Float; var target: Float }
    private var leads: [String: Lead] = [:]
    private var idle: [AVAudioPlayerNode] = []
    private var tasters: [AVAudioPlayerNode] = []
    private var nextTaster = 0
    private let reader = DispatchQueue(label: "sound.reader", qos: .userInitiated)
    private var tasterFiles: [String: AVAudioFile] = [:]
    private var file: AVAudioFile?
    private var from = 0.0, begun = 0.0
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
        later = add(two); main = add(two); leads = [:]
        idle = (0..<5).map { _ in add(two) }; tasters = (0..<6).map { _ in add(two) }
        reader.async { [self] in tasterFiles = [:] }
        use(version)
    }
    private func scenes(_ v: Version) -> AVAudioFile? { ((lossless ? Sound.url("lossless/scene/\(v.rawValue)") : nil) ?? Sound.url("scene/\(v.rawValue)")).flatMap { try? AVAudioFile(forReading: $0) } }
    func use(_ v: Version) {
        guard let u = (lossless ? Sound.url("lossless/\(v.rawValue)") : nil) ?? Sound.url(v.rawValue), let f = try? AVAudioFile(forReading: u) else { return }
        version = v; file = f; laterFile = scenes(v)
        if let l = laterFile { engine.disconnectNodeOutput(later); engine.connect(later, to: engine.mainMixerNode, format: l.processingFormat) }
        engine.disconnectNodeOutput(main); engine.connect(main, to: engine.mainMixerNode, format: f.processingFormat)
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
        let w = DispatchWorkItem { [weak self] in if let self, !playing { engine.pause() } }
        rest = w; DispatchQueue.main.asyncAfter(deadline: .now() + 30, execute: w)
    }
    /// Opens the way to the loudspeaker ahead of time, so the first tap sounds at once.
    func warm() { wake() }

    private func now() -> Double { CACurrentMediaTime() }
    private func host(_ t: Double) -> AVAudioTime { AVAudioTime(hostTime: AVAudioTime.hostTime(forSeconds: t)) }

    func play(from second: Double, front: [String]) -> Bool {
        guard let f = file, wake() else { return false }
        #if PROBE
        record()
        #endif
        silence(); hush()
        let rate = f.processingFormat.sampleRate, frame = AVAudioFramePosition(max(0, second) * rate)
        // the recording goes on into its concert ending, so it is stopped once it has faded
        let goal = laterFile == nil ? f.length : min(f.length, AVAudioFramePosition((seam.fade[1] + 0.2) * rate))
        guard frame < goal || laterFile != nil && second < length else { return false }
        from = Double(frame) / rate; last = from
        // opening the files of many players takes a while, so the start is set once they are ready
        let ready = (version == .orchestra ? front : []).compactMap { id in feed(id).map { (id, $0) } }
        for (id, f) in ready { lead(id, f, from: from) }
        if frame < goal {
            main.scheduleSegment(f, startingFrame: frame, frameCount: AVAudioFrameCount(goal - frame), at: nil)
            main.prepare(withFrameCount: 8192)
        }
        var follows = false
        if let l = laterFile {
            let r = l.processingFormat.sampleRate, skip = AVAudioFramePosition(max(0, from - seam.cut) * r)
            if skip < l.length {
                // started together with the recording and counted in samples: by the machine's clock the two would drift apart over ten minutes
                let wait = AVAudioTime(sampleTime: AVAudioFramePosition((max(0, seam.cut - from) * r).rounded()), atRate: r)
                later.scheduleSegment(l, startingFrame: skip, frameCount: AVAudioFrameCount(l.length - skip), at: wait); later.prepare(withFrameCount: 8192)
                follows = true
            }
        }
        // the moment to start is set last, when everybody is ready: whoever gets it too late starts late and stays late
        begun = now() + 0.04
        if follows { later.play(at: host(begun)) }
        main.play(at: host(begun)); playing = true
        for l in leads.values { l.node.play(at: host(begun)) }
        settle(1)
        // frames stop when the app is in the background; the crossing must not
        crossing = Timer(timeInterval: 0.02, repeats: true) { [weak self] _ in self?.beat() }
        RunLoop.main.add(crossing!, forMode: .common)
        return true
    }
    /// The scenes' recording came while the prelude plays: it lines up behind it, and nothing stops. Not with players in front (their own lines would end with the prelude), nor once the concert ending has begun.
    func join() {
        guard playing, engine.isRunning, laterFile == nil, leads.isEmpty, position(at: now()) < seam.fade[0] - 0.5, let l = scenes(version) else { return }
        engine.disconnectNodeOutput(later); engine.connect(later, to: engine.mainMixerNode, format: l.processingFormat)
        later.volume = mainGain
        let r = l.processingFormat.sampleRate, t = now() + 0.1
        later.scheduleSegment(l, startingFrame: 0, frameCount: AVAudioFrameCount(l.length), at: AVAudioTime(sampleTime: AVAudioFramePosition(((seam.cut - position(at: t)) * r).rounded()), atRate: r))
        later.prepare(withFrameCount: 8192); later.play(at: host(t)); laterFile = l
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
    func stop() { silence(); playing = false; doze() }
    /// Tastes still sounding, or still being read, are over.
    private func hush() { tastes += 1; for n in tasters { n.volume = 0 } }
    #if PROBE
    /// For measuring only: everything sent to the loudspeaker, in Documents/heard.caf, to hold against the recordings.
    private var tape: AVAudioFile?
    private func record() {
        guard tape == nil else { return }
        let m = engine.mainMixerNode, f = m.outputFormat(forBus: 0)
        tape = try? AVAudioFile(forWriting: URL.documentsDirectory.appending(path: "heard.caf"), settings: f.settings)
        m.installTap(onBus: 0, bufferSize: 4096, format: f) { [weak self] b, _ in try? self?.tape?.write(from: b) }
    }
    #endif
    private func silence() {
        crossing?.invalidate(); crossing = nil
        main.stop(); later.stop()
        for (_, l) in leads { l.node.stop(); idle.append(l.node) }
        leads = [:]
    }
    /// Where the recording is at a moment of the machine's clock.
    private func position(at t: Double) -> Double {
        if let r = main.lastRenderTime, r.isHostTimeValid, let p = main.playerTime(forNodeTime: r), p.isSampleTimeValid, p.sampleTime >= 0 {
            return from + Double(p.sampleTime) / p.sampleRate + (t - AVAudioTime.seconds(forHostTime: r.hostTime))
        }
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
        let new = want.filter { leads[$0] == nil }.compactMap { id in feed(id).map { (id, $0) } }
        for (id, f) in new {
            let t = now() + 0.06
            lead(id, f, from: position(at: t)); leads[id]!.node.play(at: host(t))
        }
    }
    private func feed(_ id: String) -> Feed? {
        let one = Sound.line(id), two = Sound.line(id, later: true)
        return one == nil && two == nil ? nil : Feed(one, two, seam: laterFile == nil ? nil : seam)
    }
    /// As many players as are asked for: there is always a node, a new one if need be.
    private func lead(_ id: String, _ f: Feed, from second: Double) {
        let node = idle.popLast() ?? add(f.format)
        engine.disconnectNodeOutput(node); engine.connect(node, to: engine.mainMixerNode, format: f.format)
        node.volume = 0
        f.start(second); f.fill(node, to: second + 10); node.prepare(withFrameCount: 4096)
        leads[id] = Lead(node: node, feed: f, gain: 0, target: 1)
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
            if l.target == 0, g < 0.01 { l.node.stop(); idle.append(l.node); leads[id] = nil }
        }
    }
    /// A short taste of one player's line, for touching a note or moving through the music by hand.
    func taste(_ id: String, at second: Double, for length: Double, loud: Float = 0.8) {
        guard wake(), version == .orchestra else { return }
        let turn = tastes, node = tasters[nextTaster]; nextTaster = (nextTaster + 1) % tasters.count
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
                node.stop(); node.volume = loud; node.scheduleBuffer(b, at: nil); node.play()
            }
        }
    }
}

/// One player's line on its way to the loudspeaker, a few seconds ahead of the music.
/// Reading a line straight through, Apple's decoder silently skips packets it dislikes, and the line creeps ahead of the orchestra (up to a tenth of a second),
/// or goes silent for good. A jump always lands right. So the line is read in short pieces, each with its own place in time, from two readers in turn:
/// one reader alone would see nothing to jump over.
/// A player has one file from the recording and one for the music after it, or only one of the two.
private final class Feed {
    private struct Run { let readers: [AVAudioFile]; let zero: Double; var at, end: AVAudioFramePosition; var turn = 0; var falls = AVAudioFramePosition.max }
    let format: AVAudioFormat
    private let one, two: [AVAudioFile], seam: Score.Seam?
    private var runs: [Run] = [], second = 0.0

    init?(_ one: AVAudioFile?, _ two: AVAudioFile?, seam: Score.Seam?) {
        guard let f = one ?? two else { return nil }
        func pair(_ f: AVAudioFile?) -> [AVAudioFile] { f.map { [$0, (try? AVAudioFile(forReading: $0.url)) ?? $0] } ?? [] }
        format = f.processingFormat; self.one = pair(one); self.two = seam == nil ? [] : pair(two); self.seam = seam
    }
    func start(_ s: Double) {
        second = s; runs = []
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
    }
    /// The end of the prelude's line, taken down like the prelude's recording: cut off while it sounds, it would click. Read by a reader of its own, as the others may be busy.
    private static func falling(_ u: URL, from at: AVAudioFramePosition, count: AVAudioFramePosition, over f: ClosedRange<AVAudioFramePosition>) -> AVAudioPCMBuffer? {
        guard let r = try? AVAudioFile(forReading: u), let b = AVAudioPCMBuffer(pcmFormat: r.processingFormat, frameCapacity: AVAudioFrameCount(count)) else { return nil }
        r.framePosition = at
        guard (try? r.read(into: b, frameCount: AVAudioFrameCount(count))) != nil, let d = b.floatChannelData else { return nil }
        for i in 0..<Int(b.frameLength) {
            let g = Float(cos(Double(at - f.lowerBound + AVAudioFramePosition(i)) / Double(f.upperBound - f.lowerBound) * .pi / 2))
            for c in 0..<Int(b.format.channelCount) { d[c][i] *= g }
        }
        return b
    }
    /// Hands over the pieces that begin before this moment of the recording.
    func fill(_ node: AVAudioPlayerNode, to limit: Double) {
        while var r = runs.first {
            let rate = r.readers[0].processingFormat.sampleRate
            if r.at >= r.end { runs.removeFirst(); continue }
            if r.zero + Double(r.at) / rate >= limit { return }
            let n = min(AVAudioFramePosition(rate * 2), (r.at < r.falls ? min(r.falls, r.end) : r.end) - r.at), shift = AVAudioFramePosition(((r.zero - second) * rate).rounded())
            let time = AVAudioTime(sampleTime: r.at + shift, atRate: rate)
            if r.at < r.falls { node.scheduleSegment(r.readers[r.turn], startingFrame: r.at, frameCount: AVAudioFrameCount(n), at: time) }
            else if let b = Feed.falling(r.readers[0].url, from: r.at, count: n, over: r.falls...r.end) { node.scheduleBuffer(b, at: time) }
            r.at += n; r.turn = 1 - r.turn; runs[0] = r
        }
    }
}
