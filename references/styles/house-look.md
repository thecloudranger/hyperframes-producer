# House look

What every style shares. Swap the palette and type for a brand, keep the structure.

## Canvas

1080×1350 (4:5) for LinkedIn and X feeds; 1920×1080 when the video is for a site or a
talk. Keep content inside the 90% action-safe box and captions inside 80% title-safe.

## Palette (drafting set)

| Role | Hex | Use |
|---|---|---|
| Ground | `#0C1838` navy | default background, linking scenes |
| Ink | `#EAF0FB` chalk | text and lines on dark grounds |
| Accent | `#FF5B14` hi-vis orange | the motif, risky items; held back until the payoff |
| Riso pink | `#FF3D8B` | one chapter's paper |
| Riso yellow | `#FFE14D` | overprint, flurry frames, chart lines |
| Cyanotype | `#1D3FA8` | the "rebuilt" or "measured" chapter |
| Dim rule | `#56638A` | inactive ticks and grids |
| Secondary text | `#B9C3DE` | labels |

Each chapter gets its own ground, and light and dark alternate at every cut.

## Type: two voices plus a mono

- **Display** for numbers, labels and the HUD: a condensed industrial face (Big Shoulders
  Display 700/900 works). Tracking −0.02em, −0.03em on hero numbers; HUD in caps at
  +0.12em.
- **Voice** for sentences and captions: a plain grotesque (Instrument Sans 400/600).
- **Mono** for terminal text.

Self-host every font as woff2 with `@font-face` in each composition, and give no fallback
family that isn't declared: `hyperframes check` flags undeclared fallbacks.

## The HUD (a layer above every scene)

- 32 px registration crosses, inset 31 px, stroke 2, at all four corners.
- Top left: the film's title in caps. Top right: the product's one claim ("0 tokens",
  "runs locally") with an accent dot blinking every 0.4 s (`steps(1)`).
- Bottom left: a live timecode `00:SS:FF`. Bottom right: the chapter label ("03 ·
  Pipes"). Bottom centre: a segmented progress ruler, one segment per chapter, 3 px gaps,
  accent fill moving linearly.
- On every cut, `tl.set` the HUD ink to the new ground's contrast colour, including each
  flurry frame. Set a baseline once, then use `.to`: repeated `fromTo` on the same marks
  fails `check`.
- Fade the HUD out about 1.8 s into the final scene so the lockup stands alone.

## Physical finish

- Grain: an SVG `feTurbulence` fractal noise (baseFrequency 0.9, 2 octaves) at 10%
  opacity, overlay blend, over everything.
- Vignette: radial, clear to 55%, `rgba(0,0,0,.35)` at the edge.
- Impact: screen shake of ±10–14 px in 0.04 s steps on stamps and hits; squash and
  stretch (1.4/0.62) on every landing.
- For a graded or blurred look on footage use `npx hyperframes media-treatment`, never
  CSS filters.

## Motion defaults

| Move | Duration | Ease |
|---|---|---|
| Entrance | 0.25–0.5 s | `power3.out`, or `back.out(2)` for pops |
| Exit | 0.16–0.35 s | `power4.in` |
| Stagger | 0.06–0.1 s | |
| Counter | 1.1–1.6 s on a proxy object | `power2.out`, formatted with commas |
| Stamp or slam | 0.16–0.22 s from scale 1.6–2.2 and a few degrees of tilt | `power4.in`, then shake |
| Un-blur reveal | 0.4–0.5 s from 24–28 px blur at scale 1.06–1.08 | `power3.out` |

Canvas layers (particles, flow dots) are drawn from a `{t}` proxy tween with
`ease:"none"` and an `onUpdate` draw, so every frame can be seeked. Seed the random
generator.

## Flurry

The accelerate-then-hold moment before the lockup: 3–6 frames, cuts at roughly 0, .45, .9,
1.25, 1.6, 1.9 s (or on the narrator's words). Each frame slams in from scale 1.18–1.22
with a ±1–3° tilt, settling in 0.2 s with `power4.out`. Garnish one frame each:
- **RGB split:** red `#FF2A55` and cyan `#2AE5FF` copies in screen blend, jittering
  ±18 px with `steps(3)`.
- **Caution tape:** 45° navy and yellow stripes, 54 px bands, the strip at −6°.
- **Contrast slam:** a phrase as outline wallpaper in the accent, a solid slab slams
  over it, the whole frame inverts on the beat.

## Bookend lockup

The motif comes home. The wordmark un-blurs (from 24–28 px, scale 1.06–1.08, 0.45–0.5 s);
the motif lands as its full stop or above it, squashing 1.5/0.55 and recovering with
`elastic.out(1,.4)`; an accent rule draws under it (0.4 s); the subtitle types at a steady
rate with a blinking caret; the call to action pops with `back.out(2)`. Time these on the
music's beats (1, 2, 2.5, 3) and hold at least 2 s.
