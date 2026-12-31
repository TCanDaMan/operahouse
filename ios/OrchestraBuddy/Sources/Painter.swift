import Metal
import QuartzCore
import UIKit
import CoreText

struct Ink: Equatable {
    var r, g, b: UInt8
    init(_ hex: UInt32) { r = UInt8(hex >> 16 & 255); g = UInt8(hex >> 8 & 255); b = UInt8(hex & 255) }
    static let ink = Ink(0x182e2b), paper = Ink(0xfbf8f0), red = Ink(0xbe3b21), staff = Ink(0x7d8b83), quiet = Ink(0x53615a)
    var ui: UIColor { UIColor(red: CGFloat(r) / 255, green: CGFloat(g) / 255, blue: CGFloat(b) / 255, alpha: 1) }
}

/// Paints a frame in order, like a canvas: every shape becomes triangles whose edges are smoothed in the shader.
final class Painter {
    /// kind 0: a rounded stroke, a = (along, across, half width). 1: note glyph, 2: text, a = (u, v). 3: flat colour. 4: paper grain.
    private struct Vertex {
        var x, y: Float
        var r, g, b, a: UInt8
        var kind: Float
        var e, d, w, pad: Float
    }
    private struct Batch { var multiply: Bool; var clip: CGRect; var from: Int; var count: Int }
    enum Align { case left, center }

    let device: MTLDevice
    private let queue: MTLCommandQueue
    private let normal, multiplied: MTLRenderPipelineState
    private var vertices: [Vertex] = []
    private var batches: [Batch] = []
    private var buffers: [MTLBuffer?] = [nil, nil, nil]
    private var turn = 0
    private let ready = DispatchSemaphore(value: 3)
    private(set) var size = CGSize.zero
    private(set) var scale = 2.0
    private var feather: Float = 0.5
    var alpha = 1.0

    init(device: MTLDevice, glyphs: [(name: String, path: String)]) throws {
        self.device = device
        queue = device.makeCommandQueue()!
        let library = try device.makeLibrary(source: Painter.shader, options: nil)
        func pipeline(_ multiply: Bool) throws -> MTLRenderPipelineState {
            let p = MTLRenderPipelineDescriptor()
            p.vertexFunction = library.makeFunction(name: "place"); p.fragmentFunction = library.makeFunction(name: "tint")
            let c = p.colorAttachments[0]!
            c.pixelFormat = .bgra8Unorm; c.isBlendingEnabled = true
            c.sourceRGBBlendFactor = multiply ? .destinationColor : .one
            c.destinationRGBBlendFactor = .oneMinusSourceAlpha
            c.sourceAlphaBlendFactor = .one; c.destinationAlphaBlendFactor = .oneMinusSourceAlpha
            return try device.makeRenderPipelineState(descriptor: p)
        }
        normal = try pipeline(false); multiplied = try pipeline(true)
        vertices.reserveCapacity(120_000)
        makeGlyphs(glyphs)
        newTextSheet()
    }

    // MARK: a frame

