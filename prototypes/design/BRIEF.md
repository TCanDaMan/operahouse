# Design brief: an opera companion

You are the co-lead product designer. Another designer is answering the same brief separately, so
be opinionated and don't hedge. We will compare and merge.

## Who it is for and why
Opera depends on an ageing donor class. The goal is more people in their 20s to 40s who understand
it, enjoy it and buy a ticket. The founder is a former classical bass trombonist, now learning
Wagner's Parsifal in depth. They saw The Marriage of Figaro recently: it moved fast, and what
stuck was the music they already knew from the film Amadeus.
Evidence (OPERA America, 2024): newcomers who did not come back more often said they felt
disoriented, did not understand opera, or struggled with the language.

## The founder's words
"it needs to be highly intuitive, highly designed"
"this can be something big, something ambitious. but still simple, easy to understand, with so much
more to understand and learn underneath."
"warm, approachable, but also available for absolute nerds to geek out"

## What it must do
1. Follow an opera as it goes: story, words, motifs, who is playing, staging, history. Everything is
   pinned to bar numbers. Zoom from whole opera to act, scene, phrase, bar.
2. Three depths on the same music: new here, curious, deep end.
3. Tracks across an opera: going tonight (20 minutes of preparation), motifs, one instrument's chair,
   ideas and philosophy, stagings through the years.
4. Play along, kept simple: a musician picks a part and a passage, sees that passage on the page, and
   chooses which recording to play against. Nothing listens to them or scores them.
   tromboneexcerpts.org is the reference: many recordings of one passage side by side.
5. Opera houses: pick a performance near you, choose a seat, hear roughly how it sounds from there.
   A model of San Francisco's War Memorial Opera House exists. Das Rheingold opens there May 29, 2027.

## Constraints
- Phone first. Also used on a laptop with a score, on a music stand, and in the lobby with 5 minutes.
- In the theatre the phone is off. Never design for use during a live performance.
- Do not assume we can show synced visuals over Spotify or Apple Music inside the app: their terms
  appear to forbid it. Design so the experience holds with (a) public-domain or licensed audio we
  play, (b) the listener's music playing elsewhere while they keep place by tapping or by finding
  their spot, (c) no audio at all. Another team is researching what is possible.
- Someone who cannot read music must never feel locked out. Notation is one view, not the doorway.
- Accessible: 44px targets, keyboard, contrast, reduced motion.
- No invented testimonials, statistics or production photos.

## What we have
`prototypes/parsifal-six-bars/` in this repo: a working page for the first six bars of Parsifal
(open index.html in a browser). It proves the depth idea and the seat sound. It is an essay with
widgets, not yet a product. Use its musical facts; do not copy its layout.

## Deliver, in `prototypes/design/astra/`
1. `DESIGN.md`, under 900 words: the one organising idea; the navigation model; how zoom and depth
   work with thumbs; how play-along fits without becoming a second app; visual direction (type,
   colour, motion, imagery) and why; the three riskiest assumptions; the first thing you would cut.
2. `index.html`, one self-contained file, phone first and good on desktop: the core flow working,
   from opening the app, into Parsifal, following the prelude's opening, changing zoom and depth,
   to play-along. Real interaction, not pictures of screens.
3. `CRITIQUE.md`, under 300 words: the hardest honest critique of the six-bars page.

## Newer direction, 2026-12-31 (wins over anything above that disagrees)

- **More than e-learning.** The listener is highly visual and dislikes classrooms and lectures. No modules, quizzes, progress bars or course language. Test: do you understand something by seeing, hearing or handling it before you read a word? Words come last and stay short.
- **Touchstones, in the listener's words.** Tod Machover's *Hyperscore*: "it was incredible". *Midisoft*: "seeing the score on the page and playing back was wonderful". They also built a casino game app, Ridotto, because they wanted to learn the games. Our reading: let people handle music as shapes, show the score moving as it sounds, and learn by making and playing. Borrow the feeling, not the screens.
- **One landscape.** The whole opera is visible at once, then scenes, phrases, single bars. A motif can be followed as it moves between instruments and returns changed. Newcomers and experts share the same place; experts go deeper.
- **Two modes on the same bar numbers.** *Study* comes first: our own rendered orchestra with every line separate, plus a good grand piano; loop, slow, solo, mute. *Listen*: a full recording plays in the listener's own app while our page follows. Switching keeps your bar.
- **Listen is one tap.** A plain link opens the recording in Apple Music. The listener presses play there, comes back, and taps once at a moment we show ("tap at the top of the climb"). The page then runs from our own bar timings, with small earlier and later nudges. "Tap again to catch up" is always in reach, because pausing or skipping breaks the match. Never one button that starts both, and no microphone.
- **Play along is low tech.** The passage on the page and a choice of recordings to play against. No scoring or live listening.
- **Drawn, never generated.** All art is drawn in code. No AI-generated images, no image files. Art may answer the music, such as the light changing as the harmony turns.
- `prototypes/design/merged/index.html` is the combined version and is edited directly from here on.
