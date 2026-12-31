Written by Gemini 4 Neon (gemini-4-neon-high), high effort.

# Part 1: The app as it is

Ordered from highest to lowest impact on the person using it.

### 1. `[direction]` Player screens are scrolling webpages instead of viewport-locked music surfaces
- **Screens:** [desktop-03-prelude-whole.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-03-prelude-whole.jpg) through [desktop-07-garden.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-07-garden.jpg), [ipad-03-prelude-whole.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-03-prelude-whole.jpg) through [ipad-07-garden.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-07-garden.jpg), [phone-03-prelude-whole.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-03-prelude-whole.jpg) through [phone-07-garden.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-07-garden.jpg)
- **What is wrong:** Global navigation, sub-header, title/scene, score canvas, captions, action pills, minimap, transport, lyrics, commentary, and orchestra pit are stacked vertically. On [phone-03-prelude-whole.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-03-prelude-whole.jpg) and [phone-05-prelude-notes-and-ribbons.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-05-prelude-notes-and-ribbons.jpg), the Play button is completely below the fold. On [ipad-03-prelude-whole.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-03-prelude-whole.jpg) and [ipad-05-prelude-notes-and-ribbons.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-05-prelude-notes-and-ribbons.jpg), the bottom third of the Play button is sliced off by the viewport edge; on desktop it grazes the bottom pixel. Worse, scrolling down to read the English lyrics or tap the trombones in the pit scrolls the score completely off-screen.
- **Why it matters:** Listening to orchestral music and opera is simultaneous—you want to watch the score, see who is entering in the pit, and read the translation at the same time. Scrolling breaks that connection and makes the app feel like an article with an embedded audio widget.
- **Exact change:** Lock player views to `100dvh`. Drop the global top navigation bar inside a piece (keeping `← Parsifal` and `Notes | Both | Ribbons`), anchor a compact transport + minimap bar to the bottom edge, and place the orchestra pit, lyrics, and commentary in collapsible drawers/side panes (desktop/iPad) or pull-up sheets (phone) that share the screen with the score.

### 2. `[small]` An unlabeled vertical `−` / `≡` pill floats directly on top of notes and lyrics
- **Screens:** [desktop-04-prelude-close.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-04-prelude-close.jpg), [desktop-05-prelude-notes-and-ribbons.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-05-prelude-notes-and-ribbons.jpg), [desktop-06-grail-boys.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-06-grail-boys.jpg), [ipad-04-prelude-close.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-04-prelude-close.jpg), [ipad-05-prelude-notes-and-ribbons.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-05-prelude-notes-and-ribbons.jpg), [ipad-06-grail-boys.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-06-grail-boys.jpg), [phone-04-prelude-close.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-04-prelude-close.jpg), [phone-05-prelude-notes-and-ribbons.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-05-prelude-notes-and-ribbons.jpg), [phone-06-grail-boys.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-06-grail-boys.jpg), [phone-07-garden.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-07-garden.jpg)
- **What is wrong:** A tall white pill with `−` at the top and a red-ringed `≡` at the bottom sits over the right side of the staves, covering notes, beams, and German lyrics (blocking a full beat on phone). Its icons give no clear clue what it controls.
- **Why it matters:** Obscuring active notation ruins sight-reading, and an opaque floating control reads like a broken scrollbar.
- **Exact change:** Remove it from inside the notation area. Either reserve a non-overlapping right gutter with a plain label/clear icon for its function (e.g., vertical staff count/spacing), or fold it into the zoom controls and vertical pinch/two-finger gesture.

### 3. `[direction]` Short passages use a completely different player architecture than the rest of the app
- **Screens:** [desktop-08-short-passage.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-08-short-passage.jpg), [ipad-08-short-passage.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-08-short-passage.jpg), [phone-08-short-passage.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-08-short-passage.jpg) vs. `*-03` through `*-07`
- **What is wrong:** Opening a short passage switches to a separate UI with a `Study | Listen` toggle, `− Phrase ⌄ +` selector, numbered bar buttons (`1–6`), colored-border instrument pills, a loop icon, a timestamp, and a 2-column split—discarding the zooming canvas, minimap, `Slower`, and orchestra pit.
- **Why it matters:** A visual learner builds spatial habits quickly; swapping interfaces mid-app feels disjointed, and the word `Study` immediately brings back the classroom vibe the primary user dislikes.
- **Exact change:** Retire the separate short-passage template. Open short passages in the unified zooming score player, pre-zoomed to bars 1–6 with a loop toggle on the transport bar, and carry over `08`'s best idea—the colored motif brackets (`The climb`, `The ache`, `The spear`, `A sigh`)—as an overlay on the main score.

