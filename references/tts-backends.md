# TTS Backends Reference

Setup, model sizes, voice cloning, and performance data for each supported backend.

---

## Qwen3-TTS via MLX (recommended on Apple Silicon)

**Models:**
| HuggingFace ID | Size | Notes |
|---|---|---|
| `mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-bf16` | ~3.4 GB | Preset voices + cloning. Best quality. |
| `mlx-community/Qwen3-TTS-12Hz-0.6B-Base-bf16` | ~600 MB | Lightweight. Faster. Slightly lower quality. |
| `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit` | ~1.7 GB | 8-bit quantized. Memory-efficient. |

**Install:**
```bash
pip install mlx mlx-audio soundfile numpy
```

**English preset voices:** `Ryan` (dynamic male), `Aiden` (sunny American male)

**`instruct` parameter — natural language pace/energy control:**
| Instruct string | Effect on ~200-word script |
|---|---|
| `"Professional, measured delivery."` | Slow (~112s) |
| `"Confident, fast-paced, energetic. Speak with urgency."` | Fast (~84s, ~25% faster) |
| `"Warm and conversational."` | Natural podcast pace (~100s) |

**Voice cloning:** Requires both `ref_audio` (10–30s clip) AND `ref_text` (exact transcript of that clip). Without `ref_text`, silently falls back to preset voice.

**Memory safety on Apple Silicon:**
- Qwen3 is an autoregressive transformer — low peak memory
- Safe on 16GB unified memory
- Do NOT use for PyTorch Chatterbox + MPS (see Chatterbox PyTorch section)

---

## Chatterbox via MLX (fp16 / 6-bit / Turbo)

**Models:**
| HuggingFace ID | Size | Notes |
|---|---|---|
| `mlx-community/chatterbox-fp16` | ~3.4 GB | Full precision. Best MLX Chatterbox quality. |
| `mlx-community/chatterbox-6bit` | ~736 MB | 6-bit quantized. Smaller but slightly lower quality. |
| `mlx-community/chatterbox-turbo-fp16` | ~2.8 GB | Turbo variant. No `exaggeration`. Default voice = female. |

**Install:**
```bash
pip install mlx mlx-audio soundfile numpy
```

**`exaggeration` parameter (base models only — NOT Turbo):**
| Value | Character |
|---|---|
| `0.0–0.2` | Flat, robotic |
| `0.3–0.4` | Dry tech narrator |
| `0.5–0.7` | Expressive, energetic |
| `0.8–1.0` | Theatrical |

**Voice cloning:** Pass `ref_audio` path only — no transcript needed. Chatterbox extracts voice profile from waveform directly.

**Base model truncation:** fp16 and 6-bit truncate at ~32s per `generate()` call. Must generate per-sentence with `max_tokens=4096`. Turbo handles full script via `split_pattern`.

**Turbo differences:**
- `exaggeration` and `cfg_weight` silently ignored — do not pass
- `split_pattern=r"(?<=[.!?])\s+"` handles full script in one call
- Default voice is female (different from base models)

---

## Chatterbox via PyTorch CPU

**Install:**
```bash
pip install chatterbox-tts torchaudio soundfile
```

**macOS perth patch — mandatory before any import:**
```python
import perth
if getattr(perth, 'PerthImplicitWatermarker', None) is None:
    perth.PerthImplicitWatermarker = perth.DummyWatermarker
from chatterbox.tts import ChatterboxTTS
```
Without this patch: `TypeError: 'NoneType' object is not callable` on load.

**Device:** Always `"cpu"`. Never `"mps"`.

**Why never MPS on Apple Silicon:** Chatterbox is a diffusion model running 1,000 sampling steps. PyTorch MPS allocates the model weights + full diffusion inference graph + intermediate buffers simultaneously. On 16GB unified memory this causes a kernel panic. Use `device="cpu"`.

**Truncation:** PyTorch base truncates at ~40s per `generate()` call. Generate per-paragraph (split on `\n\n+`), concatenate with silence.

**Voice cloning:** Pass `audio_prompt_path` — no transcript needed.

**`exaggeration` parameter:** Same scale as MLX base (0.0–1.0). Supported and effective.

---

## Kokoro via npx

**Install:**
```bash
pip install kokoro-onnx soundfile
```

**No voice cloning.** 12 bundled voices (`npx hyperframes tts --list`), with `--speed`.

**Usage:**
```bash
npx hyperframes tts voiceover.txt --voice af_heart --output voiceover.wav
```

**Voice selection:**
| Content type | Voice | Character |
|---|---|---|
| Product demo / explainer | `af_heart` | Warm, professional |
| Technical / authoritative | `am_michael` | Clear, credible |
| Tutorial | `bf_emma` | Neutral, easy to follow |
| Marketing / upbeat | `af_sky` | Energetic |

**Language prefixes:** `a`=American English, `b`=British English, `e`=Spanish, `f`=French, `h`=Hindi, `i`=Italian, `j`=Japanese, `p`=Brazilian Portuguese, `z`=Mandarin.

---

## Performance Reference (Apple M1, 16GB, ~200-word script)

| Backend | Voice type | Generation time | Output duration |
|---|---|---|---|
| Qwen3 1.7B MLX | Preset, energetic instruct | ~3 min | ~84s |
| Qwen3 1.7B MLX | Preset, measured instruct | ~3 min | ~112s |
| Qwen3 1.7B MLX | Ref voice clone | ~3 min | ~95s |
| Chatterbox fp16 MLX | Ref voice clone | ~8 min | ~124s |
| Chatterbox PyTorch CPU | Ref voice clone | ~15 min | ~112s |
| Chatterbox PyTorch CPU | Default voice | ~10 min | ~80s |
| Kokoro | Preset | <1 min | ~75s |

**Duration varies by voice:** Clone voices inherit the reference speaker's pace — a measured speaker adds 30–50% to output duration vs default voice for the same script.

**Qwen3 `instruct` pace lever:** Same model, same voice, different instruct → ~25% duration difference.

---

## Disk / Cache Management

Models download to `~/.cache/huggingface/hub/` on first run.

```bash
# Check what's cached
ls -lh ~/.cache/huggingface/hub/ | grep -E "chatterbox|qwen3|kokoro"

# Remove a model you're no longer using
rm -rf ~/.cache/huggingface/hub/models--mlx-community--chatterbox-6bit
```

Only keep the models you actively use. A full set of all backends is ~15 GB.
