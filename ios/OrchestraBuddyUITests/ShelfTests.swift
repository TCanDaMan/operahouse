import XCTest

/// The way in: from the opera's page to one exact bar, and back to where you were.
final class ShelfTests: XCTestCase {
    let app = XCUIApplication()
    var bar: Int { Int((app.descendants(matching: .any)["score"].value as? String ?? "").filter(\.isNumber)) ?? -1 }
    override func setUp() {
        XCUIDevice.shared.orientation = .portrait
        app.launchArguments = ["-left", "0", "-playing-now", "NO", "-look", "1", "-depth", "0"]; app.launch()
        XCTAssert(app.buttons["Play from the beginning"].waitForExistence(timeout: 20)); wait(1)
    }
    func wait(_ s: Double) { Thread.sleep(forTimeInterval: s) }
    func shot(_ name: String) { let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot()); a.name = "way-in-" + name; a.lifetime = .keepAlways; add(a) }
    /// Up the page until the thing can be touched.
    @discardableResult func find(_ e: XCUIElement) -> XCUIElement { for _ in 0..<12 where !(e.exists && e.isHittable) { app.swipeUp(velocity: 900); wait(0.4) }; XCTAssert(e.exists && e.isHittable, "\(e)"); return e }
    func inMusic(_ from: ClosedRange<Int>) { XCTAssert(app.buttons["Stop"].waitForExistence(timeout: 8), "it plays"); wait(1.5); XCTAssert(from.contains(bar), "bar \(bar)") }

    func testPlayAndBack() {
        shot("opera"); app.buttons["Play from the beginning"].tap(); inMusic(1...3); shot("into-the-music")
        app.buttons["Close the music"].tap(); wait(1.2); XCTAssert(app.buttons["Play from the beginning"].isHittable)
    }
    func testPlacesAndScenes() {
        find(app.buttons["The forest"]).tap(); wait(1); shot("place")
        find(app.buttons.matching(NSPredicate(format: "label BEGINSWITH 'Morning in the forest'")).firstMatch).tap(); inMusic(114...116)
        app.buttons["Close the music"].tap(); wait(1.2); shot("back-at-the-place")
        XCTAssert(app.staticTexts["Act I: the forest"].exists, "the page is as it was left")
        XCTAssertFalse(app.buttons.matching(NSPredicate(format: "label BEGINSWITH 'The swan'")).firstMatch.exists, "what cannot play is not a button")
    }
    func testTune() {
        find(app.buttons.matching(NSPredicate(format: "label == 'Grail tune' AND NOT (label CONTAINS ',')")).element(boundBy: 1)).tap(); wait(1); shot("tune")
        app.buttons["Hear the tune alone"].tap(); wait(1.5); XCTAssert(app.buttons["Stop"].exists); shot("tune-sounds")
        find(app.buttons["Bar 39"]); shot("where-it-sounds"); app.buttons["Bar 39"].tap(); inMusic(39...40)
        app.buttons["Close the music"].tap(); wait(1.2); XCTAssert(app.buttons["Bar 39"].isHittable, "back where you were")
    }
    func testPathsActsAndComposers() {
        find(app.buttons["Going tonight"]).tap(); wait(1); shot("path"); app.navigationBars.buttons.firstMatch.tap(); wait(1)
        find(app.buttons.matching(NSPredicate(format: "label BEGINSWITH 'Act I,'")).firstMatch).tap(); wait(1); shot("act"); app.navigationBars.buttons.firstMatch.tap(); wait(1)
        app.navigationBars.buttons.firstMatch.tap(); wait(1); shot("composers"); XCTAssert(app.staticTexts["Richard Wagner"].exists)
    }
    /// The largest reading size: nothing cut off or on top of something else.
    func testLargeText() {
        app.terminate(); app.launchArguments += ["-UIPreferredContentSizeCategoryName", "UICTContentSizeCategoryAccessibilityL"]; app.launch(); wait(2); shot("large-text"); app.swipeUp(); wait(1); shot("large-text-2")
    }
    func testLandscape() { XCUIDevice.shared.orientation = .landscapeLeft; wait(1.5); shot("landscape"); XCUIDevice.shared.orientation = .portrait }
}
