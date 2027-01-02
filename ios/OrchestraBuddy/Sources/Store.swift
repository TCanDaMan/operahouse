import BackgroundAssets
import Observation
import SwiftUI
import System

/// The recordings that are too big to come with the app. Apple keeps them (Apple-Hosted Background Assets); they are fetched when asked for, and can be removed again.
/// The prelude at 320 kbps is always in the app.
@Observable final class Store {
    enum State: Equatable { case away, waiting, loading(Double), here, failed }
    /// `id` is the pack's name at Apple, and the folder everything in it lies in. A recording with another clock is another pack: the app's notes fit only their own.
    @Observable final class Pack: Identifiable {
        let id, name: String, sign: String
        fileprivate(set) var state = State.away
        fileprivate(set) var size: Int?
        /// The same in three words, for those who do not care how far a download has come.
        var standing: State { if case .loading = state { .waiting } else { state == .failed ? .away : state } }
        /// It came inside the app, as in a build for testing: nothing to fetch, nothing to remove.
        fileprivate(set) var inside = false
        @ObservationIgnored fileprivate var progress: Progress?
        @ObservationIgnored fileprivate var work: Task<Void, Never>?
        @ObservationIgnored fileprivate var turn = 0
        fileprivate init(_ id: String, _ name: String, sign: String) { self.id = id; self.name = name; self.sign = sign; if Sound.inside(sign) { inside = true; state = .here } }
        fileprivate var wanted: Bool { get { UserDefaults.standard.bool(forKey: "fetch-" + id) } set { UserDefaults.standard.set(newValue, forKey: "fetch-" + id) } }
    }
    let act = Pack("parsifal-act1", "Act I", sign: "scene/orchestra"), lossless = Pack("parsifal-act1-lossless", "Act I, lossless", sign: "lossless/scene/orchestra")
    /// The recordings on the device are not the same as before: more of them, or (true) fewer.
    @ObservationIgnored var changed: ((Bool) -> Void)?
    /// Lossless is for those who have the act: the separate lines are only there.
    var offered: [Pack] { act.state == .here || lossless.state != .away ? [act, lossless] : [act] }

    /// What is on the device already, and what was on its way when the app was closed.
    func look() {
        for p in [act, lossless] where !p.inside {
            Task { @MainActor in
                if AssetPackManager.shared.assetPackIsAvailableLocally(withID: p.id) { await open(p, p.turn) } else if p.wanted { fetch(p) }
                if p.size == nil { p.size = (try? await AssetPackManager.shared.assetPack(withID: p.id))?.downloadSize }
            }
        }
    }
    func fetch(_ p: Pack) {
        guard p.state == .away || p.state == .failed else { return }
        p.state = .waiting; p.wanted = true; p.turn += 1; let turn = p.turn
        p.work = Task { @MainActor in
            let all = AssetPackManager.shared
            let watch = Task { @MainActor in
                for await u in all.statusUpdates(forAssetPackWithID: p.id) {
                    guard turn == p.turn else { return }
                    if case .downloading(_, let g) = u { p.progress = g; p.state = .loading(g.fractionCompleted) }
                }
            }
            defer { watch.cancel() }
            do {
                let a = try await all.assetPack(withID: p.id); p.size = a.downloadSize
                try await all.ensureLocalAvailability(of: a)
                watch.cancel(); await open(p, turn)
            } catch {
                print("store:", error)
                if turn == p.turn { p.state = .failed; p.progress = nil; p.wanted = false }
            }
        }
    }
    func cancel(_ p: Pack) { p.turn += 1; p.wanted = false; p.progress?.cancel(); p.work?.cancel(); p.progress = nil; p.state = .away }
    func remove(_ p: Pack) {
        guard p.state == .here, !p.inside else { return }
        p.turn += 1; p.state = .away; Sound.forget(p.id); changed?(true)
        Task { do { try await AssetPackManager.shared.remove(assetPackWithID: p.id) } catch { print("store:", error) } }
    }
    /// The folder is asked for, not each file: asked for a file, the system can refuse what it has (developer.apple.com/forums/thread/796356).
    @MainActor private func open(_ p: Pack, _ turn: Int) async {
        let id = p.id, folder = await Task.detached { try? AssetPackManager.shared.url(for: FilePath(id)) }.value
        guard turn == p.turn else { return }
        p.progress = nil; p.wanted = false
        guard let folder, FileManager.default.fileExists(atPath: folder.appending(path: p.sign + ".m4a").path) else { p.state = .failed; return }
        Sound.know(id, folder); p.state = .here; changed?(false)
    }
}

/// One pack of recordings: how big it is, how far it has come, and the one thing to do about it.
struct PackRow: View {
    let store: Store, pack: Store.Pack
    @State private var sure = false
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            ViewThatFits(in: .horizontal) {
                HStack(spacing: 14) { words; Spacer(minLength: 8); button }
                VStack(alignment: .leading, spacing: 10) { words; button }
            }
            if case .loading(let f) = pack.state { ProgressView(value: f).tint(Color.red_).accessibilityLabel("Download of \(pack.name)") }
        }
        .padding(.vertical, 12).frame(minHeight: 58).accessibilityElement(children: .contain).accessibilityIdentifier("pack-" + pack.id)
        .confirmationDialog("Remove the recordings of \(pack.name)?", isPresented: $sure, titleVisibility: .visible) { Button("Remove", role: .destructive) { store.remove(pack) } }
    }
    private var words: some View {
        VStack(alignment: .leading, spacing: 2) {
            Text(pack.name).font(.body.weight(.medium))
            if !about.isEmpty { Text(about).font(.footnote).foregroundStyle(Color.dim).monospacedDigit() }
        }
    }
    private var about: String {
        func bytes(_ n: Double) -> String { Int64(n).formatted(.byteCount(style: .file)) }
        let size = pack.size.map { bytes(Double($0)) } ?? ""
        switch pack.state {
        case .away: return size
        case .waiting: return "Waiting"
        case .loading(let f): return pack.size.map { "\(bytes(Double($0) * f)) of \(size)" } ?? f.formatted(.percent.precision(.fractionLength(0)))
        case .here: return size.isEmpty ? "Downloaded" : "Downloaded, \(size)"
        case .failed: return "The download stopped. Check the connection and the free space."
        }
    }
    @ViewBuilder private var button: some View {
        switch pack.state {
        case .away: small("Download", "arrow.down") { store.fetch(pack) }
        case .failed: small("Try again", "arrow.clockwise") { store.fetch(pack) }
        case .waiting, .loading: small("Cancel", "xmark") { store.cancel(pack) }
        case .here: if !pack.inside { small("Remove", "trash") { sure = true } }
        }
    }
    private func small(_ name: String, _ icon: String, _ act: @escaping () -> Void) -> some View {
        Button(action: act) {
            Label(name, systemImage: icon).font(.callout.weight(.semibold)).padding(.horizontal, 16).frame(minHeight: 44).background(Color.ink.opacity(0.07), in: .capsule).contentShape(.capsule)
        }.buttonStyle(.plain).accessibilityLabel("\(name), \(pack.name)")
    }
}
