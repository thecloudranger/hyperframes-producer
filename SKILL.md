---
name: hyperframes-producer
description: End-to-end HyperFrames animation production — concept through rendered MP4. Covers concept analysis, storyboard, TTS backend selection (Qwen3-TTS MLX / Chatterbox MLX / PyTorch / Kokoro) with config-driven pipeline, voice cloning, transcription, scene calibration, caption overlay, HTML sub-comp architecture, and render.
---

# HyperFrames Producer

Full production pipeline: concept → storyboard → approval → TTS → transcribe → captions → HTML animation → render.

**Prerequisites:** Read `hyperframes` and `hyperframes-media` skills first. They govern composition rules, data-attribute conventions, and raw media commands. This skill adds the production workflow on top.

---

## Phase 1: Concept Analysis

**Goal:** Extract what the viewer should believe after watching that they didn't believe before.

Derive from context (or ask):
1. **Claim** — one sentence: what does this convince the viewer of?
2. **Naive model** — what does the viewer wrongly believe right now?
3. **Reveal** — what insight corrects it?
4. **Spatial metaphor** — LEFT/CENTER/RIGHT layout, radial, or vertical stack?

Output a 4-line brief before any scene work:
```
Claim:    <one sentence>
Naive:    <wrong model viewer holds>
Reveal:   <the insight that corrects it>
Space:    <spatial metaphor — e.g. LEFT=source, CENTER=orchestrator, RIGHT=target>
```

---

## Phase 2: Style Direction

**Aesthetic target:** ByteByteGo system diagram clarity + 3Blue1Brown patient spatial reveals.

Characteristics:
- Components enter as boxes with labels — never pre-placed
- Arrows draw in via SVG `stroke-dasharray` animation — never just appear
- Text reveals word-group by word-group — not full paragraphs at once
- Color encodes role: purple=orchestrator, green=healthy/done, orange=in-motion/warning, red=breach/error
- No decorative gradients — flat components with subtle inner glow on active elements
- White space is intentional — never fill space because it exists

**Motion arc vocabulary** — declare arc before writing any HTML:
| Label | Energy | Entrance duration | Use for |
|-------|--------|------------------|---------|
| `SLOW` | Low | 0.8s+ | Establishing shots, S1 |
| `BUILD` | Medium | 0.4–0.6s staggered | System assembling |
| `REVEAL` | High | 0.2–0.3s | Surprise element |
| `SLAM` | Peak | 0.1s + scale pulse | Breach, crisis moment |
| `REFLECT` | Low | 1.5–2s | Final scene only |

Example arc declaration: `SLOW → BUILD → BUILD → REVEAL → SLAM → REFLECT`

---

## Phase 3: Scene Breakdown (Storyboard)

Build this table before writing any HTML or voiceover:

```
| Scene | Title | Start | Duration | Energy | Transition | Key Visual |
|-------|-------|-------|----------|--------|------------|------------|
| S1    | ...   | 0s    | 13s      | SLOW   | dip-black  | ...        |
```

Rules:
- Total duration ≈ word count ÷ 130 (words/min at natural TTS pace)
- With voice cloning, pace is determined by reference speaker — can be 30–50% slower
- `instruct` string on Qwen3-TTS changes pace 20–30%: "measured" → longer, "fast-paced energetic" → shorter
- No scene shorter than 6s
- No scene longer than 20s without an internal beat change
- S1 always SLOW (establish spatial metaphor)
- Peak energy scene always immediately precedes REFLECT
- Final scene always REFLECT, fades to black in last 2s

---

## Phase 4: Approval Gate

<HARD-GATE>
STOP here. Do not write voiceover, code, or generate audio until the user approves.
</HARD-GATE>

Present to user with `AskUserQuestion` — ask all three questions:

**Q1 — Scene table approval:** show the scene table from Phase 3.

**Q2 — TTS model choice:**

