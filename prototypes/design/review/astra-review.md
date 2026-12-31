Written by GPT-6.3 Astra (gpt-6.3-astra), high effort.

# Opera Buddy — design review

My strongest impression is that **the artwork makes me want to enter this world, but the player makes me feel like I'm operating a website.**

The opening question, the landscape, the illustrated journey through Parsifal and the musical shapes all belong together. There is a distinctive, rather lovely visual idea here. I would protect it quite fiercely.

The difficulty starts when I want to listen. Suddenly I have to understand the organization of the app, decide between several kinds of interaction, and scroll between things that ought to be experienced simultaneously.

The iPad is where I feel the greatest unrealized potential. It could be an extraordinary instrument for exploring an orchestra.

# Part 1 — The app as it is

I reviewed all 24 screenshots. The findings below are ordered by expected improvement, across both categories.

For brevity, **all sizes** means the `desktop-`, `ipad-` and `phone-` versions of the named file.

## 1. Playing the music is too far away from the music

**`direction`** · All sizes · `03-prelude-whole.jpg`, `04-prelude-close.jpg`, `05-prelude-notes-and-ribbons.jpg`, `06-grail-boys.jpg`, `07-garden.jpg`

On desktop and iPad, the main play button is already being cut off by the bottom of the initial viewport on the prelude. On the phone, it is entirely below the fold. The vocal scenes push it considerably farther down.

Meanwhile, the score, its zoom controls, the instrument selection and the playback controls occupy different vertical positions on a long page.

This is the most consequential problem in the app. I want to hear something, look at it, change something, and hear the difference immediately. Every scroll interrupts that relationship.

**Change:** Give the player a viewport-height layout. Reserve a permanent bottom row for playback and a thin overview of the piece immediately above it. Let the score take the remaining space. Put optional material within reach without moving the playback controls.

The score should never scroll away because I'm choosing an instrument.

## 2. There are two different ideas of how a music player works

**`direction`** · All sizes · `04-prelude-close.jpg`, `08-short-passage.jpg`

The short passage is markedly different from the full score. It has a landscape banner, Study and Listen modes, a phrase selector, numbered bars, a separate explanation column, outlined instrument pills and different playback controls.

The full score has a continuous canvas, a miniature overview, an orchestra and a different set of musical controls.

I have to learn the app twice. More importantly, the short passage competes with the most interesting thing the app has invented.

**Change:** Make a short passage a particular position and magnification on the same continuous score. Opening *The opening* should take me straight to bars 1–6, with those bars selected and ready to repeat. Preserve the colored phrase divisions and names. Use the same controls, instruments and explanation mechanism everywhere.

Give every passage a way to zoom back out into the complete piece.

## 3. The orchestra is one of the best features, and it's buried

**`direction`** · All sizes · `04-prelude-close.jpg`, `06-grail-boys.jpg`, `07-garden.jpg`

The seating diagram is immediately interesting to me. I understand the dark room, the illuminated sections and the little individual players. It promises something quite unusual.

But on desktop it's below the score, playback, explanations and reading-level controls. On a phone it can be several screens away. By the time I get there, I can't see what those players are playing.

The person who used to play bass trombone should be able to get interested in the trombones almost immediately.

**Change:** Bring the orchestra up to the lower edge of the score. Give it a compact resting state that shows the sections currently playing. Let it expand over part of the score when touched. Select a section and immediately see its music come forward on the canvas.

Keep the illuminated individual seats. They're a beautiful way to show activity.

## 4. The home page contains too many competing ways to begin

**`direction`** · All sizes · `02-home.jpg`

There is a hero invitation, the whole opera, five listening paths, the full prelude, an invitation to sit with the trombones, five Grail excerpts, a garden excerpt and three short passages.

All are plausible starting points. Their relationships aren't obvious. Is *The opening* the same music as *Start with the tune*? Does touching the illustrated Prelude take me somewhere different from *Open the score*?

A newcomer has been handed a rather extensive contents page before discovering what listening here feels like.

**Change:** Make the illustrated opera map the main means of entering the work. Keep the hero and its single primary action. Touching a scene on the map should reveal its available music directly beneath it. Put passages, instruments and relevant listening paths there.

