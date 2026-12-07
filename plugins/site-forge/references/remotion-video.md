# Remotion promo video — proven end-to-end pipeline (the fallback engine)

> **HyperFrames is the video engine since Wed 23 Sep 2026 (Adam's call, 2:43 PM EDT):**
> `hyperframes-video.md`. This file is the fallback, and the home of films already built in
> Remotion, the service-area route film, and Remotion-only 3D. Its "Stack decision" section
> below argues the opposite and is kept as the record of what was weighed that afternoon.

A scene-based promo with a voiceover and karaoke captions, rendered the
**macOS-safe way**. This is the exact pipeline that shipped; generalize the
names/brand. Build the video *after* the site, only if the brief wants one.

Scripts referenced here live in `${CLAUDE_SKILL_DIR}/scripts/` and take
arguments — run them, don't reimplement them.

## Contents
1. [Stack & project shape](#1-stack--project-shape)
2. [Step 1 — Voiceover (edge-tts)](#2-step-1--voiceover-edge-tts)
3. [Step 2 — Karaoke captions](#3-step-2--karaoke-captions)
4. [Step 3 — Audio mix](#4-step-3--audio-mix)
5. [Step 4 — Render (the macOS < 15 workaround)](#5-step-4--render-the-macos--15-workaround)
6. [Composition structure](#6-composition-structure)
7. [Install just-in-time](#7-install-just-in-time)

---

## 1. Stack & project shape
Remotion `4.0.481` + React `18.3.1`. Deps: `remotion`, `@remotion/cli`,
`@remotion/captions`, `@remotion/google-fonts`. A minimal project:

```
video/
├── package.json          # deps above
├── remotion.config.ts
├── tsconfig.json
├── src/
│   ├── index.ts          # registerRoot(RemotionRoot)
│   ├── Root.tsx          # <Composition> config (id, fps, size, durationInFrames)
│   ├── Promo.tsx         # the scenes + <Captions/>
│   └── captions.json     # generated (step 2)
├── public/               # images referenced via staticFile('x.jpg')
└── assets/               # vo-script.txt, vo.mp3, vo.srt, music.mp3, mixed.wav
```

Root.tsx is tiny — one `<Composition id="Promo" component={Promo}
durationInFrames={N} fps={30} width={1920} height={1080} />`. Fonts load via
`loadFont()` from `@remotion/google-fonts/<Family>` (pick distinctive fonts to
match the site's theme).

## 2. Step 1 — Voiceover (edge-tts)
Write the narration to `assets/vo-script.txt` (plain prose, ~1 short paragraph
per ~10s). Generate the audio **and** a sentence-level SRT in one call:

```bash
edge-tts --voice en-US-AndrewNeural --rate=-4% \
  --file assets/vo-script.txt \
  --write-media assets/vo.mp3 \
  --write-subtitles assets/vo.srt
```

`en-US-AndrewNeural` is a warm, credible male VO; `--rate=-4%` slows it slightly. It was
the house voice of the Remotion era ("Do not substitute"), and it stays this fallback's
default. **Superseded for new films on Sep 23 2026:** the HyperFrames kit picks a voice from a
pooled, rotated set and keeps each client on its own voice across rebuilds
(`hyperframes-video.md`, "The pools"). The lesson behind the old rule still holds whatever the
pool picks: ChristopherNeural at +8% was used once on a small-engine client and Adam's
reaction was "the vo voice is horrible? what happened, prev were always good?". Verify the
render by PITCH rather than by ear:

```bash
ffmpeg -v error -i vo.mp3 -t 8 -ac 1 -ar 22050 -f wav /tmp/v.wav -y
# autocorrelate voiced frames; median F0 should land near 110 Hz to match the fleet
```

**Write initialisms for the ear.** `A.T.V.s` is spoken as "a t v s". Write **`A T V's`**.
Same class: phone numbers are always digit-by-digit ("eight six three"), never "eight
hundred sixty three"
for gravitas. Check duration with `ffprobe -v error -show_entries
format=duration -of csv=p=0 assets/vo.mp3` and size the composition to fit
(`durationInFrames ≈ ceil(seconds * fps) + a short tail`).

## 3. Step 2 — Karaoke captions
edge-tts emits **sentence-level** cues. Convert them to **word-level**
`@remotion/captions` tokens (so words light up in sync) with the bundled script:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/build-captions.py
# reads assets/vo.srt  ->  writes src/captions.json
```

It distributes each sentence's exact `[start,end]` across its words weighted by
length — deterministic, stdlib-only, perfectly bounded to the VO. (Run it from
the video project dir, or edit its `HERE`-relative paths.)

In the composition, page the tokens and render a **readable** caption — the two
details that made captions legible over busy footage:

```tsx
import { createTikTokStyleCaptions } from '@remotion/captions';
import captionsJson from './captions.json';
const { pages } = createTikTokStyleCaptions({
  captions: captionsJson as any,
  combineTokensWithinMilliseconds: 1100, // ~one short line per page
});

// inside <Captions/>: find the active page by time, then per token:
//   color: active ? GOLD : 'rgba(255,255,255,.85)'   // karaoke highlight
// and wrap the line in a lozenge so it never washes out on bright frames:
//   backgroundColor: 'rgba(15,30,40,.74)', padding: '18px 42px',
//   borderRadius: 20, boxShadow: '0 12px 34px rgba(0,0,0,.4)'
```

The lozenge/pill background + text-shadow is the fix for "captions hard to read";
the gold-vs-white token color is the karaoke effect.

## 4. Step 3 — Audio mix
Two steps, never a fixed bed volume: render with the voice only (step 4 stitches the frames
with `assets/vo.wav`), then mix the bed under it at a MEASURED separation and remux into the
film:

```bash
bash ${CLAUDE_SKILL_DIR}/scripts/render-video.sh Promo "$PWD" assets/vo.wav out/promo.mp4 30
python3 ${CLAUDE_SKILL_DIR}/scripts/mix-measured.py --vo assets/vo.mp3 --music assets/music.mp3 \
  --mp4 out/promo.mp4 --target 10.5     # bisects the bed gain; stereo 48 kHz; loudnorm I=-16 TP=-1.5
```

`--target` is the voice-over-music separation measured in the voice's own gaps: about 7.5 dB
reads as a present bed, 10.5 dB is "a little quieter" (the tour-company build), 10 dB on the seafood build
(`~/money/seafood-demo/video/render.sh` runs exactly this pair). The old one-step
`mix-audio.sh` (music at a fixed `volume=0.20`, then `loudnorm=I=-14`) is retired: it gave
21 dB of separation (the bed inaudible) and mono. (Loudness targets differ by engine: this
tool normalizes to -16 LUFS, the HyperFrames kit's `finish` to -14.) **Do not** put `<Audio>`
in the composition — audio is muxed in post, which is also what dodges the macOS bug.

**`amix` has no `normalize=0` on older ffmpeg** (e.g. 4.3.x): passing it aborts
with `Error initializing complex filters / Option not found`. The trap is that
`amix` *always* normalizes by halving every input, so the obvious "fix" (drop the
option) leaves the whole mix — voice included — too quiet; a too-quiet bed is the
tell that someone worked around it wrong. To mix a bed **under** a voiceover
without `normalize`: pre-attenuate the music, let `amix` halve both, then push the
sum back up so the VO returns to full while the pre-set music sits audibly beneath
it:

```bash
ffmpeg -i vo.mp3 -i music.mp3 \
  -filter_complex "[1:a]volume=0.28[m];[0:a][m]amix=inputs=2:duration=first,volume=2[a]" \
  -map "[a]" mixed.wav
```

## 5. Step 4 — Render (the macOS < 15 workaround)
**Why this is non-obvious:** on macOS older than 15 (Sequoia), a direct
`remotion render <Comp> out.mp4` **aborts** the moment it reads an audio asset.
Remotion's bundled `ffprobe` (`@remotion/compositor-darwin-x64`) links against a
newer AVFoundation symbol that isn't present:

```
dyld[]: Symbol not found: (_AVCaptureDeviceTypeContinuityCamera)
Command was killed with SIGABRT (Aborted): .../compositor-darwin-x64/ffprobe ...
→ Remotion requires macOS 15 (Sequoia) or later.
```

**The fix** (keep the composition silent, render frames, mux audio with *system*
ffmpeg):

```bash
bash ${CLAUDE_SKILL_DIR}/scripts/render-video.sh Promo ./video assets/vo.wav out/promo.mp4 30
```

That script: renders a JPEG **sequence** (`remotion render Promo out/frames
--sequence --image-format=jpeg`), which never invokes the audio probe, then
stitches frames + the voice track with the system `ffmpeg` into an H.264 mp4;
`mix-measured.py` then puts the bed under it (step 3). On
macOS ≥ 15 the direct render works too, but the sequence path is harmless and
portable — prefer it. (Frames are named `element-NNN.jpeg`, 0-indexed.)

To re-render after a copy change: regenerate VO → captions → mix → render. A
narration word change must flow through *all four* (the audio says it, the
captions time to it) — don't edit only `captions.json`.

## 6. Composition structure
Scenes are `<Sequence from={f} durationInFrames={d}>` stacked in one
`<AbsoluteFill>`, each fading via an `interpolate` opacity envelope; entrances
use `spring()`. Useful building blocks (see the shipped `Promo.tsx`): a
`KenBurns` image (scale + pan over time), a `Words` stagger (per-word spring
delay), `Chip` pills, a final contact "card". Put `<Captions/>` and an optional
vignette/grain `<AbsoluteFill>` last so they sit on top.

## 7. Install just-in-time
Only when the brief calls for a video: `npm i` the Remotion deps in the project,
and ensure `edge-tts` (`pip install edge-tts` / `pipx install edge-tts`) and
`ffmpeg` are present. In `auto` mode, if any of these fail or need interaction,
skip the video and flag "upgrade: add a promo video"; in `full`, ask the user to
help install.

---

# Learned rebuilding the portfolio build film (2026-07-31)

## The Ken Burns push is the default gesture. Cut it.

A slow scale on every still is what a slideshow does. It says nothing about the
photograph and it is the same gesture every time, which is the definition of
filler. The client's word for it was "the stupid bland zoom".

**Replace it with a real idea from the subject.** On a photography film that is the
FILM ADVANCE: frames held perfectly still, and the cut is the strip pulling up
through the gate with the black rebate passing between frames.

```tsx
const REBATE = height * 0.085;
const travel = height + REBATE;
const y = (1 - inP) * travel - outP * travel;   // inP/outP eased over ~0.34s
```

Render the incoming frame behind the outgoing one so the gate is never empty.

**Verify the hold is genuinely static**: two frames inside one hold must be
pixel-identical in a region away from the type. `max diff 0` or the zoom is still
in there somewhere.

## Portraits in a 16:9 gate lose 55-63%

`object-fit: cover` on a 2:3 portrait in a 1.78 gate keeps 37% of the height, and
on a wedding photograph that is reliably the subject's head. Measure the whole
set before laying out the edit.

Portraits become **plates**: shown whole against the ground, offset to one side,
with the type living in the space beside them. Landscapes still bleed. The film
gets rhythm out of it as a bonus.

## Positioned type: anchor from the correct edge

An absolutely positioned block with `left: 93%` and no width gets **shrink-to-fit
sizing from only the space remaining to its right** (1920 - 1786 = 134px). A
`translate(-100%)` then moves the box back so it LOOKS anchored, but the width was
already decided and `maxWidth: 56%` never got a chance. Result: a four-word
caption set one word per line.

```tsx
...(anchor === 'start' ? { left: x }
  : anchor === 'end'   ? { right: `calc(100% - ${x})` }
  :                      { left: 0, right: 0 })
```

Give `Rise`-style clip wrappers ~0.22em of `padding-bottom`, or `overflow:hidden`
shears every italic descender.

## Type belongs to its frame and must leave with it

Fade captions on the outgoing transition (`opacity: 1 - outP`). Without it the
type stays pinned while the photograph slides away and for a third of a second
one frame's words sit on top of the next frame's picture.

## Match the film's grade to the site's

If the site is a monochrome contact sheet, the film is too, with the same one or
two frames in colour. Otherwise it is a different object that happens to be
embedded. Same for the end card: a paper end card inside a dark film embedded in
an ink band strobes white every 34 seconds.

## Music: measure it, and be honest that you cannot hear it

Two tracks were rejected before this was taken seriously. **You cannot evaluate
audio.** What you CAN do is measure it, and the measurements are decisive:

```python
# onset strength = positive spectral flux; dyn = 20*log10(peak/median rms)
# quiet = share of frames under 8% of peak
```

| | rejected loop | licensed piano |
|---|---|---|
| onset density | 319 | 23 |
| dynamic range | 5.0 dB | 21.6 dB |
| genuine silence | 7% | 48% |

An onset density in the hundreds with 5 dB of range is a wall-to-wall compressed
loop with no quiet section anywhere to cut to. **No re-cut fixes that**, which is
worth saying out loud before spending an hour trying.

Synthesising a replacement is possible (inharmonic partial stack, per-partial
decay, Schroeder reverb) and it got from 319 to 71, but it still missed its own
targets and shipping audio you cannot judge, twice rejected, is a bad bet. Ask.

**Source, then licence properly.** Kevin MacLeod's catalogue is CC BY 4.0 and
downloadable at `https://incompetech.com/music/royalty-free/mp3-royaltyfree/<Title>.mp3`.
Score several candidates on the profile above and take the winner. **CC BY
attribution is mandatory**: title, author, source, licence, on a visible page.

## Lock the edit to the track's real tempo

Detect BPM by autocorrelating the onset envelope, then put every cut on a bar
line. Do not force a track onto a grid you already built: re-time the beats. And
pick the WINDOW by measurement too, scoring 20-35s windows for sparseness,
dynamics and silence.

```python
ac = np.correlate(o, o, 'full')[len(o)-1:]
peak = lo + int(np.argmax(ac[lo:hi]))       # lo/hi bound 45-120 BPM
bpm = 60 * (sr/hop) / peak
```

---

# Learned rebuilding the truck client film (2026-09-02)

## The project's `node_modules` will be gone, and the render step is where you find out

The July render tree had been cleaned up months earlier. `package.json` still pinned everything
correctly, but nothing was installed, so `npx tsc --noEmit` and the render both fail with module
resolution errors that read like a broken composition. **Check `ls node_modules | wc -l` during
the writing step, not at the render**, and run `npm install` (no flags, the pins are in the
lockfile) before the sequence render needs it. It takes a couple of minutes on this machine.

## A 28-second voiceover cannot carry a long service list. Split spoken from shown

The client's list ran to eleven services. Measured across 13 edge-tts candidates: every script
that spoke all eleven ran **29.4 to 40.8 seconds**, against a 26-29s target set by the film's own
structure. The mandated lines (name and street, same-day, the review line, the quote line, the
phone digits) alone take **15.9s**, leaving about 12s for services.

**So the VO carries the seven that a customer searches for, and the on-screen sheet carries all
eleven.** That is not a compromise, it is the right division: a viewer reads a list faster than
they hear one, and the spoken track stays a sentence rather than an inventory. Build the sheet as
grouped rows (LIFTS / WHEELS / SUSPENSION / BOARDS AND LIGHTS / MECHANICAL), not eleven lines.

## Measure the bed IN THE MIX, in the voice's own silences

The writing step reported **13.7 dB** of voice-to-bed separation and it was wrong, because it
compared the two INPUT files' integrated loudness (`vo.mp3 -20.0`, `music.mp3 -33.7`). Input
loudness does not describe a mix: `amix` halves both inputs, `loudnorm` then moves the sum, and
the bed's level relative to the voice is whatever survives.

Measure the artefact instead, two ways, and expect them to agree within about a decibel:

```python
# 1. VO-gap method: RMS of the MIX in the windows where the VO file is silent, vs where it speaks
quiet = vo_rms < 0.003; loud = vo_rms > 0.03
sep = 20*log10(median(mix_rms[loud])) - 20*log10(median(mix_rms[quiet]))
# 2. residual: subtract the gain-matched VO from the mix, measure what is left
```

The real figure was **10.5 dB**, under `make-score.py`'s own 12 dB target. The fix is one number
in the mix step (`volume=0.20` to `0.15`), which took the separation to **15.1 dB**, and it does
**not** need a re-render: remux the existing video stream with the new audio.

```bash
ffmpeg -i out/promo.mp4 -i assets/mixed.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k out/promo-remix.mp4
```

`-c:v copy` is the whole point. A 903-frame re-render to change the music volume is an hour of
CPU for nothing.

## Verify the film by looking at a contact sheet of its own frames

Extract 12 evenly spaced frames **plus the first frame of every caption page** (compute the pages
with the same logic the composition uses, not a fixed interval), tile them with timestamps, and
look at the sheet. That is what catches a label naming the wrong truck, a caption over a busy
part of the frame, an accent that did not follow the re-skin, and a portrait cover-cropped instead
of plated. Sample the accent pixels of the caption highlight, the plate header and the end card
and assert they are within about 12 per channel of the token; a stale hex in one component is
invisible at thumbnail size.

**Static holds: measure on the rendered JPEGs, not on the decoded mp4.** The same region across
two frames of one hold reads `max diff 0` in the sequence and **3 to 11** after H.264, which is
quantization noise, not motion. Testing the mp4 alone would send you looking for a zoom that is
not there.

---

# REBUILDING A PROMO THAT THE CLIENT CALLED SLOP (the truck client, 2026-09-04)

Adam's verdicts, in order: *"low effort lazy boring ai slop with outdated media no visuals
and bad not helpful useful specific info and sounds weird and unnatural"*, then *"can barely
hear the music"*, then *"just a bunch of words bruh like just listing out, no connection,
not natural, bunch of jargon and buzzwords"*, then *"goes way too fast"*. Every one correct.

## The script mistake worth remembering: I swapped one list for another

Original: "Leveling and lift kits for trucks, Jeeps and SUVs. Wheels and tires mounted and
balanced here..." - a service list. My first rebuild: "Eight inch ReadyLIFT, twenty-fours on
thirty-fives. Five inch Rough Country air ride..." - **a spec list, and jargon to anyone not
already a truck person.**

**What worked:** a through-line in plain English (*you already bought the truck, this is
where it becomes yours* -> higher -> or lower -> lit -> wheels -> one shop -> proof ->
number) with **the specs moved ON SCREEN**. A truck guy reads "24x14 on 35s"; everyone else
just sees the truck. Say the reason out loud, show the number.

## Pacing: the fix is usually more script, not a slower transition

"Goes way too fast" between two night shots. The real fault: a 57-frame line split across
two photos, so the first held **0.67s**. Adding "Twenty pods, wired and sealed" bought 74
frames and both shots got ~2s. **Check every hold: nothing under a second except a
deliberate beat.** Final holds were 3.07 / 2.60 / 1.90 / 2.47 / 3.53 / 3.47 / 3.50 / 1.27
then a 5.4s end card.

## The end card must be up while the number is SPOKEN

The last photo held 118 frames and the card only appeared after the phone number had
started. Cut the photo to cover "Call or text" and put the card up for the whole number.

## AUDIO: the whole chain was wrong and nobody had measured it

- **edge-tts is hardcoded to `audio-24khz-48kbitrate-mono-mp3`.** Not configurable. That
  thinness is the source; stop mangling it downstream rather than hunting a setting.
- The mix was **192 kHz**, encoded **96 kHz MONO AAC**. Correct: 48 kHz stereo, loudnorm
  I=-16 TP=-1.5.
- **"I can barely hear the music" was the opposite of the defect: the bed measured 4.5 dB
  LOUDER than the speech.** Measure the FINISHED FILE in the VOICE GAPS (detect them with
  `silencedetect` on the VO), never the input files.
- **10.6 dB separation is the textbook number and the client could not hear the music at
  all. 6.9 dB is what he approved.** The ear in the room wins.
- ffmpeg 4.3: `amix` has no `normalize`; `sidechaincompress` needs an explicit `aformat` on
  BOTH inputs; write long graphs to a file and use `-filter_complex_script` because shell
  quoting mangles them.
- A bed tagged only `encoder=Lavf58` was ffmpeg-generated, so it is ours - no licensing
  question. Check tags before assuming a track needs clearing.

## FOUR DEFECTS THAT ONLY RENDERING CAUGHT

1. **Burned-in captions were the OLD script, twice.** They sat on top of the new spec plates
   and stated lines the voice no longer said. **`captions.json` must be regenerated from
   `vo.srt` AFTER every script change** - I generated it before, twice.
2. **Text contrast failed 11 of 18 samples** (lime numerals at 1.79:1 against a 3.0 floor).
   And the first measurement was itself wrong: it sampled ON the glyphs, mixing the ink into
   its own background. **Sample clean ground beside the text.**
3. **The final scene was built for a PORTRAIT source** and every frame was 16:9, so it
   rendered squashed - while setting the phone number immediately before the end card set it
   again.
4. **A scene ran 27 frames while its text needed 21 just to finish animating in.**

## A graphic I built and deleted

A ride-height gauge - a dimension line drawing up the truck. Right idea for a shop that
sells ride height in two directions. **The truck sits differently in every photograph, so
the line never touched what it claimed to measure.** A measurement that measures nothing is
decoration dressed as information, which is the failure being fixed. Cut it and say so.
(A first attempt was invisible anyway: `vectorEffect="non-scaling-stroke"` makes
`strokeWidth` device pixels, so 0.38 drew a third of a pixel.)

## Also removed: a 5px accent bar down one side of the caption card

Flagged by the impeccable hook as the most recognisable tell of a generated interface. It
carried no meaning and the caption already read at 16:1.

## Route films: a per-journey motion graphic, not a promo (the tour-company build, 2026-09-14)

The promo pattern above (photos + VO + captions) was retired on this site. The owner wanted
the film to SHOW the route: an animated map, each leg inked on its own beat, the camera
moving stop to stop, a day bar, one photo plate per stop, the narrator naming the stops in
order. Reference implementation: `~/money/tours-demo/video/src/{RouteFilm,RouteMap}.tsx`;
data from `build/export-map.py` (the site's own `geo.json` and `PLACES` through the same
Mercator) into `video/src/map.json`, and `films.json` (stops, sentences from the edge-tts srt,
durationMs, day ranges). One composition per journey, `film-<slug>`, defaultProps
`{film, hideCaptions:false}`. Helpers: `video/scripts/render-films.sh`, `video/scripts/remix.py`.

Rules that came out of six renders:
- **Strokes in map units, never `non-scaling-stroke` with a dash pattern.** The ink is
  `pathLength={1}` + `strokeDasharray="1 1"` + `strokeDashoffset={1-p}`; `unit(px) = px *
  box.w / 1920` sizes widths, pins, labels and the sea hatch so they hold screen size at any
  zoom. Under `non-scaling-stroke` the dash rescaled with the stroke and the route drew in pieces.
- **Ink continuously; never re-draw per beat.** Restarting the dash at each stop made the route
  flash and the earlier pins vanish. Ink is cumulative across legs; stops not yet reached are
  HOLLOW pins (paper fill, brass stroke), reached ones filled.
- **The camera frames the STOP, not its group.** Boxes built around a stop's places (Aswan +
  Kom Ombo + Edfu) centred the group and put Aswan's own pin under the progress strip.
  `box16(..., anchor=(stop.x, stop.y))`: size from the group, position from the anchor, the
  anchor at (0.45, 0.64) of the box so the text block (top-left) and the plate (top-right)
  never cover it. Labels flip to `textAnchor="end"` past screen x 1000.
- **Verify a beat from the rendered mp4 at its timestamp**: `ffmpeg -ss 15.5 -i film.mp4
  -frames:v 1 frame.jpg`, then LOOK. A composition still can lie about audio-timed layout.
- **Posters are stills without captions.** `npx remotion still src/index.ts film-<slug>
  out/<slug>-poster.jpg --frame=64 --jpeg-quality=86 --props='{"film":"<slug>","hideCaptions":true}'`.
  `remotion still` needs the entry point as its first argument; in zsh `set -- $spec` does not
  word-split, so pass explicit arguments (the failure reads as a puppeteer "No target found"
  browser fault and is not).
- **Mix to a measured separation.** `scripts/mix-measured.py --vo --music --mp4 --target 10.5`
  bisects the bed gain against separation measured in the voice's gaps, outputs stereo 48 kHz,
  remuxes with `-c:v copy`. Fixed-volume mixing gave 21 dB and mono. 7.5 dB was the first
  approval; "a little quieter" landed at 10.5.
- **Render in the background; finish in ONE foreground call.** Three films take about 15 min on
  this machine; the Bash tool caps at 10. `run_in_background` the render script (it survives the
  turn), wait for the harness's completion notice (never a sleep loop), then remix + posters +
  copy + rebuild + gates + dist + deploy + live byte check as one bounded call (about 4 min).
  Two foreground waits died at exit 143 before this was learned.
- **Indicative numbers live in one place and say so.** Nights per stop came from nobody;
  `DAY_SPLIT` + `DAY_SPLIT_NOTE` in `content.py` feed both the film's day bar and the note
  printed beside the film on the page.
- **A play button OUTSIDE the `<video>`.** A click handler on the element fought the native
  centre control on phones (two events cancelled: "only plays after a reload"). The element
  keeps `controls preload="metadata" playsinline` and a poster; a separate `.film-play` button
  toggles play.
- **The film belongs on the journey page, not the home page** (owner's call): home stays a photo
  strip; the route film sits under the itinerary it explains. Cache `/assets/film/*` a week in
  `_headers`; the files are renamed by rev when they change.

## Promo from the business's own footage: varied formats, not text on stills (the seafood build, 2026-09-23)

Adam: *"the promo video not just being text but having vids that play and pics and such and
different formats and variations."* Reference project: `~/money/seafood-demo/video/`
(`src/Promo.tsx`, `src/Captions.tsx`, `src/theme.ts`). 38.5s, 1280x720, seven scenes whose cuts
sit on the voiceover's own sentence boundaries (read from the SRT, not guessed).

**Vary the FORMAT scene to scene** so no two neighbours share a layout:

| Scene | Format | Material |
|---|---|---|
| Place | full-bleed photo, stencil title, coordinates | their boat at sunset |
| Since | photo under a dark wash, their badge beside the year | the market front |
| Traps in | colour field + a portrait CLIP on a rounded plate | their loading reel |
| Claws only | full-bleed photo, a coral chip with the rule | crew holding a live crab |
| Fresh, then on ice | two plates side by side: a clip and a photo | rinse reel + claws on ice |
| The counter | title holds the stage, then docks top-left as a 3x2 grid fills ON THE SPOKEN WORD | six product photos |
| End card | badge, season date, the phone number in stencil as it is spoken | sunset at 26% |

- **Transition: a rising waterline**, a wavy `clip-path` polygon rising over about 16 to 18
  frames with a thin light stroke along the edge. It is from their world, it replaces the
  Ken Burns push, and neighbouring `<Sequence>`s overlap by 20 frames so it has something to
  rise over.
- **Portrait reels become plates**, never letterboxed or cropped to 16:9 (the 55 to 63% loss
  above).
- **Grid reveal on word times**: each tile springs in 6 frames before its word's timestamp
  from the caption JSON.
- **Captions own the bottom band.** The karaoke lozenge sits at about y 628 to 680 of 720; scene
  labels go ABOVE their plates, and `untilMs` stops captions when the end card carries the
  same words.

**On macOS < 15, video on the timeline cannot render at all through Remotion's video
component.** `OffthreadVideo` probes with the bundled ffprobe and aborts
(`_AVCaptureDeviceTypeContinuityCamera`), even for `remotion still`. Pre-extract with the system
ffmpeg and render frames as images:

```bash
ffmpeg -i public/traps.mp4 -vf "fps=30,scale=400:-2" -q:v 3 public/seq-traps/%04d.jpg
```
```tsx
const SEQ_LEN = { traps: 285, hose: 242 };             // frames on disk
const file = `seq-${seq}/${String(Math.min(frame, SEQ_LEN[seq] - 1) + 1).padStart(4, '0')}.jpg`;
<Img src={staticFile(file)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
```
A 1155-frame film with two sequences rendered in about 4 minutes at concurrency 2.

**Labels are claims.** "Cooked off the boat" sat on a clip of raw claws being rinsed; the
owner's caption said they "move before the cooking process". Read the caption of every reel
before labelling it (field lesson #342).

**The bed can be too hot for `mix-measured.py`'s floor.** At gain 0.15 it still measured 6.7 dB
against a 10 dB target. Pre-attenuate (`-af volume=0.3`) and rerun: 9.9 dB (field lesson #343).

**On the page**: a poster frame that shows the title, the play button placed off the title
(bottom right of the frame), sound on click, native controls after. Encode for the web at
CRF 29 with AAC 96k: 2.1MB for 38.5s.

# Stack decision, 3D, and what HyperFrames taught (2026-09-23)

> **Superseded the same afternoon.** This section argues for Remotion ("Engine | Remotion
> (stays)", "This Mac, any HyperFrames version | Remotion"); Adam chose HyperFrames at 2:38 PM
> EDT and skipped the switch tests at 2:43 PM (the switch plan at the end of this section).
> The engine is HyperFrames: `hyperframes-video.md`. Kept as history, and for its 3D recipe, the
> audio-source labels and the HyperFrames findings, which still hold.

Researched and tested on this Mac (macOS 12.7.4, i5-5250U, 8 GB, Intel HD 6000) on Wed 23 Sep
2026. Free music, voices, SFX and 3D assets, each labelled FREE / CREDIT / COND / NO:
`references/free-media-library.md`. Research record: `~/.claude/explanations/20260923_brag-hyperframes/`.

## The stack

| Layer | Choice | Why |
|---|---|---|
| Engine | **Remotion** (stays) | Proven here, 3D included; free for up to 3 people |
| Parts bin | **HyperFrames' catalogue** (387 pieces, Apache-2.0) | Most blocks are paused GSAP timelines: drop them into Remotion with the official `@remotion/gsap` `useGsapTimeline` (it "builds a paused GSAP timeline and seeks it to the current frame"); 3D blocks port to `@remotion/three` |
| Method | **brag's** (below) | The part of brag that matters is engine-agnostic |
| Media | `references/free-media-library.md` | Labelled, sourced, dated |
| Custom engine | No | A 178-line toy renderer worked (byte-identical re-render), which proves the idea and also shows everything Remotion already solves |

**Is there a real difference between Remotion and HyperFrames?** Not in the engine: both load a
page in headless Chrome, freeze its clock, seek every animation to frame *n*, screenshot it and
pipe the frames to FFmpeg. The differences are the authoring language (React components vs one
HTML page), the kit around it (HyperFrames: 21 agent skills, 387 catalogue pieces, a lint/check
loop; Remotion: years of production use, official GSAP/three/transparency packages), and
**reliability on this Mac**, which is where HyperFrames lost (below). The licence only matters
past 3 people.

**Layering another tool's render:** `<OffthreadVideo transparent>` or `<Video>` from
`@remotion/media` plays ProRes 4444 or WebM with alpha. **Untested on macOS 12**: Remotion's
bundled video tools are what crash below macOS 15 on audio probing (section 5), and a video
layer may hit the same path. Test before relying on it.

**Re-evaluate HyperFrames** on a newer Mac (macOS 15+, Apple Silicon) or at its 1.0.

## brag's method, to borrow (MIT; latent-spaces/brag v0.3.0)

- **Shape:** hook 2-3 s, reveal 2-4 s, 2-3 highlights 5-12 s, outro 2-4 s; 15-25 s total.
- **Plan before building:** a 9-question rubric (what is it, best claim, visual hook, what UI to
  show, shortest satisfying length, tone, sound, caption, the user flow: entry, key action,
  result), then a storyboard with per-scene seconds that must add up.
- **Reading floors:** ~0.8 s settled per short label, ~0.3 s per word for a sentence (1.2 s
  minimum). Pace comes from motion and cuts, never from pulling text early. For clients, the
  truth rules still govern every on-screen claim.
- **Audio by measurement, since the model can't hear:** a beat grid and strong cues per music
  track (librosa), and an acoustic score per SFX file (brightness, high-frequency risk); lock
  1-3 big reveals to strong cues (within 0.15 s), snap sequential items to beats (0.10 s).
- **Poster as frame 0:** pick the best settled frame and overwrite only frame 0 with it, so every
  platform's thumbnail shows it:
  `ffmpeg -y -i in.mp4 -i poster.jpg -filter_complex "[0:v][1:v]overlay=0:0:enable='eq(n,0)'[v]" -map "[v]" -map 0:a? -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a copy -movflags +faststart out.mp4`

## 3D in Remotion (proven 2026-09-23)

A 4 s 1280x720 scene (metal torus knot, orbiting cubes, real shadows, camera push-in) rendered
120/120 frames in **53 s** including bundling; frames checked by eye.

1. `npm i three @react-three/fiber @remotion/three @types/three`. Pin every `@remotion/*` to the
   exact `remotion` version (4.0.527 here); fiber 9.8.0 needs react 19.0-19.3.
2. `remotion.config.ts`: `Config.setChromiumOpenGlRenderer("angle")`. ANGLE worked first time on
   the HD 6000.
3. **A `tsconfig.json` is required**: 4.0.527 exits with "Could not find a tsconfig.json file in
   your project". Copy `remotion-dev/template-helloworld`'s.
4. Wrap the scene in `<ThreeCanvas width height camera shadows>` and drive every motion from
   `useCurrentFrame()`, never React Three Fiber's `useFrame()`.
5. Render as section 5, adding `--gl=angle --browser-executable=<an existing
   chrome-headless-shell> --concurrency=1`. Reusing
   `~/money/remotion-project/node_modules/.remotion/chrome-headless-shell/...` (Chrome
   149) saves a ~100 MB download per project.
6. Harmless: "PCFSoftShadowMap has been removed. Using PCFShadowMap instead." (fiber's `shadows`
   default vs three r186).

Helpers: drei (ready-made cameras, 3D text, environment lighting, loaders), postprocessing
(bloom, depth of field). Assets: Poly Haven, ambientCG, Kenney 3D, Quaternius (CC0). The working
demo is `~/.claude/explanations/20260923_brag-hyperframes/demo-3d/remotion/src/Scene3D.tsx`, which
may be deleted; this recipe is the durable copy.

**A second proven path, with no npm install: a raw WebGL renderer shared with the website**
(the seafood build, 2026-09-23; field lesson #359). The buoy in `~/money/seafood-demo/src/buoy-gl.js`
(WebGL 1, no library) draws on the site and, imported as-is, in `video/src/Depth.tsx`, so the film
and the page show one object. The recipe:
1. `Config.setChromiumOpenGlRenderer('angle')` in `remotion.config.ts`.
2. Draw in a `useLayoutEffect` keyed on the frame (`[frame, fps, ...]`), between
   `delayRender` and `continueRender`.
3. Create the context with `preserveDrawingBuffer: true` (buoy-gl takes it as
   `new BuoyGL(canvas, { preserve: true, ... })`).
4. Release it with `WEBGL_lose_context` on unmount.

Through `scripts/render-video.sh`'s JPEG-sequence path it rendered 1,158 frames in about three
minutes on the 2015 Air.

## Audio sources, relabelled

- edge-tts `en-US-AndrewNeural` was the house voice when this was written (FREE: no licence
  either way); the kit now rotates a voice pool (`hyperframes-video.md`, "The pools"). The
  licence-clean fallback is Kokoro-82M (Apache-2.0), which runs here without PyTorch.
- The macOS `say` voices are **NO** for anything published (Apple's licence: personal,
  non-commercial use only).
- `@remotion/sfx`: only 7 of its 32 sounds are CC0; the other 25 are meme clips with no
  licence, and six belong to other companies.

## HyperFrames on this Mac (v0.8.65): why it isn't the engine

- **It rendered three blank videos as success**: exit 0, "artifact validated", 17.8 KB for 6.7 s
  of 1080p, one buried `sub_timeline_readiness_timeout` warning. **Cause: the default is
  `best-effort`.** Always pass `--no-best-effort`: on the same setup it stopped with "Render
  blocked by 1 correctness warning", exit 1, no file (proven 2026-09-23). Still look at the
  frames. The same class recurs upstream (issues #2548, #3352, #3395, all closed; this variant
  was unreported).
- **`hyperframes add` installs a block's assets one folder deeper than the block's import map
  expects**, so three.js 404s (`sub_timeline_script_failure`). Workaround: copy the block's
  `assets/` to the project root, then
  `npx hyperframes render . --composition compositions/<block>/<block>.html`. (The block's own
  docs still show 0.8.12 syntax, which now fails with "Not a directory".)
- **3D runs on the CPU here**: 20 min 16 s for a 6.7 s 1080p block (~6 s a frame). **Root cause
  (proven 2026-09-23):** HyperFrames' Mac GPU mode passes `--use-gl=angle --use-angle=metal`, and
  on this 2015 Intel HD 6000 that gives "NO WEBGL" (forced, Chrome logs "Could not create a WebGL
  context"), so it falls back to SwiftShader, Chrome's CPU emulation. Remotion's `--gl=angle`
  passes `--use-gl=angle`, which Chrome resolves to OpenGL here: WebGL2 on the real chip. Any Mac
  whose GPU supports Metal (all Apple Silicon) should give HyperFrames the GPU (untested). Chrome is
  also capped at 150 on macOS 12 and capture is screenshot-only.
  **FIXED the same day: the kit's `tools/chrome-gl.sh`** wraps Chrome 149 and rewrites
  HyperFrames' `--use-angle=metal` to `--use-angle=gl`; with `--browser-gpu` the same block
  rendered in 32.5 s (from 20 min 16 s), frames identical, and the PERM Tracker film's 16,000
  WebGL particles rendered 1,860 frames in 8.5 min. Detail: `hyperframes-video.md`.
- **`npx hyperframes init` installs its skills globally** (`~/.claude/skills`,
  `~/.agents/skills`) unless `HYPERFRAMES_SKIP_SKILLS=1`; its `--skip-skills` flag is disabled on
  purpose.
- **Telemetry is on by default** (PostHog; OS, CPU, RAM; the HeyGen account email if signed in):
  `HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1`. The media-use scripts ignore
  `hyperframes telemetry disable`.
- `HYPERFRAMES_BROWSER_PATH` reuses an existing chrome-headless-shell (Remotion's Chrome 149
  worked). FFmpeg 4.3.2 here lacks `-fps_mode`, so variable-frame-rate video clips inside a
  composition will fail.

## When to switch: a newer Mac, or HyperFrames 1.0 (decided 2026-09-23)

Remotion wins today mostly for reasons tied to this Mac and to HyperFrames' defaults, not to the
engine:

| Why Remotion wins now | A newer Mac fixes it? | HyperFrames 1.0 fixes it? |
|---|---|---|
| ~~HyperFrames 3D runs on the CPU (20 min for 6.7 s)~~ Fixed here by `tools/chrome-gl.sh` (32.5 s) | n/a | n/a |
| Chrome capped at 150; screenshot-only capture | Yes | No |
| FFmpeg 4.3.2 lacks `-fps_mode` (phone clips fail) | Yes, with a current FFmpeg | No |
| Blank videos reported as success | Already solved: `--no-best-effort` | Maybe (the default could change) |
| `hyperframes add` puts a block's files in the wrong folder | No: their bug, any machine | Only if someone reports it (unreported as of today) |
| ~2 releases a day, pre-1.0 | No | That's what 1.0 should mean |
| Remotion is proven, fails loudly by default, and holds 6 years of fixes plus this pipeline | No | No |

A newer Mac helps Remotion too (the macOS < 15 audio-probe crash goes, so no sequence workaround).

| Situation | Answer |
|---|---|
| This Mac, any HyperFrames version | **Remotion.** The machine is the bottleneck |
| Newer Mac, HyperFrames 0.8.x | **Remotion stays the default.** Use HyperFrames for specific jobs after testing them (captions on client footage, a catalogue block rendered directly), always with `--no-best-effort` |
| Newer Mac and a HyperFrames that passes the test below | **HyperFrames likely becomes the default for promos built from a website** (its input is HTML, which is what site-forge makes: `hyperframes capture <url>`, the 387-piece catalogue, a checker that fails on WCAG contrast and overflow, no seat fees). Keep Remotion for films already built in it, custom 3D (React Three Fiber and drei are the richer kit) and data-driven templates |

**The switch test (about 30 minutes; all six must pass):**
1. Mount a catalogue block the normal way (`add`, then `index.html`) and render with
   `--no-best-effort`: exit 0 and non-blank frames on a contact sheet.
2. Turn a demo site into a 20 s promo (`/product-launch-video` or `capture`): frames look right.
3. Deliberately break a composition (drop its timeline registration): it must exit non-zero.
4. Render the same thing twice: identical, or near-identical, frames.
5. Put a phone clip (variable frame rate) inside a composition: it renders.
6. Time it: a 20 s 1080p promo in minutes, not tens of minutes.

### The switch plan (Adam chose HyperFrames: Wed 23 Sep 2026, 2:38 PM EDT)

**Outcome (2:43 PM EDT): Adam skipped the six tests** ("skipping tests and max set up"), and the
kit was built the same afternoon on the old Mac: `references/hyperframes-video.md`. Every render
runs strict with a frame check, so the first real films are the test; the six tests above stay
here for whenever a render looks wrong. Steps 3 to 5 below are done (see that file), step 1
happens on the new Mac with Homebrew, step 2 was skipped. The list is kept as the record.

1. **Set up (new Mac):** current Node; a current FFmpeg (confirm `-fps_mode` exists); Python with
   edge-tts, plus Kokoro; then HyperFrames with `HYPERFRAMES_SKIP_SKILLS=1
   HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1`. Ask Adam about Homebrew first: the ban's reason
   was old macOS compiling from source.
2. **Run the six tests** (about 30 minutes).
3. **Build the starter kit:** one HyperFrames project template that does everything the Remotion
   promo does, in brag's shape:
   - voiceover: edge-tts, voice from the pool; its word timings drive the karaoke captions
   - photos: Ken Burns as a GSAP scale and pan
   - music: from the pool, beat grid measured once (brag's librosa script) so reveals land on beats
   - the site itself: `hyperframes capture <url>` for its real sections, colours and assets
   - checks: `lint`, `check` (contrast, overflow), render with `--no-best-effort`, a contact
     sheet, poster as frame 0

   Prove it end to end on one real demo site before any client sees it.
4. **Wire it into site-forge:** Phase 6 points at the kit and a new `references/hyperframes-video.md`.
   This file stays as the fallback, and for films already built in Remotion, heavy 3D and
   data-driven templates. HyperFrames' 21 skills go into the video project rather than the global
   skills folder, if its installer allows that. Update the manifest; run the drift checker.
5. **Pools and formats, so no two clients get the same film:** a voice pool (Andrew plus four or
   five others), a music pool (10 to 15 beat-measured tracks, with a log of which client got
   which), an SFX pool, and a formats menu: the 15-25 s launch promo, a 9:16 social cut, a 6 s
   bumper, a 30-60 s explainer, a review card, the service-area route film. Downloads need
   Adam's OK.
6. **Leave old films alone:** anything already built in Remotion stays in Remotion.

## Changing one line of a finished voiceover (the seafood build, 2026-11-02)

The closing line went stale ("Season opens October fifteenth"). Re-voicing the whole script would shift every scene
cut, so only the last two sentences were replaced:
1. **Find the voice by measurement.** Synthesize the old line in each candidate voice and rate, and correlate the
   loudness envelopes with the original. `en-US-AndrewNeural` at `-4%` scored 0.993; the same voice at `+0%` scored 0.47.
2. **Cut inside a measured pause.** The silence between "clams." and the old line ran 28.69 s to 29.16 s; cutting at
   29.00 s and adding the new take (0.16 s lead-in) puts the new first word exactly where the old one began. Check
   the seam's peak (5 against speech at 17,634) and that the untouched part still matches (0.997).
3. Take the new captions from edge-tts `WordBoundary` events, offset to the cut, and say lines that never go stale
   ("Stone crab season runs October fifteenth to May first").

## Nov 23 2026: the new Mac arrives

The switch plan (`~/.claude/plans/new-mac-switch-2026-11-23.md`) runs step 1 above on the new Mac (current Node and FFmpeg), then the six switch tests for real. HyperFrames stays the pick if it passes all six; the macOS < 15 workaround in section 5 is deleted either way.
