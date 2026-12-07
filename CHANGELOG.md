# Changelog

## v2.1.0 — 2026-12-07

### Changed
- `scripts/el_vo.py` is now `scripts/vo.py`, with `--engine kokoro` (the default, free and
  local) or `--engine elevenlabs`. Both write the same `segments.json` and `words.json`;
  Kokoro's word timings come from local `transcribe`, respelled to match the script.
- Docs say plainly that no paid account is needed, show the one-time Kokoro setup, and
  warn that signed-in `media-use` voice bills HeyGen credits unless you pass
  `--provider kokoro`.

## v2.0.0 — 2026-12-07

Rebuilt as a layer on the official HyperFrames skills (0.10.x).

### Added
- Style library: motif chase, missing bars, dot-matrix receipt, brick wall, blueprint
  sheets, and the shared house look.
- `scripts/el_vo.py`: ElevenLabs voiceover with word timings and per-line caching; the key
  comes from the environment.
- `scripts/synth.py`: music bed and effects generated from a JSON schedule.
- Voice-first timing: `assets/segments.json` from the generator replaces transcript
  anchors (anchors stay as a fallback for single recordings).
- References for voice, timing, sound, scene templates, and current HeyGen and
  HyperFrames features with their costs.

### Changed
- Workflow follows upstream: three storylines and one stop, SPEC.md, `check --json`,
  `snapshot --review` and REVIEW.md, preview before render.
- Scene template uses `#root`, matching ids, `fromTo`, exits, and no per-scene CDN
  scripts. Media lives in `assets/`; captions are one captions-track host with timed
  groups.
- Renders use `--quality looks` to iterate and `delivery` to ship.
- Transcription: `small.en` for English (the default), Parakeet when installed; the
  transcript is at `assets/transcript.json`; the root duration comes from the audio file.
- Local TTS detail moved to `references/local-tts.md`. Kokoro has 12 bundled voices.

### Removed
- Dip-to-black between every scene, the `hyperframes-media` skill reference, and the
  320-line hard limit (now a tip).

## v1.0.0 — 2026-05-28

Initial release.

### TTS backends
- Qwen3-TTS 1.7B CustomVoice via MLX (recommended on Apple Silicon)
- Qwen3-TTS 0.6B Base via MLX (lightweight fallback)
- Chatterbox fp16 + 6-bit via MLX (voice cloning, `exaggeration` param)
- Chatterbox Turbo via MLX (fastest, no `exaggeration`)
- Chatterbox PyTorch CPU (best quality, any platform)
- Kokoro via `npx hyperframes tts` (preset voices, no cloning)

### Pipeline
- `vo_config.json` config-driven dispatch — switch backends without editing Python
- Per-paragraph generation with configurable `silence_ms` gaps
- Voice cloning: Chatterbox (ref audio only), Qwen3 (ref audio + transcript)
- `recalibrate.py` anchor phrase pattern for scene boundary detection
- Inlined `__captions` JS array — no fetch(), works in render sandbox
- Approach A: Whisper word timestamps for clean plain-English scripts

### Known patterns documented
- MPS crash on Apple Silicon with diffusion models → always use `device: "cpu"`
- Phonetic respellings cause Whisper hallucination → write plain English
- Compound word mispronunciation fix → split into two words in voiceover.txt
- Anchor drift across voice/model changes → re-verify after every swap
- fetch() returns 404 in HyperFrames render sandbox → inline all caption data
- `repeat: -1` hangs render at 5% → calculate finite repeat count
- `render` takes directory path, not file path
- Valid quality flags: `draft` | `standard` | `high` (not `medium`)
