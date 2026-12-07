# Sound

A film over about 15 seconds that tells something gets a music bed and sound on its
visible actions, unless the person asked for silence. Upstream's rules are in
`/hyperframes` → `references/sound.md`; this file adds the code-generated route the style
library uses.

## Three routes for the bed

| Route | How | Cost |
|---|---|---|
| **Generated in code** | `scripts/synth.py` with a `bed` block: kick, hat, clap, bass plucks, pads, Am–F–C–G at a fixed tempo | Free, no licences, deterministic |
| **Catalog track** | `/media-use` → `media-use resolve --type bgm` (10k+ tracks) | Free when signed in (`npx hyperframes auth login`) |
| **Generated track** | `/media-use` music generation, or local MusicGen | A few cents in credits, or free locally |

The code bed is plain on purpose: it sits under a voice without fighting it. For a film
with no voice, a catalog track with a real arrangement usually lands better.

## Effects only on visible actions

Clicks on keys and buttons, a blip per row that appears, a whoosh on each scene cut, a
pop on a landing, a stamp on a stamp. Nothing for things the eye can't see. Write the
events from the scene generator, so sound and picture share one schedule; a hit reads
best one frame after its picture.

```json
{"duration": 38.0,
 "bed": {"bpm": 128, "intro_beats": 4, "lockup": 34.5, "hits": [31.2, 32.1, 33.0]},
 "events": [{"t": 4.62, "sfx": "click"}, {"t": 5.30, "sfx": "blip", "n": 0},
            {"t": 7.10, "sfx": "whoosh"}]}
```

`uv run --with numpy scripts/synth.py sound.json assets/sound.wav` masters to −16 LUFS,
true peak −1.5 dB.

## Recipes

What each effect is, so you can tune it or rebuild it elsewhere.

| Sound | Recipe |
|---|---|
| kick | sine sweeping 135 → 45 Hz (45 + 90·e^(−30t)), amplitude e^(−9t), 0.35 s |
| hat | white noise through a first difference (crude high-pass), decay 60/s, 60 ms |
| clap | three noise bursts at 0, 12 and 24 ms, each decaying 80/s, overall 14/s |
| pluck | sine plus 0.35 × its octave, decay 7/s, 0.25 s, an octave below the bar's root |
| pad | one sine per note plus a 0.3 partial detuned ×1.003, 0.4 s attack, 0.6 s release |
| click | noise decaying 400/s plus a 1.5–2.6 kHz sine decaying 300/s, 20 ms |
| blip | sine, decay 40/s, 90 ms, rising two semitones per row from E5 |
| whoosh | noise through a one-pole low-pass that opens over 0.28 s, sine-windowed, peaking just before the cut |
| stamp | 70 Hz thud 0.18 s plus an 80 ms noise click |
| impact | 55 Hz thud 0.5 s plus a 0.9 s noise burst |

### Receipt printer

| Sound | Recipe |
|---|---|
| dot | sine at 2,300 ± 200 Hz plus noise, decay τ ≈ 14 samples (about 2 ms); louder with more dots in the column. One per printed column |
| motor | 120 Hz square plus noise, sine-windowed, under each line |
| head reversal | 110 Hz thunk, 50 ms |
| paper feed | 260 Hz whirr, 70 ms |
| power-on | 70 Hz thunk 0.12 s, a 140 Hz whirr 0.45 s, a 95 Hz thunk |
| tear | smoothed noise 0.45 s with a (1−u)^1.5 envelope and random ×3 crackles, plus a 60 Hz thunk |

### Bricks

| Sound | Recipe |
|---|---|
| landing | 150–240 Hz thunk with grit noise, 60 ms; at least 18 ms between landings |
| swing | noise through a low-pass that opens over the swing, louder as u² |
| debris | a 180–320 Hz thud for each bounce faster than 160 px/s, scaled by speed |

## Mixing

- Voice at volume 1. The bed at about 0.14 under the voice and 0.3–0.4 between lines (or
  one bed at 0.4 when the voice is sparse).
- Effects at 0.6–0.9; the whoosh under the cut, never over a word.
- Check the result with `npx hyperframes audio assets/<file> --json` and fix levels with
  `npx hyperframes normalize-audio`. Say the mix was measured, not heard.