    func begin(size: CGSize, scale: Double) {
        if scale != self.scale { self.scale = scale; newTextSheet() }
        self.size = size; feather = Float(1 / scale); alpha = 1
        vertices.removeAll(keepingCapacity: true); batches.removeAll(keepingCapacity: true)
        batches.append(Batch(multiply: false, clip: CGRect(origin: .zero, size: size), from: 0, count: 0))
    }
    /// Everything painted from here on is kept inside the box, or darkens what is under it.
    func layer(clip: CGRect? = nil, multiply: Bool = false) {
        batches[batches.count - 1].count = vertices.count - batches[batches.count - 1].from
        batches.append(Batch(multiply: multiply, clip: clip ?? CGRect(origin: .zero, size: size), from: vertices.count, count: 0))
    }
    func present(_ drawable: CAMetalDrawable) {
        batches[batches.count - 1].count = vertices.count - batches[batches.count - 1].from
        guard !vertices.isEmpty, let commands = queue.makeCommandBuffer() else { return }
        ready.wait()
        turn = (turn + 1) % 3
        let bytes = vertices.count * MemoryLayout<Vertex>.stride
        if (buffers[turn]?.length ?? 0) < bytes {
            buffers[turn] = device.makeBuffer(length: max(bytes * 3 / 2, 1 << 20), options: .storageModeShared)
        }
        let pass = MTLRenderPassDescriptor()
        pass.colorAttachments[0].texture = drawable.texture
        pass.colorAttachments[0].loadAction = .clear; pass.colorAttachments[0].storeAction = .store
        pass.colorAttachments[0].clearColor = MTLClearColor(red: 251 / 255, green: 248 / 255, blue: 240 / 255, alpha: 1)
        guard let buffer = buffers[turn], let e = commands.makeRenderCommandEncoder(descriptor: pass) else { ready.signal(); return }
        vertices.withUnsafeBytes { buffer.contents().copyMemory(from: $0.baseAddress!, byteCount: bytes) }
        var view = SIMD4<Float>(Float(size.width), Float(size.height), Float(scale), 0)
        e.setVertexBuffer(buffer, offset: 0, index: 0)
        e.setVertexBytes(&view, length: 16, index: 1); e.setFragmentBytes(&view, length: 16, index: 1)
        e.setFragmentTexture(glyphSheet, index: 0); e.setFragmentTexture(textSheet, index: 1)
        let w = drawable.texture.width, h = drawable.texture.height
        for b in batches where b.count > 0 {
            let x0 = max(0, min(w, Int((b.clip.minX * scale).rounded()))), x1 = max(0, min(w, Int((b.clip.maxX * scale).rounded())))
            let y0 = max(0, min(h, Int((b.clip.minY * scale).rounded()))), y1 = max(0, min(h, Int((b.clip.maxY * scale).rounded())))
            guard x1 > x0, y1 > y0 else { continue }
            e.setScissorRect(MTLScissorRect(x: x0, y: y0, width: x1 - x0, height: y1 - y0))
            e.setRenderPipelineState(b.multiply ? multiplied : normal)
            e.drawPrimitives(type: .triangle, vertexStart: b.from, vertexCount: b.count)
        }
        e.endEncoding()
        commands.present(drawable)
        commands.addCompletedHandler { [ready] _ in ready.signal() }
        commands.commit()
    }

    // MARK: shapes

