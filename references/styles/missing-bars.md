# Missing bars

**One chart with a gap in it, and the tool gets the missing data back. The empty months
rise again, hatched so nobody mistakes them for measured.**

**Use it for** any "we recover, reconstruct or backfill what you lost" story: expired
logs, deleted history, sampled metrics. About 18 s: a 13 s chart scene and a 5 s lockup.

## Device and form

Before and after in one frame that keeps rebuilding without a cut. Only the HUD's chapter
label changes (for example at 0, 3.2, 6.4 and 10.6 s: question, lost, search, rebuilt).

## Look

- Navy ground, chalk axis at 3 px, month initials in the display face at 34 px.
- **Measured** bars: solid chalk. **Inferred** bars: a 12 px hatch (45°, 4 px chalk
  lines). Hatched always means inferred.
- A second series as a stepped line in yellow, 6 px, split into one path segment per
  month so the gap segments can draw on later.
- Empty slots: dashed accent outlines (10/8).
- Source strips under the chart: one 2.6×34 px tick per active day; ticks in the gap
  months are accent, the rest dim.
- At the reveal the navy ground floods to cyanotype blue in 0.6 s.

## Beat sheet

| Time | Move |
|---|---|
| 0.1 s | Axis draws (0.6 s); month letters stagger in 0.03 s apart |
| 0.5 s | Measured bars grow from the baseline (0.6 s, `power3.out`, stagger 0.07) |
| 1.4 s | A 150 px accent "?" springs into the gap with `elastic.out(1,.45)`, then wobbles ±10° six times |
| 3.5 s | A stamp ("LOGS EXPIRED", 56 px caps in a 6 px box) slams from scale 1.6 and −14° to −6° (0.22 s, `power4.in`); the frame shakes ±10 px six times at 0.04 s; the empty slots flicker with `steps(1)` |
| 6.3 s | The stamp falls off spinning; the strip ticks grow (1.5 ms apart); the dot drops onto the strip, squashes and scans across it (1.3 s, `power2.inOut`) |
| 7.4 s | Each tick it passes fires 5 sparks that arc about 60 px up into its month's slot (0.8 s, smoothstep) |
| 8.0 s | Inferred bars rise (1.4 s, `power2.out`); the missing line segments draw |
| 10 s | Ground floods to cyanotype; a leader label names what was rebuilt |

A caption line per chapter sits above the chart: 58 px, blurring in from 8 px in 0.4 s.

## Example scene (about 4 s): "where did March go?"

| Time | On screen |
|---|---|
| 0 s | The axis draws, Jan–Dec appear |
| 0.5–1.2 s | "Builds per month" grows; March is a dashed accent slot |
| 1.4 s | "?" springs into March |
| 2.5 s | Caption: "CI logs expired after 30 days." |
| 3.5 s | Stamp "LOGS EXPIRED" slams with a shake |

## Pitfalls

- One frame. Let things change in place; a cut breaks the "same chart, now whole" payoff.
- Keep the legend honest: if the hatch means "inferred", never hatch anything measured.
