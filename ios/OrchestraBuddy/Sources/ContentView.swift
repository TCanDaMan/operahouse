import SwiftUI

struct ContentView: View {
    let player: Player
    /// Back to the page the music was opened from.
    let close: () -> Void
    @State private var details = false

    var body: some View {
        GeometryReader { g in
            let top = g.safeAreaInsets.top, under = g.safeAreaInsets.bottom, side = max(g.safeAreaInsets.leading, g.safeAreaInsets.trailing), w = g.size.width, h = g.size.height + top + under
            let low = h < 500, phone = min(w, h) <= 500 || w <= 760, foot = (low ? 84 : 202) + under
            ZStack(alignment: .topLeading) {
                ScoreView(player: player, top: top, foot: foot, side: side)
                Tools(player: player, phone: phone, close: close).padding(.horizontal, 14 + side).padding(.top, top + 4)
                Away(player: player, lines: player.above, up: true, phone: phone)
                    .frame(maxWidth: .infinity, alignment: .trailing).padding(.trailing, 14 + side).padding(.top, top + 88)
                VStack(spacing: 0) {
                    Spacer(minLength: 0)
                    Away(player: player, lines: player.below, up: false, phone: phone).frame(maxWidth: .infinity, alignment: .trailing).padding(14).padding(.trailing, side)
                    if !player.wide { Strip(player: player).frame(height: 30).padding(.horizontal, (phone ? 14 : 32) + side).transition(.opacity) }
                    Foot(player: player, details: $details, seats: !phone, low: low).padding(.horizontal, side).padding(.bottom, under).frame(height: foot).background(Color.paper)
                }
                Knob(player: player).position(x: player.knobX, y: h - foot - 15)
                Hint(player: player).frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .bottom).padding(.bottom, foot + 66)
            }
            .ignoresSafeArea()
            .animation(.easeOut(duration: 0.35), value: player.wide)
        }
        .background(Color.paper).foregroundStyle(Color.ink)
        .sheet(isPresented: $details) { Details(player: player) }
        .onChange(of: player.missed) { details = true }
    }
}

private struct Tools: View {
    @Bindable var player: Player; let phone: Bool, close: () -> Void
    var body: some View {
        HStack(spacing: 8) {
            Button(action: close) { Image(systemName: "xmark").font(.system(size: 16, weight: .semibold)).frame(width: 44, height: 44).contentShape(.circle) }
                .background(Color.pill.opacity(0.95), in: .circle).shadow(color: .ink.opacity(0.17), radius: 3, y: 1).accessibilityLabel("Close the music")
            if !player.wide {
                Button { player.out() } label: { Text("Whole piece").lineLimit(1).padding(.horizontal, 16).frame(minHeight: 44) }
                    .background(Color.pill.opacity(0.95), in: .capsule).shadow(color: .ink.opacity(0.17), radius: 3, y: 1)
            }
            Spacer(minLength: 0)
            Choice(names: phone ? ["All", "Now"] : ["All players", "Playing now"], at: player.every ? 0 : 1) { player.every = $0 == 0 }
                .shadow(color: .ink.opacity(0.17), radius: 3, y: 1)
        }.font(.system(size: 15, weight: .medium)).buttonStyle(.plain)
    }
}

struct Choice: View {
    let names: [String], at: Int, pick: (Int) -> Void
    var body: some View {
        HStack(spacing: 0) {
            ForEach(names.indices, id: \.self) { i in
                Button { if i != at { pick(i) } } label: { Text(names[i]).lineLimit(1).padding(.horizontal, 13).frame(minHeight: 38).contentShape(.capsule) }
                    .foregroundStyle(i == at ? Color.pill : .ink).background(i == at ? Color.ink : .clear, in: .capsule)
                    .accessibilityAddTraits(i == at ? .isSelected : [])
            }
        }.padding(3).background(Color.pill.opacity(0.95), in: .capsule).buttonStyle(.plain).font(.system(size: 15))
    }
}

/// Players who sound outside the part of the page on show. A tap goes to the nearest.
private struct Away: View {
    let player: Player, lines: [Int], up: Bool, phone: Bool
    var body: some View {
        let most = phone ? 1 : 2, names = lines.prefix(most).map { player.score.lines[$0].name }.joined(separator: ", ")
        Button { if let l = lines.first { player.show(l, up: up) } } label: {
            Text((up ? "Above: " : "Below: ") + names + (lines.count > most ? " and \(lines.count - most) more" : ""))
                .font(.system(size: 14)).padding(.horizontal, 14).frame(minHeight: 36)
        }
        .buttonStyle(.plain).background(Color.pill.opacity(0.95), in: .capsule).shadow(color: .ink.opacity(0.17), radius: 3, y: 1)
        .opacity(lines.isEmpty ? 0 : 1).allowsHitTesting(!lines.isEmpty).accessibilityHidden(lines.isEmpty).animation(.easeOut(duration: 0.3), value: lines.isEmpty)
    }
}

