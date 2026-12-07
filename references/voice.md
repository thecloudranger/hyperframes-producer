# Voice

Pick a route, write the script for the ear, generate it first, and let it set the clock.

## Routes

| Route | Quality | Word timings | Cost | Use when |
|---|---|---|---|---|
| **Kokoro** (`scripts/vo.py`, the default) | Good for drafts and plain narration | Yes, via local `transcribe` | Free, local, 12 voices; needs `pip install kokoro-onnx soundfile` once | Always works, no key or account |
| **ElevenLabs** (`scripts/vo.py --engine elevenlabs`) | Best for a launch | Yes, `/with-timestamps` | Your own plan; reads `ELEVENLABS_API_KEY` | The film ships publicly and you have a key |
| **HeyGen voice** via `/media-use` (`media-use resolve --type voice`) | Good | Yes, returned directly | 3 free minutes a month signed in (`npx hyperframes auth login`), then credits; cloning needs a plan | You already use HeyGen |
| **Qwen3-TTS / Chatterbox** (MLX or PyTorch) | Good, clonable | Transcribe after | Free, local, heavy | You need your own voice cloned offline ([local-tts.md](local-tts.md)) |

Nothing here needs a paid account. `scripts/vo.py` uses Kokoro unless you pass
`--engine elevenlabs`, and both engines write the same `segments.json` and `words.json`,
so you can draft free, lock the picture, then swap the voice and re-time with one run.

**Never put a key in the project.** Scripts read keys from the environment.

**Signed in to HyperFrames, `media-use resolve --type voice` uses paid HeyGen speech by
default.** Pass `--provider kokoro` (or `--local-only`) to keep it free.

### Kokoro setup (once)

`npx hyperframes tts` runs Kokoro-82M locally but needs its Python package:

```bash
pip install kokoro-onnx soundfile
# or keep it in a venv and point HyperFrames at it:
uv venv ~/.venvs/kokoro && uv pip install --python ~/.venvs/kokoro/bin/python kokoro-onnx soundfile
export HYPERFRAMES_PYTHON=~/.venvs/kokoro/bin/python
```

The first run downloads the model; after that it works offline. Voices: `npx hyperframes
tts --list` (`am_michael`, `am_adam`, `bm_george`, `af_heart` and more, plus Spanish,
French, Hindi, Italian, Japanese, Portuguese and Chinese).

## Writing for the ear

These come from a launch voiceover that went through many rejected takes:

- **Plain spoken English.** Write how you'd say it to a colleague. Read it aloud.
- **Round the numbers.** "Seven thousand prompts", not "7,671". The screen shows the
  exact figure.
- **Never read commands aloud.** "Dangerous commands", not "rm dash r f". The screen
  shows the command.
- **No lists of three.** "It's free, it's open source, and it runs locally" sounds like a
  rally speech. Say one thing.
- **No stock openers.** A question with a newsreader lift ("Ever wonder what you
  actually built?") sounds like stock AI. A plain question you'd really ask is fine.
- **One short line per scene.** If a line needs a comma, it may be two scenes.
- Spell the product name the way it's said ("builder wrapped"), and let the captions
  write it properly.

## ElevenLabs settings that worked (optional upgrade)

- Newest model (`eleven_v4` at the time of writing). The previous generation sounded
  dated next to it.
- Audition 3–4 voices on the **same lines** before committing; pick the one that sounds
  least like it's acting.
- Stability 0.5, similarity 0.75, style 0, speaker boost on, a fixed seed per take.
- Speed it up afterwards with ffmpeg `atempo` (1.05–1.12, pitch kept), not with the
  model's speed setting, which barely moves on v4. Divide the word timings by the same
  factor (the script does both).
- Cache each take by a hash of voice, model, settings and text, so re-runs cost nothing
  and you can re-take single lines.

```bash
python3 scripts/vo.py script.json                              # Kokoro, free
python3 scripts/vo.py script.json --voice bm_george --speed 1.1

export ELEVENLABS_API_KEY=...            # from your own shell or a password manager
python3 scripts/vo.py script.json --engine elevenlabs --voice <voice_id> --tempo 1.1
python3 scripts/vo.py script.json --engine elevenlabs --voice <voice_id> --retake l3 l5
```

`script.json` is a list of `{"id": "l1", "text": "..."}`. Output: `assets/vo/l1.wav`…,
`assets/vo/voiceover.wav` (all lines with gaps), `assets/segments.json`,
`assets/words.json`.

## In the composition

One `<audio>` per line (or the joined file), each with an `id`, `data-start`,
`data-duration` and `data-volume="1"`. The music bed sits at about 0.14 under the voice
and comes up between lines; see [sound.md](sound.md).
