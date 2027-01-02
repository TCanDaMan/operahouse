import SwiftUI

/// A text in which every known name and word has a dotted line under it. A tap says who or what it is.
struct Explained: View {
    let text: String, guide: Guide?; var own: String?
    @State private var shown: Library.Entry?
    @State private var after: (() -> Void)?
    var body: some View {
        if let guide {
            Text(guide.library.marked(text, own: own))
                .environment(\.openURL, OpenURLAction { u in
                    guard u.scheme == "word", let e = guide.library.entry(u.host() ?? "") else { return .systemAction }
                    shown = e; return .handled
                })
                .explains($shown, $after, guide)
        } else { Text(text) }
    }
}
private extension View {
    /// The card, and where its buttons lead once it has gone.
    func explains(_ shown: Binding<Library.Entry?>, _ after: Binding<(() -> Void)?>, _ guide: Guide) -> some View {
        sheet(item: shown, onDismiss: { let go = after.wrappedValue; after.wrappedValue = nil; go?() }) { e in
            Explanation(guide: guide, entry: e) { go in after.wrappedValue = go; shown.wrappedValue = nil }
        }
    }
}

/// Who or what it is, its tune, and a way to hear it.
private struct Explanation: View {
    let guide: Guide, entry: Library.Entry, leave: (@escaping () -> Void) -> Void
    @Environment(\.dismiss) private var dismiss
    @State private var high = 320.0
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                HStack(spacing: 16) {
                    if entry.drawn { Portrait(id: entry.id).frame(width: 76, height: 76) }
                    Text(entry.name).font(.custom("Baskerville", size: 30, relativeTo: .title)).accessibilityAddTraits(.isHeader)
                    Spacer(minLength: 0)
                    Button { dismiss() } label: { Image(systemName: "xmark").font(.footnote.weight(.semibold)).frame(width: 44, height: 44).background(Color.ink.opacity(0.07), in: .circle) }.accessibilityLabel("Close")
                }
                Explained(text: entry.text, guide: guide, own: entry.id).font(.body).lineSpacing(3).fixedSize(horizontal: false, vertical: true)
                // over the music there is no page to go to
                if !guide.open, let id = entry.tune, let t = guide.library.tune(id) {
                    Button { leave { guide.path.append(.tune(id)) } } label: {
                        HStack(spacing: 10) { Capsule().fill(Color(t.colour)).frame(width: 18, height: 5); Text(t.name).font(.body.weight(.medium)); Image(systemName: "chevron.right").font(.footnote.weight(.semibold)) }.frame(minHeight: 44).contentShape(.rect)
                    }
                }
                if let at = entry.at {
                    let reach = guide.reach(at.act, at.bar)
                    if reach == .here {
                        Button { leave { guide.enter(at.bar, lines: at.line.map { [$0] } ?? []) } } label: {
                            Label(entry.hear, systemImage: "play.fill").font(.callout.weight(.semibold)).padding(.horizontal, 20).padding(.vertical, 8).frame(minHeight: 50).foregroundStyle(Color.pill).background(Color.red_, in: .capsule)
                        }
                    } else { Text(reach == .away ? "Its music is not downloaded." : "Its music is not in the app yet.").font(.subheadline).foregroundStyle(Color.dim) }
                }
            }
            .buttonStyle(.plain).padding(22).frame(maxWidth: .infinity, alignment: .leading)
            .onGeometryChange(for: Double.self) { $0.size.height } action: { high = $0 }
        }
        .scrollBounceBehavior(.basedOnSize).background(Color.paper).foregroundStyle(Color.ink).tint(.ink)
        .presentationDetents([.height(high + 12), .large]).presentationBackground(Color.paper).preferredColorScheme(.light)
    }
}
struct Portrait: View {
    let id: String; var round = 16.0
    var body: some View { if let i = UIImage(named: "portrait-\(id).png") { Image(uiImage: i).resizable().aspectRatio(1, contentMode: .fit).clipShape(.rect(cornerRadius: round)).accessibilityHidden(true) } }
}

/// The main characters in a row.
struct People: View {
    let guide: Guide
    @State private var shown: Library.Entry?
    @State private var after: (() -> Void)?
    var body: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(alignment: .top, spacing: 10) {
                ForEach(guide.library.people.compactMap(guide.library.entry)) { e in
                    Button { shown = e } label: {
                        VStack(spacing: 8) { Portrait(id: e.id).frame(width: 84, height: 84); Text(e.name).font(.subheadline).multilineTextAlignment(.center) }.frame(width: 104).contentShape(.rect)
                    }.buttonStyle(.plain)
                }
            }.padding(.horizontal, 10)
        }.padding(.horizontal, -18).explains($shown, $after, guide)
    }
}

/// All names and words, by kind, with a search.
struct WordsPage: View {
    let guide: Guide
    @State private var asked = ""
    @State private var shown: Library.Entry?
    @State private var after: (() -> Void)?
    var body: some View {
        // found by name first, then those whose text speaks of it
        let kinds = [2, 1].flatMap { how in guide.library.kinds.map { k in (id: "\(k.id) \(how)", name: k.name, entries: guide.library.entries.filter { $0.kind == k.id && $0.answers(asked) == how }) } }.filter { !$0.entries.isEmpty }
        List {
            ForEach(kinds, id: \.id) { k in
                Section {
                    ForEach(k.entries) { e in
                        Button { shown = e } label: {
                            HStack(spacing: 14) {
                                if e.drawn { Portrait(id: e.id, round: 10).frame(width: 44, height: 44) }
                                VStack(alignment: .leading, spacing: 2) { Text(e.name).font(.body.weight(.medium)); Text(e.text).font(.subheadline).foregroundStyle(Color.dim).lineLimit(2) }
                                Spacer(minLength: 0)
                            }.contentShape(.rect)
                        }.buttonStyle(.plain).listRowBackground(Color.paper)
                    }
                } header: { Text(k.name).font(.custom("Baskerville", size: 22, relativeTo: .title2)).foregroundStyle(Color.ink).textCase(nil) }
            }
            if kinds.isEmpty { Text("Nothing found for “\(asked)”.").foregroundStyle(Color.dim).listRowBackground(Color.paper) }
        }
        .listStyle(.plain).scrollContentBackground(.hidden).background(Color.paper)
        .searchable(text: $asked, placement: .navigationBarDrawer(displayMode: .always), prompt: "Name or word")
        .navigationTitle("Names and words").navigationBarTitleDisplayMode(.inline).toolbarBackground(Color.paper, for: .navigationBar)
        .explains($shown, $after, guide)
    }
}
