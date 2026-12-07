# Whisper Guide: Anchor Design and Quirk Patterns

How to design stable anchor phrases for `recalibrate.py` and what to do when Whisper produces unexpected output.

---

## How Anchor Phrases Work

`recalibrate.py` (see [timing.md](timing.md)) finds known 3–4 word sequences in `assets/transcript.json` to locate scene boundaries. Each anchor marks the START of a new scene. The script applies a 0.5s buffer before the anchor timestamp to give the animation time to settle.

```python
anchors = [
    ("phrase that starts scene 2", "S1→S2"),
    ("phrase that starts scene 3", "S2→S3"),
]
```

Output:
```
phrase that starts scene 2   S1→S2   14.3s  → data-start="13.8"
phrase that starts scene 3   S2→S3   27.1s  → data-start="26.6"
```

---

## Anchor Design Rules

**Rule 1: Use common English words, not jargon.**
Whisper recognizes common words reliably. Technical terms, brand names, and proper nouns vary by voice. If your script says "MyFramework handles the routing", anchor on "handles the routing" not "MyFramework".

**Rule 2: 3–4 words only.**
Shorter = more likely to match exactly. Longer = more characters that must be exactly right after Whisper normalization.

**Rule 3: Must be unique in the transcript.**
If the phrase appears twice, `recalibrate.py` will match the first occurrence. Design anchors around phrases that only occur once.

**Rule 4: Re-verify after every voice or model change.**
The same spoken audio produces different Whisper output depending on the TTS voice. A stable anchor with one model may return NOT FOUND with another.

**Rule 5: Avoid as anchor starts:**
- Brand names (transcribed phonetically, often wrong)
- Compound technical nouns
- Acronyms pronounced as single words
- Words at the very start of a paragraph (may be slightly mistimed)

**Rule 6: Prefer words in the middle of a sentence.**
Mid-sentence words have cleaner timestamps than sentence-initial words (which can inherit trailing silence from the previous sentence).

---

## Investigating a NOT FOUND Anchor

When `recalibrate.py` prints `NOT FOUND`, run:

```bash
python3 -c "
import json
words = json.load(open('assets/transcript.json'))
for w in words:
    if START < w['start'] < END:
        print(f\"{w['start']:.2f}s  {w['text']}\")
" 
# Replace START and END with the expected timestamp range in seconds
```

Find the new stable phrase from what Whisper actually transcribed. Update the anchor.

---

## Known Whisper Quirk Patterns

### Pattern 1: Brand names transcribed as phonetically similar common words

Brand names that sound like English words get replaced by those words.

**What you say:** `"MyProduct processes requests"` → Whisper: `"my product processes requests"` (lowercase, sometimes split differently)

**What happens:** If used as anchor start, case mismatch or splitting causes NOT FOUND.

**Fix:** Normalize case in anchor — use lowercase in the anchor phrase search string (the script already calls `.lower()`). If the brand is consistently split or merged differently, anchor on the words after it.

### Pattern 2: Technical jargon mangled

Infrastructure terms, protocol names, and domain jargon get replaced by phonetically similar common words.

**What you say:** `"The orchestrator dispatches"` → Whisper: `"the orchestra dispatches"` or `"the orchestrated dispatches"`

**Fix:** Anchor on `"dispatches the"` or another stable surrounding phrase.

### Pattern 3: Compound words mispronounced by TTS

Some TTS models blend compound word stress incorrectly. Whisper then transcribes what was actually spoken.

**Symptom:** Anchor for the compound fails; transcript shows a single garbled word or two unexpected words.

**Fix in voiceover.txt:** Split the compound. `"Cutover"` → `"Cut over."` Each word gets clean separate stress. Update the anchor to match the two-word version.

### Pattern 4: Anchor drift between TTS voice changes

The same script word gets pronounced slightly differently by different TTS voices. Whisper takes a different transcription path.

**Example pattern:** A word ending in `-ls` may be heard as `-lz` or `-ls` depending on voice, producing different transcription.

**Symptom:** `recalibrate.py` shows NOT FOUND immediately after switching voice or model, even though the script didn't change.

**Fix:** Always run `recalibrate.py` after every voice or model swap. Investigate NOT FOUND anchors with the debug command above. Update anchors to reflect what the new voice actually produces.

### Pattern 5: CamelCase or run-together compound proper nouns

Long compound proper nouns (API names, event types, class names) that are spoken as a single run-on word cause Whisper to hallucinate.

**Symptom:** A 2–3 word section of the transcript is complete nonsense — unrelated English words.

**Fix:** Whisper timestamps remain accurate even when text is wrong. Use the timestamps for timing. Correct the display text in the caption `t:` field manually.

### Pattern 6: Phonetic respellings cause section-wide hallucination

If voiceover.txt contains phonetic spellings (letter-by-letter acronyms, hyphenated syllables), TTS speaks those sounds literally. Whisper cannot map the resulting audio back to any known English sequence and produces random text.

**Symptom:** An entire paragraph of the transcript is nonsense.

**Fix:** Do not use phonetic respellings. Modern TTS (Qwen3, Chatterbox) handles brand names, acronyms, and jargon natively when written in plain English.

---

## Caption Text Correction Pattern

After generating the `__captions` array from Whisper timestamps, review all brand names and jargon:

1. Timestamps in the array are correct — keep `s:` and `e:` values as-is
2. Display text (`t:`) may need correction — fix the string, leave the timing alone

```javascript
// Whisper output — timing correct, text wrong
{t:"my product processes requests", s:14.20, e:16.80}

// Corrected — timing unchanged, display text fixed
{t:"MyProduct processes requests", s:14.20, e:16.80}
```

This is faster than re-transcribing and produces perfectly synced captions.

---

## Model selection

`npx hyperframes transcribe` picks an engine with `--engine auto`: Parakeet if it is
installed (`npx hyperframes models install parakeet`: more accurate and 5–10× faster),
otherwise whisper.cpp, whose runtime it installs itself. `--engine heygen` is a billed
cloud option that adds `--speakers`.

| Audio | Model |
|---|---|
| English speech | `small.en` (the default) |
| English speech over music | `medium.en` |
| Another language | `small --language xx` (a `.en` model would translate it) |
| Heavy jargon, still wrong | `medium.en`, then fix captions from the script (below) |

```bash
npx hyperframes transcribe assets/voiceover.wav --model medium.en
```

The transcript lands in `assets/transcript.json`; the command prints the path.