| Model | Platform | Speed | Voice | Quality | Notes |
|-------|----------|-------|-------|---------|-------|
| `mlx-qwen3` 1.7B CustomVoice | macOS arm64 | Fast (~3 min) | Ryan / Aiden (English) or clone | ★★★★★ | **Recommended.** Natural language `instruct` controls pace/energy. Native MLX — no crash risk on 16GB. |
| `mlx-qwen3` 0.6B Base | macOS arm64 | Very fast (<2 min) | Limited presets or clone | ★★★★ | Lightweight fallback if 1.7B too slow |
| `chatterbox` fp16 MLX | macOS arm64 | Medium (~8 min) | Male American or clone | ★★★★ | Better expressiveness via `exaggeration` param |
| `chatterbox` PyTorch | Any (CPU) | Slow (~15 min) | Male American or clone | ★★★★★ | Best overall quality; `exaggeration` works; safe on any RAM |
| `kokoro` | Any | Fast (<1 min) | 54 preset voices, no cloning | ★★★ | Reliable preset; good for prototyping |

**Q3 — Reference audio for voice cloning:**
- Check if any `.mp3` / `.wav` / `.m4a` files exist in the project directory
- If found: show filenames, ask if user wants to use one for voice cloning
- **Chatterbox (PyTorch + MLX):** needs only `ref_audio` (10–30s clip). No transcript.
- **Qwen3-TTS:** needs both `ref_audio` AND `ref_text` (exact transcript of the clip). Without `ref_text`, silently falls back to preset voice.
- Kokoro does not support voice cloning — skip this question if Kokoro selected

Only proceed after explicit approval on all three.

---

## Phase 5: Voiceover Script

Write to `voiceover.txt` in the project directory.

Rules:
- One idea per paragraph — blank line = paragraph break = silence gap in audio
- **Do NOT use phonetic respellings.** See warning below.
- ~130 words/min at natural TTS pace (Qwen3 Ryan energetic)
- Voice cloning tempo varies by reference speaker — measured speakers run 30–50% longer for same word count
- Do NOT mark scene boundaries with comment lines — `voiceover.txt` is passed directly to TTS; comments corrupt audio
- Write scene transition cues as natural sentence breaks in the prose instead

**HARD RULE: No phonetic respellings in voiceover.txt**

Previous practice was to use `Kon-tin-you-ity`, `S R M`, `D R Plan`, `R P O` etc. This causes catastrophic Whisper hallucination:
```
Voiceover.txt: "Kon-tin-you-ity fixes this..."
Whisper:       "Continue, you idiot observes it..."
```
Modern TTS handles brand names and acronyms natively. Write plain English:
- Brand names: write them normally — TTS pronounces them as spoken words, not letter-by-letter
- Acronyms: `RPO`, `API`, `SLA` — TTS reads them naturally without spacing
- URLs: write the full domain as one word (e.g. `"yourproduct.com"`) not phonetically spaced out

**Exception for compound mispronunciations:** If TTS pronounces a compound word wrong, split it:
- "Cutover" → TTS says "cootover" → write `"Cut over."` — TTS pronounces correctly, caption shows "Cutover."

**Anchor phrase design (for recalibrate.py):**
- 3–4 word sequences unique in the transcript, marking scene start
- Avoid brand names as anchor starts — Whisper often transcribes them as a phonetically similar common word
- Avoid technical jargon that Whisper mangles — anchor on common English words immediately before or after it
- Use common English words SURROUNDING jargon as anchors, not the jargon itself
- Anchors drift across model/voice changes — re-verify after every voice swap (see Phase 8)

---

## Phase 6: TTS Generation — Config-Driven Pipeline

### The vo_config.json pattern (required)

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

### The generate_vo.py dispatch pattern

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

### 6a: Qwen3-TTS MLX (recommended on macOS arm64)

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

### 6b: Chatterbox fp16 MLX (macOS arm64, best expressiveness)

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

### 6c: Chatterbox Turbo MLX (fastest MLX, macOS arm64)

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

### 6d: Chatterbox PyTorch (any platform, best quality)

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

### 6e: Kokoro (preset voices, any platform)

