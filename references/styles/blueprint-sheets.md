# Blueprint sheets, cut on the voice

**A narrated chain of stat posters. Each poster is a drawing sheet with its own paper,
title block and corner marks, one big number lands per sheet, and the voice decides every
cut.**

**Use it for** a launch video with voice for any stats or report tool: the most "here's
what it does" of the five. About 35–40 s.

## Device and form

A number lands, five times, in an object-to-object chain: spoken question → product name
→ one command in a terminal → five sheets → a three-frame flurry → the share screen → the
lockup.

**The motif is the sheet's corner registration cross "+".** It opens as one big accent
cross mid-frame (scale 7, arms rotated ±30° into a star), rises above the title, then
flies to the four corners to become the HUD (0.42 s, `power4.inOut`, arms rotating back
to a plain +). It takes each scene's ink at each cut, and at the lockup it gathers back
into one cross above the wordmark.

## Sheet anatomy (1080×1350)

- A 2 px frame inset 48 px, 32 px corner crosses.
- Section title in the display face at 45 px; a hero number at 335 px (tracking −.03em).
  On riso sheets print the number twice, a yellow copy offset about 11 px under the ink
  copy in multiply, to fake misregistration.
- A body line at 39 px and one data visual (bars, a calendar of cells, a stepped line).
- An architect's title block along the bottom: handle / sources / method / "Sheet N of
  5" / "Scale 1 : 1 yr".
- Paper stocks flip value at every cut: riso pink (navy ink, yellow overprint),
  whiteprint (navy ink), cyanotype (chalk ink on a 32 px grid at 12%), night (chalk ink).
  Linking scenes are plain navy. The accent is held back until the flurry.
- Prefix every SVG id per sheet, or hatch patterns collide across scenes.

## The voice is the clock

- Generate the voice first, with word timings ([voice.md](../voice.md)).
- Each line starts 0.1–0.45 s after the previous scene ends. Inside a line, cut 0.1–0.5 s
  *before* the word that names the next number. Each scene ends 0.2–0.5 s after its line.
- Captions: one phrase at a time on a rounded (6 px) navy pill at 88%, padding 12×26,
  42 px, 64 px from the bottom. Scale the sheets to 85% (918×1148) to leave the band
  clear. Scenes whose words are already on screen (the hook, the flurry) get no caption.
- The music runs at a fixed tempo underneath (128 BPM worked); only the lockup is timed
  on beats.

## Sheet internals

Rebuild every sheet animation as GSAP tweens, time-scaled to finish 0.45 s before the
cut: lines draw by dashoffset (1.6 s, `power3.inOut`); bars grow from the left (1.1 s,
stagger 0.12); calendar cells pop from scale 0.4, 4 ms apart (0.28 s); the streak lights
accent 12 ms a cell; late labels fade in. Each sheet enters by rising 5% out of a 10 px
blur (0.24 s, `power3.out`).

## Linking scenes

- **Terminal:** "One command." at 92 px over a bordered terminal; 14 characters typed
  45 ms apart; five "✓ read <source>" rows sliding in from −12 px every 0.22 s; a final
  accent row with the result.
- **Share:** a screenshot of the post composer rises 60 px; a cursor travels 0.7 s
  (`power3.inOut`) to the Post button and clicks (scale 0.82 yoyo, an accent flash).
- **Lockup:** wordmark at 158 px un-blurs from 24 px (0.45 s); a 700 px accent rule draws
  (0.4 s); subtitle and call to action follow half a beat apart.

## Example sheet (about 4 s): "builds", whiteprint

| Time | On screen |
|---|---|
| 0.0 s | Cut on the word "builds"; the sheet rises out of blur; corner crosses turn navy |
| 0.1 s | Frame and title block draw; "The pipeline." top left |
| 0.3 s | "12,480" lands at 335 px; "CI runs across 41 repos" |
| 0.5–2.5 s | 365 cells pop 4 ms apart; the longest green streak lights accent |
| 1.0–2.8 s | Caption pill: "Twelve thousand builds." |
| 3.6 s | Whoosh, cut to the next stock |

## Lessons from the versions before the final

- CSS keyframes offset by a variable didn't seek reliably. Rebuild them as GSAP tweens.
- Fixed beat lengths for scenes felt mechanical next to a voice. Cut on the words.
- Five or six static flurry frames became three, cut on the narrator's words.
- A slogan hook became a plain spoken question.
- Captions convert the voice script back to written form (a product name, a flag), but
  it's better not to say commands aloud at all.
