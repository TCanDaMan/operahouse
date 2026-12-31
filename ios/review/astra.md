_Written by gpt-6.3-astra (Codex, high reasoning effort) on 2026-12-31, 13:33 to 13:37 Pacific time, about commit 1ebffe1. Unedited below this line._

# Orchestra Buddy — independent review

The strongest thing here is the relationship between the picture of the whole piece and the engraved score. You can recognise the same music at radically different scales. That is worth protecting.

The biggest weakness is that **the app can be playing interesting music while showing almost none of it**. The two squires screenshots are particularly revealing. The orchestra is doing something, the lights say so, and almost the entire page is rests.

There are also several playback faults I would address before extending this to a whole opera.

I read all nine Swift source files, `project.yml`, the entire UI test suite, and reviewed all twelve screenshots. This is a static review. I haven't run the app, measured performance or listened to the transition because the recordings and music data are absent. Nothing was changed or installed.

# 1. Code

Ordered by severity. Line numbers refer to `OrchestraBuddy/Sources/` unless otherwise specified. Confidence describes how certain I am of the fault from the code. Performance consequences remain estimates.

### 1. Pulling out headphones during a scrub can restart playback through the speaker

**High confidence** · `Sound.swift:50–59`, `Player.swift:46,60–65`, `ScoreSurface.swift:171,192–204,233–254`, `ContentView.swift:110–113`

A horizontal drag stops playback and remembers to resume it. If the headphones disconnect during that drag, `Player.stop()` returns immediately because playback is already marked stopped. The remembered intention to resume survives. Releasing the finger or finishing the coast starts playback again.

The strip has its own independent version of the same problem. Even a cancelled touch can resume playback.

**Smallest fix:** Give `Player` one generation counter for playback intentions. Interruptions, route loss and explicit stops invalidate pending resumes, even when already paused. Both gestures must check their saved generation before resuming.

### 2. Lock-screen pause can lose minutes of progress

**High confidence** · `Player.swift:53–73,189–205`, `ScoreSurface.swift:69–83`, `Sound.swift:140–147`, `project.yml:33`

Background audio is enabled, but `pos` is refreshed only by the display link. Lock the device, listen for five minutes, then pause through headphones. `stop()` stops the nodes without first capturing the current audible position. The next play can return to approximately where the screen was locked.

Natural completion also depends on `tick()`. With no frames, the app can remain marked playing after the audio finishes.

