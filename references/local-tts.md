# Local TTS backends (detail)

Moved from SKILL.md v1 and still current for the local route. Re-check the mlx-audio model IDs if a load fails: they were last verified in May 2026. Kokoro through `npx hyperframes tts` now ships 12 voices (`tts --list`) and takes `--speed`.

Write the output to `assets/vo/voiceover.wav`, and dump each paragraph's start and end to `assets/segments.json` as you concatenate chunks (see [timing.md](timing.md)): scene boundaries are then exact, with no transcript anchors.

## The vo_config.json pattern (required)

Always create `vo_config.json` in the project directory. All TTS settings live here — no editing Python to switch models.

```json
{
  "backend": "mlx-qwen3",
  "device": "cpu",
  "ref_audio": null,
  "ref_text": null,
  "exaggeration": 0.4,
  "temperature": 0.8,
  "silence_ms": 600,
  "qwen_model": "mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-bf16",
  "qwen_voice": "Ryan",
  "qwen_instruct": "Confident, fast-paced, energetic delivery. Speak with urgency and conviction.",
  "kokoro_voice": "am_michael",
  "mlx_model": "mlx-community/chatterbox-fp16"
}
```

**Field reference:**
| Field | Values | Notes |
|---|---|---|
| `backend` | `mlx-qwen3` \| `mlx-fp16` \| `mlx-6bit` \| `mlx-turbo` \| `pytorch` \| `kokoro` | Switches entire TTS engine |
| `device` | `"cpu"` | Keep `"cpu"` for PyTorch. Never `"mps"` — see HARD-GATE below |
| `ref_audio` | `"filename.mp3"` or `null` | Path relative to project dir |
| `ref_text` | `"Exact words in that clip."` or `null` | Required for Qwen3 clone mode |
| `silence_ms` | `400`–`800` | Gap between paragraphs. `600` = natural scene break. `400` = tight. |
| `qwen_voice` | `"Ryan"` \| `"Aiden"` | English male presets. Ryan = dynamic. Aiden = sunny. |
| `qwen_instruct` | Natural language string | **Primary pace/energy lever.** "Measured" = slow. "Fast-paced energetic" = 25% faster. |
| `exaggeration` | `0.0`–`1.0` | Chatterbox only (base models). `0.4` = tech narrator. Ignored by Turbo. |

<HARD-GATE>
NEVER set `device: "mps"` for PyTorch Chatterbox on Apple Silicon. Chatterbox is a diffusion model — 1000 sampling steps. MPS allocates model + full diffusion graph + buffers simultaneously. On 16GB unified memory this causes a kernel panic / laptop freeze. Use `"cpu"` only.
</HARD-GATE>

## The generate_vo.py dispatch pattern

Write one `generate_vo.py` that reads `vo_config.json` and dispatches to the correct backend. This is the production-proven pattern:

```python
"""
Voiceover generator — backend selected via vo_config.json.
"""
import json, re, pathlib, sys
import numpy as np
import soundfile as sf

base = pathlib.Path(__file__).parent
cfg = json.loads((base / "vo_config.json").read_text())

backend      = cfg.get("backend", "mlx-qwen3")
ref_audio    = cfg.get("ref_audio")
ref_text     = cfg.get("ref_text")
exaggeration = cfg.get("exaggeration", 0.4)
temperature  = cfg.get("temperature", 0.8)
silence_ms   = cfg.get("silence_ms", 600)
kokoro_voice = cfg.get("kokoro_voice", "am_michael")
mlx_model    = cfg.get("mlx_model")
device_cfg   = cfg.get("device", "cpu")

text = (base / "voiceover.txt").read_text().strip()
ref_path = str(base / ref_audio) if ref_audio else None
if ref_path and not pathlib.Path(ref_path).exists():
    print(f"ref_audio not found: {ref_path}"); sys.exit(1)

print(f"Backend : {backend}")
print(f"Ref     : {ref_path or '(none)'}")
print(f"Script  : {len(text.split())} words")
```

---

## 6a: Qwen3-TTS MLX (recommended on macOS arm64)

**Model:** `mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-bf16` (~3.4 GB)
**Why:** Best speed/quality balance on Apple Silicon. Native MLX — no MPS crash risk. Natural language `instruct` controls pace and energy without re-downloading. Cleans Whisper transcription better than Chatterbox.

**Dep check + install:**
```bash
python -c "from mlx_audio.tts.utils import load_model; print('OK')" 2>/dev/null || pip install mlx mlx-audio soundfile numpy
```

