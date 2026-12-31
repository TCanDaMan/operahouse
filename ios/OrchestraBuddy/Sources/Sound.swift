import AVFoundation
import QuartzCore

/// The recording, and each player's own line from the same recording. A held line plays over the rest, which gets softer.
/// All files share one clock, so they are started on the same sample.
final class Sound {
    enum Version: String, CaseIterable { case orchestra = "orchestra", piano = "piano" }

    private let engine = AVAudioEngine()
    private let main = AVAudioPlayerNode()
    /// The music after the recording: sampled instruments, in files of their own. See tools/scene.
    private let later = AVAudioPlayerNode()
    private var laterFile: AVAudioFile?
    private let seam: Score.Seam
    private var crossing: Timer?
    private struct Lead { let node: AVAudioPlayerNode; var gain: Float; var target: Float }
    private var leads: [String: Lead] = [:]
    private var idle: [AVAudioPlayerNode] = []
    private var tasters: [AVAudioPlayerNode] = []
    private var nextTaster = 0
    private let reader = DispatchQueue(label: "sound.reader", qos: .userInitiated)
    private var tasterFiles: [String: AVAudioFile] = [:]
    private var file: AVAudioFile?
    private var from = 0.0, begun = 0.0
    private var mainGain: Float = 1
    private(set) var playing = false
    private(set) var version = Version.orchestra
    var interrupted: (() -> Void)?

    static func url(_ name: String) -> URL? {
        for ext in ["m4a", "mp3"] { if let u = Bundle.main.url(forResource: name, withExtension: ext, subdirectory: "Audio") { return u } }
        return nil
    }
    /// How long the recording is, with the last chord dying away.
    var length: Double {
        func seconds(_ f: AVAudioFile?) -> Double { f.map { Double($0.length) / $0.processingFormat.sampleRate } ?? 0 }
        return laterFile == nil ? seconds(file) : seam.start + seconds(laterFile)
    }
    static func has(_ v: Version) -> Bool { url(v.rawValue) != nil }

    init(seam: Score.Seam) {
        self.seam = seam
        engine.attach(later); engine.connect(later, to: engine.mainMixerNode, format: AVAudioFormat(standardFormatWithSampleRate: 48000, channels: 2))
        engine.attach(main); engine.connect(main, to: engine.mainMixerNode, format: AVAudioFormat(standardFormatWithSampleRate: 48000, channels: 2))
        let one = AVAudioFormat(standardFormatWithSampleRate: 48000, channels: 2)
        for _ in 0..<5 { let n = AVAudioPlayerNode(); engine.attach(n); engine.connect(n, to: engine.mainMixerNode, format: one); idle.append(n) }
        for _ in 0..<6 { let n = AVAudioPlayerNode(); engine.attach(n); engine.connect(n, to: engine.mainMixerNode, format: one); tasters.append(n) }
        use(.orchestra)
        let hear = NotificationCenter.default
        hear.addObserver(forName: AVAudioSession.interruptionNotification, object: nil, queue: .main) { [weak self] n in
            if n.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt == AVAudioSession.InterruptionType.began.rawValue { self?.interrupted?() }
        }
        hear.addObserver(forName: AVAudioSession.routeChangeNotification, object: nil, queue: .main) { [weak self] n in
            // headphones pulled out: stop, as every player does
            if n.userInfo?[AVAudioSessionRouteChangeReasonKey] as? UInt == AVAudioSession.RouteChangeReason.oldDeviceUnavailable.rawValue { self?.interrupted?() }
        }
        hear.addObserver(forName: .AVAudioEngineConfigurationChange, object: engine, queue: .main) { [weak self] _ in
            if self?.playing == true { self?.interrupted?() }
        }
    }
    func use(_ v: Version) {
        guard let u = Sound.url(v.rawValue), let f = try? AVAudioFile(forReading: u) else { return }
        version = v; file = f; laterFile = Sound.url("scene/\(v.rawValue)").flatMap { try? AVAudioFile(forReading: $0) }
        if let l = laterFile { engine.disconnectNodeOutput(later); engine.connect(later, to: engine.mainMixerNode, format: l.processingFormat) }
        engine.disconnectNodeOutput(main); engine.connect(main, to: engine.mainMixerNode, format: f.processingFormat)
    }
    @discardableResult private func wake() -> Bool {
        if engine.isRunning { return true }
        let s = AVAudioSession.sharedInstance()
        do {
            try s.setCategory(.playback, mode: .default); try s.setPreferredIOBufferDuration(0.01); try s.setActive(true)
            engine.prepare(); try engine.start(); return true
        } catch { print("sound:", error); return false }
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
        silence()
        let rate = f.processingFormat.sampleRate, frame = AVAudioFramePosition(max(0, second) * rate)
        // the recording goes on into its concert ending, so it is stopped once it has faded
        let last = laterFile == nil ? f.length : min(f.length, AVAudioFramePosition((fade.upperBound + 0.2) * rate))
        guard frame < last || laterFile != nil && second < length else { return false }
        from = Double(frame) / rate; begun = now() + 0.04
        if frame < last {
            main.scheduleSegment(f, startingFrame: frame, frameCount: AVAudioFrameCount(last - frame), at: nil)
            main.prepare(withFrameCount: 8192)
        }
        if let l = laterFile {
            let r = l.processingFormat.sampleRate, skip = AVAudioFramePosition(max(0, from - seam.start) * r)
            if skip < l.length {
                // started together with the recording and counted in samples: by the machine's clock the two would drift apart over ten minutes
                let wait = AVAudioTime(sampleTime: AVAudioFramePosition((max(0, seam.start - from) * r).rounded()), atRate: r)
                later.scheduleSegment(l, startingFrame: skip, frameCount: AVAudioFrameCount(l.length - skip), at: wait); later.prepare(withFrameCount: 8192)
                later.play(at: host(begun))
            }
        }
        main.play(at: host(begun)); playing = true
        lean(front, at: begun); settle(1)
        // frames stop when the app is in the background; the crossing must not
        crossing = Timer(timeInterval: 0.02, repeats: true) { [weak self] _ in self?.cross() }
        RunLoop.main.add(crossing!, forMode: .common)
        return true
    }
    /// When the recording and the sampled instruments cross. The piano recording's harmony turns to its ending exactly at the cut, and the sampled piano begins there: a short crossing.
    private var fade: ClosedRange<Double> { version == .piano ? seam.cut - 0.4...seam.cut - 0.02 : seam.fade[0]...seam.fade[1] }
    private func cross() {
        var a: Float = 1, b: Float = 0
        if laterFile != nil {
            let q = clamp((position(at: now()) - fade.lowerBound) / (fade.upperBound - fade.lowerBound), 0, 1)
            a = Float(cos(q * .pi / 2)); b = version == .piano ? 1 : Float(sin(q * .pi / 2))
        }
        main.volume = mainGain * a; later.volume = mainGain * b
    }
    func stop() { silence(); playing = false }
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

