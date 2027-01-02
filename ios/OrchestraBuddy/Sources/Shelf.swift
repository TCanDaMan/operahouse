import SwiftUI

/// The way in: composers, the opera with its drawn story, tunes, listening paths and acts. Everything here opens the player at one exact bar, and the player leads back.
struct Shelf: View {
    @Bindable var guide: Guide
    var body: some View {
        NavigationStack(path: $guide.path) {
            Composers(guide: guide).navigationDestination(for: Stop.self) { s in
                switch s {
                case .opera: Opera(guide: guide)
                case .words: WordsPage(guide: guide)
                case .act(let id): if let a = guide.library.act(id) { ActPage(guide: guide, act: a) }
                case .tune(let id): if let t = guide.library.tune(id) { TunePage(guide: guide, tune: t) }
                case .path(let i): PathPage(guide: guide, at: i)
                }
            }
        }
        .tint(.ink).foregroundStyle(Color.ink)
        .onChange(of: guide.path) { guide.hush() }
        .fullScreenCover(isPresented: $guide.open) { ContentView(player: guide.player) { guide.close() } }
    }
}

private func serif(_ size: Double, _ like: Font.TextStyle = .title) -> Font { .custom("Baskerville", size: size, relativeTo: like) }

/// One page: it scrolls, on paper, and its lines never get too long.
private struct Page<Content: View>: View {
    let title: String; @ViewBuilder let content: Content
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 34) { content }
                .frame(maxWidth: 940, alignment: .leading).padding(.horizontal, 18).padding(.top, 8).padding(.bottom, 48).frame(maxWidth: .infinity)
        }
        .background(Color.paper).navigationTitle(title).navigationBarTitleDisplayMode(.inline).toolbarBackground(Color.paper, for: .navigationBar)
    }
}
private struct Titled<Content: View>: View {
    let title: String; @ViewBuilder let content: Content
    var body: some View {
        VStack(alignment: .leading, spacing: 14) {
            Text(title).font(serif(29)).accessibilityAddTraits(.isHeader)
            content
        }
    }
}
private struct Pill: View {
    let name: String, icon: String; var hot = false; let act: () -> Void
    var body: some View {
        Button(action: act) {
            Label(name, systemImage: icon).font(.callout.weight(.semibold)).padding(.horizontal, 20).padding(.vertical, 8).frame(minHeight: 50)
                .foregroundStyle(Color.pill).background(hot ? Color.red_ : .ink, in: .capsule)
        }.buttonStyle(.plain)
    }
}

/// A place in the music. What the app cannot play yet is there to be seen, says so, and is not a button.
private struct Going: View {
    let guide: Guide, name: String, act: String, bar: Int; var lines: [String] = [], meta = ""
    var body: some View {
        let reach = guide.reach(act, bar), on = reach != .none
        Button { if reach == .here { guide.enter(bar, lines: lines) } else { guide.path.append(.act(act)) } } label: {
            HStack(spacing: 14) {
                Image(systemName: reach == .away ? "arrow.down" : "play.fill").font(.footnote).frame(width: 40, height: 40).background(Color.ink.opacity(0.07), in: .circle).opacity(on ? 1 : 0)
                VStack(alignment: .leading, spacing: 2) {
                    Text(name).font(.body.weight(.medium)).multilineTextAlignment(.leading)
                    if reach != .here { Text(on ? "Not downloaded" : "Not in the app yet").font(.footnote).foregroundStyle(Color.dim) }
                }
                Spacer(minLength: 8)
                if !meta.isEmpty { Text(meta).font(.subheadline).foregroundStyle(Color.dim) }
            }.frame(minHeight: 58).contentShape(.rect)
        }
        .buttonStyle(.plain).allowsHitTesting(on).accessibilityElement(children: .combine).accessibilityRemoveTraits(on ? [] : .isButton)
        .overlay(alignment: .bottom) { Rectangle().fill(Color.ink.opacity(0.12)).frame(height: 1) }
    }
}
private struct Onward: View {
    let name: String, to: Stop; var meta = ""
    var body: some View {
        NavigationLink(value: to) {
            HStack(spacing: 14) {
                Text(name).font(.body.weight(.medium)).multilineTextAlignment(.leading)
                Spacer(minLength: 8)
                if !meta.isEmpty { Text(meta).font(.subheadline).foregroundStyle(Color.dim).multilineTextAlignment(.trailing) }
                Image(systemName: "chevron.right").font(.footnote.weight(.semibold)).foregroundStyle(Color.dim)
            }.frame(minHeight: 58).contentShape(.rect)
        }.buttonStyle(.plain).overlay(alignment: .bottom) { Rectangle().fill(Color.ink.opacity(0.12)).frame(height: 1) }
    }
}
private struct Print: View {
    let name: String
    var body: some View { if let i = UIImage(named: name + ".jpg") { Image(uiImage: i).resizable().accessibilityHidden(true) } else { Color.ink.opacity(0.08) } }
}

