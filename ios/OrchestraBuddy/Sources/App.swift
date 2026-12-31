import AVFoundation
import SwiftUI

@main struct OrchestraBuddyApp: App {
    @State private var player: Player? = Bundle.main.url(forResource: "music", withExtension: "json").flatMap { try? Score(url: $0) }.map(Player.init)
    var body: some Scene {
        WindowGroup {
            Group {
                if let player { ContentView(player: player) } else { Text("The music could not be opened.").font(.title2) }
            }.preferredColorScheme(.light)
            #if DEBUG
            .onAppear { unplug() }
            #endif
            #if PROBE
            .onAppear { player?.probe() }
            #endif
        }
    }
}

#if DEBUG
/// For the tests: launched with `-unplug-after 12`, the app is told after that many seconds that the headphones are gone.
private func unplug() {
    let s = UserDefaults.standard.double(forKey: "unplug-after"); guard s > 0 else { return }
    DispatchQueue.main.asyncAfter(deadline: .now() + s) {
        NotificationCenter.default.post(name: AVAudioSession.routeChangeNotification, object: nil,
                                        userInfo: [AVAudioSessionRouteChangeReasonKey: AVAudioSession.RouteChangeReason.oldDeviceUnavailable.rawValue])
    }
}
#endif

extension Color {
    init(_ i: Ink) { self.init(red: Double(i.r) / 255, green: Double(i.g) / 255, blue: Double(i.b) / 255) }
    static let ink = Color(Ink.ink), paper = Color(Ink.paper), red_ = Color(Ink.red), dim = Color(Ink(0x4c5a54)), pill = Color(Ink(0xfffdf6))
}
