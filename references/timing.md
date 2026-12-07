# Timing: scene starts, word timings and the root duration

The voice sets the clock. You need two things from it: **when each line starts** (scene
boundaries) and **when each word is said** (captions and cuts inside a line).

## 1. Scene boundaries: write them while generating, don't guess them later

Whatever makes the voice knows exactly where each line starts. Record it in
`assets/segments.json` as you generate, and scene boundaries are exact, with no anchor
drift when the voice or model changes:

```json
[
  {"id": "l1", "text": "How much did you build this year?", "start": 0.00, "end": 2.31},
  {"id": "l2", "text": "One command reads it.",               "start": 2.91, "end": 4.40}
]
```

- `scripts/vo.py` writes it, along with `words.json`, for both Kokoro (the default) and
  ElevenLabs.
- In a local `generate_vo.py` ([local-tts.md](local-tts.md)), keep a running total:
  `start = sum(len(chunk) for chunk in previous) / sr`, add each chunk's length and the
  `silence_ms` gap, and dump the list next to the wav.
- HeyGen voice through `/media-use` returns word timestamps directly.

Then each scene's `data-start` is its line's start minus a small lead (0.1–0.45 s), and
its `data-duration` runs to 0.2–0.5 s after its line ends. To cut inside a line, cut
0.1–0.5 s *before* the word that names the next thing.

## 2. Word timings for captions

- ElevenLabs `/with-timestamps` and HeyGen voice give word timings. Use them.
- For a local voice or a recording: `npx hyperframes transcribe assets/voiceover.wav`
  (writes `assets/transcript.json`). Model choice and the quirk patterns are in
  [whisper-guide.md](whisper-guide.md).
- Captions show the **script's** words at the transcript's times. Whisper mishears
  product names; your script doesn't.

## 3. The root duration

Take it from the audio file, not from the last word: the last word's end drops trailing
silence, and Whisper can invent words over a silent tail.

```bash
npx hyperframes audio assets/voiceover.wav --json   # or:
ffprobe -v error -show_entries format=duration -of csv=p=0 assets/voiceover.wav
```

Root `data-duration` = the voice's duration plus the lockup hold (2–3 s), not less.

## Fallback: anchors on a single recording

When the source is one recorded take with no segment data, find scene boundaries from
the transcript with anchor phrases (3–4 common words that open each scene):

```python
"""recalibrate.py: scene starts from assets/transcript.json anchors."""
import json, pathlib, subprocess
base = pathlib.Path(__file__).parent
words = json.loads((base / "assets" / "transcript.json").read_text())
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
      "format=duration", "-of", "csv=p=0", str(base / "assets" / "voiceover.wav")]))

anchors = ["phrase that opens scene two", "phrase that opens scene three"]
scenes = ["s1-hook", "s2-proof", "s3-lockup"]  # compositions/ names

starts = [0.0]
for a in anchors:
    want = a.lower().split()
    for i in range(len(words)):
        got = [w["text"].lower().strip(".,—'-") for w in words[i:i + len(want)]]
        if got == want:
            starts.append(max(0.0, round(words[i]["start"] - 0.3, 2)))
            break
    else:
        print(f"NOT FOUND: {a!r}: print the words around where you expect it")
for name, s, e in zip(scenes, starts, starts[1:] + [dur]):
    print(f'{name:<16} data-start="{s}" data-duration="{round(e - s, 2)}"')
print(f'root data-duration="{round(dur + 2.5, 2)}"  (voice + lockup hold)')
```

Re-run it after every new take: timings move with every voice, model or script change.