    @inline(__always)
    private func v(_ x: Double, _ y: Double, _ c: Ink, _ a: Double, _ kind: Float, _ e: Float, _ d: Float, _ w: Float) -> Vertex {
        Vertex(x: Float(x), y: Float(y), r: c.r, g: c.g, b: c.b, a: UInt8(max(0, min(255, a * 255 + 0.5))), kind: kind, e: e, d: d, w: w, pad: 0)
    }
    @inline(__always)
    private func quad(_ a: Vertex, _ b: Vertex, _ c: Vertex, _ d: Vertex) {
        vertices.append(a); vertices.append(b); vertices.append(c); vertices.append(b); vertices.append(d); vertices.append(c)
    }
    func rect(_ x: Double, _ y: Double, _ w: Double, _ h: Double, _ c: Ink) { fade(x, y, w, h, c, 1, c, 1) }
    /// A box that goes from one colour to another, left to right.
    func fade(_ x: Double, _ y: Double, _ w: Double, _ h: Double, _ c0: Ink, _ a0: Double, _ c1: Ink, _ a1: Double) {
        quad(v(x, y, c0, a0 * alpha, 3, 0, 0, 0), v(x, y + h, c0, a0 * alpha, 3, 0, 0, 0),
             v(x + w, y, c1, a1 * alpha, 3, 0, 0, 0), v(x + w, y + h, c1, a1 * alpha, 3, 0, 0, 0))
    }
    func grain() {
        let w = Double(size.width), h = Double(size.height)
        quad(v(0, 0, .ink, alpha, 4, 0, 0, 0), v(0, h, .ink, alpha, 4, 0, 0, 0), v(w, 0, .ink, alpha, 4, 0, 0, 0), v(w, h, .ink, alpha, 4, 0, 0, 0))
    }
    func line(_ x0: Double, _ y0: Double, _ x1: Double, _ y1: Double, _ width: Double, _ c: Ink, round: Bool = false) {
        let dx = x1 - x0, dy = y1 - y0, l = (dx * dx + dy * dy).squareRoot()
        guard l > 0 else { if round { dot(x0, y0, width / 2, c) }; return }
        // a line thinner than a pixel is drawn one pixel wide and paler
        let thin = min(1, width * scale), hw = max(width / 2, 0.5 / scale), a = alpha * thin
        let out = hw + Double(feather), nx = -dy / l * out, ny = dx / l * out, W = Float(hw), D = Float(out)
        quad(v(x0 + nx, y0 + ny, c, a, 0, 0, D, W), v(x0 - nx, y0 - ny, c, a, 0, 0, -D, W),
             v(x1 + nx, y1 + ny, c, a, 0, 0, D, W), v(x1 - nx, y1 - ny, c, a, 0, 0, -D, W))
        if round { cap(x0, y0, -dx / l, -dy / l, hw, c, a); cap(x1, y1, dx / l, dy / l, hw, c, a) }
    }
    /// Half a disc at the end of a stroke that runs in the direction (ux, uy).
    private func cap(_ x: Double, _ y: Double, _ ux: Double, _ uy: Double, _ hw: Double, _ c: Ink, _ a: Double) {
        let out = hw + Double(feather), nx = -uy * out, ny = ux * out, W = Float(hw), D = Float(out)
        quad(v(x + nx, y + ny, c, a, 0, 0, D, W), v(x - nx, y - ny, c, a, 0, 0, -D, W),
             v(x + nx + ux * out, y + ny + uy * out, c, a, 0, D, D, W), v(x - nx + ux * out, y - ny + uy * out, c, a, 0, D, -D, W))
    }
    func dot(_ x: Double, _ y: Double, _ r: Double, _ c: Ink) {
        let o = r + Double(feather), W = Float(r), D = Float(o)
        quad(v(x - o, y - o, c, alpha, 0, -D, -D, W), v(x - o, y + o, c, alpha, 0, -D, D, W),
             v(x + o, y - o, c, alpha, 0, D, -D, W), v(x + o, y + o, c, alpha, 0, D, D, W))
    }
    /// A bar with upright ends, for beams.
    func beam(_ x0: Double, _ y0: Double, _ x1: Double, _ y1: Double, _ thick: Double, _ c: Ink) {
        let hw = max(thick / 2, 0.5 / scale), o = hw + Double(feather), W = Float(hw), D = Float(o)
        quad(v(x0, y0 - o, c, alpha, 0, 0, -D, W), v(x0, y0 + o, c, alpha, 0, 0, D, W),
             v(x1, y1 - o, c, alpha, 0, 0, -D, W), v(x1, y1 + o, c, alpha, 0, 0, D, W))
    }