### 4. `[direction]` Mid-zoom in dense vocal scores collapses into illegible overlapping text and ribbons
- **Screens:** [desktop-07-garden.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-07-garden.jpg), [ipad-07-garden.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-07-garden.jpg) (compare [phone-07-garden.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-07-garden.jpg))
- **What is wrong:** In `Both` mode across bars 7–23 of Klingsor's garden, colored pitch ribbons, black vocal syllables, and faint engraved staves all draw on top of one another. In bars 11–16, six overlapping Flower Maiden parts turn into an unreadable tangle of colliding words.
- **Why it matters:** Continuous zoom is one of the app's defining strengths; if the middle zoom level turns messy when multiple voices enter, the zoom breaks down precisely during the richest polyphony.
- **Exact change:** Enforce clean semantic-zoom thresholds: when more than ~6–8 bars of a multi-voice score are visible, hide individual syllables and ghosted staves, showing only crisp color-coded ribbons (with lyrics revealed only for a single tapped/soloed voice); cross-fade full staves and syllables in once zoomed close enough to read cleanly (as in [phone-07-garden.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-07-garden.jpg)).

### 5. `[small]` Phone bottom tab bar covers player content and pushes playback off-screen
- **Screens:** [phone-03-prelude-whole.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-03-prelude-whole.jpg), [phone-04-prelude-close.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-04-prelude-close.jpg), [phone-05-prelude-notes-and-ribbons.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-05-prelude-notes-and-ribbons.jpg), [phone-06-grail-boys.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-06-grail-boys.jpg), [phone-08-short-passage.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-08-short-passage.jpg)
- **What is wrong:** The fixed bottom `Listen / Play along / Houses` bar stays visible inside every player screen, stealing ~64px of height, hiding the Play button below the first viewport on `phone-03` and `phone-05`, and slicing across transport buttons, zoom controls, and instrument pills while scrolling.
- **Why it matters:** On a phone, users expect the bottom edge of a music player to hold playback controls—not top-level site tabs that compete with the Play button.
- **Exact change:** Hide the global bottom tab bar inside piece/player screens (since `← Parsifal` already exits to Home) and use that anchored bottom bar for playback controls.

### 6. `[small]` Two identical red Play buttons on Klingsor's garden cause immediate confusion
- **Screens:** [desktop-07-garden.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-07-garden.jpg), [ipad-07-garden.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-07-garden.jpg), [phone-07-garden.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-07-garden.jpg)
- **What is wrong:** One red circular Play button + slider sits directly under the Flower Maidens illustration ("Move the slider to see how the garden ends"), and an identical red Play button sits below the score. Only a tiny footnote at the bottom explains that the garden ending has no music yet.
- **Why it matters:** Two primary red Play buttons on one screen leave the listener guessing which one starts the opera and whether the stage drawing follows the music.
- **Exact change:** Drive the Flower Maidens stage animation from the single main music transport. Replace the upper red Play button with a neutral, secondary toggle/slider labeled `End of the garden (silent)` or open it as a separate step after the waltz.

