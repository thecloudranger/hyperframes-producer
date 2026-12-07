#!/usr/bin/env python3
"""Generate a voiceover with ElevenLabs, with word timings, one line at a time.

    export ELEVENLABS_API_KEY=...          # never written to the project
    python3 scripts/el_vo.py script.json --voice VOICE_ID [--tempo 1.1] [--retake l3 l5]

script.json: [{"id": "l1", "text": "How much did you build this year?"}, ...]

Writes, under --out (default assets/):
  vo/<id>.wav          each line, 48 kHz mono, sped up by --tempo with pitch kept
  vo/voiceover.wav     all lines joined with --gap seconds of silence
  segments.json        each line's start and end in voiceover.wav
  words.json           every word's start and end in voiceover.wav

Takes are cached in vo/.cache by a hash of voice, model, settings and text, so a re-run
costs nothing and --retake regenerates only the lines you name (with a new seed).
Needs ffmpeg and ffprobe. Standard library only.
"""
import argparse, base64, hashlib, json, os, pathlib, subprocess, sys, urllib.request

API = "https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_192"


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


def synth(key, voice, model, settings, text, seed):
    body = json.dumps({"text": text, "model_id": model, "voice_settings": settings, "seed": seed}).encode()
    req = urllib.request.Request(API.format(voice=voice), data=body, method="POST",
                                 headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs said {e.code}: {e.read().decode()[:300]}")


def duration(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(path)]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script")
    ap.add_argument("--voice", required=True, help="ElevenLabs voice id")
    ap.add_argument("--model", default="eleven_v4", help="use the newest model your plan has")
    ap.add_argument("--tempo", type=float, default=1.0, help="speed-up after generation, e.g. 1.1")
    ap.add_argument("--gap", type=float, default=0.35, help="silence between lines in voiceover.wav")
    ap.add_argument("--stability", type=float, default=0.5)
    ap.add_argument("--similarity", type=float, default=0.75)
    ap.add_argument("--out", default="assets")
    ap.add_argument("--retake", nargs="*", default=[], help="line ids to regenerate")
    a = ap.parse_args()

    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("Set ELEVENLABS_API_KEY in your shell (never in the project), or draft with "
                 "`npx hyperframes tts` instead.")
    lines = json.loads(pathlib.Path(a.script).read_text())
    out = pathlib.Path(a.out)
    vo, cache = out / "vo", out / "vo" / ".cache"
    cache.mkdir(parents=True, exist_ok=True)
    settings = {"stability": a.stability, "similarity_boost": a.similarity, "style": 0,
                "use_speaker_boost": True, "speed": 1.0}

    takes_file = cache / "takes.json"
    takes = json.loads(takes_file.read_text()) if takes_file.exists() else {}
    segments, words, t = [], [], 0.0
    for n, line in enumerate(lines):
        lid, text = line["id"], line["text"]
        if lid in a.retake:
            takes[lid] = takes.get(lid, 0) + 1
        seed = 1000 + takes.get(lid, 0)
        h = hashlib.sha256(json.dumps([a.voice, a.model, settings, text, seed]).encode()).hexdigest()[:16]
        mp3, meta = cache / f"{h}.mp3", cache / f"{h}.json"
        if not mp3.exists():
            print(f"{lid}: generating")
            r = synth(key, a.voice, a.model, settings, text, seed)
            mp3.write_bytes(base64.b64decode(r["audio_base64"]))
            meta.write_text(json.dumps(words_from_alignment(r["alignment"])))
        else:
            print(f"{lid}: cached")
        wav = vo / f"{lid}.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3), "-af", f"atempo={a.tempo}",
                        "-ar", "48000", "-ac", "1", str(wav)], check=True)
        d = duration(wav)
        segments.append({"id": lid, "text": text, "start": round(t, 3), "end": round(t + d, 3)})
        for w in json.loads(meta.read_text()):
            words.append({"line": lid, "text": w["text"],
                          "start": round(t + w["start"] / a.tempo, 3), "end": round(t + w["end"] / a.tempo, 3)})
        t += d + (a.gap if n < len(lines) - 1 else 0)
    takes_file.write_text(json.dumps(takes))

    # Join the lines with silence between them.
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
