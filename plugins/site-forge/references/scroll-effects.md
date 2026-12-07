# Scroll Effects — scrub sequences, before/after, and the perf rules

Heavy, high-impact scroll moments. These are **optional capabilities** — use one
as a centerpiece when the brief earns it, not all of them on every site. Read
the [Performance rules](#perf) before adding more than one.

## Contents
- [Canvas image-sequence scrubber (Apple-style)](#scrub)
- [Transformation hero: one real photo becomes a scrubbed before-to-after](#transform)
- [Before / after clip-path wipe](#before--after-clip-path-wipe)
- [Scroll UI — progress bar + back-to-top ring](#scroll-ui--progress-bar--back-to-top-ring)
- [Scroll-driven fill on a TALL section](#tall-fill)
- [Performance rules — read before stacking effects](#perf)
- [Step-driven stories: measure on scroll, never a 1px IntersectionObserver band](#step-stories)

<a id="scrub"></a>
## Canvas image-sequence scrubber

Scrub through a sequence of JPEG frames tied to scroll — the "cinematic" Apple
product-page effect. Key decisions that make it robust:
- **Draw pre-extracted JPEG frames to a canvas — never scrub `video.currentTime`.**
  This is the whole reason the technique exists: mobile browsers (iOS Safari
  especially) stall or render blank on programmatic `currentTime` seeks, so a
  video scrubber that looks fine on desktop ships broken on phones. Frames drawn
  to a canvas scrub reliably everywhere. Export ~60–90 frames from a short clip
  (see `references/images.md` for the ffmpeg extract).
- **Build the ScrollTrigger immediately** and draw the *nearest already-loaded*
  frame, so scrubbing works while frames are still streaming in — never gate the
  build on "all frames loaded" (that race often never fires).
- **Lazy-boot the frame loader** via IntersectionObserver with `rootMargin`
  ~200px so the sequence preloads just before the section arrives, not on page
  load. (A bigger margin like 700px is fine when you want a longer head start;
  200px is the floor that still feels instant.)
- **Re-size the canvas defensively — the boot can win a race with layout.** The
  IntersectionObserver may fire before the section's height settles, so the very
  first `sizeCanvas()` reads a tiny (or zero) `clientWidth` and the backing store
  ends up too small, leaving the frame blurry or absent. Guard for it: re-size
  whenever `canvas.width < canvas.clientWidth * dpr`, and **redraw the current
  frame on every image `onload`** so a late-correct size repaints. Always wire
  `im.onerror` to `console.warn` (a missing frame should surface, not silently
  hold the sequence), and NaN-guard `data-frame-count` (`Number(...) || fallback`)
  so a typo'd attribute degrades to a default instead of looping `NaN` times.
- **If your scrub markup wraps the frames in a track / pinned element, give it a
  dedicated class like `.frames-track` — never the bare `.track`.** That name
  collides with the back-to-top progress ring's faint `.track` circle below, and
  one rule will silently restyle the other.

```js
(() => {
  const section = document.querySelector('.scrub');
  const canvas = document.getElementById('scrubCanvas');
  if (!section || !canvas) return;
  const ctx = canvas.getContext('2d', { alpha: false });
  const COUNT = 80;                                   // number of frames
  const url = i => `seq/frame_${String(i + 1).padStart(3, '0')}.jpg`;
  const frames = [], loaded = [], state = { i: 0 };

  function nearestLoaded(idx) {                        // fallback while streaming
    if (loaded[idx]) return idx;
    for (let d = 1; d < COUNT; d++) { if (loaded[idx - d]) return idx - d; if (loaded[idx + d]) return idx + d; }
    return -1;
  }
  function draw(req) {                                 // cover-fit draw
    const idx = nearestLoaded(Math.max(0, Math.min(COUNT - 1, req | 0)));
    if (idx < 0) return;
    const img = frames[idx], cw = canvas.width, ch = canvas.height;
    const ir = img.naturalWidth / img.naturalHeight, cr = cw / ch;
    let dw, dh, dx, dy;
    if (ir > cr) { dh = ch; dw = ch * ir; dx = (cw - dw) / 2; dy = 0; }
    else { dw = cw; dh = cw / ir; dx = 0; dy = (ch - dh) / 2; }
    ctx.drawImage(img, dx, dy, dw, dh);
  }
  function sizeCanvas() {
    const dpr = Math.min(devicePixelRatio || 1, 1.5);  // cap DPR — perf
    canvas.width = Math.round(canvas.clientWidth * dpr) || 2;
    canvas.height = Math.round(canvas.clientHeight * dpr) || 2;
    draw(state.i);
  }
  let started = false;
  function preload() {
    if (started) return; started = true;
    for (let i = 0; i < COUNT; i++) {
      const img = new Image();
      img.onload = () => { loaded[i] = true; if (i === 0) sizeCanvas(); draw(state.i); };
      img.onerror = () => {};
      img.src = url(i); frames[i] = img;
    }
    sizeCanvas();                                      // build the scrub NOW
    if (!RM) {
      gsap.to(state, { i: COUNT - 1, ease: 'none',
        scrollTrigger: { trigger: section, start: 'top top', end: 'bottom bottom', scrub: 0.4, invalidateOnRefresh: true, onUpdate: () => draw(state.i) } });
      ST.refresh();
    }
  }
  new IntersectionObserver((es, ob) => es.forEach(e => { if (e.isIntersecting) { preload(); ob.disconnect(); } }), { rootMargin: '200px' }).observe(section);  // floor that feels instant; bump toward 700px for a longer head start
  addEventListener('resize', sizeCanvas);
})();
```
The `.scrub` section is tall (e.g. `height:300vh`) with a `position:sticky`
canvas inside, so scroll distance maps to frames. If you have no video, this same
sticky-canvas slot can hold a single image with a Ken-Burns transform instead
(the `auto`-mode fallback).

<a id="transform"></a>
## Transformation hero: one real photo becomes a scrubbed before-to-after (2026-10-05)

The scrubber above plays frames; the hard part is MAKING frames that read as one continuous shot of a
real place changing (bare yard to finished pool, gutted room to staged, cluttered garage to empty).
Black Line Ops' `scroll-scrub-hero` (github.com/Black-Line-Ops/scroll-scrub-hero, MIT, v1.3.1, read
Oct 5 2026) solves it with a **keyframe chain**: a chat model writes a storyboard of 4 to 8 states,
an image model edits each state FROM THE ORIGINAL PHOTO and the previous state (both inputs: original
only loses continuity, previous only drifts), a person approves a contact sheet, then a first/last-
frame video model fills the motion between each pair, and the clips are cut to numbered frames.
One long generated video drifts; independent frames strobe; the chain is the middle path.

**It is not free as shipped.** It runs only through kie.ai (a paid reseller): Kling 3.0 at $0.07/s
std, $0.09/s pro, about **$2.55 for a 6-state pro hero** (their cost table, quoting kie.ai's own
pages). Kling's own free tier is a NO in `free-media-library.md`. The free route (Flow TESTED Oct 5, below):
- keyframes: Gemini image editing from the client's photo (Google doesn't claim the output);
- in-betweens: Google Flow "Frames to Video" (first and last frame, Veo 3.1). **Confirmed by Adam
  from his own use (Oct 5 2026): 50 free credits a day, Veo 3.1 Fast 20 a clip** (so two Fast clips
  a day; third-party sites put Veo 3.1 Lite at 10, so four tweens a day, quality untested). Also
  worth an experiment: Wan 2.1 FLF2V (Apache-2.0 per its model card) on a free Hugging Face Space,
  quality unknown; its card says Chinese prompts work best;
- frames: ours. This Mac's ffmpeg 4.3.2 has NO libwebp encoder (their `build-frames.mjs` refuses
  without it), so extract PNGs with ffmpeg and write WebP with Pillow.

**Wan 2.2 first/last frame on a free Hugging Face Space, TESTED Oct 5 2026.** Weights Apache-2.0 (Wan2.1-FLF2V
and Wan2.2-I2V model cards); Space `multimodalart/wan-2-2-first-last-frame` (Lightning LoRA, 8 steps),
called with no account through its Gradio API by `scripts/wan-flf.py <start> <end> "<prompt>" <out.mp4>
[seconds]`. **Free, not unlimited**: Hugging Face's own ZeroGPU doc gives 2 min of GPU a day with no
account, 5 min with a free account, 40 min on PRO ($9/mo), resetting 24 h after first use. One 3 s
clip took 48 s end to end, so roughly 2 clips a day anonymously and 6 with a free account. What it
returns needs work before it's a hero: **832x560 at 16 fps**, both ends pop (frame 0 and the last are
the sharp input photo; frame 0 to 1 measured 5.65 against a ~1.0 step), and the Space's encoder
pulses every 12 frames. `scripts/make-loop.py <clip> <out.mp4>` fixes all of it locally: drops 2
frames per end, smooths the pulse (atadenoise), splices a frame-exact loop (the last k frames fade
into the first k), interpolates to exactly 2x fps over three copies and keeps the middle one, scales
to 1920 wide and writes a poster. Measured: the loop jump went from 8.31 to 1.42 against a 0.26
median step and a 0.83 max. Same image as first AND last frame gives a looping hero clip with
gentle motion (roofers barely moved: ask for a slow camera push or a named motion).

**First transformation hero, Oct 5 2026 (`~/money/video/scrub-pool/`, demo page in `demo/`).** Four Gemini
stills (bare my state yard, dug, shell, finished pool) each made by editing the previous one in one chat,
then three Wan clips through Adam's account (`~/.cache/huggingface/token`; ~45 s each, 3 s, 864x480 at
16 fps), cut by `scripts/scrub-frames.py` into 145 WebP frames at 1280 wide, 13 MB. What it taught:
- **Wan's 8-step Space POPS rather than builds** when two stills differ a lot: grass to dug hole in a
  few frames, then it holds (the repo's "lens switch"). Clip 3 (deck in, water fills) was the most
  gradual. Smaller changes per still are the fix: more stages, one change each.
- **Gemini drifted the camera between stills 2 and 3** (house lower and larger), and Wan rendered that
  as a camera jump mid-clip. Check every still against still 1 for framing before spending a clip.
- **The Space reserves 180 s of quota per call** (actual use ~45 s), so a free account (300 s) passes
  about 3 calls a day; with no account the 180 s check fails once anything is used.
- 13 MB is a demo weight, not a site weight: ship ~960 wide and fewer frames on phones.
- **Adam's verdict, 12:14 PM EDT: "that was terrible ... we'll be using flow."** Wan is OUT for
  transformation heroes; Google Flow (Veo 3.1 Frames to Video) is the tool. `wan-flf.py` and
  `make-loop.py` stay for subtle looping clips only.

**The Flow route, TESTED Oct 5 2026 (12:15 to 1:05 PM EDT): ONE first/last-frame clip covers the
whole build, and it works.** Same project folder, `flow/pool-v2.mp4`, demo rebuilt on it.
- **Flow (flow.google.com) is now an agent chat**, not a Frames to Video form. Set the defaults first
  under the composer's settings icon (video: 16:9, x1, model menu offers Omni 1.1 Flash, Veo 3.1 Lite,
  Fast, Quality), keep "Confirm before generating: Always" so every spend shows its price, attach the
  start still then the end still with the composer's attach button (asset picker, "Add to prompt", in
  that order), and say which is FIRST and which is LAST in the prompt. It answered "costing 20
  credits?" for one 8 s Veo 3.1 Fast clip; high demand queues it, about 1 to 2 min end to end.
- **Uploading into Flow from automation:** it creates its file input only when Upload is clicked, so
  hook `HTMLInputElement.prototype.click` to append the input to the page and label it, then `find` +
  `file_upload`. (Recipe in the session transcript of Oct 5; it's ten lines.)
- **Clip 1 failed on framing, not on Veo.** The end still (a separate Gemini image) was framed slightly
  wider than the start still, and Veo bridged the two by a cross-dissolve at ~4 s with a ghosted house,
  then sat on the finished pool for the last 3.5 s. Its shell was kidney-shaped and morphed to a
  rectangle. **The fix: make the end still BY EDITING THE START STILL in Flow** (Nano Banana 2, prompt
  "keep the exact same camera position, lens, framing and crop ... only change the middle of the
  lawn"). House, fence and palm landed on the same pixels. It generated without asking for credits;
  whether image edits cost anything wasn't confirmed.
- **Pace it in the prompt by the second** ("seconds 0 to 2 an excavator digs a rectangular hole exactly
  where the pool will be; 2 to 4 a rectangular concrete shell with the same shape as the final pool;
  4 to 6 coping and deck; 6 to 8 it fills, the chairs appear"; plus "no camera movement, no zoom, no
  cuts, no dissolves"). Clip 2 followed it: excavator, forms, shell, deck, water, chairs across all 8 s,
  camera locked. Its one artefact: the excavator fades in and out as a ghost over ~4 frames each and
  motion-blurs while it swings, which reads as time-lapse.
- **The free download is 720p** (1280x720, 24 fps, 192 frames, ~3 MB, with an AAC track); 1080p and 4K
  are behind Upgrade. Flow's own download menu (arrow at top of the open clip, then 720p) saved it
  straight to ~/Downloads, and the extension kept working afterwards: a native menu click is not the
  injected fetch + `<a download>` that bricked it on Sep 3.
- Cut with `scrub-frames.py --raw` (Veo has no encoder pulse, and the denoise would ghost real motion):
  192 frames at 1280 wide, 20.1 MB, 105 KB each. Too heavy for a live page: a phone set near 720 wide
  and a lower WebP quality is the production step.
- **Solve the caption scrim over every frame** (`scrim-solve.py` in the project: maps the caption box
  through the canvas's cover-fit at 1440x900 and 390x844, blends in sRGB, 98th percentile of a 1.5 px
  blur): the finished white deck needs **.524 black** under white body text. A full-width .55 band
  dulled the money shot, so desktop got a corner ellipse (`radial-gradient(ellipse 933px 400px at 0
  100%, rgba(0,0,0,.55) 75%, transparent)`, its solid core sized to the widest caption measured in
  the page) and phones keep the band. Shorten the widest caption lines first; the scrim follows the text.
- **Adam's verdict, 1:08 PM EDT: "MUCH better perfect."** This is the method for transformation heroes:
  end still edited from the start still in Flow, one paced Veo 3.1 Fast clip, `--raw` frames, solved scrim.

**Their engineering lessons, worth taking regardless:**
- Derive the frame path from where the config script actually loaded (`new URL('.', script.src)`),
  never a hard-coded `assets/...`: that resolves against the DOCUMENT and paints a blank canvas on
  any page not at the site root, with no error.
- Frames with alpha must `clearRect` before each `drawImage`; opaque frames must not (it costs a
  clear per frame for nothing). Get it wrong and the subject drags a trail.
- About 2vh of scroll per frame feels natural (250 frames wants a 500 to 600vh section).
- A generated segment counts as done only when its file is on disk, and the frame builder re-checks
  the storyboard's segment list itself and refuses a gap ("a guarantee enforced at one end only is
  not enforced"). The last frame of clip N equals the first of clip N+1: drop it, or the scrub
  holds.
- Measure every join between clips (their `seams.mjs`) and re-make only the bad segment.

**Using it on a real business (Adam's call, Oct 5 2026):** generated imagery is fine in demos and
promos, because when selling there often are no client photos yet; whether it stays on the live site
is the client's decision. The bar is that it looks great, every time. What still holds: never caption
a generated "after" as a specific finished job of theirs (the copy describes the service), and when
the client has real before/after photos, those go in the wipe below.

<a id="beforeafter"></a>
## Before / after clip-path wipe

Two stacked images; scroll wipes the "after" over the "before" via an animated
`clip-path: inset(…)`, with a draggable-looking edge line that tracks the seam.
Pin the section (`height:200vh`, sticky inner) so the wipe spans real scroll.
```js
(() => {
  const after = document.querySelector('.ba-after'), edge = document.querySelector('.ba-edge'), baEl = document.querySelector('.ba');
  if (!after || !baEl) return;
  if (RM) { after.style.clipPath = 'inset(0 0 0 0)'; return; }   // static: show "after"
  let baW = baEl.clientWidth;
  addEventListener('resize', () => { baW = baEl.clientWidth; });
  const s = { p: 0 };
  gsap.to(s, { p: 1, ease: 'none', scrollTrigger: {
    trigger: '.ba-sec', start: 'top top', end: 'bottom bottom', scrub: .5, invalidateOnRefresh: true,
    onUpdate: () => {
      after.style.clipPath = `inset(0 0 0 ${(1 - s.p) * 100}%)`;
      edge.style.transform = `translateX(${(1 - s.p) * baW}px)`;
      edge.style.opacity = (s.p > 0.01 && s.p < 0.99) ? '1' : '0';
    }
  }});
})();
```
This shines when the two images are a genuine transformation (worn→new,
before→after, day→night). Generate the pair with the same-base edit trick in
`references/ai-media.md` so they register perfectly.

<a id="scrollui"></a>
## Scroll UI — progress bar + back-to-top ring

The standard award-site scroll chrome: a thin bar across the top that fills as
you read, and a circular back-to-top button whose ring mirrors the same
fraction. It's cheap, it's expected on a polished site, and it gives the page a
sense of length and place. Two behaviours carry it:
- **The button appears only after you've scrolled** (~500px), never at the very
  top — a back-to-top control at the top is noise. Reveal it by toggling a
  `.show` class, not by animating from zero, so it can't flicker on at `y=0`.
- **Scroll-to-top routes through Lenis when present** so the trip uses the same
  smooth-scroll engine as the rest of the page (`window.__lenis`); fall back to
  native `scrollTo({behavior:"smooth"})` when Lenis isn't on the page.

Precompute the ring circumference once (`2π × r`, with `r=22` here) and set it as
the `stroke-dasharray`; then drive a single `stroke-dashoffset` from full to zero
as progress goes 0→1. Run the whole thing off one **passive** scroll listener —
it only reads `scrollY` and writes transforms, so it must never block scrolling.

```js
(() => {
  const prog = document.querySelector('.scroll-prog');
  const toTop = document.querySelector('.to-top');
  const bar  = toTop && toTop.querySelector('.bar');
  if (!prog || !toTop || !bar) return;
  var C = 2 * Math.PI * 22;                 // ring circumference (r = 22)
  bar.style.strokeDasharray = C;
  addEventListener('scroll', () => {
    var p = Math.min(1, scrollY / (document.documentElement.scrollHeight - innerHeight));
    prog.style.transform = 'scaleX(' + p + ')';
    bar.style.strokeDashoffset = C * (1 - p);
    toTop.classList.toggle('show', scrollY > 500);
  }, { passive: true });
  toTop.addEventListener('click', () => {
    window.__lenis ? __lenis.scrollTo(0) : scrollTo({ top: 0, behavior: 'smooth' });
  });
})();
```

Markup — a fixed bar that scales from its left edge, and a button wrapping an SVG
with two concentric circles (a faint `.track` and an accent `.bar`). Rotate the
SVG `-90deg` so the ring starts filling from 12 o'clock. The button is hidden by
default and revealed only by `.to-top.show`:
```html
<div class="scroll-prog" aria-hidden="true"></div>
<button class="to-top" aria-label="Back to top">
  <svg viewBox="0 0 50 50">
    <circle class="track" cx="25" cy="25" r="22"></circle>
    <circle class="bar"   cx="25" cy="25" r="22"></circle>
  </svg>
</button>
```
```css
.scroll-prog { position: fixed; top: 0; left: 0; right: 0; height: 3px;
  background: var(--accent); transform-origin: 0 50%; transform: scaleX(0); z-index: 60; }
.to-top { position: fixed; bottom: 24px; right: 24px; opacity: 0; pointer-events: none;
  transition: opacity .3s; z-index: 60; }
.to-top.show { opacity: 1; pointer-events: auto; }
.to-top svg { transform: rotate(-90deg); }                  /* ring starts at top */
.to-top .track { fill: none; stroke: rgba(255,255,255,.15); stroke-width: 3; }
.to-top .bar   { fill: none; stroke: var(--accent); stroke-width: 3; stroke-linecap: round; }
```
Note the `.track` class here is the back-to-top ring's faint circle — keep the
canvas scrubber's frames track on a different name (`.frames-track`) so the two
don't collide.

<a id="tall-fill"></a>
## Scroll-driven fill on a TALL section, measured against the section not the viewport
A "how it works" flow that fills in as you scroll is a staple. The trap: the
section is a short horizontal row on desktop and a tall vertical stack on mobile,
and a viewport-anchored formula that feels right on desktop finishes on mobile
while step one is still the only thing on screen.

**Wrong** — the whole progress range is a fraction of the viewport, so on a
section three screens tall it completes almost immediately:
```js
var p = (innerHeight * 0.82 - r.top) / (innerHeight * 0.44);
```

**Right** — on narrow screens divide by the SECTION's own height, so progress
tracks how far you have scrolled *through* it and the last step lights up as you
actually reach it:
```js
var r = flow.getBoundingClientRect();
var narrow = innerWidth < 900;
var p = narrow
  ? (innerHeight * 0.66 - r.top) / Math.max(1, r.height * 0.72)   // scales with the stack
  : (innerHeight * 0.82 - r.top) / (innerHeight * 0.44);
p = Math.max(0, Math.min(1, p));
flow.style.setProperty('--fill', (p*100).toFixed(1) + '%');
steps.forEach(function(s,i){ s.classList.toggle('lit', p >= (i+0.55)/steps.length); });
```
`Math.max(1, …)` guards a zero height before layout. Because the divisor is the
element's own height, the timing self-corrects when the stack gets taller (more
steps, longer copy) instead of needing a new magic number.

Always give it a `prefers-reduced-motion` branch that sets the fill to 100% and
lights every step immediately, and a hard-finish safety net so a fill can never
strand half-drawn.

<a id="perf"></a>
## Performance rules (read before stacking effects)

The fastest way to make a beautiful site feel cheap is to run every heavy effect
at once. Discipline:
- **One heavy effect per viewport.** Stagger the scrubber, the 3D, and the
  before/after down the page so only one is computing at a time. Never put two
  scrubbing canvases on screen together.
- **Lazy-init everything below the fold** with IntersectionObserver — don't
  preload a 90-frame sequence or boot a WebGL context the user may never reach.
- **Cap DPR** (`Math.min(devicePixelRatio, 1.5)`) on canvas/WebGL — retina at
  full DPR quadruples fill cost for little visible gain.
- **`will-change` is a loan, not a gift.** Add it only to elements actively
  transforming; leaving it on everything bloats GPU memory and backfires. Prefer
  toggling it on enter / off on exit.
- **`contain: paint`** on self-contained animated sections to isolate their
  repaints from the rest of the page.
- **Render on demand** for anything you drive yourself (3D, canvas) — only draw
  when visible AND something changed (a `dirty` flag), not every rAF.
- Always provide the **reduced-motion static path** — it's both accessibility
  and your low-power fallback.

<a id="step-stories"></a>
## Step-driven stories: measure on scroll, never a 1px IntersectionObserver band (agency.example, Oct 7 2026)

A "step crosses a line, the phone changes" story used an IntersectionObserver whose rootMargin made a 1px band at a
line computed from `innerHeight`. Fine in Chrome; stuck on step one in iOS Chrome (WebKit), because when the
observed viewport is even 2px shorter than `innerHeight` (toolbar showing) the band is negative and nothing ever
intersects. The fix: on scroll (rAF-throttled) take `visualViewport.height`, compute the line from the sticky
element's live `getBoundingClientRect().bottom`, and pick the last step whose top is above it. No band, no edge.
Test it at phone width in an iframe (preview.py --qa), then on a real iPhone over the LAN preview before deploying.