### 7. `[direction]` Rings of utility pills and helper sentences make the player feel like a worksheet
- **Screens:** `*-03-prelude-whole.jpg` through `*-08-short-passage.jpg`
- **What is wrong:** Around the score sit 15+ buttons (`+`, `−`, `All`, `Bend the notes`, `Same bar, with voices`, `Show everyone`, `Everyone / Just mine / Without mine`, `On piano`, `Next entrance`) plus four separate instructional captions (`Pinch, double-tap...`, `Tap a note to hear it...`, `Tap a word...`, `Seats light up as they play... In the score, drag a player's name...`). Meanwhile, the most tactile interactions (dragging a player's name in the score) are invisible except in fine print at the bottom.
- **Why it matters:** Reading how to operate a player kills curiosity, especially for someone who avoids classrooms and learns visually by touching things.
- **Exact change:** Strip permanent helper paragraphs and peripheral pills. Surface direct manipulation through visual affordances on the canvas itself (a subtle drag handle beside instrument names, an inline jump chip at Bar 1/20 for `With voices`, a brief visual ripple on first load) and group secondary audio options (`Slower`, `On piano`, `Next entrance`) into one clean drawer.

### 8. `[small]` Commentary pane on short passages loads empty with nothing selected, plus a duplicate bookmark icon
- **Screens:** [desktop-08-short-passage.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-08-short-passage.jpg), [ipad-08-short-passage.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-08-short-passage.jpg), [phone-08-short-passage.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-08-short-passage.jpg)
- **What is wrong:** Under `The climb`, none of `New to it | More detail | For musicians` is selected, leaving the entire right half of the desktop/iPad screen blank. On `desktop-08`, squeezing all six bars into the narrow left column cramps the notation horizontally; two Bookmark icons appear ~160px apart; and on `phone-08`, `Bar 1 ⌄` and `0:01 / 0:34` disappear altogether.
- **Why it matters:** An empty right column looks like missing data, and duplicated icons add clutter.
- **Exact change:** Pre-select the commentary level matching the user's onboarding choice so text appears immediately, remove the inner circular Bookmark button, and give the score at least 65% width on desktop (or full width above the note).

### 9. `[direction]` Home page scatters four competing ways into the Prelude across six stacked webpage blocks
- **Screens:** [desktop-02-home.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-02-home.jpg), [ipad-02-home.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-02-home.jpg), [phone-02-home.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-02-home.jpg)
- **What is wrong:** A user landing on Parsifal sees four separate, unexplained entry points to the exact same opening music (`Start with the tune` hero button, `Prelude` in "The whole opera" panorama, `Open the score` / `Sit with the trombones`, and `Short passages → The opening`) alongside five "Listening paths" and three separate lists below.
- **Why it matters:** First-timers don't know which button to press or how "The opening" differs from "Start with the tune," and the illustrated panorama—the most inviting visual map on the page—lacks clear cues that you can tap into each scene from it.
- **Exact change:** Make "The whole opera" panorama the main interactive navigator: tapping any illustrated scene (Prelude, Grail hall, Klingsor's garden, etc.) opens that scene's score directly, with its short passages nested inside. Consolidate the redundant Prelude links below it, and move `Sit with the trombones` into an instrument-seat picker under `In the pit` or right alongside the hero Play button.

### 10. `[small]` Orchestra pit confuses "selected" with "playing" and duplicates `Show everyone` vs. `Everyone`
- **Screens:** [desktop-04-prelude-close.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-04-prelude-close.jpg), [ipad-04-prelude-close.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-04-prelude-close.jpg), [phone-04-prelude-close.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-04-prelude-close.jpg), `*-06-grail-boys.jpg`, `*-07-garden.jpg`
- **What is wrong:** In [desktop-07-garden.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-07-garden.jpg) at Bar 12, `Flower 1` is silent (whole-bar rests) yet its seat tile is bright white with a grey dot, while `Chorus, middle` and `Chorus, low` are actively singing yet stay dark with tiny glowing gold dots. The caption `Seats light up as they play` contradicts the visual weight—bright white looks "lit up" even during a rest. Above the pit sits `Show everyone`, and directly below sits `Everyone | Just mine | Without mine`, using the same word for two different things (score visibility vs. audio mix).
- **Why it matters:** A listener watching the pit to see who is currently playing will misread resting selected instruments as active, and won't immediately know why there are two `Everyone` controls.
- **Exact change:** Reserve bright/warm illumination strictly for seats *actively making sound*, and indicate selected/pinned seats with a crisp colored border or check ring instead of a solid white fill. Rename `Show everyone` to `All staves` (or `Full score`) so it clearly contrasts with the audio mix control `Everyone / Just mine / Without mine`.

### 11. `[small]` Whole-prelude overview loses contrast in the middle, duplicates itself in the minimap, and stretches on phone
- **Screens:** [desktop-03-prelude-whole.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-03-prelude-whole.jpg), [ipad-03-prelude-whole.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-03-prelude-whole.jpg), [phone-03-prelude-whole.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-03-prelude-whole.jpg)
- **What is wrong:** Across bars 45–65 (`Faith`), pale gold dashes nearly disappear against the cream background. Directly beneath the 115-bar overview, the minimap draws the exact same 115-bar picture again. On [phone-03-prelude-whole.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-03-prelude-whole.jpg), squishing 115 bars into a tall vertical rectangle turns melodic contours into vertical barcodes and omits bar labels before `20`.
- **Why it matters:** The zoomed-out view is meant to show the piece's whole shape at a glance; faded brass/string passages and stretched proportions blur that architecture.
- **Exact change:** Deepen the ochre/gold note color for clear contrast against the cream wash, hide the minimap while zoomed to `All` (fading it in once zoomed), label `1` on the phone top axis, and give the phone whole-piece canvas a wider, shorter aspect ratio so time reads horizontally.

### 12. `[small]` Red playhead slices through German markings, and the phone translation caption is silently cut off
- **Screens:** [desktop-04-prelude-close.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-04-prelude-close.jpg), [ipad-04-prelude-close.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-04-prelude-close.jpg), [phone-04-prelude-close.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-04-prelude-close.jpg), `*-05-prelude-notes-and-ribbons.jpg`
- **What is wrong:** At Bar 1, the vertical red playhead runs directly through the first letters of *sehr ausdrucksvoll* and *mit Dämpfer* on both staves. On [phone-04-prelude-close.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-04-prelude-close.jpg) and [phone-05-prelude-notes-and-ribbons.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-05-prelude-notes-and-ribbons.jpg), the translation caption stops at `mit Dämpfer with mutes`, silently omitting `sehr ausdrucksvoll with great expression`.
- **Why it matters:** A playhead cutting through engraved text looks sloppy, and phone users miss half the translation without any sign that text was truncated.
- **Exact change:** Render the playhead behind text at slightly softer opacity (or park the idle playhead cleanly before the bar's first beat), and allow the German glossary line on phone to wrap onto a second line instead of clipping.

### 13. `[small]` Commentary depth switcher sits below the paragraph it controls
- **Screens:** [desktop-04-prelude-close.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-04-prelude-close.jpg), [ipad-04-prelude-close.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-04-prelude-close.jpg), [phone-04-prelude-close.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-04-prelude-close.jpg), `*-06-grail-boys.jpg`
- **What is wrong:** `New to it | More detail | For musicians` sits underneath the paragraph (`The opening tune`, `The boys`), whereas on `08-short-passage` it sits above.
- **Why it matters:** A score reader (like a former trombonist) finishes reading the beginner note before noticing they could have switched to `For musicians`.
- **Exact change:** Place the three-way switcher consistently between the section heading and the body text everywhere.

### 14. `[small]` Opaque or contradictory button labels (`Bend the notes`, `On piano`)
- **Screens:** `*-03-prelude-whole.jpg` through `*-08-short-passage.jpg`
- **What is wrong:** `Bend the notes` gives no clear idea what will happen (pitch-bending? rubato? ornamenting?), and switches from an outlined pill (`03`–`07`) to a solid dark primary pill (`08`). On `*-06-grail-boys.jpg` and `*-07-garden.jpg`, an `On piano` button sits below the mixer even though the orchestra is already a piano reduction (`Piano, right` / `Piano, left`).
- **Why it matters:** Plain labels work best when they predict the exact outcome; mystery buttons erode trust.
- **Exact change:** Rename `Bend the notes` to describe its exact action in plain words (e.g., `Shape the tempo` or `Shift the pitches`) with one consistent secondary style. On vocal scenes already accompanied by piano, hide `On piano` or relabel it `Voices on piano` if it replaces the vocal synth.

### 15. `[small]` First-screen cards slice across the red sun and lack clefs on the staff previews
- **Screens:** [desktop-01-first-screen.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-01-first-screen.jpg), [ipad-01-first-screen.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-01-first-screen.jpg), [phone-01-first-screen.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-01-first-screen.jpg)
- **What is wrong:** Nearly a third of the top is empty sky, pushing the three white cards down across the red sun (`desktop-01`, `ipad-01`) and leaving tiny distracting orange/castle slivers peeking between stacked cards (`phone-01`). The subtitle collides lightly with the birds on desktop/iPad, and the `Yes` / `A little` staff illustrations omit a clef.
- **Why it matters:** This is the app's memorable first impression; the art feels accidentally occluded rather than composed around the cards, and a clef-less staff looks slightly unfinished to a musician.
- **Exact change:** Raise the heading and card group ~60–80px into the open sky (or shift the sun higher above the cards), add a subtle warm shadow under the cards, and draw a treble clef on the `Yes` and `A little` staves.

### 16. `[small]` Clipped horizontal scroll bars on phone give no indication that more content lies off-screen
- **Screens:** [phone-02-home.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-02-home.jpg), [phone-06-grail-boys.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-06-grail-boys.jpg)
- **What is wrong:** On `phone-02-home`, "The whole opera" panorama clips off at the `T` of `The Grail hall` with no scroll cue (even though "Listening paths" below has `<` `>` buttons). On `phone-06-grail-boys`, the scene tabs chop `Altos, tenors` to `tenors` and `Daylight` to `Dayli` at the container edges.
- **Why it matters:** Hard text chops look like CSS overflow bugs and hide the rest of the opera and scene sections.
- **Exact change:** Add soft edge-fade masks to horizontal scroll rows, add a thin position indicator or `<` `>` cues on the phone panorama, and keep generous horizontal inset padding on the Grail scene tabs.

### 17. `[small]` Low contrast on `Good Friday`, jagged `Grail`/`Faith` ticks, and awkward bar wrapping on phone
- **Screens:** [desktop-02-home.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/desktop-02-home.jpg), [ipad-02-home.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/ipad-02-home.jpg), [phone-02-home.jpg](file:///private/tmp/claude-501/s/088155666775/scratchpad/rN/shots/phone-02-home.jpg), `*-03-prelude-whole.jpg`
- **What is wrong:** In "The whole opera" panorama, white `Good Friday` text sits over bright white/yellow flowers and loses legibility. In the prelude strip, `| Grail` is bumped up onto a second line to avoid `| Faith`, creating an uneven baseline. On `phone-02-home`, right-aligned track labels wrap awkwardly (`Bar / 54`, `24 / bars`).
- **Why it matters:** Small typographic friction chips away at the poster-like polish of the illustrations.
- **Exact change:** Add a subtle bottom dark gradient scrim (0% to 50% opacity, ~36px tall) across the bottom of "The whole opera" card, align `Grail` and `Faith` cleanly using a consistent two-tier offset or small callout ticks, and apply `white-space: nowrap` to bar labels in track rows.

---

### What works and should be kept

1. **The "Do you read music?" opening screen (`*-01-first-screen.jpg`):** Respectful, warm, and immediately clear. Calling the third option `Not yet` and reassuring the user `It only changes how you see it first` welcomes newcomers without talking down to musicians.
2. **The continuous zooming score and `Notes / Both / Ribbons` bridge (`*-03`, `*-04`, `*-05`, `*-08`):** Translucent pitch ribbons layered directly behind crisp Verovio notation—and the color-labeled phrases (`The climb`, `The ache`, `The spear`, `A sigh`) on `08`—serve score readers and visual newcomers on the exact same canvas.
3. **The code-drawn art and warm print palette (`*-01`, `*-02`, `*-07`):** The tactile paper grain, mineral colors, listening-path emblems (including the trombone for `In the pit`), and blooming Flower Maidens give the app an unmistakable, handcrafted soul that feels nothing like a classroom tool.
4. **The physical orchestra pit and `Sit with the trombones` perspective (`*-02`, `*-04`, `*-06`, `*-07`):** Treating the orchestra as a room you can step into—soloing or removing your own section (`Everyone / Just mine / Without mine`)—turns listening into active participation.
5. **Plain, honest writing (`*-02`, `*-04`, `*-06`, `*-07`):** No hype, no lectures. Labels like `Same bar, with voices`, `Where translators disagree`, and candid notes about tempo choices and computer stand-in voices respect the listener's intelligence.

---

# Part 2: The next version

Make the screen an **illuminated score table**—not a webpage with a music box inside it, but a single full-bleed acoustic surface where the paper itself is the instrument.

### 1. The first three seconds (before anyone touches it)
After answering "Do you read music?", the piece opens edge-to-edge on warm grained paper—no top navbar, no rows of pills, no helper paragraphs.

On **iPad (landscape)**, the entire Prelude (or chosen scene) breathes across the canvas as a luminous map of colored sound and harmonic mood washes. At Bar 1, a fine terracotta playhead needle rests over the opening phrase, which pulses once—gently—like an invitation. Only three tiny anchors sit at the quiet corners: `← Parsifal` (top-left), `Notes · Both · Ribbons` (top-right), and a whisper-thin hairline of the whole piece along the bottom edge with a small breathing dot at Bar 1.

On **phone (portrait)**, the same edge-to-edge surface opens zoomed closer (four to six bars wide so melodies feel horizontal, never squished), with the same bottom hairline scrubber and gentle pulse on the first note.

### 2. Touch grammar—and the one gesture that teaches the rest
**The keystone gesture: touch and hold anywhere on the music.** The instant a finger lands on a note or ribbon, that voice sounds immediately—like pressing a bow to a string—its ink warms with light, and its instrument name blooms softly in the left margin. **Slide right or left while holding** and you bow through time at your own speed, forward or backward, hearing chords resolve under your fingertip. Once someone feels that touching the score makes sound, every other touch follows physical intuition:

- **Tap empty paper (or two-finger tap):** Play or pause.
- **Tap a note or German word:** Sound that note briefly, or pop a tiny floating translation right above the word.
- **Double-tap:** Smoothly toggle between whole-piece overview and readable bars.
- **Drag horizontally:** Glide through time; while playing, the score scrolls smoothly past a steady focal playhead so your eyes stay still.
- **Pinch:** Continuous semantic zoom—from whole-piece color architecture, to phrase ribbons, to engraved Verovio staves, down to a single bar.
- **Pull an instrument's line or margin name outward toward you:** Lifts that player forward in both sound and ink; push back to blend.
- **Two-finger vertical drag:** Expand or collapse staves (active players only vs. full orchestra).
- **Edges:** Swipe up from the bottom edge to lift the orchestra pit floor; swipe down from the top edge (opera) to reveal the drawn stage frieze; swipe from the right edge for quiet margin notes.

### 3. Core actions without button panels
- **Play and stop:** Tap open paper, or tap the subtle playhead dot on the bottom hairline.
- **Move through time:** Drag the canvas directly, hold-and-bow slowly across a passage, or skim a thumb across the bottom whole-piece hairline.
- **Bring one instrument forward:** Pull its margin label outward, hold on its line, or swipe up the pit floor and tap `Trombones`—its staff expands and glows brass-ochre while the rest of the orchestra steps back acoustically.
- **See the words:** Original German stays engraved under the vocal staves; the plain English line fades in softly just beneath the active phrase as it is sung. Tap any German word directly on the score for a word-level gloss—never scrolling away.
- **Learn what is happening:** Tap any colored motif ribbon or German marking (`sehr ausdrucksvoll`) to open a two-line card anchored to that bar, with a single `More` notch stepping from plain language to orchestration and harmony details.

### 4. What iPad does that phone cannot
- **Two hands at once:** Rest the left hand on a slim vertical orchestra rail at the left edge to lean into `Trombones` or `Cellos`—like riding a fader—while the right hand pinches into a chord, scrubs time, or taps a lyric. Lift the left hand and the full orchestra blooms back.
- **Apple Pencil:** Hover to inspect pitch, instrument, and harmonic function without tapping; press and drag along a line to bow it with pressure-sensitive volume; circle any few bars to snap a live loop; tap a motif to light faint threads showing every later bar where it returns along the bottom hairline.
- **Landscape vs. Portrait:** Landscape is a *conducting table*—wide time with the drawn stage or live orchestra pit docked beside the score so both stay visible together. Portrait becomes a *music stand*—tall multi-staff notation for reading or playing along, with the stage frieze perched cleanly above.
- **Phone:** Built for one thumb—auto-focuses on active staves plus your pinned instrument, keeps the whole-piece hairline right under the thumb, and opens the pit, stage, or margin notes as fast half-height sheets.

### 5. Symphonies as well as operas
Because the surface is musical first—time, pitch, timbre, and the physical orchestra—it needs no singers or plot to shine. In a symphony, vocal staves and translations simply aren't there, giving full orchestral staves more room. Pulling down the top edge reveals a **drawn form map** (movements, themes, and dynamic arcs) instead of a stage scene, while the pit, motif threads, and `Trombones` spotlight work identically.

### 6. Look, motion, light—and the "show a friend" moment
- **Look:** Warm archival paper (`#F7F3EA`) with tactile grain by day, and a stand-lamp dark pit mode (`#191715`) for evening listening. Pine-black ink, terracotta playhead, muted mineral instrument hues (brass ochre, string sienna, woodwind sage, vocal plum), crisp editorial serif, plain sans labels, Verovio engraving.
- **Motion and light:** 120Hz spring zoom and inertial glide. As each voice plays, its ink subtly thickens and glows in sync with its real dynamic envelope (`pp` hairlines swelling to rich `f` strokes), while its pit seat breathes warm amber.
- **The moment someone shows a friend:** Laying an iPad on a table, holding one finger on the opening cello line to bow slowly through Wagner's harmony, pinching smoothly out from one eighth note to the glowing map of the whole prelude, and pressing `Trombones` with the other hand to feel the low brass surge out of the room.

### 7. What to leave out
- No top navigation bar or bottom tab bar inside a piece.
- No `Study / Listen` split, quizzes, streaks, or classroom chrome.
- No stacked utility pills (`Bend the notes`, duplicate play buttons, `Show everyone` beside `Everyone`) or instructional paragraphs.
- No scrolling webpage layout that pushes the score off-screen.
- No stock photos, generated images, or taglines.