// MARK: pages

private struct Composers: View {
    let guide: Guide
    var body: some View {
        Page(title: "Composers") {
            Titled(title: guide.library.composer.name) {
                Explained(text: guide.library.composer.text, guide: guide).font(.body).lineSpacing(3)
                NavigationLink(value: Stop.opera) {
                    VStack(alignment: .leading, spacing: 4) {
                        Print(name: "hero-wide").aspectRatio(2.6, contentMode: .fit).clipShape(.rect(cornerRadius: 17))
                        Text("Parsifal").font(serif(27)).padding(.top, 8)
                        Text("Three acts, 1882").font(.subheadline).foregroundStyle(Color.dim)
                    }.contentShape(.rect)
                }.buttonStyle(.plain).accessibilityElement(children: .combine)
                VStack(alignment: .leading, spacing: 4) {
                    Text("Das Rheingold").font(serif(27))
                    Text("Planned next. There is no music yet.").font(.subheadline)
                }.foregroundStyle(Color.dim).frame(maxWidth: .infinity, alignment: .leading).padding(20)
                    .background(Color.ink.opacity(0.05), in: .rect(cornerRadius: 17)).accessibilityElement(children: .combine)
            }
        }
    }
}

private struct Opera: View {
    let guide: Guide
    @Environment(\.horizontalSizeClass) private var size
    @Environment(\.verticalSizeClass) private var tall
    @Environment(\.dynamicTypeSize) private var type
    /// The bar to go on from. The row comes and goes only while the picture above it is in sight, so that a page left further down stays where it was.
    @State private var left: Int?
    @State private var top = true
    var body: some View {
        let l = guide.library, small = size == .compact && tall != .compact, below = small && type.isAccessibilitySize, start = Pill(name: "Play from the beginning", icon: "play.fill", hot: true) { guide.enter(1) }
        Page(title: "Parsifal") {
            VStack(alignment: .leading, spacing: 8) {
                Print(name: small ? "hero-tall" : "hero-wide").aspectRatio(small ? 430.0 / 520 : 2.6, contentMode: .fit).clipShape(.rect(cornerRadius: 17))
                    .overlay(alignment: small ? .topLeading : .leading) {
                        VStack(alignment: .leading, spacing: 0) {
                            Text(l.composer.name).font(.callout).dynamicTypeSize(...DynamicTypeSize.accessibility2)
                            Text("Parsifal").font(.custom("Baskerville", fixedSize: small ? 78 : 104)).tracking(-3).lineLimit(1).minimumScaleFactor(0.6).accessibilityAddTraits(.isHeader)
                            if !below { start.padding(.top, 12) }
                        }.padding(small ? 22 : 44)
                    }
                    .onScrollVisibilityChange(threshold: 0.5) { top = $0; if $0 { left = guide.left } }
                if below { start }
                if let b = left, let s = l.act("act1")?.scenes.last(where: { $0.from <= b }) { Going(guide: guide, name: "Go on: \(s.name)", act: "act1", bar: b, meta: "Bar \(b)") }
            }
            .onAppear { left = guide.left }
            .onChange(of: guide.left) { _, b in if top || (left != nil && b != nil) { left = b } }
            Titled(title: "The whole opera") {
                Keys(guide: guide)
                Story(guide: guide, high: small ? 300 : 384)
                Card(guide: guide, place: l.places[guide.place])
            }
            Titled(title: "Who is who") {
                People(guide: guide)
                Onward(name: "All names and words", to: .words)
            }
            Titled(title: "Tunes") { Tunes(tunes: l.tunes) }
            Titled(title: "Listening paths") {
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 12) {
                        ForEach(l.paths.indices, id: \.self) { i in
                            NavigationLink(value: Stop.path(i)) {
                                Print(name: "path-\(i)").frame(width: 200, height: 173)
                                    .overlay(alignment: .bottomLeading) { Text(l.paths[i].name).font(serif(20, .title3)).lineLimit(1).minimumScaleFactor(0.7).padding(14) }
                                    .clipShape(.rect(cornerRadius: 15))
                            }.buttonStyle(.plain)
                        }
                    }.padding(.horizontal, 18)
                }.scrollClipDisabled().padding(.horizontal, -18)
            }
            Titled(title: "Scene by scene") {
                VStack(spacing: 0) {
                    ForEach(l.acts) { a in
                        let n = a.scenes.filter { guide.reach(a.id, $0.from) == .here }.count, none = guide.reach(a.id, a.scenes.first?.from ?? 1) == .none
                        Onward(name: a.name, to: .act(a.id), meta: none ? "Not in the app yet" : "\(n) of \(a.scenes.count) scenes play")
                    }
                }
            }
        }
    }
}

