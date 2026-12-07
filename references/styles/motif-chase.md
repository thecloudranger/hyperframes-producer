# Motif chase

**A single dot goes looking for the answer through the machine and ends as the full stop
of the product's name.**

**Use it for** a teaser for a tool that reads or gathers something local (logs, history,
repos, config), when you want curiosity before you show the product. About 20 s, no voice
or one spoken line.

## Device and form

A question, the search, the answer. Each scene ends by turning its main object into the
next scene's opening object:

dot → stretches into a laser → the laser's line opens into a terminal window → the window
collapses to a line that becomes a pipe → the pipe fills a tank that scales 9× and floods
the next ground → folders collapse to specks that seed a particle swarm → the swarm blurs
into the flurry → the dot drops in as the full stop of the wordmark.

Scene lengths that worked: 3.0 / 2.4 / 2.6 / 2.0 / 4.2 / 2.2 / 5.0 s.

## First 2 seconds

- The question's words land out of reading order (3rd, 1st, 4th, 2nd), 0.09 s apart, each
  dropping from −140 px through an 8 px blur with a 1.25 vertical stretch
  (`back.out(2)`, 0.5 s). The question mark's hook draws on in 0.55 s.
- A design-tool selection box with corner handles and a live "W 610 · H 160" readout
  appears, and a cursor drags one word 7% bigger and turns it accent. The tool overlay
  says "this was made", which a plain caption can't.
- Meanwhile the dot falls and bounces three times (contacts at 1.05, 1.45, 1.75 s; peaks
  −150 then −60 px), squashing 1.4/0.62 on each contact with a shadow that scales with
  it. At 2.35 s it stretches into a laser and tears off to the right with a white flash.

## Techniques

- **Ripple grid:** each cell's delay is its distance from a corner × 0.07 s; it pops with
  `back.out(2.5)` then flips colour with a 14 px hop.
- **Flow dots:** accent dots glow down each pipe on a canvas layer driven by a `{t}`
  proxy tween, never `requestAnimationFrame`.
- **Swarm:** a few hundred seeded particles swirl in, settle on their target cells with a
  cubic in-out ease, then the cells fill solid.
- **Flood transition:** the last object (a tank, a bar) scales 9× in 0.3 s into the next
  scene's ground colour.

## Example scene (about 4 s): "02 · Pipes", chalk ground

| Time | On screen |
|---|---|
| 0.0 s | The navy line carried from the last scene becomes the first of five pipes; all draw on by dashoffset (0.7 s, stagger 0.06) |
| 0.1–0.5 s | Source labels slide in from −30 px: `~/.bash_history  41,200 commands`, `git  312 repos`… |
| 0.5–2.5 s | Accent dots flow down each pipe into a tank; its level rises (`scaleY`, 1.4 s, `power2.in`) |
| 3.7 s | The tank scales 9× in 0.3 s and floods into the next chapter's pink ground |

## Pitfalls

- Mark deliberately overlapping layers with `data-layout-allow-overlap` so the layout
  check doesn't flag them.
- The HUD's ink has to follow every flurry frame's colour.