    /// These lines come forward; the rest goes back.
    func lean(_ ids: [String], at start: Double? = nil) {
        guard playing else { return }
        let want = version == .orchestra ? ids : []
        for (id, l) in leads where !want.contains(id) && l.target > 0 { leads[id]!.target = 0 }
        for id in want {
            if leads[id] != nil { leads[id]!.target = 1; continue }
            let one = Sound.line(id), two = Sound.line(id, later: true)
            guard !idle.isEmpty, let f = one ?? two else { continue }
            let node = idle.removeLast(), t = start ?? now() + 0.06
            engine.disconnectNodeOutput(node); engine.connect(node, to: engine.mainMixerNode, format: f.processingFormat)
            node.volume = 0
            inPieces(one, two, on: node, from: start == nil ? position(at: t) : from)
            node.prepare(withFrameCount: 4096); node.play(at: host(t))
            leads[id] = Lead(node: node, gain: 0, target: 1)
        }
    }
    /// Reading a line straight through, Apple's decoder silently skips packets it dislikes, and the line creeps ahead of the orchestra (up to a tenth of a second),
    /// or goes silent for good. A jump always lands right. So the line is read in short pieces, each with its own place in time, from two readers in turn:
    /// one reader alone would see nothing to jump over.
    /// A player has one file from the recording and one for the music after it, or only one of the two.
    private func inPieces(_ one: AVAudioFile?, _ two: AVAudioFile?, on node: AVAudioPlayerNode, from second: Double) {
        func run(_ f: AVAudioFile, _ a: Double, _ z: Double, zero: Double) {
            let rate = f.processingFormat.sampleRate, piece = AVAudioFramePosition(rate * 2), readers = [f, (try? AVAudioFile(forReading: f.url)) ?? f]
            let shift = AVAudioFramePosition(((zero - second) * rate).rounded()), end = z.isFinite ? min(f.length, AVAudioFramePosition((z - zero) * rate)) : f.length
            var at = AVAudioFramePosition(max(0, a - zero) * rate), turn = 0
            while at < end {
                let n = min(piece, end - at)
                node.scheduleSegment(readers[turn], startingFrame: at, frameCount: AVAudioFrameCount(n), at: AVAudioTime(sampleTime: at + shift, atRate: rate))
                at += n; turn = 1 - turn
            }
        }
        if let one, second < seam.line || laterFile == nil { run(one, second, laterFile == nil ? .infinity : seam.line, zero: 0) }
        if let two { run(two, max(second, seam.line), .infinity, zero: seam.start) }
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
        let node = tasters[nextTaster]; nextTaster = (nextTaster + 1) % tasters.count
        let after = second >= seam.line && laterFile != nil, key = after ? id + ", later" : id, begin = after ? second - seam.start : second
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
                guard engine.isRunning, b.format.channelCount == node.outputFormat(forBus: 0).channelCount, b.format.sampleRate == node.outputFormat(forBus: 0).sampleRate else { return }
                node.stop(); node.volume = loud; node.scheduleBuffer(b, at: nil); node.play()
            }
        }
    }
}
