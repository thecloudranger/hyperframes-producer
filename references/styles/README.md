# Style library

Five styles for tech and developer-tool videos, each one shipped in a real launch, plus
the house look they share. Pick one in Phase 2; each card says when it fits, what's on
screen, and the numbers (durations, eases, sizes) that make it read as finished work
rather than a first HyperFrames attempt.

| Style | Story it tells | Length | Voice |
|---|---|---|---|
| [Motif chase](motif-chase.md) | A question, a search through the machine, the answer | ~20 s | none or one line |
| [Missing bars](missing-bars.md) | Data was lost; the tool gets it back | ~18 s | optional |
| [Dot-matrix receipt](dot-matrix-receipt.md) | Your usage, printed as an itemised bill | ~16 s | none |
| [Brick wall](brick-wall.md) | Work piles up, something breaks it, it still stands | ~16 s | none |
| [Blueprint sheets](blueprint-sheets.md) | A narrated chain of stat posters, one number per sheet | ~35–40 s | yes, the clock |

All five use [the house look](house-look.md): one motif that transforms, a HUD on every
frame, two type voices, a physical finish and a bookend lockup.

## Rules that apply to every style

- **No faces.** No people, avatars, eyes on a mascot or face emoji. A dot stays a dot.
  Flat vector scenes with a cute character read as a beginner's HyperFrames video.
- **Real data from one facts file.** The generator reads `facts.json`; nothing on screen is
  typed by hand.
- **One motif, transformed.** Every scene ends by turning its main object into the next
  scene's opening object. No hard cut between unrelated layouts.
- **Accelerate, then hold.** Cuts speed up into a flurry, then the lockup holds still.
- **Light and dark flip at every cut.** Hold the brightest accent back for the moment
  that matters.
- **Everything is seekable.** GSAP timelines only, no CSS animations, no
  `requestAnimationFrame`, seeded randomness, physics baked to frames.

## Anti-patterns that were tried and rejected

- A set of unconnected 3 s loops: pretty, no story.
- A mascot with eyes and a gaze rig on flat layouts: "too simplistic".
- A hand-drawn "boiling" sketch line on a brand that is otherwise drafting-precise.
- A slogan hook ("Ever wonder what you built?"). A plain spoken question works; a stock
  one doesn't.

## Credits

The motion grammar behind the house look (one transforming motif, a persistent HUD, a beat grid, the flurry and the bookend lockup) is inspired by [Herk Edit Kit](https://github.com/nateherkai/herk-edit-kit) by Nate Herk (MIT).