/// Shows one tune in the drawing, and plays it.
private struct Keys: View {
    let guide: Guide
    var body: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) {
                ForEach(guide.library.tunes.prefix(3)) { t in
                    let on = guide.lit == t.id
                    Button { guide.lit = on ? nil : t.id; on ? guide.hush() : guide.ring(t.id) } label: {
                        HStack(spacing: 8) { Capsule().fill(Color(t.colour)).frame(width: 18, height: 5); Text(t.name).font(.subheadline) }
                            .padding(.horizontal, 14).frame(minHeight: 44).background(Color(t.colour).opacity(on ? 0.2 : 0.07), in: .capsule)
                    }.buttonStyle(.plain).accessibilityAddTraits(on ? .isSelected : [])
                }
            }.padding(.horizontal, 18)
        }.padding(.horizontal, -18)
    }
}

/// The opera from left to right, with the tunes drawn where they sound.
private struct Story: View {
    let guide: Guide, high: Double
    var body: some View {
        let l = guide.library, wide = high * 1360 / 384, one = wide / l.span
        ScrollViewReader { to in
            ScrollView(.horizontal, showsIndicators: false) {
                ZStack(alignment: .topLeading) {
                    Print(name: "story").frame(width: wide, height: high)
                    HStack(spacing: 0) {
                        ForEach(l.places.indices, id: \.self) { i in
                            Button { guide.place = i } label: {
                                Text(l.places[i].short).font(serif(18, .body)).foregroundStyle(Color.pill).lineLimit(1).minimumScaleFactor(0.6).dynamicTypeSize(...DynamicTypeSize.xLarge)
                                    .padding(.bottom, 6).overlay(alignment: .bottom) { if guide.place == i { Capsule().fill(Color.pill).frame(height: 3) } }
                                    .padding(.horizontal, 8).padding(.bottom, 8)
                                    .frame(width: l.places[i].wide * one, height: high, alignment: .bottomLeading)
                                    .contentShape(.rect)
                            }.buttonStyle(.plain).id(i).accessibilityAddTraits(guide.place == i ? .isSelected : [])
                        }
                    }
                    ForEach(threads(wide)) { t in
                        NavigationLink(value: Stop.tune(t.tune)) {
                            Ribbon(heights: t.heights).stroke(Color.pill, style: StrokeStyle(lineWidth: 9, lineCap: .round, lineJoin: .round))
                                .overlay { Ribbon(heights: t.heights).stroke(t.colour, style: StrokeStyle(lineWidth: 4.5, lineCap: .round, lineJoin: .round)) }
                                .frame(width: t.wide, height: high * 0.085).padding(.vertical, high * 0.0225).contentShape(.rect)
                        }
                        .buttonStyle(.plain).opacity(guide.lit == nil || guide.lit == t.tune ? 1 : 0.12).animation(.easeOut(duration: 0.2), value: guide.lit)
                        .offset(x: t.x, y: t.y - high * 0.0225).accessibilityLabel("\(l.tune(t.tune)?.name ?? ""), \(l.places[t.place].short)")
                    }
                }.frame(width: wide, height: high, alignment: .topLeading).clipShape(.rect(cornerRadius: 17)).padding(.horizontal, 18)
            }
            .scrollClipDisabled()
            .onChange(of: guide.place) { _, i in withAnimation { to.scrollTo(i, anchor: .center) } }
        }.padding(.horizontal, -18)
    }
    private struct Thread: Identifiable { let id, place: Int; let tune: String; let heights: [Double]; let colour: Color; let x, y, wide: Double }
    /// Where each line hangs, as on the web page (threads_ in front.js).
    private func threads(_ wide: Double) -> [Thread] {
        let l = guide.library; var x = 0.0, all: [Thread] = []
        for (i, p) in l.places.enumerated() {
            let w = p.wide / l.span * wide
            for k in p.tunes {
                let shape = k == "open" && i == l.places.count - 1 ? "last" : k == "grail" && p.act == "act2" ? "bent" : k
                guard let h = l.contours[shape], let t = l.tune(k) else { continue }
                let long = min(w * 0.74, k == "open" ? 150 : 100), side = k == "grail" ? 0.72 : k == "faith" ? 0.3 : 0.5, down = k == "open" ? 0.06 : k == "grail" ? 0.2 : 0.33
                all.append(Thread(id: all.count, place: i, tune: k, heights: h, colour: Color(t.colour), x: x + (w - long) * side, y: down * high, wide: long))
            }
            x += w
        }
        return all
    }
}
/// A melody as one line: level while a note lasts, bending to the next.
private struct Ribbon: Shape {
    let heights: [Double]
    func path(in r: CGRect) -> Path {
        var p = Path(); guard heights.count > 1, let lo = heights.min(), let hi = heights.max() else { return p }
        let g = r.width / Double(heights.count), k = min(7, g * 0.45)
        func y(_ m: Double) -> Double { r.minY + r.height * (1 - (m - lo) / max(1, hi - lo)) }
        p.move(to: CGPoint(x: r.minX, y: y(heights[0])))
        for (i, m) in heights.enumerated() {
            let end = r.minX + g * Double(i + 1); p.addLine(to: CGPoint(x: end - k, y: y(m)))
            if i + 1 < heights.count { p.addCurve(to: CGPoint(x: end + k, y: y(heights[i + 1])), control1: CGPoint(x: end, y: y(m)), control2: CGPoint(x: end, y: y(heights[i + 1]))) }
        }
        return p
    }
}

