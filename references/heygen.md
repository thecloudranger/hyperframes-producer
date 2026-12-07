# What HeyGen and HyperFrames add (checked against 0.10.x, December 2026)

HyperFrames is made by HeyGen. Most of it is free and local; some media routes need a
free sign-in (`npx hyperframes auth login`) and a few cost credits. `/media-use` asks
before anything paid; cap spend with `.hyperframes/credit-limit.json`.

This skill makes faceless tech videos, so anything built around a person on screen is
out.

| Capability | What it gives you | Cost | Fit for a faceless tech video |
|---|---|---|---|
| **Studio preview** (`npx hyperframes preview`) | Live preview to approve before render; `--selection` reads what the person pointed at | Free, local | Yes, the approval surface |
| **HyperFrames desktop app**, `open`, `catch-up` | Edit by pointing or typing; changes made there sync back. Run `catch-up` when a command asks | Free; Pro adds the built-in agent (Framey) | Yes, offer it for hand edits |
| `check --json` (lint, runtime, layout, contrast, craft) | The gate before preview | Free | Yes, every time |
| `snapshot --review` | Beat frames, a seam strip at every cut and a phone-size contact sheet | Free | Yes, write REVIEW.md from it |
| `timeline --json`, `history begin/end` | What plays when; undoable turns around your edits | Free | Yes, on existing projects |
| **Registry** (`catalog --query … --json`, `add`) | About 450 blocks: code typing, code diff, code highlight, diagrams, charts, transitions, caption styles | Free | **Strong**: search before hand-building a code or chart scene |
| `capture <url>` | Screenshots, fonts, colour tokens and assets from a site | Free (vision captions need a key) | **Strong** when the product has a site: show the real UI |
| `media-treatment` | Grades, grain, vignette, stylise on images and video | Free, local | For screen recordings and b-roll only |
| `tts` (Kokoro, 12 voices) | Local draft voice | Free | Yes, drafts |
| `transcribe` (Parakeet or whisper.cpp; `--engine heygen`) | Word timings | Local free; HeyGen billed | Yes |
| **HeyGen voice** (`media-use resolve --type voice`) | Voice **with word timestamps**, no transcription pass | 3 free minutes a month signed in, then credits; cloning needs a plan | Yes |
| **Music catalog** (`media-use resolve --type bgm`) | 10k+ tracks | Free signed in; generated tracks cost a few cents | Yes, when the code bed is too plain |
| SFX (bundled kit, Openverse) | Clicks, whooshes, risers, glitches | Free (credit CC BY) | Yes |
| Image search and generation | Stills and icons | Search free signed in; generation costs credits | Yes, no people |
| Generated video (`media-use generate --type video`) | 5–15 s shots from a first frame | About $0.02/s | Maybe, for abstract b-roll |
| `cloud render`, `share` | Hosted render; a review link | Paid plan; `share` free for 5 projects (`--public` is visible to anyone with the link) | Optional |
| `usage --json` | How much of your **Claude Code** limits are left (not HeyGen's) | Free, no telemetry | Run before a long build |
| Avatars, talking photos, lip sync, person cut-outs | Presenters | Paid | **Out**: no faces |

Renders: iterate with `npx hyperframes render --quality looks -o draft.mp4` (the
default), deliver with `--quality delivery`. `--format mov|webm|gif|png-sequence`,
`--resolution 4k`, `--start/--end` for a range, `-c compositions/x.html` for one scene.
Node 22.19 or newer and FFmpeg are required.
