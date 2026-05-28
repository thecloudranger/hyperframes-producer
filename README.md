# hyperframes-producer

A Claude Code skill for end-to-end video production with [HyperFrames](https://hyperframes.dev) and local TTS — from concept to rendered MP4.

Covers the full pipeline:

```
concept → storyboard → TTS voiceover → transcription → scene calibration
→ caption overlay → HTML animation → render
```

Supports multiple TTS backends with a single config file — switch models, voices, and reference audio without editing code.

---

## What It Does

- **Concept analysis** — extracts the core claim, naive model, and reveal before any production work
- **Storyboard** — scene table with timing, energy arc, and transition plan
- **Approval gate** — presents scene plan + TTS model choice before generating anything
- **Config-driven TTS** — `vo_config.json` controls backend, voice, reference audio, pace, and silence gaps
- **Multi-backend support** — Qwen3-TTS MLX, Chatterbox MLX (fp16/6bit/turbo), PyTorch Chatterbox, Kokoro
- **Voice cloning** — reference audio support for Chatterbox (audio only) and Qwen3-TTS (audio + transcript)
- **Scene calibration** — anchor phrase detection in Whisper transcript → automatic `data-start`/`data-duration` values
- **Caption overlay** — phrase-grouped captions from Whisper word timestamps, inlined as JS (no fetch())
- **Sub-composition architecture** — root < 100 lines, each scene < 320 lines

---

## Installation

### Claude Code (recommended)

```bash
# Clone into your Claude skills directory
git clone https://github.com/YOUR_USERNAME/hyperframes-producer \
  ~/.claude/skills/hyperframes-producer
```

The skill is automatically available as `hyperframes-producer` in Claude Code.

### Claude Projects

Upload `SKILL.md` to your Claude Project as a project file. Reference it in your system prompt or ask Claude to read it.

### Manual

Copy `SKILL.md` content into your Claude system prompt or custom instructions.

---

## Dependencies

### HyperFrames

```bash
npm install -g hyperframes
```

### TTS backends (install only what you need)

```bash
# Qwen3-TTS + Chatterbox via MLX (macOS Apple Silicon)
pip install mlx mlx-audio soundfile numpy

# Chatterbox via PyTorch (any platform)
pip install chatterbox-tts torchaudio soundfile

# Transcription (required for scene calibration + captions)
brew install whisper-cpp        # macOS
# or: apt-get install whisper-cpp  (Linux)

# Kokoro preset voices (no cloning, any platform)
pip install kokoro-onnx soundfile
```

---

## Quick Start

Once the skill is installed, open a project folder and say:

```
Create a HyperFrames explainer video for [your topic]
```

Claude will run through the full production pipeline, asking for approval before generating audio or writing any HTML.

To use a specific TTS backend from the start:

```
Create a HyperFrames explainer video for [topic].
Use Qwen3-TTS with Ryan voice, energetic delivery.
```

---

## vo_config.json

The pipeline generates this file in your project directory. Edit it to switch backends without touching Python:

```json
{
  "backend": "mlx-qwen3",
  "ref_audio": null,
  "ref_text": null,
  "silence_ms": 600,
  "qwen_model": "mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-bf16",
  "qwen_voice": "Ryan",
  "qwen_instruct": "Confident, fast-paced, energetic delivery.",
  "mlx_model": "mlx-community/chatterbox-fp16",
  "kokoro_voice": "am_michael",
  "exaggeration": 0.4,
  "temperature": 0.8,
  "device": "cpu"
}
```

See [`references/vo-config.md`](references/vo-config.md) for the full field reference.

---

## TTS Backend Comparison

| Backend | Platform | Generation (200 words) | Quality |
|---|---|---|---|
| Qwen3-TTS 1.7B MLX | macOS arm64 | ~3 min | ★★★★★ |
| Chatterbox fp16 MLX | macOS arm64 | ~8 min | ★★★★ |
| Chatterbox PyTorch CPU | Any | ~10–15 min | ★★★★★ |
| Kokoro preset | Any | <1 min | ★★★ |

See [`references/tts-backends.md`](references/tts-backends.md) for setup, model sizes, and voice cloning details.

---

## References

- [`references/tts-backends.md`](references/tts-backends.md) — backend setup, model sizes, voice cloning, performance
- [`references/whisper-guide.md`](references/whisper-guide.md) — Whisper quirk patterns, anchor phrase design, NOT FOUND investigation
- [`references/vo-config.md`](references/vo-config.md) — full `vo_config.json` field reference

---

## Related Skills

- [`hyperframes`](https://github.com/hyperframes/skills) — composition authoring rules, GSAP patterns, data attributes
- [`hyperframes-media`](https://github.com/hyperframes/skills) — TTS, transcription, background removal CLI commands
- [`hyperframes-cli`](https://github.com/hyperframes/skills) — lint, preview, render commands

---

## License

MIT — see [LICENSE](LICENSE)
