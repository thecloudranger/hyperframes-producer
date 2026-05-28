# hyperframes-producer

![demo](demo.gif)

A Claude Code skill for end-to-end video production with [HyperFrames](https://hyperframes.dev) and local TTS, from concept to rendered MP4.

```
concept > storyboard > TTS voiceover > transcription > scene calibration
> caption overlay > HTML animation > render
```

One config file controls the entire pipeline. Switch TTS models, voices, and reference audio without touching Python.

---

## What It Does

- **Concept analysis** extracts the core claim, naive model, and reveal before any production work
- **Storyboard** builds a scene table with timing, energy arc, and transition plan
- **Approval gate** presents the scene plan and TTS model choice before generating anything
- **Config-driven TTS** via `vo_config.json` controls backend, voice, reference audio, pace, and silence gaps
- **Multi-backend support**: Qwen3-TTS MLX, Chatterbox MLX (fp16/6bit/turbo), PyTorch Chatterbox, Kokoro
- **Voice cloning** via reference audio for Chatterbox (audio only) and Qwen3-TTS (audio + transcript)
- **Scene calibration** uses anchor phrase detection in the Whisper transcript to produce `data-start`/`data-duration` values
- **Caption overlay** builds phrase-grouped captions from Whisper word timestamps, inlined as JS (no fetch())
- **Sub-composition architecture** keeps root under 100 lines and each scene under 320

---

## Installation

### Claude Code

```bash
git clone https://github.com/thecloudranger/hyperframes-producer \
  ~/.claude/skills/hyperframes-producer
```

The skill loads automatically as `hyperframes-producer` in Claude Code.

### Claude Projects

Upload `SKILL.md` as a project file. Reference it in your system prompt or ask Claude to read it.

### Manual

Copy `SKILL.md` into your Claude system prompt or custom instructions.

---

## Dependencies

### HyperFrames

```bash
npm install -g hyperframes
```

### TTS backends (install what you need)

```bash
# Qwen3-TTS + Chatterbox via MLX (macOS Apple Silicon)
pip install mlx mlx-audio soundfile numpy

# Chatterbox via PyTorch (any platform)
pip install chatterbox-tts torchaudio soundfile

# Transcription (required for scene calibration and captions)
brew install whisper-cpp        # macOS
# apt-get install whisper-cpp   # Linux

# Kokoro preset voices (no cloning, any platform)
pip install kokoro-onnx soundfile
```

---

## Quick Start

Open a project folder and say:

```
Create a HyperFrames explainer video for [your topic]
```

Claude runs the full production pipeline and asks for approval before generating audio or writing HTML.

To specify a backend upfront:

```
Create a HyperFrames explainer video for [topic].
Use Qwen3-TTS with Ryan voice, energetic delivery.
```

---

## vo_config.json

The pipeline creates this file in your project directory. Edit it to switch backends without touching code:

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

Full field reference: [`references/vo-config.md`](references/vo-config.md)

---

## TTS Backends

| Backend | Platform | Generation (200 words) | Quality |
|---|---|---|---|
| Qwen3-TTS 1.7B MLX | macOS arm64 | ~3 min | ★★★★★ |
| Chatterbox fp16 MLX | macOS arm64 | ~8 min | ★★★★ |
| Chatterbox PyTorch CPU | Any | ~10-15 min | ★★★★★ |
| Kokoro preset | Any | <1 min | ★★★ |

Setup, model sizes, and voice cloning details: [`references/tts-backends.md`](references/tts-backends.md)

---

## References

- [`references/tts-backends.md`](references/tts-backends.md) - backend setup, model sizes, voice cloning, performance
- [`references/whisper-guide.md`](references/whisper-guide.md) - Whisper quirk patterns, anchor phrase design, NOT FOUND investigation
- [`references/vo-config.md`](references/vo-config.md) - full `vo_config.json` field reference

---

## Related Skills

- [`hyperframes`](https://github.com/hyperframes/skills) - composition authoring rules, GSAP patterns, data attributes
- [`hyperframes-media`](https://github.com/hyperframes/skills) - TTS, transcription, background removal CLI commands
- [`hyperframes-cli`](https://github.com/hyperframes/skills) - lint, preview, render commands

---

## License

MIT - see [LICENSE](LICENSE)