private struct Card: View {
    let guide: Guide, place: Library.Place
    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text(place.title).font(serif(24, .title2)).accessibilityAddTraits(.isHeader)
            Explained(text: place.text, guide: guide).font(.body).lineSpacing(3)
            if let a = guide.library.act(place.act) {
                VStack(spacing: 0) {
                    ForEach(place.scenes.filter(a.scenes.indices.contains), id: \.self) { Going(guide: guide, name: a.scenes[$0].name, act: a.id, bar: a.scenes[$0].from) }
                    Onward(name: "\(a.name), scene by scene", to: .act(a.id))
                }
            }
        }
    }
}

private struct Tunes: View {
    let tunes: [Library.Tune]
    var body: some View {
        LazyVGrid(columns: [GridItem(.adaptive(minimum: 150), spacing: 12)], spacing: 12) {
            ForEach(tunes) { t in
                NavigationLink(value: Stop.tune(t.id)) {
                    VStack(alignment: .leading, spacing: 14) {
                        Shape_(tune: t, beat: nil).frame(height: 40)
                        Text(t.name).font(serif(20, .title3)).lineLimit(2).multilineTextAlignment(.leading)
                    }.padding(14).frame(maxWidth: .infinity, minHeight: 112, alignment: .topLeading).background(Color(t.colour).opacity(0.13), in: .rect(cornerRadius: 14))
                }.buttonStyle(.plain).accessibilityIdentifier("card-\(t.id)")
            }
        }
    }
}
/// A tune's notes as bars, long and high as they are. The one that sounds is full in colour.
private struct Shape_: View {
    let tune: Library.Tune, beat: Double?
    var body: some View {
        Canvas { c, s in
            let n = tune.notes, end = n.map { $0[0] + $0[1] }.max() ?? 1, lo = n.map { $0[2] }.min() ?? 0, hi = n.map { $0[2] }.max() ?? 1, thick = max(5, s.height * 0.1)
            for q in n {
                let now = beat.map { $0 >= q[0] && $0 < q[0] + q[1] } ?? false
                let r = CGRect(x: q[0] / end * s.width, y: (1 - (q[2] - lo) / max(1, hi - lo)) * (s.height - thick), width: max(2, q[1] / end * s.width - 3), height: thick)
                c.fill(Path(roundedRect: r, cornerRadius: min(4, thick / 2)), with: .color(Color(tune.colour).opacity(beat == nil || now ? 1 : 0.45)))
            }
        }.accessibilityHidden(true)
    }
}

