# hyperframes-producer

A Claude Code skill for faceless tech videos made with [HyperFrames](https://github.com/heygen-com/hyperframes):
launch films, dev-tool teasers, "your year in numbers" posts, system explainers. It sits
on top of the official HyperFrames skills and adds three things:

- **A style library.** Five looks that have shipped, written down with their numbers:
  motif chase, missing bars, dot-matrix receipt, brick wall and blueprint sheets, plus a
  shared house look (HUD, palette, type, grain, flurry, lockup).
- **Voice-first timing.** Generate the voiceover first (free local Kokoro by default;
  ElevenLabs, HeyGen or a local clone if you have them), record when each line starts, and
  cut the picture on the words.
- **Sound from code.** A music bed and effects generated from the same schedule as the
  picture, mastered to −16 LUFS.

Tested against HyperFrames 0.10.x.

## Made with it

| [builderwrapped](https://builderwrapped.com) | [zap](https://getzap.dev) | [Hallway Wire](https://hallwaywire.com) |
|---|---|---|
| ![builderwrapped launch: stat sheets cut on the voice](media/builderwrapped.gif) | ![zap launch: worktrees fill the disk, zap clears them](media/zap.gif) | ![Hallway Wire launch: a keynote's launches pile up](media/hallwaywire.gif) |
| Blueprint sheets, ElevenLabs voice, code-generated bed | Terminal and disk-bar story, kinetic type | Data chart into the real product UI |

## Install

```bash
npx skills add heygen-com/hyperframes          # the official skills this builds on
npx skills add thecloudranger/hyperframes-producer
```

Or clone it into `~/.claude/skills/hyperframes-producer`.

You need Node 22.19+, FFmpeg and Python 3. For the free voice, install Kokoro's package
once: `pip install kokoro-onnx soundfile`. `scripts/synth.py` also needs numpy (`uv run
--with numpy …` handles it). No paid account is needed for any of it.

## Use

Ask your agent for the video, for example: "make a 20-second teaser for my CLI in the
motif chase style" or "a 40-second narrated launch video from these numbers". The skill
walks through the one idea, three storylines to pick from, a spec, the voice, the build,
`check` and review, and a preview before anything renders.

## Voice

| Route | Needs |
|---|---|
| Kokoro (`scripts/vo.py`, the default) | Nothing paid: local, no key, 12 voices |
| ElevenLabs (`scripts/vo.py --engine elevenlabs`) | Your own `ELEVENLABS_API_KEY` in the shell. Lines are cached, so re-runs are free |
| HeyGen voice through `/media-use` | A free HyperFrames sign-in gives 3 minutes a month; more costs credits |
| Qwen3-TTS / Chatterbox | Apple Silicon or a patient CPU; clones a voice from a short clip |

Keys are read from the environment and never written into a project.

## What's inside

```
SKILL.md                     the workflow
references/styles/           the five styles and the house look
references/voice.md          routes, script rules, ElevenLabs settings
references/timing.md         segments.json, word timings, the root duration
references/sound.md          bed and effect recipes, mixing
references/scene-template.md layout, root, scene and caption templates
references/heygen.md         what HeyGen and HyperFrames offer now, and what it costs
references/local-tts.md      Qwen3-TTS and Chatterbox setup and quirks
references/whisper-guide.md  when a transcript mishears
scripts/vo.py                voiceover with line and word timings (Kokoro or ElevenLabs)
scripts/synth.py             music bed and effects from a JSON schedule
```

## Credits

The house look's motion grammar (one motif that transforms, a persistent HUD, a beat
grid, the flurry and bookend lockup) is inspired by
[Herk Edit Kit](https://github.com/nateherkai/herk-edit-kit) by Nate Herk (MIT). None of
its text or brand assets are copied here.

## License

MIT, see [LICENSE](LICENSE).