**No voice cloning. 54 preset voices.**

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

## Phase 7: Transcription

```bash
npx hyperframes transcribe voiceover.wav
```

<HARD-GATE>
whisper-cpp required. Python `openai-whisper` will NOT work — lacks the `--dtw` flag.
Dep check: `which whisper-cli 2>/dev/null || echo "MISSING"`
If missing: `brew install whisper-cpp`
</HARD-GATE>

**Output:** `transcript.json` — flat array of `{"id":"w0","text":"Hello","start":0.0,"end":0.5}`

**Model rule:** always use `small`, never `small.en` — `.en` models translate non-English to English.

**Note the total duration printed by transcribe** — this is the authoritative duration value for all `data-duration` attributes. Never estimate or reuse a previous value.

---

## Phase 8: Scene Calibration

After every new `voiceover.wav`, run `recalibrate.py`. Timing shifts on every voice/model/script change.

**Write `recalibrate.py` to the project directory:**

```python
"""
Extract scene boundary timestamps from transcript.json.
Run after: npx hyperframes transcribe voiceover.wav
"""
import json, pathlib, sys

base = pathlib.Path(__file__).parent
words = json.loads((base / "transcript.json").read_text())
audio_duration = words[-1]["end"] if words else None

# === CONFIGURE THESE FOR YOUR PROJECT ===
# Anchor phrase design rules:
#   1. Use 3–4 words unique in the transcript
#   2. Prefer common English words adjacent to jargon, not jargon itself
#   3. Test anchors after EVERY voice or model change — Whisper renders
#      the same word differently across voices
#   4. If NOT FOUND: check transcript via:
#      python3 -c "import json; [print(f'{w[\"start\"]:.1f}s {w[\"text\"]}')
#        for w in json.load(open('transcript.json')) if START < w['start'] < END]"
anchors = [
    ("anchor phrase s2", "S1→S2"),
    ("anchor phrase s3", "S2→S3"),
    # one per scene boundary...
]
scene_names = ["s1-name", "s2-name"]  # match compositions/ filenames without .html
# ========================================

print(f"\nAudio duration: {audio_duration:.1f}s")
print(f"{'Anchor':<25} {'Scene':<30} {'Timestamp':>10}")
print("-" * 67)

starts = [0.0]
found = {}

for anchor_text, label in anchors:
    anchor_words = anchor_text.lower().split()
    for i, w in enumerate(words):
        chunk = " ".join(x["text"].lower().strip(".,—'-") for x in words[i:i+len(anchor_words)])
        if chunk == " ".join(anchor_words):
            t = w["start"]
            found[label] = t
            buffered = max(0.0, round(t - 0.5, 1))
            starts.append(buffered)
            print(f"{anchor_text:<25} {label:<30} {t:>9.1f}s")
            break
    else:
        print(f"{anchor_text:<25} {label:<30} {'NOT FOUND':>10}")

print()
if audio_duration:
    ends = starts[1:] + [round(audio_duration, 1)]
    print("=== Suggested index.html values ===")
    for scene, start, end in zip(scene_names, starts, ends):
        print(f"  {scene:<22} data-start=\"{start}\"  data-duration=\"{round(end-start,1)}\"")
    print(f"\n  Root/Audio: data-duration=\"{round(audio_duration, 1)}\"")
    print(f"\n  xfade transition times (0.5s before each scene start):")
    for s in starts[1:]:
        print(f"    {s:.1f}s")
```

**If an anchor is NOT FOUND:**
```bash
# See what Whisper actually said around the expected timestamp
python3 -c "
import json
words = json.load(open('transcript.json'))
for w in words:
    if START < w['start'] < END:
        print(f\"{w['start']:.1f}s  {w['text']}\")
"
```
Find a stable 3–4 word sequence, update the anchor, re-run.

**After running:** update `index.html`:
- Root `<div>` `data-duration` = audio_duration
- `<audio>` `data-duration` = audio_duration
- Each sub-comp `data-start` and `data-duration`
- All xfade tween time positions

