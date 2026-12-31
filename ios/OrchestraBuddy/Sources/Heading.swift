import Foundation

/// Which way a drag goes. Up and down is the easy one, since moving through time by accident takes you out of the music:
/// sideways has to be clearly meant, more so while it plays. The web player uses the same numbers.
enum Heading {
    case across, updown
    /// From where the finger landed, in points. Nothing yet: go on waiting, and leave the music alone.
    /// `free`: the picture of the whole piece, where there is nothing to scroll.
    static func of(_ dx: Double, _ dy: Double, playing: Bool, free: Bool, least: Double = 9) -> Heading? {
        let x = abs(dx), y = abs(dy)
        if free { return hypot(x, y) < 9 ? nil : x >= y ? .across : .updown }
        let far = playing ? 28.0 : 14, flat = playing ? 3.0 : 2
        if x >= far, x >= flat * y { return .across }
        return y >= least ? .updown : nil
    }
}
