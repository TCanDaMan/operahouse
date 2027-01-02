import XCTest

/// Drives the page the way hands do. Needs the recordings in OrchestraBuddy/Audio (any version will do).
final class HandsTests: XCTestCase {
    let app = XCUIApplication()
    var score: XCUIElement { app.descendants(matching: .any)["score"] }
    var bar: Int { Int((score.value as? String ?? "").filter(\.isNumber)) ?? -1 }
    var playing: Bool { app.buttons["Stop"].exists }

    override func setUp() {
        continueAfterFailure = true
        XCUIDevice.shared.orientation = .portrait
        app.launchArguments = ["-straight-in", "YES", "-playing-now", "NO", "-look", "1", "-depth", "0"]
        app.launch()
        XCTAssert(score.waitForExistence(timeout: 20)); wait(1)
        // the simulator can lose the very first touch of a run: spend one on the empty foot of the panel
        app.coordinate(withNormalizedOffset: CGVector(dx: 0.45, dy: 0.985)).tap()
    }
    func at(_ x: Double, _ y: Double) -> XCUICoordinate { score.coordinate(withNormalizedOffset: CGVector(dx: x, dy: y)) }
    func drag(_ a: XCUICoordinate, _ b: XCUICoordinate) { a.press(forDuration: 0.02, thenDragTo: b, withVelocity: 700, thenHoldForDuration: 0.15) }
    func wait(_ s: Double) { Thread.sleep(forTimeInterval: s) }
    func shot(_ name: String) {
        let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot()); a.name = name; a.lifetime = .keepAlways; add(a)
    }
    /// Along the strip to a place, from 0 to 1. It is slid there from the left, because the play button covers part of the strip. The strip can be touched 7 points beyond its ends.
    func slide(to x: Double) {
        let strip = app.descendants(matching: .any)["Place in the piece"], w = strip.frame.width - 14
        func on(_ x: Double) -> XCUICoordinate { strip.coordinate(withNormalizedOffset: CGVector(dx: 0, dy: 0.5)).withOffset(CGVector(dx: 7 + x * w, dy: 0)) }
        on(0.1).press(forDuration: 0.02, thenDragTo: on(x), withVelocity: 500, thenHoldForDuration: 0.15)
    }
    /// From the whole piece to the page, at a place across it, and stopped there.
    func open(_ x: Double) { at(x, 0.4).tap(); wait(2.4); if !app.buttons["Whole piece"].exists { shot("not-opened") }; XCTAssert(app.buttons["Whole piece"].exists, "a tap opens the page"); if playing { at(0.6, 0.4).tap() }; wait(0.6) }

    func testTapPlaysAndStops() {
        shot("whole")
        XCTAssertFalse(playing)
        at(0.4, 0.4).tap(); wait(3); XCTAssert(playing); shot("playing")
        at(0.6, 0.4).tap(); wait(0.6); XCTAssertFalse(playing)
        let b = bar; wait(1.5); XCTAssertEqual(bar, b, "it moves while stopped"); shot("stopped")
        app.buttons["Play"].tap(); wait(1); XCTAssert(playing)
        app.buttons["Stop"].tap(); wait(0.5); XCTAssertFalse(playing)
        app.buttons["Whole piece"].tap(); wait(1.8); XCTAssertFalse(app.buttons["Whole piece"].exists)
    }
    func testQuickTaps() {
        at(0.4, 0.4).tap(); wait(1); XCTAssert(playing)
        for _ in 0..<6 { at(0.4, 0.4).doubleTap() }  // twelve in quick succession: an even number
        wait(1.5); if !playing { at(0.4, 0.4).tap(); wait(1) }
        XCTAssert(playing); let b = bar; wait(5); XCTAssertNotEqual(bar, b, "it plays on after many quick taps")
        at(0.6, 0.4).tap(); wait(0.6); XCTAssertFalse(playing)
    }
    func testTapRightAfterLaunch() {
        for _ in 0..<3 { app.terminate(); app.launch(); at(0.4, 0.4).tap(); wait(2.5); XCTAssert(playing, "the first tap is heard") }
    }
    func testAcrossMovesThroughTime() {
        open(0.4); let b = bar
        drag(at(0.8, 0.4), at(0.2, 0.42)); wait(1.5); let on = bar; XCTAssertGreaterThan(on, b)
        drag(at(0.3, 0.4), at(0.9, 0.38)); wait(1.5); XCTAssertLessThan(bar, on)
        // while it plays, it goes on playing from the new place
        at(0.6, 0.4).tap(); wait(1); drag(at(0.8, 0.4), at(0.3, 0.4)); wait(2); XCTAssert(playing)
    }
    func testUpAndDownKeepsThePlace() {
        open(0.62); let b = bar; shot("before-scroll")
        drag(at(0.6, 0.55), at(0.62, 0.2)); wait(1.2); XCTAssertEqual(bar, b); shot("scrolled-down")
        drag(at(0.6, 0.2), at(0.6, 0.6)); wait(1.2); XCTAssertEqual(bar, b); shot("scrolled-up")
    }
    /// Exploring up and down while it plays: a slanting drag scrolls, and the music goes on where it was.
    func testSlantingDragKeepsTheMusic() {
        open(0.62); let b = bar, w = score.frame.width
        let from = at(0.6, 0.55)
        for (dx, dy) in [(-0.2, 0.2), (0.2, -0.2), (-0.24, -0.14)] { drag(from, from.withOffset(CGVector(dx: dx * w, dy: dy * w))); wait(1); XCTAssertEqual(bar, b, "slanting \(dx) \(dy)") }
        at(0.6, 0.4).tap(); wait(1); XCTAssert(playing); let c = bar
        // 25 degrees from level: sideways when stopped, not while it plays
        drag(from, from.withOffset(CGVector(dx: -0.3 * w, dy: 0.14 * w))); wait(0.3); XCTAssert(playing); XCTAssertLessThanOrEqual(bar - c, 1); shot("slanting-while-playing")
        // a small sideways slip is neither a tap nor a move
        drag(from, from.withOffset(CGVector(dx: 18, dy: 2))); wait(0.3); XCTAssert(playing); XCTAssertLessThanOrEqual(abs(bar - c), 1)
        // clearly sideways still moves
        let d = bar; drag(at(0.85, 0.4), at(0.15, 0.41)); wait(1); XCTAssert(playing); XCTAssertGreaterThan(bar, d)
    }
    /// A flick sideways runs on by itself. Catching it with a drag up or down scrolls, and the music goes on.
    func testCaughtFlickPlaysOn() {
        open(0.4); at(0.6, 0.4).tap(); wait(1); XCTAssert(playing); let b = bar
        at(0.85, 0.4).press(forDuration: 0.01, thenDragTo: at(0.2, 0.41), withVelocity: 2500, thenHoldForDuration: 0)
        at(0.6, 0.55).press(forDuration: 0.01, thenDragTo: at(0.6, 0.3), withVelocity: 1500, thenHoldForDuration: 0)
        wait(1); XCTAssertGreaterThan(bar, b); XCTAssert(playing, "the music goes on"); let c = bar; wait(6); XCTAssertGreaterThan(bar, c)
    }
    /// Two fingers on a trackpad follow the same rule. An iPad only: a phone has no pointer.
    func testTrackpad() throws {
        try XCTSkipUnless(XCUIDevice.shared.supportsPointerInteraction)
        open(0.62); let b = bar; shot("trackpad-before")
        score.scroll(byDeltaX: 0, deltaY: -250); wait(1.2); XCTAssertEqual(bar, b); shot("trackpad-down")
        score.scroll(byDeltaX: 0, deltaY: 250); wait(1.2); XCTAssertEqual(bar, b)
        app.buttons["Play"].tap(); wait(1); XCTAssert(playing); let c = bar
        score.scroll(byDeltaX: -200, deltaY: -120); wait(0.3); XCTAssert(playing); XCTAssert((0...2).contains(bar - c), "a slanting scroll does not move the music: it only plays on")
        let d = bar; score.scroll(byDeltaX: 500, deltaY: 10); wait(1); XCTAssert(playing); XCTAssertGreaterThan(bar, d + 1, "a sideways one does")
    }
    func testPinch() {
        open(0.5); let b = bar
        score.pinch(withScale: 2.2, velocity: 2); wait(1); shot("pinched-in"); XCTAssert(app.buttons["Whole piece"].exists, "pinching in stays on the page"); XCTAssertLessThan(abs(bar - b), 3)
        // XCTest closes its fingers from too small a distance to pinch back out: do that by hand
    }
    func testHoldALine() {
        open(0.4); at(0.6, 0.4).press(forDuration: 2.5); wait(0.5); XCTAssertFalse(playing, "a hold is not a tap")
        at(0.6, 0.4).tap(); wait(1); at(0.6, 0.4).press(forDuration: 2.5); wait(0.5); XCTAssert(playing); shot("after-hold")
    }
    /// Built with PROBE, this leaves Documents/heard.caf and probe.txt to hold against the recordings.
    func testPlayersInFront() {
        open(0.45); at(0.6, 0.4).tap(); wait(3); XCTAssert(playing)
        for name in ["Trumpets", "Horns"] where app.buttons[name].exists {
            app.buttons[name].tap(); wait(12); XCTAssert(app.buttons[name].isSelected); app.buttons[name].tap(); wait(2)
        }
        at(0.6, 0.4).press(forDuration: 6); wait(2); XCTAssert(playing); shot("players-in-front")
    }
    func testSeatsNamesAndDetails() {
        open(0.4)
        let horns = app.buttons["Horns"]
        if horns.exists {
            horns.tap(); wait(0.8); XCTAssert(horns.isSelected); shot("horns-in-front"); horns.tap(); wait(0.6); XCTAssertFalse(horns.isSelected)
        }
        app.buttons["Playing now"].exists ? app.buttons["Playing now"].tap() : app.buttons["Now"].tap()
        wait(2.2); shot("playing-now")
        app.buttons["details"].firstMatch.tap(); wait(1.2); shot("details")
        XCTAssert(app.buttons["Done"].exists); app.buttons["Ribbons"].firstMatch.tap(); wait(0.5); app.buttons["Done"].tap(); wait(1.5); shot("ribbons")
    }
    /// At a bar, on the page.
    func begin(at b: Int) { app.terminate(); app.launchArguments += ["-at-bar", "\(b)"]; app.launch(); XCTAssert(score.waitForExistence(timeout: 30)); wait(1) }
    /// The prelude runs on into the first scene: the scene's recording takes over from the prelude's at bar 111, and the singers' rows come in at bar 114.
    func testRunsOnIntoTheScene() {
        begin(at: 109); XCTAssertEqual(bar, 109); app.buttons["Play"].tap(); wait(12); shot("crossing"); wait(26); XCTAssert(playing); XCTAssertGreaterThan(bar, 114); shot("first-scene")
        // along the strip while it plays
        slide(to: 0.13); wait(3); XCTAssert(playing); XCTAssertGreaterThan(bar, 150); shot("squires")
        at(0.6, 0.4).tap(); wait(1); shot("singers-stopped")
    }
    /// From one scene into the next without a stop, all through the act. The pictures show the players of each scene.
    func testRunsOnThroughTheAct() {
        for (i, b) in [394, 742, 1072, 1256, 1440, 1575].enumerated() {
            begin(at: b - 1); app.buttons["Play"].tap(); wait(14); XCTAssert(playing, "bar \(b)"); XCTAssertGreaterThanOrEqual(bar, b); shot("scene-\(i + 3)")
        }
        // the walk needs the most rows of seats
        begin(at: 1072); app.buttons["details"].firstMatch.tap(); wait(1); let bells = app.buttons["Bells"].firstMatch; for _ in 0..<8 where !bells.isHittable { app.swipeUp(velocity: 600); wait(0.6) }; shot("seats-in-the-walk")
    }
    func testStopsAtTheEnd() {
        begin(at: 1665); app.buttons["Play"].tap(); wait(1); XCTAssert(playing)
        XCTAssert(app.buttons["Play"].waitForExistence(timeout: 40), "it stops by itself")
        app.buttons["Play"].tap(); wait(1); XCTAssert(playing); XCTAssertLessThan(bar, 3, "and starts over")
    }
    /// Before anything is downloaded the music ends with the prelude, and asking for more shows what there is to download. Needs PROBE, for `-bare`,
    /// and a signed build (`CODE_SIGN_IDENTITY=-` is enough): without the app group Apple's downloader ends the app.
    func testNothingDownloaded() {
        app.launchArguments += ["-bare", "YES"]; begin(at: 109); app.buttons["Play"].tap(); wait(2); XCTAssert(playing)
        let get = app.buttons["Download, Act I"]
        begin(at: 300); app.buttons["Play"].tap(); XCTAssert(get.waitForExistence(timeout: 5)); XCTAssertFalse(playing); shot("nothing-downloaded")
        get.tap(); wait(20); shot("download-asked-for")  // a simulator has no TestFlight: it waits or says that it stopped, and nothing else breaks
        app.buttons["Done"].tap(); wait(1); begin(at: 1); app.buttons["Play"].tap(); wait(3); XCTAssert(playing)
        app.launchArguments += ["-UIPreferredContentSizeCategoryName", "UICTContentSizeCategoryAccessibilityL"]; begin(at: 300); app.buttons["Play"].tap(); XCTAssert(get.waitForExistence(timeout: 5)); shot("nothing-downloaded-large"); get.tap(); wait(8); shot("download-large")
    }
    /// Lossless is fetched when it is chosen, the music plays on meanwhile, and after Cancel the choice stands at 320 kbps again.
    func testLosslessNotDownloaded() {
        app.launchArguments += ["-bare", "lossless"]; begin(at: 300); app.buttons["Play"].tap(); wait(2); XCTAssert(playing); app.buttons["details"].firstMatch.tap(); wait(1.2)
        func see(_ name: String) -> XCUIElement { let b = app.buttons[name]; for _ in 0..<6 where !(b.exists && b.isHittable) { app.swipeUp(velocity: 900); wait(0.5) }; return b }
        XCTAssert(see("320 kbps").isSelected); see("Lossless").tap(); let stop = app.buttons["Cancel, Act I, lossless"]; wait(0.5)
        if stop.exists { XCTAssert(app.buttons["Lossless"].isSelected); shot("lossless-asked-for"); see("Cancel, Act I, lossless").tap(); wait(0.5) }  // a simulator has no TestFlight: it waits or has failed already
        XCTAssert(see("320 kbps").isSelected); XCTAssertFalse(app.buttons["Lossless"].isSelected); shot("lossless-cancelled")
        app.buttons["Done"].tap(); wait(1.2); XCTAssert(playing, "it plays on")
    }
    func again(_ what: String, after s: Int) { app.terminate(); app.launchArguments += ["-\(what)-after", "\(s)"]; app.launch(); XCTAssert(score.waitForExistence(timeout: 20)) }
    /// Headphones pulled out while a finger moves the music: letting go must not start it through the loudspeaker.
    func testUnpluggedWhileDragging() {
        again("unplug", after: 16); open(0.4); at(0.6, 0.4).tap(); wait(1); XCTAssert(playing)
        at(0.8, 0.4).press(forDuration: 0.02, thenDragTo: at(0.3, 0.4), withVelocity: 700, thenHoldForDuration: 16)
        wait(1.5); XCTAssertFalse(playing, "it stays silent")
        app.buttons["Play"].tap(); wait(1); XCTAssert(playing, "and plays again when asked")
    }
    /// The system's audio service started anew while the music plays: it stops, keeps its place, and plays again when asked. Only our side of it: the service itself goes on.
    func testSoundServiceStartedAnew() {
        again("reset", after: 16); open(0.4); at(0.6, 0.4).tap(); wait(1); XCTAssert(playing); let b = bar
        XCTAssert(app.buttons["Play"].waitForExistence(timeout: 20), "it stops"); let c = bar; XCTAssertGreaterThanOrEqual(c, b); wait(1); XCTAssertEqual(bar, c, "and keeps its place")
        app.buttons["Play"].tap(); wait(6); XCTAssert(playing, "and plays again when asked"); XCTAssertGreaterThan(bar, c)
    }
    /// Stopped while the app is in the background, where no frames are drawn: the place is where the sound was.
    func testStoppedInTheBackground() {
        again("unplug", after: 40); open(0.4); at(0.6, 0.4).tap(); wait(1); XCTAssert(playing); let b = bar
        XCUIDevice.shared.press(.home); wait(42); app.activate(); wait(1)
        XCTAssertFalse(playing); XCTAssertGreaterThan(bar, b + 1, "the music heard in the background counts"); shot("after-background")
    }
    /// More players in front than the app keeps ready: every one of them plays. With PROBE, hold heard.caf against their lines.
    func testManyInFront() throws {
        open(0.45); try XCTSkipUnless(app.buttons["Horns"].exists)
        for name in ["Horns", "Trombones", "Trumpets"] where app.buttons[name].exists { app.buttons[name].tap(); wait(0.5); XCTAssert(app.buttons[name].isSelected) }
        app.buttons["Play"].tap(); wait(14); XCTAssert(playing); shot("many-in-front")
    }
    /// At the closest, clef and key leave the red line and the note on it free.
    func testClosest() {
        open(0.5); for _ in 0..<3 { score.pinch(withScale: 3, velocity: 3); wait(0.6) }; shot("closest")
        app.buttons["Play"].tap(); wait(2); shot("closest-playing")
    }
    /// The small staff at deep zoom, in a flat key: treble, alto and bass rows.
    func testClosestInFlats() {
        open(0.2); for _ in 0..<6 { drag(at(0.7, 0.55), at(0.7, 0.2)) }; wait(1); shot("low-strings")
        for _ in 0..<3 { score.pinch(withScale: 3, velocity: 3); wait(0.6) }
        for i in 1...4 { shot("flats-\(i)"); drag(at(0.7, 0.45), at(0.7, 0.26)); wait(0.8) }
        for _ in 0..<5 { drag(at(0.7, 0.3), at(0.7, 0.5)) }; wait(0.8); shot("flats-treble")
    }
    func testLandscape() {
        XCUIDevice.shared.orientation = .landscapeLeft; wait(1.5); shot("landscape-whole")
        at(0.62, 0.4).tap(); wait(3.5); shot("landscape-playing")
        XCUIDevice.shared.orientation = .portrait; wait(1.5); XCTAssert(playing); shot("back-to-portrait")
    }
    /// The setting starts the music anew where it was, and is remembered. Needs the lossless recording in Audio.
    func testLossless() {
        func quality(_ name: String) -> XCUIElement {
            app.buttons["details"].firstMatch.tap(); wait(1.2)
            let b = app.buttons[name]; for _ in 0..<6 where !(b.exists && b.isHittable) { app.swipeUp(velocity: 900); wait(0.5) }
            XCTAssert(b.exists && b.isHittable, name); return b
        }
        at(0.4, 0.4).tap(); wait(4); let b = bar
        var it = quality("Lossless"); it.tap(); wait(2); XCTAssert(it.isSelected); shot("sound-quality")
        app.buttons["Done"].tap(); wait(1.2); XCTAssert(playing, "it plays on"); XCTAssert((b...b + 6).contains(bar), "bar \(b), then \(bar)")
        app.terminate(); app.launch(); XCTAssert(score.waitForExistence(timeout: 20)); wait(1); at(0.4, 0.4).tap(); wait(4)
        it = quality("Lossless"); XCTAssert(it.isSelected, "remembered"); app.buttons["320 kbps"].tap(); wait(1); XCTAssertFalse(it.isSelected)
    }
    /// Orchestra, piano and both qualities in turn while it plays: always the same place. The piano in lossless has another sample rate than everything else.
    func testSwitchingWhilePlaying() {
        at(0.2, 0.4).tap(); wait(5); let b = bar, began = Date()
        app.buttons["details"].firstMatch.tap(); wait(1.2)
        for name in ["Lossless", "Piano", "320 kbps", "Lossless", "Orchestra", "Piano", "Orchestra", "320 kbps"] {
            let it = app.buttons[name]; for _ in 0..<6 where !(it.exists && it.isHittable) { app.swipeUp(velocity: 900); wait(0.5) }
            it.tap(); wait(5); XCTAssert(it.isSelected, name)
        }
        app.buttons["Done"].tap(); wait(1.2); XCTAssert(playing, "it plays on")
        let most = Int(Date().timeIntervalSince(began) / 4) + 2; XCTAssert((b + 2...b + most).contains(bar), "bar \(b), then \(bar)"); shot("after-switching")
    }
    /// The musicians' level tells the story and then the music, and the closed player keeps its room for the score. Where there is one text only, there are no levels to choose.
    func testMusiciansLevel() {
        open(0.2); slide(to: 0); wait(0.8); XCTAssertEqual(bar, 1); let high = score.frame.height
        app.buttons["details"].firstMatch.tap(); wait(1.2); app.buttons["For musicians"].tap(); wait(0.5); shot("musicians-open")
        app.swipeUp(velocity: 600); wait(1); shot("musicians-open-2"); let word = app.links.firstMatch
        for _ in 0..<4 where !word.isHittable { app.swipeDown(velocity: 600); wait(0.6) }
        word.tap(); wait(1.2); XCTAssert(app.buttons["Close"].exists, "an underlined word opens its card"); shot("musicians-word"); app.buttons["Close"].firstMatch.tap(); wait(1)
        app.buttons["Done"].tap(); wait(1.5); XCTAssertEqual(score.frame.height, high, accuracy: 1, "the score keeps its room"); shot("musicians")
        for (i, x) in [0.0047, 0.0124, 0.0236, 0.0281, 0.0369, 0.0578, 0.0678].enumerated() { slide(to: x); wait(0.8); shot("musicians-\(i + 2)") }
        slide(to: 0.0804); wait(1); shot("musicians-scene"); app.buttons["details"].firstMatch.tap(); wait(1.2); shot("scene-open")
        XCTAssert(app.buttons["Done"].exists); XCTAssertFalse(app.buttons["For musicians"].exists, "one text, no levels")
    }
}
