#!/usr/bin/env python3
"""Make a film's music bed and sound effects in code, from the same times as the picture.

    uv run --with numpy scripts/synth.py sound.json assets/sound.wav   # or: pip install numpy

sound.json (write it from your scene generator, so sound and picture share one schedule):
{
  "duration": 38.0,                 # seconds
  "bed": {"bpm": 128, "intro_beats": 4, "lockup": 34.5, "hits": [19.2, 20.1]},
  "events": [{"t": 3.10, "sfx": "click"}, {"t": 6.40, "sfx": "whoosh"},
             {"t": 7.00, "sfx": "blip", "n": 2}, {"t": 9.0, "sfx": "stamp"}]
}

"bed" is optional: a four-on-the-floor bed (kick, off-beat hat, clap from the second
bar, bass plucks, one pad chord per bar, Am-F-C-G) with a held pad before it starts, extra
hits at "hits", and one ringing chord from "lockup". Leave it out for SFX only.

SFX: click (key or UI), blip (n = rising step), whoosh (peaks on t: put t on the cut),
thunk, whirr, dot (printer dot, "dots" = loudness), tear, brick, impact, stamp, pop.
Every effect lands on the frame it names; a hit reads best one frame after its picture.

Masters to -16 LUFS, true peak -1.5 dB, with a short fade-out. Needs numpy and ffmpeg.
Seeded, so the same file in gives the same sound out.
"""
import json, pathlib, subprocess, sys
import numpy as np

SR = 44100
rng = np.random.default_rng(7)


def env(dur, decay):
    t = np.arange(int(dur * SR)) / SR
    return t, np.exp(-t * decay)


def noise(n):
    return rng.uniform(-1, 1, n)


# --- instruments -----------------------------------------------------------------------
def kick(g=1.0):
    t, e = env(0.35, 9)
    return g * np.sin(2 * np.pi * (45 * t + 90 * (1 - np.exp(-t * 30)) / 30)) * e   # 135 -> 45 Hz sweep


def hat(g=0.18):
    t, e = env(0.06, 60)
    return g * np.diff(noise(len(t) + 1)) * e                                        # crude high-pass


def clap(g=0.4):
    t, e = env(0.25, 14)
    bursts = sum(np.where(t >= d, np.exp(-(t - d) * 80), 0) for d in (0, .012, .024))
    return g * noise(len(t)) * bursts * e


def pluck(hz, g=0.22):
    t, e = env(0.25, 7)
    return g * (np.sin(2 * np.pi * hz * t) + .35 * np.sin(4 * np.pi * hz * t)) * e


def pad(hzs, dur, g=0.07):
    t = np.arange(int(dur * SR)) / SR
    a = np.minimum(1, t / 0.4) * np.clip((dur - t) / 0.6, 0, 1)
    s = sum(np.sin(2 * np.pi * h * t + i) + .3 * np.sin(2 * np.pi * h * 1.003 * t) for i, h in enumerate(hzs))
    return g * a * s / len(hzs)


# --- effects ---------------------------------------------------------------------------
def click(g=0.3):
    t, _ = env(0.02, 0)
    hz = rng.uniform(1500, 2600)
    return g * (noise(len(t)) * .5 * np.exp(-t * 400) + np.sin(2 * np.pi * hz * t) * np.exp(-t * 300))


def blip(n=0, g=0.18):
    t, e = env(0.09, 40)
    return g * np.sin(2 * np.pi * note(76 + 2 * n) * t) * e


def whoosh(g=0.22, dur=0.28):
    n = int(dur * SR)
    u, x, y = np.arange(n) / n, noise(n), np.zeros(n)
    for i in range(1, n):                                   # a low-pass that opens across the sweep
        y[i] = y[i - 1] * (.95 - .6 * u[i]) + x[i] * (.05 + .6 * u[i])
    return g * y * np.sin(np.pi * u)


def thunk(hz=90, dur=0.08, g=0.5):
    t, e = env(dur, 6 / dur)
    return g * (np.sin(2 * np.pi * hz * t) + .3 * noise(len(t)) * np.exp(-t * 80)) * e


def whirr(hz=120, dur=0.3, g=0.12):
    t = np.arange(int(dur * SR)) / SR
    return g * (np.sign(np.sin(2 * np.pi * hz * t)) * .5 + .5 * noise(len(t))) * np.sin(np.pi * t / dur)