Keep the five illustrated paths as an alternative way in. Remove the permanent succession of passage lists from the initial home page.

## 5. The garden appears to have two independent players

**`small`** · All sizes · `07-garden.jpg`

There is a play button and slider beneath the illustration, followed by another timeline and play button beneath the score. The illustration's slider is at the beginning while the score is at bar 12. Even the two play icons have different treatments.

I can't tell whether moving one will move the other, whether I'm about to hear music, or whether I can accidentally put them out of sync.

**Change:** Use one play button and one musical timeline. Have the illustration follow the score by default. Keep *Show how it ends* as a separate action for the illustrated ending that has no music. Give that action a clear way back to the current bar.

## 6. The fixed phone navigation occupies the most valuable part of the player

**`small`** · `phone-03-prelude-whole.jpg` through `phone-08-short-passage.jpg`

The persistent Listen / Play along / Houses bar claims the comfortable thumb area while I'm inside a piece. In the supplied captures, it crosses the overview, playback controls, instructions or instrument buttons depending on the page.

Some of that overlap may be a full-page screenshot artifact. The loss of usable height and the competition for the bottom edge are evident either way.

**Change:** Replace the global navigation with the player's transport while inside music. Keep the back arrow at the top. Restore the three-destination navigation when returning home. Reserve the device's bottom safe area in the layout.

## 7. The whole-piece view is beautiful but too faint to investigate

**`small`** · All sizes · `03-prelude-whole.jpg`, also the preview in `02-home.jpg`

The colored clouds communicate the broad shape of the piece beautifully. But the smallest notes, particularly across the yellow middle and pale right-hand side, almost disappear into the grain. On the desktop, several parts look like printing imperfections.

The grain has approximately the same visual frequency as some of the information I'm supposed to follow.

**Change:** Reduce the texture intensity inside the music canvas substantially. Give the smallest notes a minimum visible thickness of roughly 2 CSS pixels and increase their minimum opacity. Keep the background washes. Make the currently sounding material considerably darker and more saturated than its surroundings.

I'd preserve the richer grain in the illustrations.

## 8. The floating control on the right of the score is mysterious and obscures music

**`small`** · All sizes · `04-prelude-close.jpg`, `05-prelude-notes-and-ribbons.jpg`, `06-grail-boys.jpg`, `07-garden.jpg`

The white vertical capsule containing a minus-like mark and a circled three-line symbol looks variously like a scrollbar, menu, mixer or second zoom control.

On the phone it actually sits over notes and sung syllables. In the garden, it interferes with an already crowded staff.

**Change:** Move it out of the engraved area. If it controls the number of visible parts or staff spacing, give it a recognizable stacked-staves icon beside the existing zoom controls. Reveal the adjustment only while it's being used.

Nothing permanently opaque should sit over playable notes.

## 9. The words arrive too late

**`direction`** · All sizes · `06-grail-boys.jpg`, `07-garden.jpg`

The app has the German syllables on the score, the complete German line farther down, a word interaction, an English translation, and sometimes a second explanation of the same event.

On the phone, I cannot comfortably see the scene, the music and the meaning of the words together. The reason I might love this particular passage is separated from the experience of hearing it.

**Change:** Put the current sung line and its English translation directly alongside the musical experience, synchronized to playback. Highlight the current word. Touching a word should reveal its individual meaning in place. Make the longer translation discussion available from that line.

On an iPad in landscape, there is sufficient room to do this exceptionally well.

## 10. The garden score becomes illegible at its intermediate scale

**`small`** · `desktop-07-garden.jpg`, `ipad-07-garden.jpg`

At this scale, the ribbons, ghosted notation, syllables and overlapping voices are all fighting for the same space. The iPad version is particularly difficult around bars 12–17. I can see a fascinating pattern, but I cannot reliably follow one voice.

The more clearly engraved phone version demonstrates how much clearer the relationships can be.

**Change:** Introduce a density threshold. At intermediate magnification, show clean continuous ribbons and the words of only the selected voice. Bring the other lyrics and full notation in when there is sufficient space. Keep unselected voices visible at lower contrast.