    /// How a ribbon's light changes from left to right: nothing at x0, .44 at x1, all of it at x2.
    struct Glow {
        let x0, x1, x2: Double
        @inline(__always) func at(_ x: Double) -> Double {
            x <= x0 ? 0 : x < x1 ? 0.44 * (x - x0) / (x1 - x0) : x < x2 ? 0.44 + 0.56 * (x - x1) / (x2 - x1) : 1
        }
    }
    /// A level stretch of ribbon.
    func level(_ x0: Double, _ x1: Double, _ y: Double, _ width: Double, _ c: Ink, capLeft: Bool, capRight: Bool, glow: Glow? = nil) {
        guard x1 >= x0 else { return }
        let hw = width / 2, o = hw + Double(feather), W = Float(hw), D = Float(o)
        func piece(_ a: Double, _ b: Double) {
            let p = alpha * (glow?.at(a) ?? 1), q = alpha * (glow?.at(b) ?? 1)
            quad(v(a, y - o, c, p, 0, 0, -D, W), v(a, y + o, c, p, 0, 0, D, W), v(b, y - o, c, q, 0, 0, -D, W), v(b, y + o, c, q, 0, 0, D, W))
        }
        var a = x0
        if let g = glow {
            if g.x2 <= x0 { return }
            for m in [g.x0, g.x1, g.x2] where m > a && m < x1 { piece(a, m); a = m }
        }
        piece(a, x1)
        if capLeft { cap(x0, y, -1, 0, hw, c, alpha * (glow?.at(x0) ?? 1)) }
        if capRight { cap(x1, y, 1, 0, hw, c, alpha * (glow?.at(x1) ?? 1)) }
    }
    /// The bend that joins one note's ribbon to the next: level at both ends.
    func bend(_ x0: Double, _ y0: Double, _ x1: Double, _ y1: Double, _ width: Double, _ c: Ink, glow: Glow? = nil) {
        let w = x1 - x0, hw = width / 2, o = hw + Double(feather), W = Float(hw), D = Float(o)
        guard w > 0 else { return }
        let far = max(w, abs(y1 - y0)), n = max(2, min(14, Int(far / 3)))
        let cx0 = x1 - w * 0.45, cx1 = x1 - w * 0.55
        var pl = v(x0, y0 - o, c, alpha * (glow?.at(x0) ?? 1), 0, 0, -D, W), pr = v(x0, y0 + o, c, alpha * (glow?.at(x0) ?? 1), 0, 0, D, W)
        for i in 1...n {
            let t = Double(i) / Double(n), u = 1 - t
            let x = u * u * u * x0 + 3 * u * u * t * cx0 + 3 * u * t * t * cx1 + t * t * t * x1
            let y = y0 + (y1 - y0) * (3 * u * t * t + t * t * t)
            var dx = 3 * (u * u * (cx0 - x0) + 2 * u * t * (cx1 - cx0) + t * t * (x1 - cx1)), dy = 3 * (y1 - y0) * 2 * u * t
            let l = max(1e-6, (dx * dx + dy * dy).squareRoot()); dx /= l; dy /= l
            let a = alpha * (glow?.at(x) ?? 1)
            let nl = v(x + dy * o, y - dx * o, c, a, 0, 0, -D, W), nr = v(x - dy * o, y + dx * o, c, a, 0, 0, D, W)
            quad(pl, pr, nl, nr); pl = nl; pr = nr
        }
    }
    /// The space between two curves with the same ends, for slurs and ties. The points are already in place on the glass.
    func slur(_ p: (Double, Double), _ a: (Double, Double), _ b: (Double, Double), _ q: (Double, Double),
              _ d: (Double, Double), _ e: (Double, Double), _ c: Ink) {
        let n = max(6, min(28, Int(abs(q.0 - p.0) / 12)))
        var pl: Vertex?, pr: Vertex?
        for i in 0...n {
            let t = Double(i) / Double(n), u = 1 - t, k0 = u * u * u, k1 = 3 * u * u * t, k2 = 3 * u * t * t, k3 = t * t * t
            let x0 = k0 * p.0 + k1 * a.0 + k2 * b.0 + k3 * q.0, y0 = k0 * p.1 + k1 * a.1 + k2 * b.1 + k3 * q.1
            let x1 = k0 * p.0 + k1 * e.0 + k2 * d.0 + k3 * q.0, y1 = k0 * p.1 + k1 * e.1 + k2 * d.1 + k3 * q.1
            let x = (x0 + x1) / 2, y = (y0 + y1) / 2
            var dx = -3 * u * u * p.0 + 3 * (u * u - 2 * u * t) * a.0 + 3 * (2 * u * t - t * t) * b.0 + 3 * t * t * q.0
            var dy = -3 * u * u * p.1 + 3 * (u * u - 2 * u * t) * a.1 + 3 * (2 * u * t - t * t) * b.1 + 3 * t * t * q.1
            let l = max(1e-6, (dx * dx + dy * dy).squareRoot()); dx /= l; dy /= l
            let hw = max(0.45 / scale + 0.1, abs((x1 - x0) * -dy + (y1 - y0) * dx) / 2), o = hw + Double(feather)
            let nl = v(x + dy * o, y - dx * o, c, alpha, 0, 0, Float(-o), Float(hw)), nr = v(x - dy * o, y + dx * o, c, alpha, 0, 0, Float(o), Float(hw))
            if let l0 = pl, let r0 = pr { quad(l0, r0, nl, nr) }
            pl = nl; pr = nr
        }
    }

