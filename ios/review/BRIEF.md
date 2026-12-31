# Review of the native app

You are an independent reviewer of an iPad and iPhone app, Orchestra Buddy: `ios/` in this repository, with screenshots in `ios/screenshots`. Do not change any file. Nobody has told you what we think is wrong; say what you find.

## What it is
A full-screen surface for following a piece of music. One canvas goes from the whole piece down to a single note. Tap plays and stops; left and right moves through time; up and down moves through the players; pinching zooms; holding a line brings that player forward. The prelude of Parsifal plays from a recording and runs on into the first scene, played by sampled instruments, with sung German words. Later it holds whole operas and symphonies, so nothing may assume opera or this one piece. The person it is made for first is highly visual, a former bass trombonist, and explores by hand while listening.

Keep: the highlight that trails along a sounding line (`sounding` in `Stage.swift`) exactly as it is, the drag rule in `Heading.swift` (up and down is easy, sideways has to be meant), the drawn look, and plain labels without slogans.

## Part 1: code
Read all of `OrchestraBuddy/Sources`, `project.yml` and the tests. Look for real faults: crashes, races between the main thread and the audio reader, sound and picture drifting apart, interruptions and route changes, background playback, memory and battery, work done every frame that grows with a longer piece, accessibility. For each: file and line, what happens and when, how sure you are, and the smallest fix. Leave out matters of style. At most 15, worst first.

## Part 2: look and feel
From the screenshots, iPad and iPhone separately: what is wrong or weak, why it matters while listening, and the exact change (sizes, spacing, colour, position). Mark each `small` or `direction`. At most 10 small and 4 direction, best improvement first. Name up to 5 things to keep.

## Part 3
What would make the iPad version feel like it could only be an iPad app? At most 250 words.
