import SwiftUI
import UIKit

/// The music, filling the glass, and the hands on it.
/// Tap: play or stop. Left and right: move through time. Up and down: see the other players. Pinch: from the whole piece to one note.
/// Hold a line: bring that player forward. A drag keeps the direction it started in, and leans to up and down (Heading.swift).
final class ScoreSurface: UIView {
    override class var layerClass: AnyClass { CAMetalLayer.self }
    private var metal: CAMetalLayer { layer as! CAMetalLayer }
    private let player: Player
    private var stage: Stage { player.stage }
    private var painter: Painter?
    private var link: CADisplayLink?
    private var wanted = true, last = 0.0
    private let tag_ = UILabel()

    init(player: Player) {
        self.player = player
        super.init(frame: .zero)
        isMultipleTouchEnabled = true; backgroundColor = Ink.paper.ui
        if let d = MTLCreateSystemDefaultDevice() {
            metal.device = d; metal.pixelFormat = .bgra8Unorm; metal.framebufferOnly = true; metal.isOpaque = true
            do { painter = try Painter(device: d, glyphs: player.score.glyphs) } catch { assertionFailure("drawing: \(error)") }
        }
        tag_.textColor = .white; tag_.textAlignment = .center; tag_.layer.cornerRadius = 14; tag_.clipsToBounds = true; tag_.alpha = 0
        tag_.font = UIFont(name: "Baskerville", size: 34)
        addSubview(tag_)
        isAccessibilityElement = true; accessibilityIdentifier = "score"; accessibilityLabel = "\(player.score.work), \(player.score.title)"
        accessibilityTraits = [.adjustable, .startsMediaSession]
        accessibilityHint = "Double tap to play or stop. Swipe up or down to move by a bar."
        let wheel = UIPanGestureRecognizer(target: self, action: #selector(wheel(_:)))
        wheel.allowedScrollTypesMask = .continuous; wheel.allowedTouchTypes = []; addGestureRecognizer(wheel)
        let notches = UIPanGestureRecognizer(target: self, action: #selector(notches(_:)))
        notches.allowedScrollTypesMask = .discrete; notches.allowedTouchTypes = []; addGestureRecognizer(notches)
        let spread = UIPinchGestureRecognizer(target: self, action: #selector(spread(_:)))
        spread.allowedTouchTypes = []; addGestureRecognizer(spread)
        player.surface = self
    }
    required init?(coder: NSCoder) { fatalError() }

    override func didMoveToWindow() {
        super.didMoveToWindow()
        link?.invalidate(); link = nil
        guard window != nil else { return }
        let l = CADisplayLink(target: Relay(self), selector: #selector(Relay.frame(_:)))
        l.preferredFrameRateRange = CAFrameRateRange(minimum: 60, maximum: 120, preferred: 120)
        l.add(to: .main, forMode: .common); link = l; need()
    }
    // the link would otherwise keep this view alive for ever
    private final class Relay { weak var to: ScoreSurface?; init(_ t: ScoreSurface) { to = t }; @objc func frame(_ l: CADisplayLink) { to?.frame(l) } }

    override func layoutSubviews() {
        super.layoutSubviews()
        let q = window?.screen.nativeScale ?? traitCollection.displayScale; contentScaleFactor = q
        metal.contentsScale = q; metal.drawableSize = CGSize(width: bounds.width * q, height: bounds.height * q)
        arrange()
    }
    func room(top: Double, foot: Double, side: Double) {
        guard top != stage.safeTop || foot != stage.foot || side != stage.side else { return }
        stage.safeTop = top; stage.foot = foot; stage.side = side; stage.arrange(now: true); arrange()
    }
    private func arrange() {
        stage.still = UIAccessibility.isReduceMotionEnabled
        stage.resize(bounds.width, bounds.height, now: CACurrentMediaTime()); need()
    }
    /// Something changed: draw again.
    func need() { wanted = true; link?.isPaused = false }

    private func frame(_ l: CADisplayLink) {
        let now = l.targetTimestamp, dt = min(0.05, max(0.001, now - last)); last = now
        guard let painter, bounds.width > 0, window != nil else { return }
        #if PROBE
        let began = CACurrentMediaTime(); defer { probe(began, now) }
        #endif
        wanted = false
        glide(now, dt)
        player.tick(now: now, dt: dt)
        let more = stage.advance(now: CACurrentMediaTime(), dt: dt)
        guard let d = metal.nextDrawable() else { return need() }
        painter.begin(size: bounds.size, scale: contentScaleFactor)
        stage.draw(painter, now: CACurrentMediaTime()); painter.present(d)
        player.drawn(now: now)
        if !more, !wanted, !player.playing, coast == nil { l.isPaused = true }
    }

    #if PROBE
    /// For measuring only, built in with SWIFT_ACTIVE_COMPILATION_CONDITIONS=PROBE: one line a second in Documents/probe.txt with the machine's clock,
    /// the place in the recording, how long the work for a frame took and how far apart the frames were, in milliseconds.
    private static let paper: FileHandle? = {
        let u = URL.documentsDirectory.appending(path: "probe.txt"); FileManager.default.createFile(atPath: u.path, contents: nil)
        return try? FileHandle(forWritingTo: u)
    }()
    private var work: [Double] = [], apart: [Double] = [], lastBegan = 0.0, lastLine = 0.0
    private func probe(_ began: Double, _ due: Double) {
        let end = CACurrentMediaTime(); work.append((end - began) * 1000)
        if lastBegan > 0, began - lastBegan < 0.5 { apart.append((began - lastBegan) * 1000) }
        lastBegan = began
        guard end - lastLine >= 1, work.count > 1 else { return }
        lastLine = end; let w = work.sorted(), a = apart.sorted()
        func at(_ x: [Double], _ q: Double) -> Double { x.isEmpty ? 0 : x[Int(q * Double(x.count - 1))] }
        let s = String(format: "clock %.3f heard %.3f shown %.3f playing %d wide %d sp %.2f frames %d work %.2f/%.2f/%.2f apart %.1f/%.1f/%.1f front %@\n", end, player.sound.heard,
                       player.score.seconds(player.pos), player.playing ? 1 : 0, player.wide ? 1 : 0, stage.cam.sp, w.count, at(w, 0.5), at(w, 0.95), w.last!, at(a, 0.5), at(a, 0.95), a.last ?? 0,
                       player.front.isEmpty ? "-" : player.front.sorted().map { player.score.lines[$0].id }.joined(separator: ","))
        try? Self.paper?.write(contentsOf: Data(s.utf8)); work = []; apart = []
    }
    #endif

    // MARK: hands

    private enum Mode { case none, wait, across, updown, pinch, hold, spent }
    private struct Finger { var p: CGPoint; var line: Int? }
    private var fingers: [UITouch: Finger] = [:]
    private var mode = Mode.none
    private var start = CGPoint.zero, moved = false, rolled = CGPoint.zero, was = false, far = false, struck = ""
    /// How many times the music had been halted when the hand took it: one more, and it stays silent.
    private var halts = 0
    private var speed = 0.0, lastMove = 0.0, holdTurn = 0, lastTaste = 0.0
    /// After the finger has left: the music runs on a little and slows down.
    private struct Coast { let across: Bool; var speed: Double }
    private var coast: Coast?

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
        coastEnds(resume: false); stage.land(); player.quiet()
        for t in touches {
            fingers[t] = Finger(p: t.location(in: self))
            if fingers.count == 1 {
                mode = .wait; moved = false; start = fingers[t]!.p; speed = 0; lastMove = CACurrentMediaTime(); holdTurn += 1
                stage.settleView(); far = stage.v.a < 0.35
                let turn = holdTurn
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.23) { [weak self] in
                    guard let self, self.mode == .wait, self.holdTurn == turn, let f = self.fingers.first else { return }
                    self.mode = .hold; self.hold(f.key)
                }
            } else if mode == .hold { hold(t) } else {
                if mode == .across { endAcross(coasting: false) }
                mode = .pinch
            }
        }
        need()
    }
    override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent?) {
        let before = fingers
        for t in touches where fingers[t] != nil { fingers[t]!.p = t.location(in: self) }
        switch mode {
        case .hold: touches.forEach(hold)
        case .pinch:
            guard fingers.count > 1 else { return }
            let two = Array(fingers.keys.prefix(2))
            let a0 = before[two[0]]!.p, b0 = before[two[1]]!.p, a1 = fingers[two[0]]!.p, b1 = fingers[two[1]]!.p
            let f = max(24, hypot(a1.x - b1.x, a1.y - b1.y)) / max(24, hypot(a0.x - b0.x, a0.y - b0.y)), y0 = (a0.y + b0.y) / 2, y1 = (a1.y + b1.y) / 2
            stage.settleView(); stage.auto = false; stage.size(by: f, around: y0); if !player.wide { stage.cam.sy += y1 - y0 }
            player.pinched()
        case .wait:
            guard let p = fingers.first?.value.p else { return }
            let dx = p.x - start.x, dy = p.y - start.y
            // from here on it is neither a hold nor a tap, even if the way is not clear yet
            if !moved, hypot(dx, dy) >= 9 { moved = true; holdTurn += 1 }
            switch Heading.of(dx, dy, playing: player.playing || was, free: player.wide) {
            case .updown: mode = stage.tall && !player.wide ? .updown : .spent; if mode == .updown { stage.cam.sy += dy }
            case .across: startAcross(); across(from: p.x, to: p.x)
            case nil: break
            }
        case .updown:
            guard let t = touches.first, let o = before[t], let f = fingers[t] else { return }
            let d = f.p.y - o.p.y; stage.cam.sy += d; measure(d)
        case .across:
            guard let t = touches.first, let o = before[t], let f = fingers[t] else { return }
            across(from: o.p.x, to: f.p.x); measure(f.p.x - o.p.x)
        case .none, .spent: break
        }
        need()
    }
    private func startAcross() { mode = .across; stage.dragging = true; if player.playing { was = true; halts = player.halts }; player.stop(); player.sound.warm() }
    private func measure(_ d: Double) {
        let now = CACurrentMediaTime(); speed = 0.75 * speed + 0.25 * d / max(0.001, now - lastMove); lastMove = now
    }
    private func across(from a: Double, to b: Double) {
        stage.settleView(); go(to: far ? stage.timeAt(b) : stage.timeAt(stage.xAt(player.pos) - (b - a)))
    }
    /// Moving through the music by hand sounds the notes that pass under the line.
    private func go(to t: Double) {
        let from = player.pos; player.pos = t
        let now = CACurrentMediaTime(), a = min(from, player.pos), b = max(from, player.pos)
        guard now - lastTaste > 0.09, b > a else { return }
        var pitches: Set<Double> = []
        for i in (player.front.isEmpty ? stage.shown.indices.filter { stage.shown[$0] } : player.front.sorted()) where pitches.count < 3 {
            let l = player.score.lines[i], z = seek(l.notes, a) { $0.at }
            if z < l.notes.count, l.notes[z].at <= b, pitches.insert(l.notes[z].midi).inserted {
                player.sound.taste(l.id, at: player.score.seconds(l.notes[z].at), for: 0.45, loud: 0.6)
            }
        }
        if !pitches.isEmpty { lastTaste = now; stage.glowUntil = now + 0.2 }
    }
    private func endAcross(coasting: Bool) {
        stage.dragging = false
        if CACurrentMediaTime() - lastMove > 0.07 { speed = 0 }
        if coasting, !far, !stage.still, abs(speed) > 120 { coast = Coast(across: true, speed: speed) } else { resume() }
    }
    /// The music goes on if a hand had stopped it, also when a new touch cut the running-on short.
    private func resume() { if was { was = false; if halts == player.halts { player.start() } } }
    private func coastEnds(resume again: Bool) { guard let c = coast else { return }; coast = nil; if c.across { if again { resume() } } }
    private func glide(_ now: Double, _ dt: Double) {
        guard var c = coast else { return }
        c.speed *= exp(-dt / 0.32); coast = c; stage.settleView()
        if c.across { go(to: stage.timeAt(stage.xAt(player.pos) - c.speed * dt)) } else { stage.cam.sy += c.speed * dt }
        if abs(c.speed) < 30 || c.across && (player.pos <= 0 || player.pos >= player.score.total - 0.02) { coastEnds(resume: true) }
    }

    private func hold(_ t: UITouch) {
        guard let f = fingers[t], let at = stage.line(at: f.p.x, f.p.y) else { return }
        fingers[t]!.line = at.line
        if !player.held.contains(at.line) { UISelectionFeedbackGenerator().selectionChanged() }
        player.hold(Set(fingers.values.compactMap(\.line)))
        let l = player.score.lines[at.line]
        if !player.playing, let n = at.hit?.note, struck != "\(at.line) \(n.head)" {
            struck = "\(at.line) \(n.head)"; stage.glowUntil = CACurrentMediaTime() + 0.6
            let s = player.score.seconds(n.at); player.sound.taste(l.id, at: s, for: clamp(player.score.seconds(n.stop) - s, 0.4, 2.5))
            ring(f.p, stage.colour(at.line).ui)
        }
        let names = player.held.sorted().map { player.score.lines[$0].name }
        tag_.text = names.joined(separator: " + "); tag_.backgroundColor = stage.colour(at.line).ui
        let s = tag_.intrinsicContentSize, w = min(bounds.width - 20, s.width + 32), h = s.height + 18
        tag_.frame = CGRect(x: clamp(f.p.x - w / 2, 10, bounds.width - w - 10), y: max(stage.safeTop + 12, f.p.y - 112), width: w, height: h)
        UIView.animate(withDuration: 0.16) { self.tag_.alpha = 1 }
    }
    private func ring(_ p: CGPoint, _ c: UIColor) {
        let r = CAShapeLayer(); r.path = UIBezierPath(ovalIn: CGRect(x: -13, y: -13, width: 26, height: 26)).cgPath
        r.position = p; r.fillColor = nil; r.strokeColor = c.cgColor; r.lineWidth = 3; r.opacity = 0; layer.addSublayer(r)
        let grow = CABasicAnimation(keyPath: "transform.scale"); grow.fromValue = 1; grow.toValue = stage.still ? 1 : 4.6
        let fade = CABasicAnimation(keyPath: "opacity"); fade.fromValue = 1; fade.toValue = 0
        let both = CAAnimationGroup(); both.animations = [grow, fade]; both.duration = 0.7; both.timingFunction = CAMediaTimingFunction(name: .easeOut)
        CATransaction.begin(); CATransaction.setCompletionBlock { r.removeFromSuperlayer() }; r.add(both, forKey: nil); CATransaction.commit()
    }

    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) { lift(touches, kept: true) }
    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) { lift(touches, kept: false) }
    private func lift(_ touches: Set<UITouch>, kept: Bool) {
        var at = CGPoint.zero
        for t in touches where fingers[t] != nil { at = t.location(in: self); fingers[t] = nil }
        defer { need() }
        switch mode {
        case .hold:
            player.hold(Set(fingers.values.compactMap(\.line)))
            if fingers.isEmpty { mode = .none; struck = ""; resume(); UIView.animate(withDuration: 0.16) { self.tag_.alpha = 0 } }
        case .pinch: if fingers.isEmpty { mode = .none; resume() }
        case .across: mode = .none; endAcross(coasting: kept)
        case .updown:
            mode = .none; if CACurrentMediaTime() - lastMove > 0.07 { speed = 0 }
            if kept, !stage.still, abs(speed) > 60 { coast = Coast(across: false, speed: speed) }
            resume()
        case .wait:
            mode = .none; holdTurn += 1; guard kept, !moved else { return resume() }
            was = false; stage.settleView()
            if let l = stage.name(at: at.x, at.y) { return player.pin([l]) }
            ring(at, Ink.red.ui); player.tap(x: at.x)
        case .none, .spent: if fingers.isEmpty { mode = .none; resume() }
        }
    }
    /// Two fingers on a trackpad, of a Mac or an iPad with one: the same rule as a finger on the glass.
    @objc private func wheel(_ g: UIPanGestureRecognizer) {
        let d = g.translation(in: self); g.setTranslation(.zero, in: self)
        if g.state == .began { coastEnds(resume: false); stage.land(); player.quiet(); far = false; mode = .none; rolled = .zero }
        stage.settleView()
        if g.state == .began || g.state == .changed {
            if mode == .none {
                rolled.x += d.x; rolled.y += d.y
                switch Heading.of(rolled.x, rolled.y, playing: player.playing || was, free: player.wide, least: 5) {
                case .updown: mode = stage.tall && !player.wide ? .updown : .spent; if mode == .updown { stage.cam.sy += rolled.y }
                case .across: startAcross()
                case nil: break
                }
            } else if mode == .updown { stage.cam.sy += d.y } else if mode == .across { across(from: 0, to: d.x) }
        } else if g.state == .ended || g.state == .cancelled {
            let m = mode; mode = .none
            if m == .across { lastMove = 0; endAcross(coasting: false) } else { resume() }
            let v = g.velocity(in: self).y
            if m == .updown, g.state == .ended, !stage.still, abs(v) > 60 { coast = Coast(across: false, speed: v) }
        }
        need()
    }
    /// The wheel of a mouse changes the size, as on the web page.
    @objc private func notches(_ g: UIPanGestureRecognizer) {
        let d = g.translation(in: self).y; g.setTranslation(.zero, in: self)
        guard d != 0 else { return }
        zoom(exp(clamp(d, -40, 40) * 0.006), at: g.location(in: self).y)
    }
    /// A pinch on a trackpad does not arrive as two fingers.
    @objc private func spread(_ g: UIPinchGestureRecognizer) {
        guard g.state == .began || g.state == .changed else { return }
        zoom(g.scale, at: g.location(in: self).y); g.scale = 1
    }
    private func zoom(_ f: Double, at y: Double) {
        coastEnds(resume: true); stage.land(); stage.settleView(); stage.auto = false; stage.size(by: f, around: y); player.pinched(); need()
    }

    // MARK: VoiceOver and the keyboard

    override func accessibilityActivate() -> Bool { player.toggle(); return true }
    override func accessibilityIncrement() { move(1) }
    override func accessibilityDecrement() { move(-1) }
    override var accessibilityValue: String? { get { "Bar \(player.score.bar(player.pos) + 1)" } set {} }
    private func move(_ n: Int) { let b = player.score.bars; player.seek(b[max(0, min(b.count - 1, player.score.bar(player.pos) + n))].start) }
    override var canBecomeFirstResponder: Bool { true }
    override var keyCommands: [UIKeyCommand]? {
        [UIKeyCommand(input: " ", modifierFlags: [], action: #selector(keyPlay)), UIKeyCommand(input: UIKeyCommand.inputLeftArrow, modifierFlags: [], action: #selector(keyBack)),
         UIKeyCommand(input: UIKeyCommand.inputRightArrow, modifierFlags: [], action: #selector(keyOn))]
    }
    @objc private func keyPlay() { player.toggle() }
    @objc private func keyBack() { move(-1) }
    @objc private func keyOn() { move(1) }
}

struct ScoreView: UIViewRepresentable {
    let player: Player, top: Double, foot: Double, side: Double
    func makeUIView(context: Context) -> ScoreSurface {
        let v = ScoreSurface(player: player); v.room(top: top, foot: foot, side: side); DispatchQueue.main.async { v.becomeFirstResponder() }; return v
    }
    func updateUIView(_ v: ScoreSurface, context: Context) { v.room(top: top, foot: foot, side: side) }
}
