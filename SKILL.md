---
name: hyperframes-producer
description: Use when making a narrated or music-driven tech video with HyperFrames (a product launch, a dev-tool teaser, a stats or "year in review" film, a system explainer) and you want a proven faceless house style, a voiceover (ElevenLabs, HeyGen or local TTS), code-generated sound, or scene timing driven by the voice.
---

# HyperFrames Producer

A production layer on top of `/hyperframes` for faceless tech videos: a library of styles
that have shipped, a voice-first timing pipeline, and sound generated from the same
schedule as the picture.

**Read `/hyperframes` first.** Its contract, story, spec, review and sound references
govern everything; this skill never overrides them. Media (voice, music, images) goes
through `/media-use`, commands through `/hyperframes-cli`, ready-made blocks through
`/hyperframes-registry`. Tested against HyperFrames 0.10.x (Node 22.19+, FFmpeg).

## What this adds

| Need | Where |
|---|---|
| A look that's been to production | [references/styles/](references/styles/README.md): five styles plus the shared house look |
| Voiceover routes and settings | [references/voice.md](references/voice.md), `scripts/vo.py`, [references/local-tts.md](references/local-tts.md) |
| Scene timing from the voice | [references/timing.md](references/timing.md) |
| Music bed and effects in code | [references/sound.md](references/sound.md), `scripts/synth.py` |
| Project layout, scene and caption templates | [references/scene-template.md](references/scene-template.md) |
| What HeyGen and HyperFrames offer now, and what it costs | [references/heygen.md](references/heygen.md) |
| Whisper quirks when a transcript mishears | [references/whisper-guide.md](references/whisper-guide.md) |

## Workflow

### 1. The one idea

Before any scene, write four lines:

```
Claim:   what the viewer believes after watching
Naive:   what they believe now
Reveal:  what corrects it (the number, the before/after, the demo)
Viewer:  one real person doing one real task
```

Collect the real numbers into `facts.json`. Every on-screen figure reads from it; nothing
is invented.

### 2. Three storylines, one stop

Follow `/hyperframes` → `references/story.md`. Propose three storylines that are three
different films. Offering each with a style from the library is a quick way to do that:

| Style | Device | Length | Voice |
|---|---|---|---|
| [Motif chase](references/styles/motif-chase.md) | a dot searches the machine, becomes the full stop | ~20 s | none or one line |
| [Missing bars](references/styles/missing-bars.md) | one chart with a gap, refilled | ~18 s | optional |
| [Dot-matrix receipt](references/styles/dot-matrix-receipt.md) | stats printed as a bill, then torn off | ~16 s | none; the printer is the sound |
| [Brick wall](references/styles/brick-wall.md) | work stacks into a wall, survives a wrecking ball | ~16 s | none |
| [Blueprint sheets](references/styles/blueprint-sheets.md) | stat posters cut on the narrator's words | 35–40 s | yes |

Stop once for the person to pick. Put everything else (length, aspect, voice route,
music, anything paid with its free alternative beside it) in a single line of
assumptions, not in separate questions. Skip the stop if they asked for no questions.

### 3. SPEC.md

Per `/hyperframes` → `references/spec.md`: every adjective as a number. Copy the chosen
style card's numbers in. The house look uses things upstream bans by default (HUD, grids,
crosshairs, grain, particles, a dark ground). Declare them in SPEC.md as the chosen look so
`check` warnings about them are deliberate.

### 4. Script and voice

Write one short spoken line per scene, following the rules in
[voice.md](references/voice.md): plain speech, rounded numbers, never a command read
aloud, no lists of three. Then pick a route:

- **Kokoro, the default and free:** `python3 scripts/vo.py script.json`. Local, no key,
  no account; needs `pip install kokoro-onnx soundfile` once (see voice.md).
- **ElevenLabs, optional:** `python3 scripts/vo.py script.json --engine elevenlabs
  --voice <id> --tempo 1.1`, with `ELEVENLABS_API_KEY` from the shell. Never write a key
  into the project.
- **HeyGen voice** through `/media-use`: word timings come back directly. Signed in, it
  bills credits unless you pass `--provider kokoro`.
- **Local cloning** (Qwen3-TTS, Chatterbox) when the voice must be yours and offline:
  [local-tts.md](references/local-tts.md).

Each route ends with `assets/segments.json` (line starts) and word timings. Draft on
Kokoro and swap the voice later: the re-time is one run.

### 5. Time it to the voice

[timing.md](references/timing.md): scenes start just before their line, cuts land just
before the word that names the next thing, and the root duration comes from `ffprobe`
plus the lockup hold. For a single recorded take, use the anchor fallback.

### 6. Build

- `npx hyperframes init <dir> --skip-skills`, or reuse the layout in
  [scene-template.md](references/scene-template.md).
- Search the registry before hand-building a code, chart, diagram or transition scene:
  `npx hyperframes catalog --query "code typing" --json`.
- When the product has a site, `npx hyperframes capture <url>` and show the real UI. Never
  draw a mockup of something that exists.
- For more than three scenes, write a generator that reads `facts.json` and
  `segments.json` and writes the compositions and `sound.json`. A new voice take then
  re-times the whole film in one run.
- Transitions have a cause on screen: one object turns into the next, a flood, a slam, a
  wipe. Use 3–5 kinds per film. Never a dip-to-black between every scene.

### 7. Sound

A bed plus effects only on visible actions: [sound.md](references/sound.md). Generate it
with `uv run --with numpy scripts/synth.py sound.json assets/sound.wav`, or take a
catalog track through `/media-use`. Duck the bed to about 0.14 under the voice. Measure
with `npx hyperframes audio <file> --json`.

### 8. Check, review, preview

```bash
npx hyperframes check --json          # fix every error, weigh every warning
npx hyperframes snapshot --review     # beats, seams, phone-size sheet → write REVIEW.md
npx hyperframes preview               # stop here until the person approves
```

Look at the snapshot frames yourself before saying anything works. Offer the HyperFrames
desktop app for hand edits.

### 9. Render

```bash
npx hyperframes render --quality looks -o draft.mp4      # iterate
npx hyperframes render --quality delivery -o final.mp4   # after approval
```

Check the delivered file: duration (`ffprobe`), loudness (`audio --json`), and a few
frames at the cuts.

## Rules that keep biting

| Rule | Why |
|---|---|
| No faces: no people, avatars, talking photos, and no eyes on mascots | The house style is faceless; HeyGen's avatar features are out |
| Every number comes from `facts.json` | A wrong stat in a launch video can't be fixed after posting |
| One motif, transformed, never decorating | It's what makes 20 seconds feel designed |
| Accelerate, then hold the lockup at least 2 s | The flurry earns the hold; the hold is what people screenshot |
| Light and dark flip at every cut | It reads as a cut on a phone at feed size |
| Everything seekable: `fromTo`, proxy tweens for canvas, seeded randomness, physics baked to keyframes | Renders must be identical, and Studio scrubs both ways |
| Keys only from the environment | The skill and its projects get shared |
| No phonetic respellings in scripts ("Kon-tin-you-ity") | TTS reads plain names fine, and respellings derail transcription |
| Split a mispronounced compound ("Cut over.") | A cheap fix for one word; captions still show "Cutover" |
| Keep files short enough to read in one pass | A tip, not a gate: split dense scenes into two hosts |