*Both* should always produce a readable combination.

## 11. The short-passage explanation area looks unfinished

**`small`** · `desktop-08-short-passage.jpg`, `ipad-08-short-passage.jpg`, `phone-08-short-passage.jpg`

On desktop, almost half the working area contains a heading, three experience levels, a Music dropdown, a Play along link and a large expanse of nothing.

I can see that *The climb* is selected. I can't see what the app wants me to notice about it. On the phone, this empty-feeling section comes after a considerable scroll.

**Change:** Open the content for the selected phrase by default. Put the actual observation immediately beneath *The climb*. Move the experience-level selector beneath the observation. If there is no observation for a phrase, give that space back to the music.

## 12. The phone's opera map doesn't reveal its extent

**`small`** · `phone-02-home.jpg`

The desktop map is a wonderful overview. The phone shows the curtain and most of the forest, with almost no indication that an entire opera continues to the right.

The listening paths immediately beneath it have navigation arrows. The much larger and more important horizontal illustration doesn't.

**Change:** Add the same previous and next controls to *The whole opera*. Snap horizontal movement to scenes, leave a little of the next scene visible, and add a thin position indicator beneath the illustration. Make the scene names part of the clickable areas.

## 13. The phone's scene selector clips the very things I'm choosing between

**`small`** · `phone-06-grail-boys.jpg`

The selection strip starts with a detached “tenors” and finishes with “Dayli…”. The selected item is clear, but the structure of the scene is difficult to understand. It looks accidentally cropped.

**Change:** Snap to complete items and use a subtle fade at the scrollable edges. Keep the current item and its immediate neighbors visible wherever possible. Use a little more space between choices instead of a continuous band disappearing under the edges.

## 14. The first screen on the phone loses its alignment

**`small`** · `phone-01-first-screen.jpg`

The three choices are handsome, but the first row's picture and text begin substantially farther right than those in the other two. The rows also have different heights. My eye has to keep finding the labels again.

**Change:** Give all three cards the same two-column grid, illustration width, text start position and minimum height. Keep the question exactly as it is. Remove the paragraph beneath it and shorten the choice descriptions to *Score*, *Score and ribbons*, and *Ribbons*.

The pictures already explain the decision unusually well.

## 15. Repeated instructions make the player feel more academic than it is

**`small`** · All sizes · `03-prelude-whole.jpg` through `08-short-passage.jpg`

There are instructions for zooming, tapping notes, holding and sliding, choosing players, dragging names, touching words and moving the garden slider. There are also substantial technical credits and translation qualifications in the listening flow.

Most of this is understandable individually. Collectively, it makes a playful experience feel like something I need to study before I can use it.

**Change:** Replace repeated gesture instructions with immediate visible responses to touch. Keep the translations of musical markings because they teach something about the music itself. Put sources, credits, rendering limitations and translation qualifications in an accessible *About this performance* entry, retaining any required attribution.

---

## Five things I would protect

| Keep | Why |
|---|---|
| **The opening question** — `01-first-screen.jpg` | It respects the listener's starting point. The three pictures explain a potentially intimidating distinction in seconds. |
| **The illustrated Parsifal landscape** — `02-home.jpg` | The sun, castle, water and dark trees establish a remarkable sense of place. The phone composition is particularly successful. |
| **The illustrated journey through the opera** — `02-home.jpg` | Seeing musical ideas recur across changing scenery is the most original teaching device on the home page. It makes recurrence understandable before explaining it. |
| **The transition from musical shapes to engraving** — `03` through `05` | The translucent ribbon sitting directly behind the notes is excellent. It lets a non-reader begin to understand notation through recognition. |
| **The illuminated orchestra** — `04`, `06`, `07` | Individual lights, physical grouping and the dark pit give the music a human source. This deserves a much more central role. |

# Part 2 — The next version

## I would make the iPad itself the instrument

Imagine putting the iPad flat on a table between two people. They can listen, reach in, pick something out of the orchestra and show each other what they've discovered.

That's the experience I'd design around.

### 1. The first three seconds

In landscape, the music fills the glass.