    // MARK: note glyphs, drawn once, large, and scaled down from there

    private struct Cell { var u0, v0, u1, v1: Float; var x, y, w, h: Double }
    private var glyphSheet: MTLTexture!
    private var cells: [Cell] = []
    func glyph(_ g: Int, _ x: Double, _ y: Double, _ sp: Double, _ c: Ink) {
        let s = cells[g], x0 = x + s.x * sp, y0 = y + s.y * sp, x1 = x0 + s.w * sp, y1 = y0 + s.h * sp
        quad(v(x0, y0, c, alpha, 1, s.u0, s.v0, 0), v(x0, y1, c, alpha, 1, s.u0, s.v1, 0),
             v(x1, y0, c, alpha, 1, s.u1, s.v0, 0), v(x1, y1, c, alpha, 1, s.u1, s.v1, 0))
    }
    private func makeGlyphs(_ glyphs: [(name: String, path: String)]) {
        let W = 4096, H = 2048, space = 84.0, q = space * 0.004, pad = 16.0
        let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W, space: CGColorSpaceCreateDeviceGray(),
                            bitmapInfo: CGImageAlphaInfo.none.rawValue)!
        ctx.setFillColor(gray: 0, alpha: 1); ctx.fill(CGRect(x: 0, y: 0, width: W, height: H)); ctx.setFillColor(gray: 1, alpha: 1)
        let paths = glyphs.map { Painter.path($0.path) }
        cells = Array(repeating: Cell(u0: 0, v0: 0, u1: 0, v1: 0, x: 0, y: 0, w: 0, h: 0), count: glyphs.count)
        var x = 0.0, y = 0.0, row = 0.0
        for i in paths.indices.sorted(by: { paths[$0].boundingBox.height > paths[$1].boundingBox.height }) {
            let b = paths[i].boundingBoxOfPath, w = (b.width * q).rounded(.up) + pad * 2, h = (b.height * q).rounded(.up) + pad * 2
            if x + w > Double(W) { x = 0; y += row; row = 0 }
            assert(y + h <= Double(H), "the glyph sheet is full")
            ctx.saveGState()
            ctx.translateBy(x: x + pad - b.minX * q, y: Double(H) - y - pad - b.maxY * q); ctx.scaleBy(x: q, y: q)
            ctx.addPath(paths[i]); ctx.fillPath(); ctx.restoreGState()
            cells[i] = Cell(u0: Float(x / Double(W)), v0: Float(y / Double(H)), u1: Float((x + w) / Double(W)), v1: Float((y + h) / Double(H)),
                            x: (b.minX * q - pad) / space, y: (-b.maxY * q - pad) / space, w: w / space, h: h / space)
            x += w; row = max(row, h)
        }
        let d = MTLTextureDescriptor.texture2DDescriptor(pixelFormat: .r8Unorm, width: W, height: H, mipmapped: true)
        d.mipmapLevelCount = 5; d.usage = .shaderRead
        glyphSheet = device.makeTexture(descriptor: d)!
        glyphSheet.replace(region: MTLRegionMake2D(0, 0, W, H), mipmapLevel: 0, withBytes: ctx.data!, bytesPerRow: W)
        let commands = queue.makeCommandBuffer()!, blit = commands.makeBlitCommandEncoder()!
        blit.generateMipmaps(for: glyphSheet); blit.endEncoding(); commands.commit()
    }
    /// The font's outlines use only M, L, Q, C and Z.
    private static func path(_ s: String) -> CGPath {
        let p = CGMutablePath(); var op: Character = "M", n: [CGFloat] = []
        func flush() {
            let pt = stride(from: 0, to: n.count - 1, by: 2).map { CGPoint(x: n[$0], y: n[$0 + 1]) }
            switch op {
            case "M": if let f = pt.first { p.move(to: f); pt.dropFirst().forEach { p.addLine(to: $0) } }
            case "L": pt.forEach { p.addLine(to: $0) }
            case "Q": for i in stride(from: 0, to: pt.count - 1, by: 2) { p.addQuadCurve(to: pt[i + 1], control: pt[i]) }
            case "C": for i in stride(from: 0, to: pt.count - 2, by: 3) { p.addCurve(to: pt[i + 2], control1: pt[i], control2: pt[i + 1]) }
            default: break
            }
            n = []
        }
        var spaced = ""
        for ch in s { if ch.isLetter && ch != "e" { spaced += " \(ch) " } else if ch == "," { spaced += " " } else { spaced.append(ch) } }
        for w in spaced.split(separator: " ") {
            if let d = Double(w) { n.append(d) } else { flush(); op = w.first!; if op == "Z" { p.closeSubpath() } }
        }
        flush(); return p
    }

    // MARK: words

    enum Face: String { case sans = "HelveticaNeue-Bold", bold = "Baskerville-Bold", italic = "Baskerville-Italic", serif = "Baskerville" }
    private struct Label { var cell: Cell; var width: Double }
    private var textSheet: MTLTexture!
    private var labels: [String: Label] = [:]
    private var pen = CGPoint.zero, penRow = 0.0
    private let sheet = 2048
    private func newTextSheet() {
        let d = MTLTextureDescriptor.texture2DDescriptor(pixelFormat: .r8Unorm, width: sheet, height: sheet, mipmapped: false)
        d.usage = .shaderRead
        textSheet = device.makeTexture(descriptor: d)!; labels = [:]; pen = .zero; penRow = 0
    }
    /// Kept between frames only: when the sheet is full it is emptied before a new frame begins.
    func tidy() { if pen.y > Double(sheet) * 0.8 { newTextSheet() } }

    private func label(_ s: String, _ face: Face, _ size: Double, halo: Bool) -> Label {
        let key = "\(face.rawValue)|\(size)|\(halo)|\(s)"
        if let l = labels[key] { return l }
        let font = CTFontCreateWithName(face.rawValue as CFString, size, nil)
        let line = CTLineCreateWithAttributedString(NSAttributedString(string: s, attributes: [NSAttributedString.Key(kCTFontAttributeName as String): font]))
        let path = CGMutablePath(), width = CTLineGetTypographicBounds(line, nil, nil, nil)
        for run in CTLineGetGlyphRuns(line) as! [CTRun] {
            let n = CTRunGetGlyphCount(run); var g = [CGGlyph](repeating: 0, count: n), at = [CGPoint](repeating: .zero, count: n)
            CTRunGetGlyphs(run, CFRange(), &g); CTRunGetPositions(run, CFRange(), &at)
            let used = (CTRunGetAttributes(run) as NSDictionary)[kCTFontAttributeName as String].map { $0 as! CTFont } ?? font
            for i in 0..<n { if let p = CTFontCreatePathForGlyph(used, g[i], nil) { path.addPath(p, transform: CGAffineTransform(translationX: at[i].x, y: at[i].y)) } }
        }
        let shape: CGPath = halo ? path.copy(strokingWithWidth: 4, lineCap: .round, lineJoin: .round, miterLimit: 2) : path
        let b = shape.isEmpty ? CGRect(x: 0, y: 0, width: 1, height: 1) : shape.boundingBoxOfPath, pad = 2.0
        let w = (b.width * scale).rounded(.up) + pad * 2, h = (b.height * scale).rounded(.up) + pad * 2
        if pen.x + w > Double(sheet) { pen = CGPoint(x: 0, y: pen.y + penRow); penRow = 0 }
        guard w <= Double(sheet), pen.y + h <= Double(sheet) else { return Label(cell: Cell(u0: 0, v0: 0, u1: 0, v1: 0, x: 0, y: 0, w: 0, h: 0), width: width) }
        let iw = Int(w), ih = Int(h)
        let ctx = CGContext(data: nil, width: iw, height: ih, bitsPerComponent: 8, bytesPerRow: iw, space: CGColorSpaceCreateDeviceGray(),
                            bitmapInfo: CGImageAlphaInfo.none.rawValue)!
        ctx.setFillColor(gray: 0, alpha: 1); ctx.fill(CGRect(x: 0, y: 0, width: iw, height: ih)); ctx.setFillColor(gray: 1, alpha: 1)
        ctx.translateBy(x: pad - b.minX * scale, y: pad - b.minY * scale); ctx.scaleBy(x: scale, y: scale)
        ctx.addPath(shape); ctx.fillPath()
        textSheet.replace(region: MTLRegionMake2D(Int(pen.x), Int(pen.y), iw, ih), mipmapLevel: 0, withBytes: ctx.data!, bytesPerRow: iw)
        let S = Double(sheet), top = (h - pad) / scale + b.minY
        let l = Label(cell: Cell(u0: Float(pen.x / S), v0: Float(pen.y / S), u1: Float((pen.x + w) / S), v1: Float((pen.y + h) / S),
                                 x: b.minX - pad / scale, y: -top, w: w / scale, h: h / scale), width: width)
        labels[key] = l; pen.x += w; penRow = max(penRow, h)
        return l
    }
    func width(_ s: String, _ face: Face, _ size: Double) -> Double { s.isEmpty ? 0 : label(s, face, size, halo: false).width }
    /// Sizes that change with the zoom are rounded to a few steps and stretched the rest of the way.
    func text(_ s: String, _ face: Face, _ size: Double, _ x: Double, _ y: Double, _ c: Ink, align: Align = .left, halo: Bool = false) {
        guard !s.isEmpty else { return }
        let step = size <= 15 ? size : pow(1.18, (log(size) / log(1.18)).rounded(.up)), f = size / step
        for h in halo ? [true, false] : [false] {
            let l = label(s, face, step, halo: h), x0 = x + (align == .center ? -l.width * f / 2 : 0) + l.cell.x * f, y0 = y + l.cell.y * f, k = l.cell, ink = h ? Ink.paper : c
            quad(v(x0, y0, ink, alpha, 2, k.u0, k.v0, 0), v(x0, y0 + k.h * f, ink, alpha, 2, k.u0, k.v1, 0),
                 v(x0 + k.w * f, y0, ink, alpha, 2, k.u1, k.v0, 0), v(x0 + k.w * f, y0 + k.h * f, ink, alpha, 2, k.u1, k.v1, 0))
        }
    }

    private static let shader = """
    #include <metal_stdlib>
    using namespace metal;
    struct In { packed_float2 at; packed_uchar4 color; float kind; packed_float4 a; };
    struct Out { float4 at [[position]]; float4 color; float4 a; float kind [[flat]]; };
    vertex Out place(uint i [[vertex_id]], const device In *in [[buffer(0)]], constant float4 &view [[buffer(1)]]) {
        In p = in[i]; Out o; float2 q = float2(p.at) / view.xy;
        o.at = float4(q.x * 2 - 1, 1 - q.y * 2, 0, 1); o.color = float4(uchar4(p.color)) / 255; o.a = float4(p.a); o.kind = p.kind; return o;
    }
    fragment float4 tint(Out p [[stage_in]], constant float4 &view [[buffer(1)]],
                         texture2d<float> glyphs [[texture(0)]], texture2d<float> words [[texture(1)]]) {
        constexpr sampler fine(filter::linear, mip_filter::linear, address::clamp_to_edge), plain(filter::linear, address::clamp_to_edge);
        float cover = 1;
        if (p.kind < .5) cover = saturate((p.a.z - length(p.a.xy)) * view.z + .5);
        else if (p.kind < 1.5) cover = glyphs.sample(fine, p.a.xy, bias(-.5)).r;
        else if (p.kind < 2.5) cover = words.sample(plain, p.a.xy).r;
        else if (p.kind > 3.5) {
            uint2 g = uint2(p.at.xy / max(1.0, view.z * .5)); uint s = g.x * 1664525u + g.y * 1013904223u; s ^= s >> 13; s *= 0x5bd1e995u; s ^= s >> 15;
            float a = float((s >> 8) % 34u) / 255 * p.color.a; return float4(float3((s >> 31) ? a : 0), a);
        }
        float a = p.color.a * cover; return float4(p.color.rgb * a, a);
    }
    """
}