<HARD-GATE>
Root data-duration MUST equal actual audio duration from transcription. Shorter = animation cuts before voiceover ends. Longer = dead air. Always use recalibrate.py output — never estimate or reuse a previous value.
</HARD-GATE>

---

## Phase 9: HTML Animation Build

### File architecture (mandatory for >2 scenes)

```
project/
├── index.html              ← root, < 100 lines: sub-comp declarations + xfade tweens only
├── vo_config.json          ← all TTS settings
├── voiceover.txt
├── voiceover.wav
├── transcript.json
├── generate_vo.py
├── recalibrate.py
└── compositions/
    ├── s1-<name>.html      ← each < 320 lines
    ├── s2-<name>.html
    └── ...
```

<HARD-GATE>
320-line limit per file. API streaming stalls on files > 320 lines (231s+ gap observed in production). Count lines before writing. If approaching limit: split into nested sub-comps or reduce animation complexity.
</HARD-GATE>

### Root index.html responsibilities

Root handles ONLY:
1. Audio element
2. Sub-comp clip declarations (`data-composition-src`)
3. Crossfade `#xfade` overlay tweens
4. Caption `#captions` div + inlined caption JS
5. Register `window.__timelines["main"]`

**xfade patterns:**
```js
// Standard dip-to-black (0.5s total)
tl.to("#xfade", { opacity: 1, duration: 0.25, ease: "power2.in" }, T);
tl.to("#xfade", { opacity: 0, duration: 0.25, ease: "power2.out", overwrite: "auto" }, T + 0.25);

// Dramatic/breach dip (longer in, short out)
tl.to("#xfade", { opacity: 1, duration: 0.35, ease: "power3.in" }, T);
tl.to("#xfade", { opacity: 0, duration: 0.2, ease: "power2.out", overwrite: "auto" }, T + 0.35);

// Soft dip (final scene entrance)
tl.to("#xfade", { opacity: 1, duration: 0.3, ease: "power2.in" }, T);
tl.to("#xfade", { opacity: 0, duration: 0.3, ease: "power2.out", overwrite: "auto" }, T + 0.3);
```

### Sub-comp template

```html
<template id="sN-name-template">
  <div data-composition-id="sN-name" data-width="1920" data-height="1080">
    <style>
    [data-composition-id="sN-name"] { /* scoped styles */ }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <script>
    window.__timelines = window.__timelines || {};
    const tl = gsap.timeline({ paused: true });
    // Entrance tweens ONLY (gsap.from / gsap.fromTo)
    // NO exit tweens except final scene fade-to-black
    // No repeat:-1 anywhere — calculate finite count from composition duration
    window.__timelines["sN-name"] = tl;
    </script>
  </div>
</template>
```

### Per-file lint after each write

```bash
npx hyperframes lint compositions/sN-name.html
# Fix all errors before writing next file
```

---

## Phase 10: Caption Overlay

<HARD-GATE>
Do NOT use `fetch("transcript.json")` in index.html. The HyperFrames render engine runs in a sandboxed browser with no filesystem access — fetch() returns 404 silently and captions are blank in the rendered MP4. The render output shows "[non-blocking] Failed to load resource: the server responded with a status of 404 (Not Found)" — easy to miss. Always inline caption data as a synchronous JS array.
</HARD-GATE>

### Strategy selection

**A — Whisper timestamps (plain English script, recommended):**
Use when `voiceover.txt` contains no phonetic respellings. Whisper timestamps are accurate; word-level grouping works reliably.

**B — Calculated timestamps (script had phonetic respellings):**
Legacy path only. If voiceover.txt previously had respellings and was already generated, compute start times from sentence durations in generate_vo.py output + `silence_ms / 1000` gaps. With modern plain-English scripts, Approach A is always preferred.

### Approach A: Whisper timestamp phrases (standard)

Group words into display phrases (3–7 words). Get raw groupings:

