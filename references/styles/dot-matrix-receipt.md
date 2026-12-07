# Dot-matrix receipt

**Your stats printed as an itemised bill on green-bar tractor paper. The head moves both
ways, every dot clicks, and the receipt tears off at the end.**

**Use it for** "your usage, itemised" posts, cost reports, a year in review. A tactile
one-take of about 16 s; the sound sells it, so don't ship it silent.

## Look

- Desk: navy with a 40 px chalk grid at 6% alpha.
- Paper: 780 px wide, `#F6F4EC`, with `#DCEBD6` bars alternating every 50 px line;
  46 px sprocket margins with navy holes every 34 px and dashed `#C9C4B4` perforations;
  a soft drop shadow.
- **Text is a hand-built 5×7 dot font**, 28 columns a line, 6-dot pitch per character.
  Each dot is a zero-length stroke with round caps, 4.3 px (5.0 in double width), ink
  `#232A4A`. Totals print in double width. A web font breaks the illusion.
- Printer: chalk body, `#C9D3EA` slots, 5 px navy outlines, an "ON LINE" LED that turns
  accent, a model plate in the display face. The head is a chalk block on a navy rail.
- The tear: the receipt's clip-path ends in a zigzag (26 px teeth, 12 px deep).

## Beat sheet

| Time | Move |
|---|---|
| 0.15 s | Power on, LED lights |
| 0.3–0.8 s | Head homes |
| from 1.0 s | Lines print: each takes 0.10 + 0.0105 s × characters, then a 0.09 s line feed. Odd lines print right to left. Each line is revealed by a linear clip-path synced to the head's x. The paper advances 50 px in 0.08 s (`power2.inOut`) and the head bobs 2 px |
| last line + 0.35 s | Tear: the receipt jerks up 24 px and tilts −1.5° (0.12 s); the printer drops 420 px out of frame (0.6 s, `power3.in`); the receipt rises and scales to 0.8 at centre (1.0 s, `power3.inOut`); an accent glow fades up |
| tear + 1.3 s | Tagline fades in; hold about 3.5 s |

## Sound: generated from the same schedule as the picture

For every column the head prints, count its dots and place one click, so each click lands
on a dot. Recipes are in [sound.md](../sound.md#receipt-printer): dot click, motor whirr
per line, head-reversal thunk, paper feed, power-on, tear. Master with a compressor and
loudnorm: sparse clicks are otherwise too quiet.

## Example scene (about 4 s): a deploy tool's bill

| Time | Prints |
|---|---|
| 0–1 s | Power on, head homes |
| 1.0–1.5 s | `**** DEPLOYCTL 2026 ****` left to right |
| 1.6–2.0 s | `DEPLOYS ........ 1,204` right to left |
| 2.1–2.5 s | `ROLLBACKS .......... 37` |
| 2.6–3.4 s | `CLOUD COST ...... $0` in double width |
| 3.8 s | Feed and tear |

## Pitfalls

- Picture and sound must come from one schedule, or the clicks drift off the dots.
- Keep lines to 28 characters; wrap long labels into two lines rather than shrinking.