private struct Knob: View {
    let player: Player
    var body: some View {
        Button { player.toggle() } label: {
            Image(systemName: player.playing ? "pause.fill" : "play.fill").font(.system(size: 24)).foregroundStyle(.white)
                .frame(width: 60, height: 60).background(Color.red_, in: .circle)
                .background(Circle().fill(Color.red_.opacity(0.22)).scaleEffect(1 + player.loud * 0.6))
                .shadow(color: Color(Ink(0x5a1a0a)).opacity(0.27), radius: 7, y: 3)
                // a near miss still counts: beside it stand the players' names, and a tap there brings one forward
                .contentShape(.rect.inset(by: -8))
        }.buttonStyle(.plain).accessibilityLabel(player.playing ? "Stop" : "Play")
    }
}

private struct Hint: View {
    let player: Player
    @State private var shown = ""
    var body: some View {
        Text(shown).font(.system(size: 18)).multilineTextAlignment(.center).foregroundStyle(Color.pill)
            .padding(.horizontal, 18).padding(.vertical, 12).background(Color.ink, in: .rect(cornerRadius: 16)).frame(maxWidth: 460).padding(.horizontal, 24)
            .opacity(player.hint.isEmpty ? 0 : 1).animation(.easeOut(duration: 0.3), value: player.hint.isEmpty).allowsHitTesting(false)
            .onChange(of: player.hint) { _, s in if !s.isEmpty { shown = s } }
    }
}

/// The whole piece as one thin strip: slide along it to go anywhere.
private struct Strip: View {
    let player: Player
    @State private var was: Bool?
    @State private var halts = 0
    var body: some View {
        GeometryReader { g in
            ZStack(alignment: .leading) {
                Picture(score: player.score)
                Rectangle().fill(Color.red_).frame(width: 3).offset(x: player.progress * g.size.width - 1)
            }
            .clipShape(.rect(cornerRadius: 9)).overlay(RoundedRectangle(cornerRadius: 9).stroke(Color.ink.opacity(0.12)))
            .contentShape(.rect.inset(by: -7))
            .gesture(DragGesture(minimumDistance: 0).onChanged { d in
                if was == nil { was = player.playing; halts = player.halts; player.stop() }
                player.seek(clamp(d.location.x / g.size.width, 0, 1) * player.score.total, resume: false)
            }.onEnded { _ in player.arrive(); if was == true, halts == player.halts { player.start() }; was = nil })
        }
        .accessibilityElement().accessibilityLabel("Place in the piece").accessibilityValue("Bar \(player.score.bar(player.progress * player.score.total) + 1)")
        .accessibilityAdjustableAction { d in
            let p = player.score.passages, i = player.passage + (d == .increment ? 1 : -1)
            if p.indices.contains(i) { player.seek(player.score.bars[p[i].bar - 1].start); player.arrive() }
        }
    }
}
private struct Picture: View, Equatable {
    let score: Score
    static func == (a: Picture, b: Picture) -> Bool { a.score === b.score }
    var body: some View {
        Canvas { c, s in
            c.fill(Path(CGRect(origin: .zero, size: s)), with: .linearGradient(Gradient(stops: score.wash.map { .init(color: Color($0.1), location: $0.0) }),
                                                                               startPoint: .zero, endPoint: CGPoint(x: s.width, y: 0)))
            for l in score.lines {
                var p = Path()
                for n in l.notes {
                    let x = n.at / score.total * s.width, y = s.height - 5 - (n.midi - score.low) / (score.high - score.low) * (s.height - 10)
                    p.move(to: CGPoint(x: x + 0.6, y: y)); p.addLine(to: CGPoint(x: max(x + 1, n.stop / score.total * s.width - 0.8), y: y))
                }
                c.stroke(p, with: .color(Color(Stage.colours[l.kind]!).opacity(0.5)), style: StrokeStyle(lineWidth: 0.9, lineCap: .round))
            }
        }.drawingGroup()
    }
}

