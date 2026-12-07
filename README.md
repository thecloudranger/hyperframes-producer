<p align="center">
  <img alt="hyperframes producer: styles that shipped, timing cut on the voice, sound made in code" src=".github/assets/banner.png" width="900">
</p>

<h3 align="center">Faceless tech videos, made by your coding agent.</h3>

<p align="center">A Claude Code skill on top of <a href="https://github.com/heygen-com/hyperframes">HyperFrames</a> for launch films, dev-tool teasers,<br>"your year in numbers" posts and system explainers. Free and local by default.</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#made-with-it">Made with it</a> ·
  <a href="#the-styles">The styles</a> ·
  <a href="#voice">Voice</a> ·
  <a href="SKILL.md">SKILL.md</a>
</p>

<p align="center">
  <a href="https://github.com/thecloudranger/hyperframes-producer/releases/latest"><img alt="Release" src="https://img.shields.io/github/v/release/thecloudranger/hyperframes-producer?color=FF5B14&labelColor=0C1838"></a>
  <a href="https://github.com/heygen-com/hyperframes"><img alt="HyperFrames 0.10.x" src="https://img.shields.io/badge/HyperFrames-0.10.x-1D3FA8?labelColor=0C1838"></a>
  <a href="#voice"><img alt="Voice: free by default" src="https://img.shields.io/badge/voice-free_by_default-2E7D5B?labelColor=0C1838"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-FF5B14?labelColor=0C1838"></a>
  <a href="https://github.com/thecloudranger/hyperframes-producer/stargazers"><img alt="Stars" src="https://img.shields.io/github/stars/thecloudranger/hyperframes-producer?style=flat&color=FF5B14&labelColor=0C1838"></a>
</p>

## Made with it

| [builderwrapped](https://builderwrapped.com) | [zap](https://getzap.dev) | [Hallway Wire](https://hallwaywire.com) |
|:---:|:---:|:---:|
| ![builderwrapped launch: stat sheets cut on the voice](media/builderwrapped.gif) | ![zap launch: worktrees fill the disk, zap clears them](media/zap.gif) | ![Hallway Wire launch: a keynote's launches pile up](media/hallwaywire.gif) |
| Blueprint sheets, voiceover, code-made bed | Terminal and disk-bar story, kinetic type | A data chart into the real product UI |

## Quick start

```bash
npx skills add heygen-com/hyperframes                 # the official skills this builds on
npx skills add thecloudranger/hyperframes-producer
pip install kokoro-onnx soundfile                     # once, for the free local voice
```

Then ask your agent:

> Make a 40-second narrated launch video for my CLI from these numbers, in the blueprint sheets style.

It works out the one idea, offers three storylines to pick from, writes a spec, makes the
voice, builds the scenes, runs `check` and a review, and stops at a preview before anything
renders. You need Node 22.19+, FFmpeg and Python 3. No paid account is needed.

## What it adds

- **A style library.** Five looks that have shipped, written down with their timings,
  palettes and pitfalls, plus a shared house look.
- **Voice-first timing.** The voice is generated first; each line's start time sets the
  cuts, and captions use the script's spelling at the voice's timing.
- **Sound from code.** A music bed and effects generated from the same schedule as the
  picture, mastered to −16 LUFS. No stock tracks or licences.
- **Current HyperFrames.** Templates and commands checked against 0.10.x, with a plain list
  of which HeyGen features are free, which cost credits, and which don't fit faceless work.

## The styles

| Style | The idea | Length | Voice |
|---|---|:---:|:---:|
| [Blueprint sheets](references/styles/blueprint-sheets.md) | Stat posters on drawing-sheet paper, one big number each, cut on the narrator's words | 35–40 s | yes |
| [Motif chase](references/styles/motif-chase.md) | A dot goes looking through the machine and lands as the full stop of the name | ~20 s | optional |
| [Missing bars](references/styles/missing-bars.md) | One chart with a gap; the tool brings the lost months back, hatched as inferred | ~18 s | optional |
| [Dot-matrix receipt](references/styles/dot-matrix-receipt.md) | Your stats printed as an itemised bill, every dot clicking, then torn off | ~16 s | no |
| [Brick wall](references/styles/brick-wall.md) | Work stacks into a wall, a wrecking ball swings through, the stamp says it held | ~16 s | no |

All of them share the [house look](references/styles/house-look.md): a navy ground, one
accent held back for the payoff, a corner HUD, grain, a fast flurry and a held lockup.

## Voice

| Route | Cost | Word timings |
|---|---|---|
| **Kokoro** (`scripts/vo.py`, the default) | Free, local, 12 voices | from local `transcribe` |
| **ElevenLabs** (`scripts/vo.py --engine elevenlabs`) | Your own `ELEVENLABS_API_KEY` | returned with the audio |
| **HeyGen** via `/media-use` | 3 free minutes a month signed in, then credits | returned with the audio |
| **Qwen3-TTS / Chatterbox** | Free, local, clones a voice from a short clip | from local `transcribe` |

```bash
python3 scripts/vo.py script.json                                        # free
python3 scripts/vo.py script.json --engine elevenlabs --voice <id> --tempo 1.1
```

Both engines write the same `segments.json` and `words.json`, so you can draft for free and
swap the voice later with one run. Keys come from your shell and never go into a project.

## What's inside

```
SKILL.md                     the workflow your agent follows
references/styles/           the five styles and the house look
references/voice.md          routes, script rules, settings
references/timing.md         line and word timings, the root duration
references/sound.md          bed and effect recipes, mixing
references/scene-template.md project layout, scene and caption templates
references/heygen.md         what HeyGen and HyperFrames offer, and what it costs
references/local-tts.md      Qwen3-TTS and Chatterbox setup and quirks
references/whisper-guide.md  when a transcript mishears
scripts/vo.py                voiceover with line and word timings
scripts/synth.py             music bed and effects from a JSON schedule
```

## Credits

The house look's motion grammar (one transforming motif, a persistent HUD, a beat grid, the
flurry and the bookend lockup) is inspired by
[Herk Edit Kit](https://github.com/nateherkai/herk-edit-kit) by Nate Herk (MIT). None of its
text or brand assets are copied here.

## License

MIT, see [LICENSE](LICENSE).
