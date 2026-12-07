# vo_config.json Field Reference

All TTS pipeline settings in one file. Edit this — never edit `generate_vo.py` — to switch backends, voices, and generation parameters.

---

## Full Schema

```json
{
  "backend":       "mlx-qwen3",
  "device":        "cpu",
  "ref_audio":     null,
  "ref_text":      null,
  "exaggeration":  0.4,
  "temperature":   0.8,
  "silence_ms":    600,
  "qwen_model":    "mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-bf16",
  "qwen_voice":    "Ryan",
  "qwen_instruct": "Confident, fast-paced, energetic delivery.",
  "mlx_model":     "mlx-community/chatterbox-fp16",
  "kokoro_voice":  "am_michael"
}
```

---

## Field Definitions

### `backend`

**Type:** string  
**Valid values:** `mlx-qwen3` | `mlx-fp16` | `mlx-6bit` | `mlx-turbo` | `pytorch` | `kokoro`

Selects the entire TTS engine. Changing this one field switches all generation logic.

| Value | Engine | Platform |
|---|---|---|
| `mlx-qwen3` | Qwen3-TTS via mlx-audio | macOS arm64 |
| `mlx-fp16` | Chatterbox fp16 via mlx-audio | macOS arm64 |
| `mlx-6bit` | Chatterbox 6-bit via mlx-audio | macOS arm64 |
| `mlx-turbo` | Chatterbox Turbo via mlx-audio | macOS arm64 |
| `pytorch` | Chatterbox via PyTorch CPU | Any |
| `kokoro` | Kokoro via npx hyperframes tts | Any |

---

### `device`

**Type:** string  
**Valid values:** `"cpu"`  
**Default:** `"cpu"`

PyTorch backend only. Always `"cpu"`. Never `"mps"` — PyTorch + MPS with diffusion models causes memory exhaustion on Apple Silicon (kernel panic). MLX backends ignore this field.

---

### `ref_audio`

**Type:** string or null  
**Example:** `"speaker.mp3"`  
**Default:** `null`

Path to reference audio file for voice cloning, relative to the project directory. Accepts `.mp3`, `.wav`, `.m4a`. 10–30 seconds of clean single-speaker speech works best.

- **Chatterbox (all variants):** only `ref_audio` needed — voice profile extracted from waveform
- **Qwen3-TTS:** requires BOTH `ref_audio` AND `ref_text` for clone mode. Without `ref_text`, falls back to preset voice silently.
- **Kokoro:** ignored — no cloning support

When `null`: uses the model's default voice.

---

### `ref_text`

**Type:** string or null  
**Example:** `"This is exactly what I said in the reference clip."`  
**Default:** `null`

**Qwen3-TTS only.** Exact transcript of what is spoken in `ref_audio`. Qwen3 uses this for phoneme alignment to extract the voice profile. Must match the audio precisely.

Set both `ref_audio` and `ref_text` to enable Qwen3 clone mode. Setting only `ref_audio` without `ref_text` silently falls back to preset voice.

---

### `exaggeration`

**Type:** float, 0.0–1.0  
**Default:** `0.4`

**Chatterbox base models only** (fp16, 6-bit, PyTorch). Controls emotional expressiveness.

| Range | Character |
|---|---|
| 0.0–0.2 | Flat, robotic |
| 0.3–0.4 | Dry tech narrator |
| 0.5–0.7 | Expressive, energetic |
| 0.8–1.0 | Theatrical — often too much for technical content |

**Ignored by:** Chatterbox Turbo (silently), Qwen3-TTS, Kokoro.

---

### `temperature`

**Type:** float, 0.5–1.0  
**Default:** `0.8`

Controls generation randomness. Lower = more consistent but slightly robotic. Higher = more natural variation but less predictable. `0.8` is the recommended default.

---

### `silence_ms`

**Type:** integer (milliseconds)  
**Default:** `600`

Gap inserted between generated paragraphs. Applies to all backends except Kokoro (which generates a single continuous file).

| Value | Feel |
|---|---|
| 300–400 | Tight, minimal breathing room |
| 500–600 | Natural scene break |
| 700–900 | Dramatic pause |

Maps to one paragraph break in `voiceover.txt` (blank line between paragraphs).

---

### `qwen_model`

**Type:** string  
**Default:** `"mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-bf16"`

HuggingFace model ID for the `mlx-qwen3` backend. Override to switch between 0.6B (faster, smaller) and 1.7B (better quality), or between bf16 and quantized variants.

Common options:
- `mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-bf16` — full quality, English presets
- `mlx-community/Qwen3-TTS-12Hz-0.6B-Base-bf16` — lightweight, faster
- `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit` — memory-efficient

---

### `qwen_voice`

**Type:** string  
**Default:** `"Ryan"`

Preset voice name for Qwen3-TTS CustomVoice models. Ignored when clone mode is active (`ref_audio` + `ref_text` both set).

English voices: `Ryan`, `Aiden`

---

### `qwen_instruct`

**Type:** string  
**Default:** `""`

Natural language delivery instruction for Qwen3-TTS. This is the primary lever for controlling pace and energy — more effective than any numeric parameter.

The same model + voice + script produces noticeably different output with different instruct strings:

```json
"Confident, fast-paced, energetic delivery. Speak with urgency and conviction."
→ ~25% faster output

"Professional, measured delivery."
→ slower, deliberate pacing

"Warm and conversational."
→ natural podcast pace

""
→ model default for the voice
```

---

### `mlx_model`

**Type:** string  
**Default:** `"mlx-community/chatterbox-fp16"`

HuggingFace model ID for `mlx-fp16`, `mlx-6bit`, or `mlx-turbo` backends. Overrides the per-backend default.

---

### `kokoro_voice`

**Type:** string  
**Default:** `"am_michael"`

Voice ID for the Kokoro backend. Run `npx hyperframes tts --list` to see the 12 bundled voices.

Common picks:
- `af_heart` — warm, professional female
- `am_michael` — clear, credible male
- `bf_emma` — neutral British female
- `af_sky` — energetic female