def dot(dots=4):
    t = np.arange(int(0.006 * SR))
    hz = 2300 + rng.uniform(-200, 200)
    return (0.09 + 0.05 * dots) * (0.6 * np.sin(2 * np.pi * hz * t / SR) + 0.5 * noise(len(t))) * np.exp(-t / 14)


def tear(g=0.5):
    n = int(0.45 * SR)
    u, x, y = np.arange(n) / n, noise(n), np.zeros(n)
    for i in range(1, n):
        y[i] = .7 * y[i - 1] + .3 * x[i]
    y *= np.where(rng.random(n) < .004, 3, 1) * (1 - u) ** 1.5
    return g * y + np.pad(thunk(60, .12, .4), (0, max(0, n - int(.12 * SR))))[:n]


def brick(g=0.34):
    return thunk(rng.uniform(150, 240), .06, g) + .3 * g * noise(int(.06 * SR)) * np.exp(-np.arange(int(.06 * SR)) / SR * 70)


def impact(g=0.8):
    a, b = thunk(55, .5, g), noise(int(.9 * SR)) * np.exp(-np.arange(int(.9 * SR)) / SR * 5) * .4 * g
    a = np.pad(a, (0, len(b) - len(a)))
    return a + b


def stamp(g=0.6):
    a = thunk(70, .18, g)
    a[:int(.08 * SR)] += noise(int(.08 * SR)) * .3 * g * np.exp(-np.arange(int(.08 * SR)) / SR * 60)
    return a


def pop(g=0.3):
    t, e = env(0.12, 30)
    return g * np.sin(2 * np.pi * (300 + 900 * np.exp(-t * 40)) * t) * e


SFX = {"click": click, "blip": blip, "whoosh": whoosh, "thunk": thunk, "whirr": whirr, "dot": dot,
       "tear": tear, "brick": brick, "impact": impact, "stamp": stamp, "pop": pop}


def note(m):
    return 440 * 2 ** ((m - 69) / 12)


def place(buf, t, sig):
    i = int(t * SR)
    if i < 0:
        sig, i = sig[-i:], 0
    j = min(len(buf), i + len(sig))
    if j > i:
        buf[i:j] += sig[:j - i]


def bed(buf, cfg, dur):
    b = 60 / cfg.get("bpm", 128)
    intro = cfg.get("intro_beats", 4)
    lock = cfg.get("lockup", dur - 3)
    bars = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [55, 60, 64]), (55, [55, 59, 62])]  # Am F C G
    place(buf, 0, pad([note(n) for n in (57, 60, 64, 69)], intro * b + .3, .16))
    beat = intro
    while beat * b < lock:
        t = beat * b
        place(buf, t, kick(.9 if beat % 4 == 0 else .7))
        place(buf, t + b / 2, hat())
        if beat % 2 == 1 and beat >= intro + 7:
            place(buf, t, clap(.22))
        root, chord = bars[((beat - intro) // 4) % 4]
        for half in (0, .5):
            place(buf, t + half * b, pluck(note(root - 12)))
        if (beat - intro) % 4 == 0:
            place(buf, t, pad([note(n) for n in chord], 4 * b))
        beat += 1
    for t in cfg.get("hits", []):
        place(buf, t, clap(.45))
        place(buf, t, kick(1.0))
    place(buf, lock, kick(1.0))
    place(buf, lock, pad([note(n) for n in (45, 57, 60, 64, 69)], dur - lock + .5, .2))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    cfg = json.loads(pathlib.Path(sys.argv[1]).read_text())
    dur = float(cfg["duration"])
    buf = np.zeros(int((dur + 1) * SR))
    if cfg.get("bed"):
        bed(buf, cfg["bed"], dur)
    for ev in cfg.get("events", []):
        fn = SFX[ev["sfx"]]
        kw = {k: v for k, v in ev.items() if k not in ("t", "sfx")}
        sig = fn(**kw)
        place(buf, ev["t"] - (len(sig) / SR * .8 if ev["sfx"] == "whoosh" else 0), sig)
    buf = buf[:int(dur * SR)]
    buf *= .85 / (np.abs(buf).max() or 1)
    out = pathlib.Path(sys.argv[2])
    out.parent.mkdir(parents=True, exist_ok=True)
    raw = out.with_suffix(".raw.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", str(raw)],
                   input=buf.astype(np.float32).tobytes(), check=True)
    fade = max(0, dur - 1.2)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af",
                    f"afade=t=out:st={fade:.2f}:d=1.2,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,"
                    "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", str(out)], check=True)
    raw.unlink()
    print(f"{dur:.2f} s -> {out}")


if __name__ == "__main__":
    main()
