# Changelog

## v1.0.0 — 2025-05-28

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
