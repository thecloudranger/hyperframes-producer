#!/usr/bin/env python3
"""Generate a voiceover one line at a time, with line and word timings.

    python3 scripts/vo.py script.json                                  # free, local (Kokoro)
    python3 scripts/vo.py script.json --engine elevenlabs --voice ID --tempo 1.1

script.json: [{"id": "l1", "text": "How much did you build this year?"}, ...]

Engines
  kokoro (default)  Free and local, through `npx hyperframes tts`; word timings from
                    `npx hyperframes transcribe` (also local). Needs the kokoro-onnx Python
                    package once: `pip install kokoro-onnx soundfile`, or point
                    HYPERFRAMES_PYTHON at a venv that has it. --voice defaults to am_michael;
                    `npx hyperframes tts --list` shows all 12.
  elevenlabs        Your own ELEVENLABS_API_KEY from the shell (never written to the
                    project). Word timings come back with the audio.

Writes, under --out (default assets/):
  vo/<id>.wav          each line, 48 kHz mono, sped up by --tempo with pitch kept
  vo/voiceover.wav     all lines joined with --gap seconds of silence
  segments.json        each line's start and end in voiceover.wav
  words.json           every word's start and end in voiceover.wav, spelled as in the script

Takes are cached in vo/.cache by a hash of engine, voice, settings and text, so a re-run
costs nothing and --retake regenerates only the lines you name (with a new seed).
Needs ffmpeg and ffprobe. Standard library only.
"""
import argparse, base64, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile, urllib.request

EL_API = "https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_192"


# --- ElevenLabs --------------------------------------------------------------------------
def words_from_alignment(al):
    """Turn per-character timings into per-word timings."""
    out, cur, start, end = [], "", None, None
    for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            if cur:
                out.append({"text": cur, "start": start, "end": end})
            cur, start = "", None
            continue
        if start is None:
            start = s
        cur, end = cur + ch, e
    if cur:
        out.append({"text": cur, "start": start, "end": end})
    return out


