# Project layout and templates

Checked against HyperFrames 0.10.x. Upstream's contract (`/hyperframes` → `SKILL.md` and
`references/format.md`) wins over anything here; `npx hyperframes check --json` prints a
`Fix:` line for most mistakes.

```
my-film/
  index.html                root: scene hosts, audio, nothing else
  compositions/
    s1-hook.html            one scene per file
    s2-terminal.html
    captions.html           every caption group, on one captions track
  assets/
    fonts/*.woff2
    vo/voiceover.wav        or vo/l1.wav, l2.wav…
    sound.wav               bed and effects from scripts/synth.py
    segments.json, words.json
  facts.json                the real numbers every scene reads
  STORYLINES.md, SPEC.md, REVIEW.md
```

## Root `index.html`

```html
<html>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="38.5"
         data-width="1080" data-height="1350">
      <div id="s1-hook" data-composition-id="s1-hook" data-composition-src="compositions/s1-hook.html"
           data-start="0" data-duration="3.2" data-track-index="1" data-track-kind="graphics"
           data-width="1080" data-height="1350" style="z-index:1"></div>
      <!-- …one host per scene… -->
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html"
           data-start="0" data-duration="38.5" data-track-index="9" data-track-kind="captions"
           data-width="1080" data-height="1350" style="z-index:50"></div>

      <audio id="vo-l1" class="clip" src="assets/vo/l1.wav" data-start="0.25" data-duration="2.31"
             data-volume="1"></audio>
      <audio id="bed" class="clip" src="assets/sound.wav" data-start="0" data-duration="38.5"
             data-volume="0.4"></audio>
    </div>
    <script>window.__timelines["main"] = gsap.timeline({ paused: true });</script>
  </body>
</html>
```

- The host's `id`, the scene root's `data-composition-id` and its `__timelines` key are the
  same string. A mismatch makes each scene wait 45 s at render, then show static frames.
- Paint order is `z-index`; `data-track-index` is only the Studio lane.
- Every `<audio>` has an `id`, or it's left out of the mix.

## A scene

```html
<template>
  <style>
    @font-face { font-family: "Display"; src: url("assets/fonts/display-900.woff2"); font-weight: 900; }
    #root { position: absolute; inset: 0; background: #0C1838; }
    #s2-title { position: absolute; left: 97px; top: 140px; font: 900 92px "Display"; color: #EAF0FB; }
  </style>
  <div id="root" data-composition-id="s2-terminal" data-width="1080" data-height="1350">
    <h1 id="s2-title" class="clip" data-start="0.1" data-duration="3.0">One command.</h1>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    tl.fromTo("#s2-title", { opacity: 0, y: 40, filter: "blur(10px)" },
              { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.3, ease: "power3.out" }, 0.1);
    tl.to("#s2-title", { opacity: 0, filter: "blur(12px)", duration: 0.18, ease: "power4.in" }, 2.9);
    window.__timelines["s2-terminal"] = tl;
  </script>
</template>
```

- Everything inside `<template>`; style the root as `#root` with `inset: 0`.
- `fromTo`, never `from`: scenes are re-seeked, and `from` drifts on seek-back.
- Exits are allowed and wanted: 40–50% shorter than the entrance, with blur or the
  scene's own move. Land the end state just before the element's `data-start +
  data-duration`.
- Prefix ids per scene (`#s2-title`). Ids must be unique across the assembled page,
  including SVG pattern and gradient ids.
- No CDN scripts per scene, no `fetch()`, no `Date.now()`, no unseeded `Math.random()`, no
  `repeat: -1`. A blinking dot is a run of explicit `tl.set` calls, not an infinite loop.
- Canvas layers: a `{ t: 0 }` proxy tweened with `ease: "none"` and an `onUpdate` that draws
  frame `t`, so any frame can be seeked.

## Captions

Only when the film has a voice (or the person asks). One file, one group per phrase,
written in the HTML, each opened and hard-killed on the timeline:

```html
<template>
  <style>
    #root { position: absolute; inset: 0; pointer-events: none; }
    .cap { position: absolute; left: 0; right: 0; bottom: 64px; margin: 0 auto; width: max-content;
           max-width: 80%; padding: 12px 26px; border-radius: 6px; background: rgba(12,24,56,.88);
           color: #EAF0FB; font: 600 42px "Voice"; opacity: 0; }
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1350">
    <div id="cap-1" class="cap clip" data-start="0.35" data-duration="1.9">How much did you build</div>
    <div id="cap-2" class="cap clip" data-start="2.95" data-duration="1.4">One command reads it.</div>
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    [["#cap-1", 0.35, 2.25], ["#cap-2", 2.95, 4.35]].forEach(([id, a, b]) => {
      tl.fromTo(id, { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.12, ease: "power2.out" }, a);
      tl.set(id, { opacity: 0, visibility: "hidden" }, b);
    });
    window.__timelines["captions"] = tl;
  </script>
</template>
```

- 3–5 words a group, one group on screen at a time, the first 0.1–0.3 s in, inside the
  80% title-safe box. Captions use the script's words at the voice's times.
- Leave a band for them: in the blueprint style the sheets scale to 85% so the pill never
  covers data.
- Prefer a ready-made style when one fits: `npx hyperframes catalog --tag caption-style --json`.

## Generator pattern

For anything over three scenes, write one Python (or Node) generator that reads
`facts.json`, `segments.json` and the style's numbers, and writes `index.html`,
`compositions/*.html` and `sound.json`. Re-running it after a new voice take re-times the
whole film. Keep files short enough to read in one pass (a few hundred lines); split a
dense scene into two hosts rather than fight `check`'s "track too dense" warning.
