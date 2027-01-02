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
        find(app.buttons.matching(NSPredicate(format: "label BEGINSWITH 'Morning in the forest'")).firstMatch); let y = app.buttons["The forest"].frame.minY
        app.buttons.matching(NSPredicate(format: "label BEGINSWITH 'Morning in the forest'")).firstMatch.tap(); inMusic(114...116)
        app.buttons["Close the music"].tap(); wait(1.2); shot("back-at-the-place")
        if y < 200 { XCTAssertEqual(app.buttons["The forest"].frame.minY, y, accuracy: 1, "at the same height") }
        XCTAssert(app.staticTexts["Act I: the forest"].exists, "the page is as it was left")
        XCTAssertFalse(app.buttons.matching(NSPredicate(format: "label BEGINSWITH 'Gurnemanz finds Kundry'")).firstMatch.exists, "what cannot play is not a button")
    }
    func testTune() {
        find(app.buttons["card-grail"]).tap(); wait(1); shot("tune")
        app.buttons["Hear the tune alone"].tap(); wait(1.5); XCTAssert(app.buttons["Stop"].exists); shot("tune-sounds")
        find(app.buttons["Bar 39"]); shot("where-it-sounds"); let y = app.buttons["Bar 39"].frame.minY; app.buttons["Bar 39"].tap(); inMusic(39...40)
        app.buttons["Close the music"].tap(); wait(1.2); XCTAssertEqual(app.buttons["Bar 39"].frame.minY, y, accuracy: 1, "back where you were")
        XCTAssert(app.buttons["Hear the tune alone"].exists, "the piano stopped when the music opened")
    }
    /// A line in the drawing leads to its tune.
    func testLineInTheDrawing() { find(app.buttons["Grail tune, The forest"]).tap(); wait(1); XCTAssert(app.buttons["Hear the tune alone"].exists); XCTAssert(app.navigationBars["Grail tune"].exists) }
    /// In at one bar, out, and in at another: the second place counts, with its own players.
    func testInAgainElsewhere() {
        app.buttons["Play from the beginning"].tap(); inMusic(1...3); app.buttons["Close the music"].tap(); wait(1.2)
        find(app.buttons["Act I, scene by scene"]).tap(); wait(1); app.buttons.matching(NSPredicate(format: "label == 'Play this scene'")).element(boundBy: 1).tap()
        inMusic(114...116); shot("in-again")
        // and from the top of the page, on from where the music was left
        app.buttons["Close the music"].tap(); wait(1.2); app.navigationBars.buttons.firstMatch.tap(); wait(1); for _ in 0..<3 { app.swipeDown(velocity: 2500); wait(0.5) }
        let on = app.buttons.matching(NSPredicate(format: "label BEGINSWITH 'Go on: Morning in the forest'")).firstMatch; XCTAssert(on.waitForExistence(timeout: 5)); shot("go-on"); on.tap(); inMusic(114...118)
    }
    func testPathsActsAndComposers() {
        find(app.buttons["Going tonight"]).tap(); wait(1); shot("path"); app.navigationBars.buttons.firstMatch.tap(); wait(1)
        find(app.buttons.matching(NSPredicate(format: "label CONTAINS 'scenes play'")).firstMatch).tap(); wait(1); shot("act"); app.navigationBars.buttons.firstMatch.tap(); wait(1)
        app.navigationBars.buttons.firstMatch.tap(); wait(1); shot("composers"); XCTAssert(app.staticTexts["Richard Wagner"].exists)
    }
    /// A name in a text opens its card; the card leads to the music, and the page of all of them can be searched.
    func testNamesAndWords() {
        find(app.buttons["The Grail hall"]).coordinate(withNormalizedOffset: CGVector(dx: 0.2, dy: 0.5)).tap(); wait(1); find(app.links["word://grail"].firstMatch).tap(); wait(1.2); shot("word"); app.buttons["Close"].firstMatch.tap(); wait(1)
        find(app.buttons["All names and words"]); shot("who-is-who"); app.buttons["Gurnemanz"].firstMatch.tap(); wait(1.2); shot("gurnemanz")
        app.buttons["Hear Gurnemanz"].tap(); inMusic(116...118); shot("gurnemanz-sings"); app.buttons["Close the music"].tap(); wait(1.2)
        find(app.buttons["All names and words"]).tap(); wait(1); shot("words")
        app.searchFields.firstMatch.tap(); app.typeText("spear"); wait(1); shot("words-searched"); XCTAssert(app.staticTexts["The holy spear"].isHittable, "found by name, so in sight"); XCTAssertFalse(app.staticTexts["Harp"].exists)
    }
    /// The largest reading size: nothing cut off or on top of something else.
    func testLargeText() {
        app.terminate(); app.launchArguments += ["-UIPreferredContentSizeCategoryName", "UICTContentSizeCategoryAccessibilityL"]; app.launch(); wait(2); shot("large-text"); app.swipeUp(); wait(1); shot("large-text-2")
    }
    func testLandscape() { XCUIDevice.shared.orientation = .landscapeLeft; wait(1.5); shot("landscape"); XCUIDevice.shared.orientation = .portrait }
    /// The first underlined word in sight under a thing opens its card.
    func word(below e: XCUIElement) {
        guard let w = app.links.allElementsBoundByIndex.first(where: { $0.isHittable && $0.frame.minY > e.frame.maxY }) else { return }
        w.tap(); wait(1.2); XCTAssert(app.buttons["Close"].exists, "card for \(w)"); app.buttons["Close"].firstMatch.tap(); wait(1)
    }
    /// The musicians' text on a tune's page: the story, then the music.
    func testTuneForMusicians() {
        for id in ["open", "grail", "faith"] {
            find(app.buttons["card-" + id]).tap(); wait(1); find(app.buttons["Musicians"]).tap(); wait(0.6); app.swipeUp(velocity: 300); wait(1); shot(id + "-for-musicians"); word(below: app.buttons["Musicians"])
            XCTAssert(app.buttons["Musicians"].isSelected); app.navigationBars.buttons.firstMatch.tap(); wait(1)
        }
    }
}