**Key API facts:**
- Import: `from mlx_audio.tts.utils import load_model` (different from Chatterbox: `from mlx_audio import tts`)
- Preset mode: pass `voice=` and optionally `instruct=`
- Clone mode: pass `ref_audio=` AND `ref_text=` — both required; `ref_text` = exact transcript of ref clip
- Without `ref_text`, clone silently falls back to preset voice — no error
- Generates per-paragraph (not full script) to allow silence gaps between scenes
- Output: `result.audio` = mx.array; `getattr(result, "sample_rate", 24000)` for sample rate

**generate_vo.py block (Qwen3 MLX):**
```python
elif backend == "mlx-qwen3":
    from mlx_audio.tts.utils import load_model

    qwen_model    = cfg.get("qwen_model", "mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-bf16")
    qwen_voice    = cfg.get("qwen_voice", "Ryan")
    qwen_instruct = cfg.get("qwen_instruct", "")

    print(f"Loading {qwen_model}...")
    model = load_model(qwen_model)

    paras = [p.strip() for p in re.split(r"\n\n+", text) if p.strip()]

    # Clone mode requires both ref_audio and ref_text
    if ref_path and ref_text:
        print(f"Mode: voice clone  ref={ref_path}")
        gen_kwargs = dict(ref_audio=ref_path, ref_text=ref_text, language="English")
    else:
        print(f"Mode: preset  voice={qwen_voice}")
        gen_kwargs = dict(voice=qwen_voice, language="English")
    if qwen_instruct:
        gen_kwargs["instruct"] = qwen_instruct
    print(f"Instruct: {qwen_instruct or '(none)'}  Paragraphs: {len(paras)}")

    chunks = []
    sample_rate = 24000
    for i, para in enumerate(paras):
        print(f"  [{i+1}/{len(paras)}] {para[:60]}...")
        results = list(model.generate(text=para, **gen_kwargs))
        audio_np = np.array(results[0].audio).flatten()
        sample_rate = getattr(results[0], "sample_rate", 24000)
        chunks.append(audio_np)
        chunks.append(np.zeros(int(sample_rate * silence_ms / 1000)))

    combined = np.concatenate(chunks[:-1])
    sf.write(str(base / "voiceover.wav"), combined, sample_rate)
    print(f"\nDuration: {len(combined)/sample_rate:.1f}s  sample_rate={sample_rate}")
```

**`qwen_instruct` tuning:**
| Instruct string | Effect on 200-word script |
|---|---|
| `"Professional, measured delivery."` | ~112s — slow and deliberate |
| `"Confident, fast-paced, energetic. Speak with urgency."` | ~84s — 25% faster |
| `"Warm and conversational."` | ~100s — natural podcast pace |
| `""` (empty) | Model default — varies by voice |

**English preset voices:**
- `Ryan` — dynamic male, strong rhythmic drive
- `Aiden` — sunny American male, clear midrange

---

## 6b: Chatterbox fp16 MLX (macOS arm64, best expressiveness)

**Model:** `mlx-community/chatterbox-fp16` (~3.4 GB)
**Why:** Supports `exaggeration` parameter for emotional expressiveness. Supports voice cloning with `ref_audio` only (no transcript needed).

<HARD-GATE>
Base model truncates at ~32s per generate() call. NEVER pass full script as one call. Split on sentence boundaries.
</HARD-GATE>

```python
elif backend in ("mlx-fp16", "mlx-6bit"):
    from mlx_audio import tts

    defaults = {
        "mlx-fp16": "mlx-community/chatterbox-fp16",
        "mlx-6bit": "mlx-community/chatterbox-6bit",
    }
    model_id = mlx_model or defaults[backend]
    print(f"Loading {model_id}...")
    model = tts.load(model_id)

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    print(f"Sentences: {len(sentences)}")

    chunks, sample_rate = [], None
    for i, sentence in enumerate(sentences):
        print(f"  [{i+1}/{len(sentences)}] {sentence[:60]}...")
        gen_kwargs = dict(temperature=temperature, exaggeration=exaggeration, max_tokens=4096)
        if ref_path:
            gen_kwargs["ref_audio"] = ref_path
        for result in model.generate(sentence, **gen_kwargs):
            chunks.append(np.array(result.audio).flatten())
            if sample_rate is None:
                sample_rate = result.sample_rate
            print(f"    → {result.audio_duration}  RTF={result.real_time_factor:.2f}")
        chunks.append(np.zeros(int(sample_rate * silence_ms / 1000)))

    combined = np.concatenate(chunks[:-1])
    sf.write(str(base / "voiceover.wav"), combined, sample_rate)
    print(f"\nDuration: {len(combined)/sample_rate:.1f}s")
```