```python
import json, re

words = json.load(open('transcript.json'))
phrases, current = [], []

for i, w in enumerate(words):
    current.append(w)
    next_w = words[i+1] if i+1 < len(words) else None
    gap = (next_w['start'] - w['end']) if next_w else 99
    ends_sentence = bool(re.search(r'[.!?]$', w['text'].strip()))
    ends_clause   = bool(re.search(r'[,;:—]$', w['text'].strip()))
    should_break  = (
        ends_sentence or (ends_clause and len(current) >= 3) or
        gap > 0.35 or len(current) >= 7 or not next_w
    )
    if should_break:
        phrases.append({'text': ' '.join(x['text'] for x in current),
                        'start': round(current[0]['start'], 2),
                        'end':   round(current[-1]['end'], 2)})
        current = []

print("const __captions = [")
for p in phrases:
    print(f'  {{t:{json.dumps(p["text"])},s:{p["start"]},e:{p["end"]}}},')
print("];")
```

**After generating:** manually correct display text where Whisper garbled brand names or jargon. Timestamps remain correct — only the `t:` string needs fixing. Example:
```
Whisper text:   "my product fixes this by grouping work loads."
Caption shows:  "MyProduct fixes this by grouping workloads."
```

### Caption CSS + JS (inline in index.html)

```html
<style>
#captions {
  position: absolute; bottom: 64px; left: 200px; right: 200px;
  text-align: center; font-family: 'JetBrains Mono', monospace;
  font-size: 38px; line-height: 1.5; color: #e8e0d5;
  text-shadow: 0 2px 12px rgba(0,0,0,0.95), 0 0 32px rgba(0,0,0,0.7);
  pointer-events: none; z-index: 60; min-height: 56px;
}
</style>
<div id="captions"></div>

<script>
const __captions = [
  {t:"First phrase text", s:0.0, e:2.5},
  // ... all phrases with corrected display text
];
(function() {
  const cap = document.getElementById("captions");
  __captions.forEach((p, i) => {
    tl.call(() => { cap.textContent = p.t; }, [], p.s);
    const next = __captions[i + 1];
    const clearAt = next ? Math.min(p.e + 0.1, next.s - 0.05) : p.e + 0.2;
    tl.call(() => { cap.textContent = ""; }, [], clearAt);
  });
})();
</script>
```

---

## Phase 11: Lint + Render

```bash
# Full lint across all files
npx hyperframes lint .

# Draft render — verify timing, captions, full duration
npx hyperframes render . --quality draft --output out-draft.mp4

# Final render
npx hyperframes render . --quality high --output out.mp4
```

**Valid quality values:** `draft` | `standard` | `high` — `medium` is NOT valid and will error.

**If render hangs at ~5%:** `repeat: -1` somewhere:
```bash
grep -rn "repeat.*-1" compositions/ index.html
```
Calculate finite count: `Math.ceil(compositionDuration / cycleDuration) - 1`

**Line count check:**
```bash
wc -l compositions/*.html index.html
# All must be < 320
```

---

## Known Whisper Quirk Patterns

These are categories of mistranscription — not project-specific words. Expect them in any production pipeline.

### Pattern 1: Brand names and product names
Whisper guesses from phonetics. A brand name that sounds like a common English word gets transcribed as that word.

**Impact:** Caption shows wrong brand. If used as anchor phrase, `recalibrate.py` returns NOT FOUND.

**Fix:** Never use brand names as anchor phrases. Correct brand name in the caption `t:` field — timestamps remain accurate even when text is wrong.

### Pattern 2: Technical jargon with uncommon phoneme sequences
Multi-syllable technical terms (orchestrators, infrastructure concepts, protocol names) get mangled. The model picks the closest phonetically similar common English word.

**Impact:** Anchor mismatch; caption garbled.

**Fix:** Anchor on common English words immediately surrounding the jargon, not the jargon itself. E.g. if "MyTechTerm polls each node" → anchor on "polls each" not "MyTechTerm."