def elevenlabs(a, text, seed, audio_path):
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("--engine elevenlabs needs ELEVENLABS_API_KEY in your shell (never in the project). "
                 "Leave --engine out to use Kokoro for free.")
    settings = {"stability": a.stability, "similarity_boost": a.similarity, "style": 0,
                "use_speaker_boost": True, "speed": 1.0}
    body = json.dumps({"text": text, "model_id": a.model, "voice_settings": settings, "seed": seed}).encode()
    req = urllib.request.Request(EL_API.format(voice=a.voice), data=body, method="POST",
                                 headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            res = json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs said {e.code}: {e.read().decode()[:300]}")
    audio_path.write_bytes(base64.b64decode(res["audio_base64"]))
    return words_from_alignment(res["alignment"])


# --- Kokoro ------------------------------------------------------------------------------
def hf(*args):
    r = subprocess.run(["npx", "-y", "hyperframes", *args, "--json"], capture_output=True, text=True)
    try:
        res = json.loads(r.stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError):
        sys.exit(f"hyperframes {args[0]} failed:\n{r.stderr[-800:]}")
    if not res.get("ok"):
        sys.exit(f"hyperframes {args[0]}: {res.get('error', {}).get('message', res)}")
    return res


def kokoro(a, text, seed, audio_path):
    with tempfile.TemporaryDirectory() as tmp:
        wav = pathlib.Path(tmp) / "line.wav"
        hf("tts", text, "--voice", a.voice, "--speed", str(a.speed), "-o", str(wav))
        res = hf("transcribe", str(wav), "--dir", tmp, "--model", a.asr_model)
        words = json.loads(pathlib.Path(res["transcriptPath"]).read_text())
        shutil.copy(wav, audio_path)
    return [{"text": w["text"], "start": w["start"], "end": w["end"]} for w in words]


# --- shared ------------------------------------------------------------------------------
def script_spelling(text, heard):
    """Captions use the script's words; keep the transcript's times when the counts match."""
    said = text.split()
    if len(said) != len(heard):
        return heard
    return [{**w, "text": s} for w, s in zip(heard, said)]


def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(path)]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script")
    ap.add_argument("--engine", choices=["kokoro", "elevenlabs"], default="kokoro")
    ap.add_argument("--voice", help="Kokoro voice (default am_michael) or ElevenLabs voice id")
    ap.add_argument("--tempo", type=float, default=1.0, help="speed-up after generation, e.g. 1.1")
    ap.add_argument("--gap", type=float, default=0.35, help="silence between lines in voiceover.wav")
    ap.add_argument("--out", default="assets")
    ap.add_argument("--retake", nargs="*", default=[], help="line ids to regenerate")
    ap.add_argument("--speed", type=float, default=1.0, help="Kokoro: speaking speed")
    ap.add_argument("--asr-model", default="small.en", help="Kokoro: transcribe model (small for non-English)")
    ap.add_argument("--model", default="eleven_v4", help="ElevenLabs: use the newest model your plan has")
    ap.add_argument("--stability", type=float, default=0.5, help="ElevenLabs")
    ap.add_argument("--similarity", type=float, default=0.75, help="ElevenLabs")
    a = ap.parse_args()
    if a.engine == "elevenlabs" and not a.voice:
        sys.exit("--engine elevenlabs needs --voice <voice id>")
    a.voice = a.voice or "am_michael"
    gen = kokoro if a.engine == "kokoro" else elevenlabs
    ext = "wav" if a.engine == "kokoro" else "mp3"
    knobs = [a.speed] if a.engine == "kokoro" else [a.model, a.stability, a.similarity]

    lines = json.loads(pathlib.Path(a.script).read_text())
    out = pathlib.Path(a.out)
    vo, cache = out / "vo", out / "vo" / ".cache"
    cache.mkdir(parents=True, exist_ok=True)
    takes_file = cache / "takes.json"
    takes = json.loads(takes_file.read_text()) if takes_file.exists() else {}

    segments, words, t = [], [], 0.0
    for n, line in enumerate(lines):
        lid, text = line["id"], line["text"]
        if lid in a.retake:
            takes[lid] = takes.get(lid, 0) + 1
        seed = 1000 + takes.get(lid, 0)
        h = hashlib.sha256(json.dumps([a.engine, a.voice, knobs, text, seed]).encode()).hexdigest()[:16]
        src, meta = cache / f"{h}.{ext}", cache / f"{h}.json"
        if not src.exists():
            print(f"{lid}: generating ({a.engine})")
            meta.write_text(json.dumps(gen(a, text, seed, src)))
        else:
            print(f"{lid}: cached")
        wav = vo / f"{lid}.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af", f"atempo={a.tempo}",
                        "-ar", "48000", "-ac", "1", str(wav)], check=True)
        d = duration(wav)
        segments.append({"id": lid, "text": text, "start": round(t, 3), "end": round(t + d, 3)})
        for w in script_spelling(text, json.loads(meta.read_text())):
            words.append({"line": lid, "text": w["text"],
                          "start": round(t + w["start"] / a.tempo, 3), "end": round(t + w["end"] / a.tempo, 3)})
        t += d + (a.gap if n < len(lines) - 1 else 0)
    takes_file.write_text(json.dumps(takes))

    args, filt = [], []
    for n, s in enumerate(segments):
        args += ["-i", str(vo / f"{s['id']}.wav")]
        filt.append(f"[{n}:a]apad=pad_dur={a.gap if n < len(segments) - 1 else 0}[a{n}]")
    concat = "".join(f"[a{n}]" for n in range(len(segments))) + f"concat=n={len(segments)}:v=0:a=1[out]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args, "-filter_complex", ";".join(filt + [concat]),
                    "-map", "[out]", str(vo / "voiceover.wav")], check=True)
    (out / "segments.json").write_text(json.dumps(segments, indent=1))
    (out / "words.json").write_text(json.dumps(words, indent=1))
    print(f"{len(segments)} lines, {t:.2f} s -> {vo / 'voiceover.wav'}, segments.json, words.json")


if __name__ == "__main__":
    main()