private struct TunePage: View {
    let guide: Guide, tune: Library.Tune
    var body: some View {
        let l = guide.library, here = tune.spots.filter { guide.reach($0.act, $0.bar) == .here }, ringing = guide.ringing == tune.id
        Page(title: tune.name) {
            VStack(alignment: .leading, spacing: 18) {
                Text(tune.name).font(serif(40, .largeTitle)).accessibilityAddTraits(.isHeader)
                TimelineView(.animation(paused: !ringing)) { _ in Shape_(tune: tune, beat: ringing ? guide.beat : nil) }.frame(height: 120)
                Explained(text: tune.text, guide: guide).font(.body).lineSpacing(3)
                Pill(name: ringing ? "Stop" : "Hear the tune alone", icon: ringing ? "stop.fill" : "play.fill") { ringing ? guide.hush() : guide.ring(tune.id) }
                if let s = here.first { Pill(name: "Hear it in the opera", icon: "play.fill", hot: true) { guide.enter(s.bar) } }
            }.padding(20).frame(maxWidth: .infinity, alignment: .leading).background(Color(tune.colour).opacity(0.13), in: .rect(cornerRadius: 17))
            Titled(title: "Where it sounds") {
                Print(name: "story").aspectRatio(1360.0 / 384, contentMode: .fit).overlay {
                    GeometryReader { g in
                        ForEach(tune.spots.indices, id: \.self) { i in
                            let s = tune.spots[i], on = guide.reach(s.act, s.bar) == .here
                            Circle().fill(on ? Color(tune.colour) : Color.pill).stroke(on ? Color.pill : Color(tune.colour), lineWidth: 2).frame(width: 11, height: 11)
                                .position(x: (l.along(s.act, s.bar) ?? 0) * g.size.width, y: g.size.height * 0.4)
                        }
                    }
                }.clipShape(.rect(cornerRadius: 12)).accessibilityHidden(true)
                ForEach(l.acts) { a in ForEach(a.scenes.indices, id: \.self) { i in scene(a, i) } }
                Text("Only the places we are sure of are listed. The tune also sounds in changed forms that are not marked yet.").font(.footnote).foregroundStyle(Color.dim)
            }
            if tune.prelude.count == 3 {
                Titled(title: "In the prelude") {
                    Choice(names: ["New to it", "More detail", "Musicians"], at: guide.player.depth) { guide.player.depth = $0 }
                    Explained(text: tune.prelude[guide.player.depth], guide: guide).font(.body).lineSpacing(4)
                }
            }
            Titled(title: "Other tunes") { Tunes(tunes: l.tunes.filter { $0.id != tune.id }) }
        }
    }
    /// The bars of one scene where the tune sounds: buttons where the app can play them, plain text where it cannot yet.
    @ViewBuilder private func scene(_ a: Library.Act, _ i: Int) -> some View {
        let bars = tune.spots.filter { $0.act == a.id && $0.scene == i }.map(\.bar), on = bars.filter { guide.reach(a.id, $0) == .here }, off = bars.filter { guide.reach(a.id, $0) != .here }
        if !bars.isEmpty {
            VStack(alignment: .leading, spacing: 8) {
                HStack(alignment: .firstTextBaseline) { Text(a.scenes[i].name).font(.body.weight(.medium)); Text(a.name).font(.subheadline).foregroundStyle(Color.dim) }
                if !on.isEmpty {
                    LazyVGrid(columns: [GridItem(.adaptive(minimum: 104), spacing: 8)], alignment: .leading, spacing: 8) {
                        ForEach(on, id: \.self) { b in
                            Button { guide.enter(b) } label: { Label("Bar \(b)", systemImage: "play.fill").font(.subheadline).frame(maxWidth: .infinity, minHeight: 44).background(Color.ink.opacity(0.07), in: .capsule) }.buttonStyle(.plain)
                        }
                    }
                }
                if !off.isEmpty { Text((off.count == 1 ? "Bar " : "Bars ") + off.map(String.init).formatted(.list(type: .and)) + (guide.reach(a.id, off[0]) == .away ? ". Not downloaded." : ". Not in the app yet.")).font(.subheadline).foregroundStyle(Color.dim) }
            }.padding(.vertical, 4)
        }
    }
}