**Smallest fix:** Capture `sound.heard` before stopping a playing node. Register a generation-checked [`.dataPlayedBack` completion](https://developer.apple.com/documentation/avfaudio/avaudioplayernodecompletioncallbacktype/dataplayedback) on the final scheduled segment and perform the state transition asynchronously on the main thread. Publish the actual audio duration, including the dying chord.

### 3. Old note previews can sound over new playback

**High confidence** · `Sound.swift:81–86,133–138,197–217`, `ScoreSurface.swift:179–190,207–216`

The reader decodes a preview asynchronously. By the time it dispatches back to the main thread, the user may have released the score, started playback, changed version or moved somewhere else.

The callback checks the engine and format, but nothing checks whether that preview still belongs to the current interaction. `silence()` also leaves all six preview nodes running.

This is an ordering race. The reader's file dictionary itself appears correctly confined to its serial queue.

**Smallest fix:** Capture a preview generation and a per-node request number. Reject obsolete completions and stop preview nodes when playback starts, the version changes or an interruption occurs.

### 4. Bringing a player forward schedules the entire remaining piece synchronously

**High confidence in the workload, medium in audible consequences** · `Sound.swift:91–106,150–183`

Every new foreground line opens files, reconnects a node and schedules two-second segments until the end of the piece. A three-hour line can require 5,400 scheduling calls. Selecting four horns could require more than 20,000.

This happens on the interaction path, against a start time chosen only 40 or 60 milliseconds ahead. A long delay can freeze the picture and leave the requested start time in the past.

**Smallest fix:** Retain the decoder workaround, but schedule a rolling 8–12 seconds per line. Refill ahead of playback on a serial scheduling queue. Prepare the initial segments before choosing the shared start time.

### 5. The app can claim to foreground players that it never plays

**High confidence** · `Sound.swift:46,150–164,188–194`, `Player.swift:36,109,146–153`

There are five foreground nodes. Pin four horns and four trombones and three lines are silently dropped. Selection comes from a `Set`, so which lines get through is not a stable musical decision.

Even a single new selection can fail while the previous five nodes are fading out. Nothing retries the rejected selection when a node becomes free.

**Smallest fix:** Reconcile requested and actual foreground lines whenever a node is released. Allocate enough nodes for permitted selections, or enforce an explicit limit before changing the visible selection. Only duck the orchestra for lines actually available at the current position.

### 6. Deep zoom can hide the very note being played

**High confidence** · `Stage.swift:56–64,152–172,244–254,474–485`

The left-hand clef and key-signature area grows with zoom. The playhead stays at 32% of phone width or 38% of iPad width.

On a 390-point-wide phone at maximum zoom, even a part without a key signature can have a left margin of roughly 183 points. The playhead is at 125 points. The opaque margin covers it.

**Smallest fix:** Cap the fixed musical header independently of score zoom. Keep at least 32 points of visible music between its right edge and the playhead. Leave `sounding` untouched.

### 7. A structurally valid music file can crash the app

**High confidence, conditional on data** · `Score.swift:110–125,150–184,189–205`, `Stage.swift:46–49,339`, `ContentView.swift:141–155,181–182`, `Sound.swift:113`

The decoder checks types, but the code subsequently assumes array lengths, unique IDs, valid note references, known instrument families, nonempty seats, three commentary levels and usable interpolation tables.

For example, an unknown seat line is removed by `compactMap`, potentially leaving an empty seat. `seat()` then accesses `s.lines[0]`.

These traps bypass the graceful error screen in `App.swift`.

**Smallest fix:** Validate the decoded structure once before constructing the runtime score. Throw a descriptive error identifying the line, bar or field. Run the same validation when producing each new piece.

### 8. Playing now searches the entire score every frame

**High confidence** · `Player.swift:67–75,112–138`

At up to 120 frames per second, `regroup()` searches each line from its beginning with `notes.contains`. Silent parts and late passages are especially expensive.

The answer normally changes only every four bars. There is also a correctness problem. When the four-bar window changes but the same players remain visible, `stage.passage` can retain the previous window's spacing calculations.

**Smallest fix:** Cache the result by four-bar block, mode, scene, device class and selections. Use binary searches or precomputed activity per block. Update the spacing window independently of changes in membership.

### 9. Engraving work grows with the length of the piece

**High confidence** · `Stage.swift:381–411,520–528`

Stems and marks already use a sensible binary search. Beams, slurs, hairpins, words and tempo changes still scan their entire collections each frame, even when only two bars are visible.

**Smallest fix:** Index these collections by horizontal position or bar. For marks spanning several bars, retain an interval index so slurs beginning offscreen survive. Drawing a particular passage should cost approximately the same in a ten-minute and a three-hour work.

### 10. The whole-piece view has a substantial memory and rendering ceiling

**High confidence in scaling** · `Stage.swift:316–330,362–369,536–554`, `Painter.swift:16–32,60–85,161–176`

Every visible note becomes geometry every frame, including the whole work when zoomed out. A simple rounded note can require 18 vertices of 32 bytes each.

At 100,000 such notes, that is approximately **58 MB of vertex data** before the three GPU buffers, their spare capacity and the rest of the score. The buffers retain their high-water allocation after zooming in. Overview label placement also grows quadratically.

**Smallest fix:** Cache the overview in horizontal tiles at a few resolutions. Aggregate notes that occupy the same pixels. Draw the moving elements separately and release oversized buffers after returning to the close view.

### 11. The audio engine stays awake after stopping

**High confidence** · `Sound.swift:67–76,107–122,133–138,188–194`

`wake()` activates the session and starts the engine. Stopping clears players but never pauses the engine or deactivates the session. Even exploring a note while stopped can leave it running.

The crossfade also runs on a 50 Hz timer throughout playback and again on every display frame, including when the fade is many minutes away.

**Smallest fix:** After a short idle grace period, pause the engine and deactivate the session when no playback or preview remains. Run the crossing timer only near the transition. Apple explicitly distinguishes [stopping players from stopping the underlying audio hardware](https://developer.apple.com/documentation/avfaudio/avaudioplayernode/stop%28%29).

### 12. The rendered picture samples an earlier moment than its presentation time

**Medium confidence in visible impact** · `ScoreSurface.swift:69–82`, `Player.swift:67–72`, `Sound.swift:139–147`

The display link supplies its target presentation timestamp. `tick()` ignores it and reads the audible position at the instant the CPU starts preparing the frame. Rendering and presentation happen afterwards.

The existing sample-clock approach is good. The remaining discrepancy is likely a small, variable lag, particularly during expensive frames. I cannot establish cumulative drift from these files.

**Smallest fix:** Add `heard(at:)` and calculate the position for the target presentation timestamp. Verify downstream latency on speakers and Bluetooth with the existing probe before changing compensation.

### 13. Audio service resets have no recovery path

**High confidence in missing recovery** · `Sound.swift:9–28,41–74`

The app handles interruption beginnings, headphone removal and engine configuration changes by stopping. It never handles a media-services reset. The existing engine, nodes and cached readers may then be unusable.

**Smallest fix:** Observe [`mediaServicesWereResetNotification`](https://developer.apple.com/documentation/avfaudio/avaudiosession/mediaserviceswereresetnotification), invalidate pending work, rebuild the audio objects and restore the session configuration. Preserve the position and wait for an explicit play request.

### 14. VoiceOver cannot explore the players on the score

**High confidence** · `ScoreSurface.swift:28–30,294–308`, `ContentView.swift:108–115,154–156,181–193`

The entire canvas is one adjustable element. VoiceOver can play and move by bars, but cannot discover individual lines, identify sounding players, inspect the text under a singer or bring a particular score line forward. The strip announces a value without an adjustment action.

Much of the interface also uses fixed-size text.

**Smallest fix:** Add a player rotor and custom actions for foregrounding, zooming and moving between passages. Make the strip adjustable. Use scalable text styles for commentary and controls, with an expanding footer where necessary.

### 15. The next piece already requires changes to the application

**High confidence** · `Score.swift:43–55,92–94`, `ContentView.swift:229–235`, `Stage.swift:20–21,183`, `ContentView.swift:128`

Every score must supply a recording handover, and the credits describe this particular recording, cast, substitutions and arrangement. The overview also assumes a fixed MIDI range of 28–94, which can place extreme notes outside the usable picture.

**Smallest fix:** Make the handover optional. Move recording information and credits into piece metadata. Derive overview pitch limits from the piece, with a small margin and consistent limits throughout that piece.

### What the tests currently miss

`HandsTests.swift` does unusually useful work on real gestures, particularly the slanting drag and caught flick. Keep those tests.

However, `testRunsOnIntoTheScene` at lines 118–126 establishes that the displayed bar advances and the app reports playback. It cannot establish that the handover is audible, continuous or aligned. Likewise, `testPlayersInFront` at lines 99–105 checks selection state.

The first additional tests I would write are:

- Lock, listen, pause remotely, resume and verify the position.
- Disconnect headphones during a scrub and its coast.
- Start playback while a deliberately delayed preview is decoding.
- Select six or more lines and verify actual node assignments.
- Compare recorded output against the expected handover and foreground timing.
- Exercise maximum zoom with a seven-accidental key signature.

---

# 2. Look and feel

Dimensions below are proposed **points**, independent of the exported screenshot resolution. Within each device, recommendations are ordered by improvement.

## iPad

### 1. Show the music the listener has gone looking for — `direction`

**Seen in** `ipad-squires`, `ipad-first-scene`, `ipad-singers`.

In the squires picture, approximately twenty stationary rows occupy most of the screen. The sounding squires are at or below the bottom edge. The listener has to read a small notification to find the visual event.

After an intentional jump along the overview strip, frame the most active group in the upcoming four bars, weighted towards pinned players. Centre it around 45% of the usable height, with at least 40 points clear below its last row.

Keep the user's vertical position once they take hold of the page. Never chase each new entrance automatically.

### 2. Give the controls their own space — `small`

The Whole piece button covers player names. The selector covers notation. The Above and Below buttons cover yet more notation.

Reserve a **48-point toolbar immediately beneath the 26-point ruler**. Put Whole piece at the left and the selector at the right. Use the intervening space for the upward offscreen control. Put its downward counterpart in a dedicated area beside the strip.

Clip the score to the unobstructed rectangle. A staff should enter cleanly beneath the toolbar.

### 3. Make the seating plan a playable instrument — `direction`

The dark panel has the visual weight of a separate application. Its five nearly identical rows are difficult to memorise, and the individual targets are only about 29 points high.

Keep the physical arrangement and the lights. Use a background of `#302824`, reduce the contrast between unselected sections and the background, and give each family a 3-point coloured edge matching the score.

Make an expanded seating plan available directly from this panel, with **44-point minimum targets, 6-point gaps and individually selectable desks**. A trombonist should be able to pick Trombone 3 without hunting down its staff.

### 4. Stop covering the miniature timeline — `small`

The large play button covers a different musical location from the current-position marker in the strip. Those two red indicators appear to disagree.

Give the transport a fixed 60-point position at the leading end of the strip, with a 12-point gap before the overview begins. Keep the musical playhead on the canvas and the 3-point position marker on the miniature.

The entire miniature then becomes directly touchable.

### 5. Remove the explanatory toast — `small`

**Seen in** `ipad-playing-now`.

The dark message obscures the lower strings precisely when the listener is trying to see the result of changing modes.

Remove both mode-change messages. The selected segment and rearrangement already explain the operation. Retain messages for actual failures.

### 6. Simplify the whole-piece landmarks — `small`

**Seen in** `ipad-whole-with-scene`.

The little forest of verticals and stacked labels competes with the music. Some labels have to be read in reverse horizontal order.

Use two levels of landmarks. Major divisions get 15-point semibold labels and 36-point uprights. Secondary landmarks get 13-point regular labels and 16-point uprights. Limit the overview to two label rows with 8 points between neighbouring labels. Reveal the remainder while zooming.

## iPhone

### 1. Give player names a protected margin — `direction`

**Seen in** `iphone-crossing`, `iphone-first-scene`, `iphone-singers`.

The labels regularly collide with notes, articulations and slurs. The white outline makes the collision particularly obvious. Trombone 1 and Trombone 2 are good examples.

Reserve a **64–78-point column** at the normal reading scale. Use 12-point semibold abbreviated names, aligned to the staff centre, such as `Tbn. 3`, `Cl. 2` and `Vln. 1`. Keep the full name on hold and in accessibility.

Fit the clef and key into the same protected area where necessary. Make the entire name cell tappable.

### 2. Give the score more of the screen — `direction`

The commentary panel occupies about a quarter of the phone, even when there are only two short lines of text. At the squires passage that space would accommodate several of the missing players.

Use a compact footer during exploration. Keep the current passage title in a **56-point row**, with an upward chevron and a 16-point horizontal inset. Pull upward or tap to reveal the complete commentary at its existing reading size. Remember the chosen position.

This also gives longer commentary room to breathe without imposing a five-line limit.

### 3. Remove the floating obstructions — `small`

**Seen in** `iphone-playing-now` and `iphone-singers`.

The Playing now toast hides the cellos and basses. The offscreen notification can hide an entire trumpet phrase. Whole piece is sitting directly on Trumpet 1.

Remove mode-change toasts. Put navigation and All/Now in a 44-point row above the score. Replace the long offscreen capsules with compact arrow-and-count controls in the toolbar and transport row, each with a 44-point hit region.

### 4. Separate play from seeking — `small`

The playback button covers roughly one-sixth of the strip's width. On the phone this is a substantial part of the work, and the UI tests have to drag from elsewhere to reach it.

Use a 52-point play button at the left of the transport row, an 8-point gap, then the full remaining width for the miniature. Keep the miniature 30 points high with a 44-point touch area. Reduce the maximum loudness halo to 8 points beyond the button.

### 5. Keep tempo instructions out of the bar numbers — `small`

**Seen in** `iphone-crossing` and `iphone-first-scene`.

The long German tempo marking is clipped across the top edge and displaces the bar numbers. At the point of transition, orientation matters most.

Give bar numbers permanent priority in the ruler. Show a tempo change on a separate 18-point-high line immediately below it when present, beginning at the visible left margin. Use 13-point Baskerville bold. Never render fragments of the beginning or end of a tempo instruction.

### 6. Give the whole-piece picture more places to land — `small`

**Seen in** `iphone-whole-with-scene`.

The overview is beautiful, but the two names provide little guidance through nearly half an hour of music. Most of the right-hand portion has no landmark at all.

Show four or five well-separated passage names at this width, using two staggered rows of 12-point text and approximately 72 points of minimum horizontal separation. Reveal closer landmarks as the picture enlarges.

## Five things to keep

1. **The sounding trail, exactly as it is.** It gives a held note duration, direction and life.
2. **The directional bias in `Heading.swift`.** It protects the listener's place while exploring.
3. **The paper, grain, ink and engraved character.** This has a distinct identity.
4. **The continuous journey from the whole-piece picture to individual notes.** It is the app's central idea.
5. **The fixed red playhead and family colours.** They establish a visual vocabulary worth using throughout the app.

---

# 3. What would make it feel unmistakably iPad?

I would make it possible to listen with both hands.

The left hand rests on the seating plan. Hold the third trombone. Add the basses with another finger. The right hand moves through the score, enlarges a passage, follows a different instrument or goes back eight bars. The held players stay under the left hand throughout.

Give the two hands independent jobs. At present, parts of the gesture handling assume that the second finger changes the first gesture. On iPad, simultaneous intentions are an opportunity.

Then give the listener a way to lay two distant staves beside one another. Pull the bass trombone towards the cellos and let their lines meet in a temporary reading area, sharing the same time axis and playhead. Release them and they return to their places. No rearrangement of the underlying score.

Use Pencil hover, where available, to identify a player or inspect a note silently. Touch remains responsible for musical action.

Finally, let the commentary slide completely away. In landscape, the entire glass should occasionally belong to the music, with the controls returning immediately under a hand.

The experience I would aim for is sitting with a large orchestral score open on a table, with the extraordinary ability to reach into it and hear how two players fit together.