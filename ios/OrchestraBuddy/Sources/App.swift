import AVFoundation
import SwiftUI

@main struct OrchestraBuddyApp: App {
    @State private var player: Player?
    @State private var guide: Guide?
    /// For the tests: launched with `-straight-in YES`, the music itself comes first.
    @State private var straight = UserDefaults.standard.bool(forKey: "straight-in")
    init() {
        let p = Bundle.main.url(forResource: "music", withExtension: "json").flatMap { try? Score(url: $0) }.map { Player(score: $0) }
        // and with `-at-bar 109` too, at that bar
        if let p, case let b = UserDefaults.standard.integer(forKey: "at-bar"), p.score.bars.indices.contains(b - 1) { p.pos = p.score.bars[b - 1].start }
        _player = State(initialValue: p); _guide = State(initialValue: p.flatMap { Guide(player: $0) })
    }
    var body: some Scene {
        WindowGroup {
            Group {
                if let player, straight || guide == nil { ContentView(player: player) { straight = false; guide?.close() } }
                else if let guide { Shelf(guide: guide) } else { Text("The music could not be opened.").font(.title2) }
            }.preferredColorScheme(.light).environment(guide)
            #if DEBUG || PROBE
            .onAppear { rehearse() }
            #endif
            #if PROBE
            .onAppear { player?.probe() }
            #endif
        }
    }
}

#if DEBUG || PROBE
/// For the tests: launched with `-unplug-after 12`, the app is told after that many seconds that the headphones are gone;
/// with `-reset-after 12`, that the system's audio service was started anew.
private func rehearse() {
    func after(_ key: String, _ name: Notification.Name, _ info: [AnyHashable: Any]? = nil) {
        let s = UserDefaults.standard.double(forKey: key); guard s > 0 else { return }
        DispatchQueue.main.asyncAfter(deadline: .now() + s) { NotificationCenter.default.post(name: name, object: nil, userInfo: info) }
    }
    after("unplug-after", AVAudioSession.routeChangeNotification, [AVAudioSessionRouteChangeReasonKey: AVAudioSession.RouteChangeReason.oldDeviceUnavailable.rawValue])
    after("reset-after", AVAudioSession.mediaServicesWereResetNotification)
}
#endif

extension Color {
    init(_ i: Ink) { self.init(red: Double(i.r) / 255, green: Double(i.g) / 255, blue: Double(i.b) / 255) }
    static let ink = Color(Ink.ink), paper = Color(Ink.paper), red_ = Color(Ink.red), dim = Color(Ink(0x4c5a54)), pill = Color(Ink(0xfffdf6))
}
