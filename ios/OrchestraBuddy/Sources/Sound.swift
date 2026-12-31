import AVFoundation
import QuartzCore

/// The recording, and each player's own line from the same recording. A held line plays over the rest, which gets softer.
/// All files share one clock, so they are started on the same sample.
final class Sound {
    enum Version: String, CaseIterable { case orchestra = "orchestra", piano = "piano" }

    private let engine = AVAudioEngine()
    private let main = AVAudioPlayerNode()
    private struct Lead { let node: AVAudioPlayerNode; let file: AVAudioFile; var gain: Float; var target: Float }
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
    var length: Double { file.map { Double($0.length) / $0.processingFormat.sampleRate } ?? 0 }
    static func has(_ v: Version) -> Bool { url(v.rawValue) != nil }

    init() {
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
        version = v; file = f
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
        let rate = f.processingFormat.sampleRate, frame = AVAudioFramePosition(max(0, second) * rate), left = f.length - frame
        guard left > 0 else { return false }
        main.scheduleSegment(f, startingFrame: frame, frameCount: AVAudioFrameCount(left), at: nil)
        main.prepare(withFrameCount: 8192)
        from = Double(frame) / rate; begun = now() + 0.04
        main.play(at: host(begun)); playing = true
        lean(front, at: begun); settle(1)
        return true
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
        main.stop()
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
            guard !idle.isEmpty, let u = Sound.url("lines/\(id)") ?? Sound.url(id), let f = try? AVAudioFile(forReading: u) else { continue }
            let node = idle.removeLast(), t = start ?? now() + 0.06, rate = f.processingFormat.sampleRate
            let frame = AVAudioFramePosition((start == nil ? position(at: t) : from) * rate), left = f.length - frame
            guard left > 0 else { idle.append(node); continue }
            engine.disconnectNodeOutput(node); engine.connect(node, to: engine.mainMixerNode, format: f.processingFormat)
            node.volume = 0
            inPieces(f, on: node, from: frame)
            node.prepare(withFrameCount: 4096); node.play(at: host(t))
            leads[id] = Lead(node: node, file: f, gain: 0, target: 1)
        }
    }
    /// Reading a line straight through, Apple's decoder silently skips packets it dislikes, and the line creeps ahead of the orchestra (up to a tenth of a second),
    /// or goes silent for good. A jump always lands right. So the line is read in short pieces, each with its own place in time, from two readers in turn:
    /// one reader alone would see nothing to jump over.
    private func inPieces(_ f: AVAudioFile, on node: AVAudioPlayerNode, from first: AVAudioFramePosition) {
        let rate = f.processingFormat.sampleRate, piece = AVAudioFramePosition(rate * 2)
        let readers = [f, (try? AVAudioFile(forReading: f.url)) ?? f]
        var at = first, turn = 0
        while at < f.length {
            let n = min(piece, f.length - at)
            node.scheduleSegment(readers[turn], startingFrame: at, frameCount: AVAudioFrameCount(n), at: AVAudioTime(sampleTime: at - first, atRate: rate))
            at += n; turn = 1 - turn
        }
    }
    /// Called every frame: loudness moves in small steps, never with a click.
    func settle(_ dt: Double) {
        let q = Float(1 - exp(-dt / 0.07)), forward = leads.values.contains { $0.target > 0 }
        mainGain += ((forward ? 0.3 : 1) - mainGain) * q; main.volume = mainGain
        for (id, l) in leads {
            let g = l.gain + (l.target - l.gain) * q; leads[id]!.gain = g; l.node.volume = g * 0.95
            if l.target == 0, g < 0.01 { l.node.stop(); idle.append(l.node); leads[id] = nil }
        }
    }
    /// A short taste of one player's line, for touching a note or moving through the music by hand.
    func taste(_ id: String, at second: Double, for length: Double, loud: Float = 0.8) {
        guard wake(), version == .orchestra else { return }
        let node = tasters[nextTaster]; nextTaster = (nextTaster + 1) % tasters.count
        reader.async { [self] in
            if tasterFiles[id] == nil, let u = Sound.url("lines/\(id)") ?? Sound.url(id) { tasterFiles[id] = try? AVAudioFile(forReading: u) }
            guard let f = tasterFiles[id] else { return }
            let rate = f.processingFormat.sampleRate, frame = AVAudioFramePosition(max(0, second - 0.01) * rate), n = AVAudioFrameCount(length * rate)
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