/// What to listen for just now, and the players in their seats.
private struct Foot: View {
    let player: Player; @Binding var details: Bool; let seats: Bool, low: Bool
    var body: some View {
        let p = player.score.passages[player.passage], next = player.passage + 1 < player.score.passages.count ? player.score.passages[player.passage + 1].bar - 1 : player.score.bars.count
        HStack(alignment: .top, spacing: 28) {
            Button { details = true } label: {
                VStack(alignment: .leading, spacing: 4) {
                    HStack(alignment: .firstTextBaseline, spacing: 12) {
                        let name = player.wide ? player.score.title : p.name, bars = player.wide ? "" : "Bars \(p.bar) to \(next)"
                        // the name is never cut short: it gets smaller, then the bar numbers go
                        ViewThatFits(in: .horizontal) {
                            heading(name, low ? 24 : 30, bars); heading(name, 24, bars); heading(name, 24, "").minimumScaleFactor(0.7)
                        }
                        Spacer(minLength: 0)
                        Image(systemName: "chevron.up").font(.system(size: 16, weight: .semibold)).frame(width: 44, height: 44).background(Color.ink.opacity(0.06), in: .circle)
                    }
                    // the first paragraph: what follows it, the music for musicians, is in the sheet
                    Text(player.wide ? player.score.about : p.text[player.depth].components(separatedBy: "\n\n")[0])
                        .font(.system(size: 17)).lineSpacing(3).lineLimit(low ? 1 : 6).multilineTextAlignment(.leading)
                }.contentShape(.rect)
            }.buttonStyle(.plain).frame(maxWidth: 760, alignment: .leading).accessibilityHint("Opens the settings and credits").accessibilityIdentifier("details")
            if seats { Spacer(minLength: 0); Seats(player: player).frame(maxWidth: 430) }
        }.padding(.horizontal, seats ? 32 : 16).padding(.top, low ? 8 : 18).frame(maxHeight: .infinity, alignment: .top)
    }
}

private func heading(_ name: String, _ size: Double, _ bars: String) -> some View {
    HStack(alignment: .firstTextBaseline, spacing: 12) {
        Text(name).font(.custom("Baskerville", size: size)).lineLimit(1)
        if !bars.isEmpty { Text(bars).font(.system(size: 15)).foregroundStyle(Color.dim).lineLimit(1) }
    }
}

/// Every seat, lit while it sounds. Hold one to bring it forward, or tap it to keep it in front.
struct Seats: View {
    let player: Player
    @State private var down: String?
    var body: some View {
        VStack(spacing: 4) {
            let rows = player.score.scenes[player.scene].seats, high = [36.0, 36, 36, 36, 36, 29, 24][min(6, rows.count)]
            ForEach(rows.indices, id: \.self) { r in
                HStack(spacing: 4) { ForEach(rows[r]) { seat($0, high) } }
            }
        }.padding(8).background(Color(Ink(0x211917)), in: .rect(cornerRadius: 18))
    }
    private func seat(_ s: Score.Seat, _ high: Double) -> some View {
        let on = !s.lines.isEmpty && s.lines.allSatisfy(player.front.contains), c = Color(Stage.colours[player.score.lines[s.lines[0]].kind]!)
        return VStack(spacing: high < 29 ? 1 : 4) {
            // a large choir shares four lights
            HStack(spacing: 4) { ForEach(0..<min(4, s.lines.count), id: \.self) { i in Light(player: player, lines: stride(from: i, to: s.lines.count, by: 4).map { s.lines[$0] }) } }.frame(height: 7)
            Text(s.name).font(.system(size: 13)).lineLimit(1).minimumScaleFactor(0.8)
        }
        .foregroundStyle(on ? Color(Ink(0x211917)) : Color(Ink(0xefe0cd))).frame(maxWidth: .infinity, minHeight: high)
        .background(on ? Color(Ink(0xfff6e4)) : Color(Ink(0x362a26)), in: .rect(cornerRadius: 9))
        .overlay(RoundedRectangle(cornerRadius: 9).strokeBorder(c, lineWidth: on ? 3 : 0)).contentShape(.rect)
        .onLongPressGesture(minimumDuration: 0.26, maximumDistance: 60) { down = s.id; player.hold(Set(s.lines)) } onPressingChanged: { if !$0, down == s.id { down = nil; player.hold([]) } }
        .simultaneousGesture(TapGesture().onEnded { if down == nil { player.pin(s.lines) } })
        .accessibilityElement(children: .ignore).accessibilityLabel(s.name).accessibilityAddTraits(on ? [.isButton, .isSelected] : .isButton)
        .accessibilityAction { player.pin(s.lines) }
    }
}
private struct Light: View {
    let player: Player, lines: [Int]
    var body: some View {
        let v = Double(lines.map { player.lights[$0] }.max() ?? 0)
        Circle().fill(Color(Ink(0x7a6a60))).frame(width: 7, height: 7)
            .overlay(Circle().inset(by: -1).fill(Color(Ink(0xffc861))).shadow(color: Color(Ink(0xffb847)).opacity(0.8), radius: 5).opacity(v))
    }
}

