# HyperFrames promo video: the engine from 23 Sep 2026

**Adam's call (Wed 23 Sep 2026, 2:43 PM EDT): HyperFrames is the video engine.** He skipped the
six-step switch test in `remotion-video.md`, so every render runs strict (`--no-best-effort`) and
gets checked frame by frame; the first real films are the test. Remotion stays for films already
built in it, for the service-area route film, and as the fallback (`remotion-video.md`).

Free media, labelled: `references/free-media-library.md`. Research record:
`~/.claude/explanations/20260923_brag-hyperframes/`.

## The kit

`~/.claude/skills/site-forge/assets/templates/hyperframes-promo/`

| File | Job |
|---|---|
| `promo.py` | Brief in, finished MP4 out: `build`, `render`, `finish`, or `all` |
| `measure_music.py` | Beat grid and strong cues for a new track (brag's cue schema; numpy + FFmpeg only) |
| `audition.py` | Labelled audition files for the pools, so picks are made by ear |
| `vendor/gsap.min.js` | GSAP 3.15.0, bundled so a render never fetches from the network |
| `examples/example.brief.json` | The worked example: the same content as the Remotion an exterior-cleaning client promo. Both builds were deleted 24 Sep 2026 (Adam's cleanup of non-production videos); since Oct 13 2026 the brief points `photos_dir` at the site's own `~/money/example/assets`, where three of its four photos exist (`window.jpg` doesn't, so scene 2 fails to copy until it names one that does) |

```bash
K=~/.claude/skills/site-forge/assets/templates/hyperframes-promo
python3 $K/promo.py BRIEF.json build              # writes ~/money/video/hyperframes/<slug>/{promo,social}/
python3 $K/promo.py BRIEF.json render --format promo   # slow: run in the background
python3 $K/promo.py BRIEF.json finish --format promo   # loudness, poster, verify, sheet, ledger
```

Use the miniconda python on the old Mac (`/opt/homebrew/Caskroom/miniconda/base/bin/python3`, it has
edge-tts, numpy and Pillow) and set `FFMPEG` to its ffmpeg.

**What `build` does:**
1. Picks a voice and a music track from `~/money/video/pools/pools.json`: tier 1, least recently
   used, and never the same track as a recent film for the same trade or area (`ledger.jsonl`).
   A brief can pin either with `"voice"` or `"music": {"track": ...}`. **Rotation spreads picks
   across clients; one client keeps its own:** a rebuild reuses the voice and music of that
   client's last finished film, and `--reroll` asks for fresh ones. (The first version rotated a
   rebuilt an exterior-cleaning client film onto a new voice because its own film was now "recently used".)
2. Voices each scene's `say` line separately with edge-tts and keeps the exact word timings
   (`boundary="WordBoundary"`), cached by text and voice.
3. Times each scene from its voice line: a lead-in, the line, a tail, a 0.33 s crossfade, and
   brag's reading floor (0.8 s + 0.3 s per word on screen). The close holds 2.4 s after the voice.
4. Builds karaoke captions from the real word timings: pages of up to 6 words or 1.1 s, split at
   sentence ends and scene changes, each word lit at the moment it's spoken. edge-tts word
   timings carry no punctuation, so sentence ends are read back from the scene's `say` line
   (without that, pages ran across sentences: "look tired CAP").
5. Trims into the music so a strong measured beat lands on the closing card (brag's method),
   then sets the music level by **measurement**: it simulates voice plus bed and bisects the bed
   gain until the voice sits 10.5 dB over the music (`scripts/mix-measured.py`'s definition:
   median level of voiced 100 ms frames against the voice's gaps; `PROMO_SEPARATION_DB=7.5` for
   a more present bed). A fixed level is a guess: HyperFrames' own default of 0.12 measured 14.2 dB
   on an exterior-cleaning client build (17.4 dB in the actual render), and a fixed level on the tour-company build
   films measured 21 dB, which is music nobody hears. The intro and outro, where nobody is
   talking, sit about 9 dB higher.
   **The gain is set per scene, not once (since 2026-09-23).** One gain calibrated on the whole
   film's median buried the voice wherever the track got louder: on the PERM Tracker film the
   track runs ~20 dB louder after its drop, and lines 3 to 5 measured only 1.5 to 2.6 dB over the
   music in the render while line 8 sat 22 dB clear. `calibrate_beds` bisects each scene's own
   voice window (padded 0.4 s) and the lane ramps between them. The same pass fixed a slicing bug:
   the calibration used to take music from film time 0 whatever window it measured.
   **Check it per line in the render, not only as one number:** a whole-film median can read fine
   while three lines are unintelligible.
   **HyperFrames' mix puts a mono voice 3.0 dB hotter against a stereo bed than the nominal gains
   say** (measured 2026-09-23 on 0.8.66: least squares over 22 s of the render, zero lag, voice
   x1.248 and bed x0.887, residual -18 dB). Its source-prep step alone is level-neutral (tested),
   so the mechanism isn't pinned; the calibration models it (`HF_MONO_VOICE_DB=3.0`) and `finish`
   warns when a film misses the target by more than 1.5 dB, which is how a HyperFrames version
   that changes it gets caught.
6. Downloads the brief's Google Fonts once (cached in the pools; OFL, FREE), copies photos, voice,
   music and SFX in, lifts the brand mark from the site's own `<svg class="mk">`, and writes
   `index.html`: plain HTML plus one paused GSAP timeline, per HyperFrames' contract.

**What `render` does:** `hyperframes lint` (must be 0 errors), then
`hyperframes render . --no-best-effort --workers 1 --fps 30 --quality looks`.

**What `finish` does:** loudness to -14 LUFS with two-pass `loudnorm` (measure, then one linear
gain; true peak -1.5), re-measures loudness and the voice-over-music separation in the finished
film with the same functions, the settled hero frame
written over frame 0 (brag's poster trick), then the checks: length within 0.2 s of the plan, an
audio stream, at most 1 of 12 sampled frames blank, and a contact sheet
(`renders/sheet.png`). **Look at the sheet before anything goes to a client.** Then it logs the
film to `ledger.jsonl`, one line per film (a re-finish replaces the old line). It takes a few
minutes per format on the 2015 Mac, because writing the poster into frame 0 re-encodes the video.

**Never measure loudness with `ebur128` on FFmpeg 4.3.2:** it fails on these files ("Error
reinitializing filters!") and still prints a summary of zeros, which reads as a real "0.0 LUFS".
The first an exterior-cleaning client finish reported exactly that; `loudnorm`'s own measurement is the meter.

## The brief

```jsonc
{
  "slug": "example", "business": "...", "trade": "...", "area": "...",
  "site": "~/money/<site>",              // for the brand mark (mark_from_site)
  "photos_dir": "...",                   // scene images are named relative to this
  "palette": {"ink", "ink2", "accent", "accent_soft", "accent2", "accent2_bright"},
  "fonts": {"display": {"family", "weights"}, "text": {"family", "weights"}},  // Google Fonts
  "mark_from_site": true,                // or "mark_svg": "<svg ...>"
  "voice": "auto",                       // or a pool id ("emma") or an edge-tts name
  "music": {"mood": "upbeat", "track": "auto"},   // moods: upbeat, uplifting, clean, energetic, chill, warm, playful
  "sfx": true, "formats": ["promo", "social"], "rate": "+0%",
  "scenes": [
    {"kind": "hero",  "image", "kb": {"from", "to", "pan"}, "badge", "lines": ["..", {"text", "underline"}], "say"},
    {"kind": "photo", "image", "kb", "lines": ["..", {"text", "tone": "soft|accent2"}], "chips": [{"label", "tone": "accent|accent2"}], "sub", "say"},
    {"kind": "quote", "quote": "verbatim review", "by": "...", "say"},
    {"kind": "close", "image", "name", "phone", "tag", "area", "say"}
  ]
}
```

**Crops:** `"focus": "x% y%"` sets the focal point of a photo (it is also where the slow zoom
anchors), and `"focus_social"` overrides it for the 9:16 cut, whose crop is far narrower. Set them
by looking at the photo with crop guides, never by guessing: on an exterior-cleaning client the hero's facade
sits at 78% across behind a palm trunk at 60%, and the window cleaner is 88% down the frame.
**Captions own the bottom of the 16:9 frame**, so a subject low in a tall photo needs the crop
anchored at the bottom edge (`"focus": "50% 100%"`), which lifts him to about 68% down; at 88%
the caption box sat on the window cleaner. The 9:16 cut, whose captions sit higher, kept 88%.

**Check a doubtful frame with a snapshot, not a full render:**
`npx hyperframes@0.8.66 snapshot . --at 12 --no-end --describe false -o snapshots` takes about a
minute. **`--describe` sends frames to Gemini by default whenever `GEMINI_API_KEY` is set**, an
upload of client material nobody asked for: always pass `--describe false`.

**Truth rules hold in the brief:** every on-screen claim comes from the site, reviews are quoted
verbatim with their real attribution, and an offer appears only if the site makes it.

## Formats menu

Pick per client so no two films feel the same. brag's launch shape is one format, not the default.

| Format | Size | Length | Shape | Status |
|---|---|---|---|---|
| Trade promo | 1920x1080 | 25-35 s | hook, what they do, a neighbour's words, the ongoing benefit, close with the phone | Built: `promo` |
| Social cut | 1080x1920 | same film | same scenes; small text scaled up for a phone (sub 42px, area 30px, chips 34px at 1080 wide); captions raised clear of app buttons; its own focal points | Built: `social` |
| Launch promo (brag) | 16:9 and 9:16 | 15-25 s | hook 2-3 s, reveal 2-4 s, 2-3 highlights 5-12 s, outro 2-4 s | A 4-scene brief; method in `remotion-video.md` |
| Bumper | 16:9 or 9:16 | 6 s | brand mark, one line, phone | A brief with one close scene |
| Explainer | 16:9 | 30-60 s | voice-led, 4-6 photo scenes | A longer brief |
| Review card | 9:16 | 8-12 s | one real review verbatim, name, close | A quote scene plus a close |
| Before/after | 9:16 | 10-15 s | a wipe between two real photos of the same job | Not built yet |
| Service-area route film | 16:9 | 20-30 s | animated map, a stop per town | Remotion (2026-09-14 section); port later |

## The pools

`~/money/video/pools/` (37 MB): `pools.json`, `LICENSES.md`, `ledger.jsonl`, `music/` (14 tracks,
each with a `cues/*.music-cues.json`), `sfx/`, `fonts/` (cache), `auditions/`.

- **Voices (20):** tier 1 is the four conversation voices, Andrew, Brian, Ava and Emma (each also in
  its "multilingual" model, a different read); Christopher was dropped on Oct 13 2026 (Adam); tier 2 is seven news/general
  voices; tier 3 is British, Australian and Irish accents, only when asked. Descriptions are
  Microsoft's own (`edge-tts --list-voices`).
- **Music (14, all ende.app, FREE):** brag's five measured Happy Beats tracks (192 kbps) plus
  nine for other moods (128 kbps previews; the 192 kbps files sit behind each song page's
  Download button, links in `pools.json`).
- **SFX:** HyperFrames' 19 Pixabay sounds and 9 Kenney picks (CC0), in roles: whoosh, pop,
  impact, riser, chime.
- **Auditions:** `voices.mp3` (each voice says its own name), `music.mp3` (each track announced,
  12 s from its first strong beat), `sfx.mp3`. Regenerate with `audition.py` after any change.
- **Never let HyperFrames pick music itself:** its local fallback is MusicGen, which is
  CC-BY-NC (NO for client work).

## Rendering on the 2015 Mac, and what changes on the new one

- On the 2015 Air, always `--no-best-effort` and `--workers 1` (8 GB; one headless browser at a time there). The new
  Mac allows six headless browsers at once (`solo-headless.sh`); its worker count is the last bullet below.
- `promo.py` sets `HYPERFRAMES_SKIP_SKILLS=1 HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
  HYPERFRAMES_NO_UPDATE_CHECK=1 HYPERFRAMES_NO_AUTO_INSTALL=1`, and on this Mac points
  `HYPERFRAMES_BROWSER_PATH` at Remotion's Chrome 149 (Chrome is capped at 150 on macOS 12).
- FFmpeg here is 4.3.2 (no `-fps_mode`), so phone clips (variable frame rate) can't go inside a
  composition on this Mac.
- **Measured render time here:** 998 frames (33 s of 1080p) in 4 min 3 s of capture, screenshot
  mode with software GPU, one worker; about 4.5 minutes per format end to end. 2D pages capture
  far faster than the 20 minutes the 3D block took.
- **WebGL needs the GL shim on this Mac.** HyperFrames hard-codes its macOS GPU flags to
  ANGLE-Metal (`--use-angle=metal`), which gives the Intel HD 6000 no WebGL at all, so anything
  3D fell back to software: a 3D block took 20 min 16 s. `tools/chrome-gl.sh` (in the kit) wraps
  Chrome 149 and rewrites those flags to `--use-angle=gl`; with `--browser-gpu` the same block
  rendered in 32.5 s with frames identical to the software render, and the probe reads
  "ANGLE (Intel Inc., Intel(R) HD Graphics 6000, OpenGL 4.1)". `promo.py` uses it automatically
  when the old Mac's Chrome exists. For a hand-built film: `HYPERFRAMES_BROWSER_PATH=<kit>/tools/chrome-gl.sh`
  plus `--browser-gpu`. The PERM Tracker film (62 s, 16,000 WebGL particles, 3D CSS planes, a
  video) rendered 1,860 frames in 8 min 33 s this way. Not needed on an Apple Silicon Mac.
- **New Mac:** Homebrew is fine there (Adam, 2026-09-23). Install Node and a current FFmpeg,
  drop the browser override, and try `--workers auto`.

## Lint: what the warnings mean

`render` stops on any lint **error**. Two warning kinds are expected and harmless on these
single-file compositions: `nested_structure_needs_subcomposition` (one per scene and caption page)
and `timeline_track_too_dense`. Both are advice about how the file looks in HyperFrames Studio's
timeline; a single-file composition is one of its documented patterns, and neither changes a
frame. `duplicate_audio_track` is real: it means an `<audio>` has no `data-duration` or shares a
lane, so `promo.py` gives every audio clip its real length and its own lane.

## HyperFrames rules the kit already follows (from its core skill, 0.8.66)

- Exactly one `gsap.timeline({paused: true})`, registered on `window.__timelines["main"]` after
  it's built; the key matches the root `data-composition-id`.
- The root's `data-duration` is fixed at compile time; clips carry `data-start` and
  `data-duration`.
- Never tween `visibility`, `display` or `autoAlpha` on a `.clip`; fade a child (`#sN-in`).
- No CSS `transform` on anything GSAP animates; set start states in `from`/`fromTo`.
- Transformed elements are block or inline-block and sized; no `<br>` (lines are block spans).
- Every `<audio>` has an `id`; no `crossorigin`; named fonts need a local `@font-face`.
- Deterministic: no clocks, no unseeded random, no network at render time, finite repeats.
  Caption pops use `yoyo` with `repeat: 1` so seeking backwards lands on the same pixels.
- **A per-frame driver and a GSAP tween never write the same element's transform.** The PERM
  film's stage labels were placed every frame by the particle projection (`style.transform`)
  and faded in with a GSAP `y` tween on the same element; during the fade GSAP's cached
  transform won and a label sat on the frame's top edge. The driver owns the outer element, the
  tween animates an inner one. HyperFrames seeks with events on, so `onUpdate` runs every frame.
- A timed `<video>` can't sit inside a timed wrapper (lint `video_nested_in_timed_element`: it
  gets the wrong frames). Wrap it in a plain div shown and hidden by opacity.

## Hand-built films: the PERM Tracker pattern (2026-09-23)

When a film needs more than the kit's scene types (3D, particles, rebuilt product UI), write one
`src/build.py` per film that emits a single composition, and keep the kit's measured helpers
(`import promo` for the bed, loudness and probes). Reference now: `~/money/video/hyperframes/permtracker-campaign/`
(the first PERM Tracker films were deleted 24 Sep 2026; see the campaign section below).

- **Every claim traced to a file**: `src/SOURCES.md` lists each on-screen fact with the product
  file or page it came from. A product's own code is a primary source for its labels and alert
  wording; its README can be stale (it said 16 calculators, the live page 13).
- **Scene cuts on measured bars** (`bar(k) = DROP + k * BAR`), the voice placed inside them.
- **One script, two formats**: `python3 src/build.py` (16:9) and `python3 src/build.py tall`
  (9:16, written to `tall/` with its own copy of the assets, since HyperFrames renders a folder).
  `pick(wide, tall)` for any number inside a GSAP line, and one tall CSS block appended last.
  Before changing a shared file, save the rendered 16:9 page and diff the new one against it:
  the only allowed differences are unstyled wrappers and no-op values.
- **Particles** (`assets/js/particles.js`): raw WebGL, every position a pure function of time
  and seeded randoms, so any frame renders alone. `vertical: true` turns the field and river 90
  degrees for 9:16 and keeps 16:9 pixels per world unit; with it off every new uniform is an
  identity, so the 16:9 film can't change.
- **`src/finish.py`**: loudness, the poster frame, blank-frame and length checks, a labelled
  contact sheet, and voice over music measured both ways (whole film, and under speech only).
- **Look at the render, not just snapshots**: the first full render's contact sheet caught three
  defects none of the planned snapshots had landed on (a label on the frame edge, a wordmark
  over the moving tile, a tile appearing before the circle reveal reached it).

## The paper-desk world: PERM Tracker films A and B (2026-09-24)

**These films, their 3D world and their folders were deleted on 24 Sep 2026 at Adam's call** ("the old ones
weren't good enough anyway"). Paths below no longer exist; the lessons stand. What replaced them is the next
section but one.

Adam's notes on the first film: no dark void, real objects instead of geometric shapes, 3D that moves
and morphs and interacts, continuity, the particle mess becoming the coloured stages, white letters on
the tile, no light hotspots. The answer is one shared engine, `~/money/video/hyperframes/permtracker-shared/lib/world.js`
(three.js r185), plus `ptfilm.py` (`write(..., world=plan, pre=js)`), `tools/finish.py`, `tools/short.py`,
`tools/thumbs.py` and `tools/render_both.sh`.

- **The world is the product's own look**: its #FAFAFA paper as a desk (dot grid drawn per pixel with
  `fwidth`, fading before it shimmers; fog the same colour, so no horizon), black borders, hard shadows,
  soft grey 3D shadows from one gentle key light. UI faces are unlit (exact colours); bodies are lit.
- **Actors that mean something**: real page captures as cards (with a browser bar that mirrors the DOM
  frame), manila case folders (the product's own case-card metaphor) with labels and stage tabs, a phone
  whose screen is a canvas the film draws, the PT tile, dashed paths that draw themselves (the site's hero
  illustration), and one particle set that morphs mess -> stream -> the site's own chart -> river -> logo.
- **3D to crisp DOM with no seam**: stand the card up face-on, then put the camera at the distance that
  maps the card's width to the DOM frame's outer width (`D = H / (2 tan(fov/2) * px_per_unit)`), offset
  so the centres match, and cross-fade in 0.15 s. Measured: 0 px shift, the page just sharpens.
- **Particles into real UI**: paint the product chart's bars empty, let the particles fall into them to
  each month's real share, then cross-fade to the real chart. The data is the site's, the motion is ours.
- **Cards that change** (a date recalculating, a window turning red): give the card `draw: "fnName"` and
  draw its face on a canvas each frame from time; return a key so the texture only uploads on change.
- **Finish check, per line**: it failed Film A at -2.9 dB. Cause: impact hits placed in the pauses of lines
  that the music's lift also lands in. Keep hits out of a line's pauses, or at 0.13 or less.
- **Lint error worth knowing**: a `<video>` with its own `data-start` inside a timed wrapper plays the
  wrong frames. Time the video on the stage and lay it over the frame.
- **Don't print a count the site disagrees with itself on** (/tools said "Seven calculators", the footer
  "All 16"). Say "Free calculators".
- **Stop a render the moment a text fix lands**; a 6-minute render of known-wrong text is waste. Kill the
  process group you started (`kill -TERM -<pgid>`), never Chrome by name: Adam's everyday Chrome shares it.

### Opening on an AI clip (the same films, 2026-09-24)

Adam generated two Veo clips and three stills for what the 3D can't do (a person waiting through the
seasons, real case files falling like dominoes). How they went in:

- **Use only the seconds that hold up, checked frame by frame.** The domino clip's line morphed and its
  camera swung from 3.7 s. Crop any camera HUD the model draws; 720p goes up with lanczos plus a light
  unsharp and is still a touch softer than the 3D, so say so.
- **Adam's call (2026-09-24): start right before anything moves, and use as much of the clip as holds up,
  near real speed.** Two cuts failed first: 2 s of a still line before a 0.3 s tip ("nothing happened"), then
  0.9 s of source slowed 2.5x ("there's more of the clip that's missing... speed it up a bit so more of it
  fits"). The approved cut is 2.15 s of source at 1/1.15 speed, tumble and settle included. Chaos that reads
  as physical (folders bouncing, one landing on its edge) is fine; a morph or a camera jump is not.
- **Pay the clip off inside the world.** After the dominoes, the missed filing window knocks the three
  recruitment cards over one after another and they stand again on "starts over": `rot` keys to FLAT with
  ease `in` (a fall accelerates), a soft paper hit on each landing.
- **For review on his phone:** email 720p copies to his own Gmail with `/office-docs`'
  `gmail-draft-attach.py` (over 4 MB it uses Gmail's media-upload route, 35 MB cap), check the To header,
  send the draft, and read it back from Sent. Two 13 s previews came to 9 MB.
- **Dip to the paper, never crossfade.** A straight crossfade ghosted a falling 3D card over the person.
  A #FAFAFA wash rises over the clip's last 0.2 to 0.35 s and clears over the next 0.3 to 0.4 s, and the
  world develops out of it: `Film.prologue(src, dur, wash_in, wash_out)` in `ptfilm.py`.
- **Cut the camera under the full wash.** At 30 fps, put the last pre-cut key between two frame times so the
  frame at `dur`, where the wash is at 1.0, is the first on the new camera.
- **9:16 without a 2.7x upscale:** the 16:9 clip is a bordered card on the dot paper with the camera looking
  straight down (a tilted camera shows the desk's horizon around it), and it punches in 3.7x under the wash.
- **A variant must not disturb the delivered cut.** `build.py --ai` writes to `ai/`; `cmp` the plain build's
  `index.html` and `build.json` before and after (byte-identical, both films, both formats).
- **Previews:** `tools/preview_ai.py` builds the variant, cuts the page to 13 s, renders strict, mixes offline,
  and cuts the delivered film's same seconds at the same loudness, skipping its frame 0 (the poster). It hit
  three traps: ffmpeg rejects `d=.6` (write `0.60`); `mix.py` choked on sounds starting after a shortened end
  (it skips them now); a strict render fails a video clip that starts after the end, so drop that clip from
  the preview page and never lower the coverage gate.
- **Compare like with like: each film keeps the mixer its delivered cut used.** The applicant film was
  remixed offline (`mix.py`); the attorney film kept the render's own mix, which sits the music 2 to 3 dB
  lower. Mixing the new cut one way and comparing it with an old cut mixed the other way read as a 4 dB
  drop on a line; mixed the same way the new opening measured 10.3 against the old 10.3.
- **Once he picks, the pick becomes the default build, and a switch keeps the old one.** `build.py` makes the
  picked film at the root; `--classic` rebuilds the first cut into `classic/` byte-identical; `--ai` writes the
  default build into `ai/` for previews. After flipping a default, check every tool that passed the old flag:
  `preview_ai.py` still passed `--ai`, which would have overwritten the delivered page.
- **Finals in one command:** `tools/final_ai.py A|B` moves the old finals into `renders/classic/` (never deletes
  them), builds, renders both formats strict, mixes where that film does, then `finish.py` and `short.py`.
  Measured here: a 55 s film renders in 4.5 to 7.7 min per format, a 13 s preview in 1.5 to 2.7 min.
- **Thumbnails are his call, and he kept the product.** The AI stills as big cards on the paper
  (`tools/thumbs_ai.py`) read well at 320 px; Adam kept the originals showing the real answer date and the
  deadline cards ("i like old thumbs"). Offer a picture thumbnail as an option, never as the replacement.
- **QuickTime keeps the old copy.** `open` on a path QuickTime already has open shows the file as it was before
  it was replaced. Close those windows first: `osascript -e 'tell application "QuickTime Player" to close (every
  document whose name starts with "B-16x9") saving no'`.
- **Before posting: YouTube's "AI use" setting.** "Creators must disclose GenAI content that ... Generates a
  realistic scene that didn't actually occur" (YouTube Help, read 2026-09-24). Both films need it; write it in
  the film's SOURCES and say it at hand-off. Google's terms don't claim ownership of Veo output.

**Writing the next Veo prompt, from what these two clips did:**
- **One simple action, early.** The dominoes' physics held for about 2 s and broke after 3.5 s; ask for the
  action in the first 2 s and a steady end state, not a long chain reaction.
- **Ask for no on-screen text or camera UI.** The window clip drew a fake camera overlay around the frame that
  had to be cropped away (a 1.24x crop of a 720p source).
- **Ask for a built-in exit.** The window clip ended in a white-out, which became a transition for free.
- **Change over time is Veo's strength.** Seasons turning outside one window read beautifully; interacting
  objects are its weakness.
- **Keep the person consistent** if a still and a clip should match: the thumbnail still showed a man, the
  clip a woman.
- **Get 1080p if the plan allows.** These came at 720p and were enlarged 1.5x.

## The PERM Tracker campaign: a split-flap board (2026-09-24, the current films)

Four cuts on Adam's "free reign... the most important thing is that it's good" brief: a trailer and an explainer
per audience, each nodding to the other, 16:9 and 9:16. `~/money/video/hyperframes/permtracker-campaign/`
(README, SOURCES.md; self-contained: its own captures, fonts and `lib/ptfilm.py`).

- **One idea carried through:** a departures board. Trailers run dark while you wait and cut to the site's paper
  on the music's return ("the lights come on"); explainers are the daylight version, each chapter opening on a
  flap board that parks in a corner as a "you are here".
- **The board is planned in Python, drawn in JS** (`lib/camp.py` `Board`, `lib/board.js`): each cell turns
  through the drum one flap per 45 ms, capped at nine flaps; the same plan synthesises the clatter track, so
  every flap heard is a flap seen. Colour-only changes are one flap. A spinning "searching" row needs its
  last blank clamped before the reveal, or it lands after the answer.
- **Trailer music is cut, not faded:** `edit_music` lays sections of one track on the film clock so the
  intro plays, then the track's own return lands on the reveal (measure the jump in 50 ms RMS; the pool's
  documentary album has four tracks with a clear return).
- **`precheck.py` before every render:** mixes the page's `<audio>` tags offline and runs finish's per-line
  voice test in seconds. It caught what the first render failed on (a line holding a hit, a bass impact and a
  board landing measured 1.6 dB over its own pauses).
- **Flap transients push a linear loudness gain past 0 dBTP** (+0.61 measured); the campaign's finish adds a
  limiter after the gain and fails on true peak over -1.0.
- **`Film.words()` returns film time already;** adding the line's start again put every word-timed cue past
  the film's end.
- **Look at every capture before using it:** one "government page" was eCFR's CAPTCHA interstitial.
- **HyperFrames refuses to render under 1 GB free** (`checkDisk`, "Low disk space"), and on this Mac its
  browser lives in `~/money/remotion-project/node_modules/.remotion/` (`promo.py` `OLD_MAC_CHROME`,
  `tools/chrome-gl.sh`): never delete that folder while this Mac renders.
- Measured here (DOM-only, no WebGL): a 49 s film renders in about 4 min per format, 62 s in 9 to 11 min, 97 s
  in 8 to 11 min; the 16:9 pass runs slower when a finish job shares the CPU.

## Measuring a new track

`python3 measure_music.py track.mp3 --out-dir ~/money/video/pools/music/cues`, then add the
track to `pools.json`. Checked 2026-09-23 against brag's librosa cue files for its five tracks:
tempo within 1%, and 92-95% of beats within 50 ms on four of them (68% on one). Two fixes got it
there: plain spectral flux follows hi-hats and put the grid 0.4 of a beat off the kick, so
onsets are mel-weighted; and a tempo range up to 180 BPM doubled the slow tracks, so it stops at
160. Where a brag cue file exists, use it.

## A voiced explainer, hand-built (a client site, 2026-10-20)

`~/money/video/hyperframes/client-site/` (`src/build.py`, `src/finish.py`, `src/SOURCES.md`): the pattern for a factual film
where every word must be sourced. Full write-up: `field-lessons.md` #455. In short:
- **Story order:** the name, why it's needed (the problem), what's done today, the product on the music's lift, how it
  works, what the tests found, one line alone on a plain colour for the key result, status. Adam rejected the first cut
  for having no voice, and the second for never saying why the product exists.
- **The voice says the captions word for word.** The captions are already traced in SOURCES.md, so nothing new is
  claimed out loud. Every line is a full, natural sentence.
- **Karaoke on whole lines:** the caption shows complete; each word lights at its edge-tts WordBoundary time. Words the
  voice won't say (a brand over its wordmark) are lit from the start. Match spoken to shown words in order after
  stripping punctuation and case.
- **Pronunciation without ears:** compare a brand's spoken word length across spellings (0.7 to 0.8 s for a word;
  letter by letter runs well over a second) and feed TTS the plain-word form.
- **Fit loop:** `voice()` raises when a line would end within 0.5 s of its caption leaving, so timing errors stop the
  build before a viewer ever sees them. A cut can hide a caption's exit under the navy dip between scenes.
- **Mix:** one `calibrate_beds` gain per voiced line, then `finish.py` re-measures each line in the render and fails
  under 7.5 dB. A quiet section of the track can take the bed to full; that's correct.
- **Check before rendering:** `npx hyperframes@0.8.66 snapshot . --at 1.8,12,27,73 --no-end --timeout 15000`, then the
  contact sheet. A full 85 s render is about 11 minutes per format on the 2015 Mac; never run another headless browser
  beside it.


## A talking-character film with AI clips and cards (a holiday greeting film, 2026-11-30, HyperFrames 0.9.107)

Hand-built (no kit): `video/src/build.py` writes `index.html` from a plan, `mix.py` the sound.
The film lessons (voice, Dreamina clips, captions, music, phone delivery) are the author's own notes;
these are the engine parts.
- **Video clips in a composition**: `<video class="clip" src=... muted playsinline data-start=S data-duration=D
  data-media-start=M>`; the runtime handles visibility from `data-start`, GSAP handles opacity and scale. `npx
  hyperframes docs data-attributes` (and `docs audio`, `docs compositions`) answers attribute questions offline.
- **Render only the start** to preview the part that's made: set the root's `data-duration` and the timeline's final
  `tl.set({}, {}, T)` to the preview length (`PREVIEW_UNTIL=<s>` in the builder), render, then rebuild without it.
- **Stills at exact times**: `npx hyperframes snapshot . --at 23.8,24.95 --no-end --keep --output <dir>`; crop and stack
  them to judge a transition frame by frame (a 0.15 s step shows fades, pops and ghosting).
- **Transitions that read as clean**: the next card slides in from the left (`xPercent:-100` to 0, 0.6 s, power2.inOut)
  over the moving clip, decorations ride with it, and the clip is hidden only after it's covered; a later page fades in
  on top of the earlier one. A clip with no spare tail is held on its last good frame only behind a covering card.
- **Layout check after any size change**, in a real browser on a local server: reset every element's `transform` and
  `opacity` first (GSAP's start states move slid-out cards off the frame), then test `scrollHeight > clientHeight` on
  every card, caption height against one line, and element boxes for overlap. It caught an arch picture over its word,
  a palm into a grid row and a long title into a palm that the eye check missed.