### Pattern 3: Compound words mispronounced by TTS → Whisper mis-transcribes
Some TTS models merge compound word stress patterns incorrectly. Whisper then transcribes what was actually spoken, not what you intended.

**Impact:** Both mispronounced audio and wrong caption text.

**Fix:** Split the compound in `voiceover.txt`: `"Cutover"` → `"Cut over."` TTS pronounces each word cleanly. Caption `t:` still shows the intended compound word.

### Pattern 4: Anchor drift across voice/model changes
The same word in the same script gets transcribed differently depending on which TTS voice generated it — pronunciation varies enough that Whisper takes a different path.

**Impact:** Anchors that worked with one voice fail with another. `recalibrate.py` shows NOT FOUND after a voice swap.

**Fix:** After every voice or model change, re-run `recalibrate.py` and verify every anchor. Investigate NOT FOUND anchors:
```bash
python3 -c "
import json
words = json.load(open('transcript.json'))
for w in words:
    if START < w['start'] < END:
        print(f\"{w['start']:.1f}s  {w['text']}\")
"
```
Pick a new stable phrase from what Whisper actually said. Update `recalibrate.py`.

### Pattern 5: CamelCase or run-together proper nouns
Multi-word concepts written as one word (compound proper nouns, API names, event types) get split or garbled unpredictably.

**Impact:** Hallucination over the relevant section — Whisper fills in plausible-sounding English that has nothing to do with the source.

**Fix:** Use word timestamps for timing (still accurate), correct display text manually in the caption array.

### Pattern 6: Phonetically spelled words → hallucination
If `voiceover.txt` contains phonetic respellings (e.g. letter-by-letter acronyms, hyphenated syllables), TTS speaks the sounds as instructed but Whisper cannot map those sounds back to any known English sequence.

**Impact:** Entire paragraph may produce nonsense transcription.

**Fix:** Do not use phonetic respellings. Write plain English — TTS handles brand names, acronyms, and jargon natively (see Phase 5).

**Rule:** After every voice or model change, run `recalibrate.py` and verify ALL anchors FOUND before computing caption timings.

---

## Performance Reference (M1 16GB, 206-word script)

| Backend | Voice/clone | Generation | Duration |
|---|---|---|---|
| Qwen3 1.7B MLX | Ryan energetic | ~3 min | 84s |
| Qwen3 1.7B MLX | Ryan measured | ~3 min | 112s |
| Qwen3 1.7B MLX | Aiden energetic | ~3 min | 95s |
| Chatterbox fp16 MLX | ref voice clone | ~8 min | 124s |
| Chatterbox PyTorch CPU | ref voice clone | ~15 min | 112s |
| Chatterbox PyTorch CPU | Default | ~10 min | 80s |
| Kokoro preset | am_michael | <1 min | ~75s |

---

## Full Execution Sequence

```
Phase 1:  Concept analysis → 4-line brief
Phase 2:  Motion arc declaration (e.g. SLOW→BUILD→REVEAL→SLAM→REFLECT)
Phase 3:  Scene breakdown table
Phase 4:  AskUserQuestion: scene approval + TTS model choice + reference audio check
Phase 5:  Write voiceover.txt — plain English, no phonetic respellings, paragraph per scene
Phase 6:  Write vo_config.json + generate_vo.py → run → voiceover.wav
Phase 7:  brew install whisper-cpp (if needed)
          → npx hyperframes transcribe voiceover.wav → transcript.json
Phase 8:  Write recalibrate.py with project anchors
          → python recalibrate.py → verify ALL anchors FOUND → get scene timings
Phase 9:  Write index.html (< 100 lines, root duration = transcribed audio duration)
Phase 10: Write compositions/s1.html … sN.html (each < 320 lines; lint after each)
Phase 11: Generate __captions array from Whisper word timestamps (Approach A)
          → correct display text for brand names → inline into index.html
Phase 12: npx hyperframes lint . → fix all errors
Phase 13: npx hyperframes render . --quality draft → verify timing + captions + full duration
Phase 14: npx hyperframes render . --quality high → final out.mp4
```