private struct Details: View {
    @Bindable var player: Player
    @Environment(Guide.self) private var guide: Guide?
    @Environment(\.dismiss) private var dismiss
    var body: some View {
        let p = player.score.passages[player.passage]
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 22) {
                    if player.store.act.state != .here { PackRow(store: player.store, pack: player.store.act) }
                    VStack(alignment: .leading, spacing: 8) {
                        Text(p.name).font(.custom("Baskerville", size: 30))
                        Explained(text: p.text[player.depth], guide: guide).font(.system(size: 18)).lineSpacing(4)
                        if Set(p.text).count > 1 { Choice(names: ["New to it", "More detail", "For musicians"], at: player.depth) { player.depth = $0 } }  // the scenes have one text so far
                    }
                    row("The page shows") { Choice(names: ["Notes", "Notes and ribbons", "Ribbons"], at: player.look.rawValue) { player.look = Look(rawValue: $0)! } }
                    if Sound.has(.piano) { row("You hear") { Choice(names: ["Orchestra", "Piano"], at: player.piano ? 1 : 0) { player.piano = $0 == 1 } } }
                    if player.store.offered.count > 1 { row("Sound quality") { Choice(names: ["320 kbps", "Lossless"], at: player.lossless && [.here, .waiting].contains(player.store.lossless.standing) ? 1 : 0) { player.quality(lossless: $0 == 1) } } }
                    // the act itself stands at the top of the sheet until it is here
                    if !player.store.act.inside, player.store.offered.count > 1 {
                        row("Recordings", slides: false) { VStack(spacing: 0) { ForEach(player.store.offered.filter { $0.state == .here || $0.id != player.store.act.id }) { PackRow(store: player.store, pack: $0) } } }
                    }
                    row("Players", slides: false) { Seats(player: player).frame(maxWidth: 430) }
                    Grid(alignment: .leadingFirstTextBaseline, horizontalSpacing: 18, verticalSpacing: 8) {
                        help("Tap", "Play or stop")
                        help("Drag left or right", "Move through the music")
                        help("Drag up or down", "See the other players, when they do not all fit")
                        help("Pinch", "From the whole piece to one note")
                        help("Hold a line or a seat", "Bring that player forward. Use more fingers for more players")
                        help("Tap a name or a seat", "Keep that player in front")
                    }.font(.system(size: 16))
                    Text("""
                    The orchestra is our recording, made in Logic Pro with its own instruments. The singers' lines are played by free sampled instruments from \
                    Versilian Studios Chamber Orchestra 2: cellos for the low voices, violas for Parsifal and the tenors, a clarinet for Kundry and the other women, a flute for the boys. \
                    All notes and words were entered by hand from the printed scores. The piano version is by Joseph Rubinstein, 1882. \
                    Piano: Salamander Grand by Alexander Holm, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Notes engraved with Verovio.
                    """).font(.system(size: 14)).foregroundStyle(Color.dim).tint(.ink)
                }.padding(24).frame(maxWidth: 720, alignment: .leading).frame(maxWidth: .infinity)
            }
            .background(Color.paper).foregroundStyle(Color.ink)
            .navigationTitle("\(player.score.work): \(player.score.title)").navigationBarTitleDisplayMode(.inline)
            .toolbar { ToolbarItem(placement: .confirmationAction) { Button("Done") { dismiss() } } }
        }.presentationDetents([.medium, .large]).presentationBackgroundInteraction(.enabled(upThrough: .medium)).preferredColorScheme(.light)
    }
    private func row(_ title: String, slides: Bool = true, @ViewBuilder _ content: () -> some View) -> some View {
        VStack(alignment: .leading, spacing: 8) { Text(title).font(.system(size: 14, weight: .semibold)).foregroundStyle(Color.dim); if slides { ScrollView(.horizontal, showsIndicators: false) { content() } } else { content() } }
    }
    private func help(_ a: String, _ b: String) -> some View { GridRow { Text(a).fontWeight(.semibold); Text(b) } }
}
