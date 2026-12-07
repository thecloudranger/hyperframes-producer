# Brick wall

**Every N units of work drop in as one brick and a wall goes up in date order. A wrecking
ball labelled with a destructive command swings through it, the debris falls under real
physics, and an inspection stamp says it's still standing.**

**Use it for** resilience and "survived the chaos" claims, commit or deploy volume, "we
break things and it still holds". About 16 s.

## Look

- Navy ground, a 5 px chalk ground line, 12 columns.
- Bricks: 60×32 px with 4 px mortar in running bond (alternate courses offset half a
  brick); accent orange, every third a shade darker. Inferred bricks are hatched with an
  orange outline.
- Month labels at the left (display face, 30 px), each fading in as that month's first
  brick lands; skip labels closer than 44 px. A live counter (display 900, 110 px) and a
  measured/inferred legend.
- Wrecking ball: pivot above the frame, length 1000 px, radius 72; a dashed chalk chain;
  the command written on the ball (for example `git push --force`).
- Stamp: a 9 px double chalk border, 14 px radius, semi-opaque fill, a radial mask for
  worn ink; "APPROVED" at 116 px with a count line and small-caps lines.

## Beat sheet

| Time | Move |
|---|---|
| 0–0.6 s | Ground line draws; caption "Every 10 deploys, one brick." blurs in at the top |
| 1.0–7.6 s | Bricks drop: brick k of N at t = 1.0 + 6.6 × (k/N)^0.92, so they arrive faster later. Each falls 120–380 px under gravity (4,200 px/s², heavier than real so it reads) and hops 7 px in 0.12 s on landing. The counter ticks |
| 8.7–9.35 s | The ball swings in from −1.25 rad, quadratic ease-in |
| contact | Shake 14/−6 px, 0.04 s × 8; the ball wobbles 0.10·sin(5s)·e^(−2.5s) for 1.2 s, then swings out |
| contact on | Bricks within R+80 px fly off; bricks above the knocked columns fall, each delayed by height/900 |
| 12.9 s | Stamp slams from scale 2.2 and −2° to −9° (0.16 s, `power4.in`), a 5 px thud bounce, a 4 px shake |

Captions in a top band: three lines, e.g. "Every 10 deploys, one brick." /
"`git push --force` ×31" / "Still standing."

## Physics: bake it, never run it live

Simulate in Python at 60 fps (restitution 0.32, friction 0.62, spin damping 0.5, side
bounce 0.4) and write each piece's per-frame (x, y, angle) into the composition. Debris
must land on what's still standing, not through it. Baking makes every render identical
and gives the sound an exact event list. Sound recipes: [sound.md](../sound.md#bricks).

## Pitfalls

- When everything has landed, the counter shows the exact total, not bricks × N.
- A brick too many makes the wall unreadable: pick N so the wall ends 6–10 courses high.
