# Voice

Pick a route, write the script for the ear, generate it first, and let it set the clock.

## Routes

| Route | Quality | Word timings | Cost | Use when |
|---|---|---|---|---|
| **ElevenLabs** (`scripts/el_vo.py`) | Best for a launch | Yes, `/with-timestamps` | Your own plan; reads `ELEVENLABS_API_KEY` | The film ships publicly |
| **HeyGen voice** via `/media-use` (`media-use resolve --type voice`) | Good | Yes, returned directly | 3 free minutes a month signed in (`npx hyperframes auth login`), then credits; cloning needs a plan | You already use HeyGen, or want timings without a transcription pass |
| **Kokoro** via `npx hyperframes tts` | Fine for drafts | Transcribe after | Free, local, 12 voices, `--speed` | Drafts, timing passes, no key |
| **Qwen3-TTS / Chatterbox** (MLX or PyTorch) | Good, clonable | Transcribe after | Free, local, heavy | You need your own voice cloned offline ([local-tts.md](local-tts.md)) |

**Never put a key in the project.** Scripts read keys from the environment. Without
`ELEVENLABS_API_KEY`, fall back to Kokoro and say so: the timing work carries over when
the final voice is generated.

Draft with Kokoro, lock the picture, then generate the final voice and re-time: the
generator reads `segments.json`, so the re-time is one command.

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

## ElevenLabs settings that worked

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
export ELEVENLABS_API_KEY=...            # from your own shell or a password manager
python3 scripts/el_vo.py script.json --voice <voice_id> --tempo 1.1
python3 scripts/el_vo.py script.json --voice <voice_id> --retake l3 l5
```

`script.json` is a list of `{"id": "l1", "text": "..."}`. Output: `assets/vo/l1.wav`…,
`assets/vo/voiceover.wav` (all lines with gaps), `assets/segments.json`,
`assets/words.json`.

## In the composition

One `<audio>` per line (or the joined file), each with an `id`, `data-start`,
`data-duration` and `data-volume="1"`. The music bed sits at about 0.14 under the voice
and comes up between lines; see [sound.md](sound.md).