---

## 6c: Chatterbox Turbo MLX (fastest MLX, macOS arm64)

**Model:** `mlx-community/chatterbox-turbo-fp16` (~2.8 GB)
**Key differences:** `exaggeration` silently ignored. Default voice = female. Full script in one call via `split_pattern`.

```python
elif backend == "mlx-turbo":
    from mlx_audio import tts
    model_id = mlx_model or "mlx-community/chatterbox-turbo-fp16"
    model = tts.load(model_id)
    gen_kwargs = dict(temperature=temperature, split_pattern=r"(?<=[.!?])\s+", max_tokens=800)
    if ref_path:
        gen_kwargs["ref_audio"] = ref_path
    chunks, sample_rate = [], None
    for result in model.generate(text, **gen_kwargs):
        chunks.append(np.array(result.audio).flatten())
        sample_rate = result.sample_rate
        print(f"  chunk {result.segment_idx}: {result.audio_duration}  RTF={result.real_time_factor:.2f}")
    combined = np.concatenate(chunks)
    sf.write(str(base / "voiceover.wav"), combined, sample_rate)
    print(f"Duration: {len(combined)/sample_rate:.1f}s")
```

---

## 6d: Chatterbox PyTorch (any platform, best quality)

**Why use:** Best overall voice quality. Supports `exaggeration`. Reference audio clone with no transcript. Works on any CPU.

**Dep check:**
```bash
python -c "from chatterbox.tts import ChatterboxTTS; print('OK')" 2>/dev/null || pip install chatterbox-tts torchaudio soundfile
```

**macOS perth patch — mandatory before import:**
```python
import perth
if getattr(perth, 'PerthImplicitWatermarker', None) is None:
    perth.PerthImplicitWatermarker = perth.DummyWatermarker
from chatterbox.tts import ChatterboxTTS
```
Without patch: `TypeError: 'NoneType' object is not callable`.

<HARD-GATE>
PyTorch base truncates at ~40s per generate() call. Split by paragraph (blank lines), not full script.
DO NOT use device="mps" — causes kernel panic on Apple Silicon with diffusion models (see vo_config.json section).
</HARD-GATE>

```python
elif backend == "pytorch":
    import torch, torchaudio, perth
    if getattr(perth, "PerthImplicitWatermarker", None) is None:
        perth.PerthImplicitWatermarker = perth.DummyWatermarker
    from chatterbox.tts import ChatterboxTTS

    device = "cpu"  # Never mps for Chatterbox
    print(f"Loading ChatterboxTTS (PyTorch, {device})...")
    model = ChatterboxTTS.from_pretrained(device=device)

    paras = [p.strip() for p in re.split(r"\n\n+", text) if p.strip()]
    silence = torch.zeros(1, int(model.sr * silence_ms / 1000))
    kwargs = dict(exaggeration=exaggeration, temperature=temperature)
    if ref_path:
        kwargs["audio_prompt_path"] = ref_path

    chunks = []
    for i, para in enumerate(paras):
        print(f"  [{i+1}/{len(paras)}] {para[:60]}...")
        wav = model.generate(para, **kwargs)
        chunks.extend([wav, silence])

    combined = torch.cat(chunks[:-1], dim=1)
    torchaudio.save(str(base / "voiceover.wav"), combined, model.sr)
    print(f"Duration: {combined.shape[1]/model.sr:.1f}s  sample_rate={model.sr}")
```

---

## 6e: Kokoro (preset voices, any platform)

**No voice cloning. 12 bundled voices (`npx hyperframes tts --list`).**

```python
elif backend == "kokoro":
    import subprocess
    cmd = ["npx", "hyperframes", "tts", str(base / "voiceover.txt"),
           "--voice", kokoro_voice, "--output", str(base / "voiceover.wav")]
    subprocess.run(cmd, check=True)
```

**Voice selection:**
| Content | Voice | Why |
|---------|-------|-----|
| Product demo / explainer | `af_heart` | Warm, professional (default) |
| Technical / authoritative | `am_michael` | Clear, credible |
| Tutorial | `bf_emma` | Neutral, easy to follow |

---