The opening phrase stretches across warm ivory paper. Beyond it, the rest of the orchestra is faintly visible. A thin line of landscape runs along the upper edge, with the castle and sun in the distance.

At the bottom is a miniature of the entire prelude, a single play button and a shallow, dark orchestra pit. The first violins and cellos are illuminated.

The listener's original choice determines whether the music appears as notes, ribbons or both.

A small back arrow, the title and the three-way display switch occupy the top edge. Everything else is music.

Before playback, the opening note has a gentle pool of light around it.

### 2. Touching the music

**The defining action is touching a musical line and hearing it.**

That first touch should explain the entire app. The note sounds, its line becomes clearer, and the corresponding players light up in the pit.

| Gesture | Response |
|---|---|
| Tap a note or ribbon | Hear that note and move the playing position there. |
| Hold a line | Bring that instrument forward for as long as the finger stays down. |
| Slide along it | Play the line at the speed of the finger, forwards or backwards. |
| Drag empty paper horizontally | Move through time. |
| Two-finger drag | Move around the score freely without sounding notes. |
| Pinch | Zoom continuously between the whole work and individual notes, anchored beneath the fingers. |
| Double-tap a phrase | Fit that phrase comfortably on screen. |
| Pull up from the pit | Reveal the full orchestra. |
| Pull down from the illustrated top edge | Reveal the current scene or movement. |

All essential actions also have simple tap alternatives.

### 3. Listening without managing controls

The play button stays in the same place. Tap it to start or pause. During playback, the music moves past a steady reading position, with enough space ahead to anticipate what's coming.

Drag anywhere along the miniature score to travel through the piece. The main view follows immediately.

Tap a seat to keep an instrument forward. Tap it again to restore the balance. Its lines become richer in color and the other parts recede.

In opera, the current sung words appear just above the pit, with the English beneath. The syllable being sung brightens. Touch a word for its meaning.

A small number of phrases carry names such as *The climb*. Touching one reveals a short observation beside the music. Touch it again for greater detail. The music continues.

### 4. What makes this exceptional on iPad

**Two hands should be genuinely useful.**

Hold the trombones with the left hand. With the right, travel through the prelude looking for their entrances. Hear them emerge from the orchestra. Release the left hand and hear the full balance return.

Hold two separate instrumental lines to hear their relationship.

With Pencil, trace a phrase to play it, circle a passage to repeat it, or draw a temporary mark connecting two appearances of a motif. Pencil gets precision. Fingers retain navigation.

Landscape favors time and orchestral breadth. Portrait gives the orchestra more vertical room, with more simultaneous staves and space for sung text.

### 5. The phone

Keep the same musical surface and gestures. Show fewer parts at once and give the selected line generous space.

The overview and transport stay under the thumb. The pit rests as a narrow row of illuminated sections and expands upward. Lyrics occupy two compact lines. The illustration can expand when wanted.

I would make every essential operation possible with one thumb. Holding a seat on iPad becomes tapping it to latch on the phone.

### 6. A symphony

The same structure works beautifully. Movements replace acts. Instrumental entrances, returning themes, changes of texture and harmonic arrivals become the landmarks.

Without singers, the space occupied by words returns to the orchestra. The illustration might be a changing abstract landscape drawn from the musical structure.

No invented story is necessary.

### 7. Color, type, motion and light

Keep the ivory, forest green, vermilion, ochre, teal and violet. Keep the elegant serif for musical and dramatic names. Use the existing sans serif sparingly.

Give each family a consistent color. Sound should create light. A sustained horn produces a long, warm glow. A pizzicato note produces a brief, precise spark. Silence leaves the paper still.

The moment I'd show a friend is zooming out from one sounding trombone note until the entire orchestra and its place in the movement become visible, without interrupting the sound. Then zooming straight back into the notes that produced it.

### 8. What I'd leave out

Permanent global navigation during playback. Separate study and listening modes. Repeated instructions. A second timeline. Reading-level controls scattered through the experience. Large banners inside the player. Decorative animation unrelated to anything being heard.

**The extraordinary thing here is already the music. Give people the pleasure of getting their hands on it.**