private struct ActPage: View {
    let guide: Guide, act: Library.Act
    var body: some View {
        Page(title: act.name) {
            Text(act.name).font(serif(40, .largeTitle)).accessibilityAddTraits(.isHeader)
            if act.id == "act1", !guide.player.store.act.inside {
                Titled(title: "Recordings") { VStack(spacing: 0) { PackRow(store: guide.player.store, pack: guide.player.store.act); PackRow(store: guide.player.store, pack: guide.player.store.lossless) } }.frame(maxWidth: 680)
            }
            ForEach(act.scenes.indices, id: \.self) { i in
                let s = act.scenes[i], reach = guide.reach(act.id, s.from), on = reach == .here
                VStack(alignment: .leading, spacing: 10) {
                    Text(s.name).font(serif(25, .title2)).accessibilityAddTraits(.isHeader)
                    Text("Bars \(s.from) to \(s.to)" + (on ? "" : reach == .away ? ". Not downloaded." : ". Not in the app yet.")).font(.subheadline).foregroundStyle(Color.dim)
                    if !s.text.isEmpty { Explained(text: s.text, guide: guide).font(.body).lineSpacing(3) }
                    if on { Pill(name: "Play this scene", icon: "play.fill") { guide.enter(s.from) } }
                }.frame(maxWidth: 680, alignment: .leading)
            }
        }
    }
}

private struct PathPage: View {
    let guide: Guide, at: Int
    var body: some View {
        let p = guide.library.paths[at]
        Page(title: p.name) {
            HStack(spacing: 18) {
                // the lower quarter of the print is kept empty for a name, which stands beside it here
                Print(name: "path-\(at)").frame(width: 132, height: 114).frame(height: 84, alignment: .top).clipShape(.rect(cornerRadius: 13))
                Text(p.name).font(serif(36, .largeTitle)).accessibilityAddTraits(.isHeader)
            }
            ForEach(p.parts.indices, id: \.self) { i in
                let part = p.parts[i]
                Titled(title: part.title) {
                    Explained(text: part.text, guide: guide).font(.body).lineSpacing(3)
                    VStack(spacing: 0) {
                        ForEach(part.rows.indices, id: \.self) { j in
                            let r = part.rows[j]
                            if let t = r.tune { Onward(name: r.name, to: .tune(t)) }
                            else if let a = r.act, let b = r.bar { Going(guide: guide, name: r.name, act: a, bar: b, lines: r.lines ?? [], meta: r.meta) }
                        }
                    }
                    if let k = part.link, let u = URL(string: k.url) { Link(k.name, destination: u).font(.body.weight(.medium)).underline().frame(minHeight: 44) }
                }
            }
        }
    }
}
