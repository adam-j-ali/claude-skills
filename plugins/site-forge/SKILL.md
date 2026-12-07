---
name: site-forge
description: >-
  Build a distinctive, production-grade website (single-page or multi-page) — and an optional
  promo video (HyperFrames kit; Remotion fallback) — for any business, product, or person, then deploy it
  free. Use whenever the user wants to build, design, mock up, prototype, or
  pitch a website, landing page, demo/spec site, or portfolio — for a local
  business, a product launch, cold-outreach demos, or themselves — even if they
  never say "site-forge". Adapts a unique aesthetic and structure to each brief
  (never a template). Two modes: auto (fast, autonomous, free agent-made media)
  and full (interactive, best quality, Gemini + Veo media).
argument-hint: "[auto|full] <what to build, for whom, any assets/links>"
---

<references_contract>
## References are mandatory, not optional

This skill ships **32 reference file(s)** (822KB). They exist because
the details in them were expensive to learn and are wrong to guess at.

**The rule: read the matching reference BEFORE you act, never after.** Reading it
afterwards to check your work is too late, the mistake is already in the output.
If a task touches an area below and you have not opened that file this session,
you are not ready to do the task. Opening one is cheap; redoing shipped work is not.

The full map with per-file triggers is in this skill (see the reference index /
map section below). Do not treat it as a menu of optional extras: it is the
index of what you are required to know before touching each area.

Manifest:

- `references/aesthetics.md` (7KB). Aesthetics: derive a fresh look per brief (the anti-slop rules, self-hosted type, the theme as CSS variables, how to recognise an AI-built site)
- `references/ai-media.md` (9KB). AI media: getting images and video for the site, auto vs full (jina, Gemini, Veo 3.1 in Google Flow as of Oct 5 2026), scrub frames, checking stock before a swap
- `references/cms-options.md` (5KB). CMS options for hand-written static sites (default none; a git-based CMS when a brief earns one)
- `references/components.md` (98KB). Components: carousel, video player, counters, Netlify Forms markup, nav and the transparent-to-solid header (measured trip), mobile submenu, the preloader and the one curtain lift rule (`#curtain-lift`), action bar, galleries, video bands, social cards, the small-label system, grey tokens
- `references/deploy.md` (39KB). Deploy: the ask-first gate, Netlify Forms (`#forms`), CLI and API gotchas, the security baseline, robots.txt (`#robots`), the LAN phone preview (`#lan-preview`), pre- and post-deploy checklists
- `references/design-profiles.md` (12KB). Design profiles: the craft floor vs aesthetic defaults, local-service / creative-portfolio / personal-agency, named bends (trap tags), the travel candidate
- `references/design-stack.md` (18KB). The design stack: the frontend-design plugin, taste-skill and Impeccable, commands, the conflict table, two reference builds
- `references/domains-and-email.md` (29KB). Domains & email: buying the name, DNS through the Porkbun API, HTTPS, DMARC, mailboxes, handover
- `references/free-media-library.md` (40KB). Free media library: music, voices, SFX, footage, photos, illustrations, icons, science images, AI generators, 3D, engines (labelled FREE / CREDIT / COND / NO)
- `references/hyperframes-video.md` (32KB). HyperFrames promo video, the engine from 2026-09-23: the kit (brief, build, render, finish), formats menu, voice and music pools with rotation, measured music level, the GL shim for WebGL on the 2015 Mac, lint notes, hand-built films, opening on an AI clip, a talking-character film with AI clips and cards (video clips, preview renders, transitions, the browser layout check)
- `references/images.md` (15KB). Images & media assets: height:auto, object-fit, lazy-loading and CLS, ffmpeg, harvesting the client's own photos (GBP, Facebook), favicons (the one home)
- `references/interactive-3d.md` (26KB). Interactive 3D: canvas pseudo-3D by default, Three.js capability-gated, WebGL debugging, cursor interaction (Adam's own site only)
- `references/layered-visuals.md` (20KB). The layered visual system: offset blocks, tone panels, numbered spine, live calculator, film band, drawing kit, label collisions, brand marks
- `references/load-transitions.md` (9KB). Load transitions: one picture per load (the route skeleton IS the page's own, sized from measurement; no keyed page fade; nothing above the fold animates in; kept rows; reserved late arrivals; the curtain; warm data), plus the frame recorder `scripts/film-load.mjs` + `film-sheet.py`
- `references/local-seo-and-ai-search.md` (59KB). Local SEO + AI search: the six moves, two of which break Google's own rules; indexing a new site, the Search Console quota (`#gsc-quota`), IndexNow, Ahrefs, site-name signals (`#site-name`), the snippet Google builds
- `references/mobile-chrome.md` (12KB). Mobile chrome: the header, the menu, the sticky action bar, the floating button, phone chrome over a photo hero
- `references/motion-vocabulary.md` (8KB). Motion vocabulary: 21 moments with timing, easing and reduced-motion state; native scroll by default
- `references/page-composition.md` (34KB). Page composition: why a page feels full or empty (bands, layering, masks, dividers, voice), and service-area maps
- `references/performance.md` (28KB). Performance: page weight and delivery, critical CSS under a strict CSP, font loading and the reveal gate (measured 2026-08-05), lazy below the fold, Lighthouse
- `references/profile-creative-portfolio.md` (13KB). Profile: `creative-portfolio` (photographers, designers, artists, studios)
- `references/profile-personal-agency.md` (4KB). Profile: `personal-agency` (an agency's own site, from one real brief)
- `references/quality-checklist.md` (127KB). Quality checklist, run before shipping: critical CSS (`#critical-css`), glued text (`#glued-text`), the social card (`#social-card`), static gates, the rendered audit
- `references/reference-sites.md` (17KB). Reference sites, the swipe file: Terra Lawn Care (conversion copy), Studio Kiln + Kurppa Hosk (the award tier, observed), Details.so's free previews (the image-driven pattern vocabulary, Adam's default since Oct 21 2026)
- `references/remotion-video.md` (42KB). Remotion promo video, the fallback engine: the proven pipeline, the measured mix, route films, 3D in Remotion, and the superseded 2026-09-23 stack decision
- `references/scroll-effects.md` (23KB). Scroll effects: scrub sequences, the transformation hero (Google Flow), before/after, progress bar and back-to-top ring, step-driven stories (measure on scroll), perf rules
- `references/scroll-performance.md` (13KB). Scroll performance: the bugs that make a build feel cheap
- `references/seo-security-audit.md` (16KB). SEO, local SEO and security: the audit, the one security header set (`#security-headers`), what it keeps catching
- `references/signature-pieces.md` (20KB). Signature pieces: the seafood build as worked recipes (tags, rope rail, season line, weight-true diagram, pinned strip, sticky story, text bubble, map, tides, packer) plus the agency site (sticky phone story, name fill, tick-box receipt, day track, once-per-session curtain)
- `references/stack-and-wiring.md` (9KB). Stack & wiring: native scroll by default; GSAP + ScrollTrigger, Lenis only when a brief needs it; reduced motion, CDN/SRI
- `references/svg-line-work.md` (10KB). SVG line work: a scroll-drawn thread that actually behaves
- `references/verify-outbound-links.md` (2KB). Verifying outbound review and profile links: the canonical Google, Facebook and Nextdoor forms, proved in a real browser
- `references/world-kit.md` (13KB). World kit: build the page's devices from the client's own world (the method, not a kit)

</references_contract>

# Site Forge

<objective>
Turn a one-line brief into a finished, deployed, award-quality website. The
output is a self-contained site with no build step on a CDN stack — a single
`index.html` for a one-pager, or a multi-page set that shares one byte-identical
shell (head, nav, footer, scripts) — optionally paired with a promo video (HyperFrames kit). The rule that makes this worth
running: **every site is designed fresh for its brief** — a plumber's one-pager
and a SaaS launch must look nothing alike (different palette, fonts, layout,
sections, motion). The references here are a **capability library you draw
from**, never a checklist you fill in. Start from a clean, fast, responsive
floor and add only what the brief earns; the references are a starting point,
not a ceiling — exceed them when the brief calls for it.
</objective>

<execution_context>
Phase 0 resolves the mode:

- **auto (fast):** Do as much as possible yourself. After the one plan/approval
  gate (Phase 3), run to completion without asking. Use only media you can make
  yourself for free (jina; MCP/Higgsfield if present). If a step blocks, needs
  interaction, or fails — skip it, keep going, list it under "Skipped / upgrade
  later" at the end. Bias to shipping.
- **full (best quality):** Interactive. Ask whenever a choice meaningfully
  changes the result, and use the best *free* media even when it needs the user
  (Google/Gemini for images, Veo 3.1 Fast in Flow for video — hand them exact
  prompts, they generate, drop the files). A blocked step → ask them to step in.

Both modes:
- 🟢 Auto: explore the environment, design, write code, extract frames, run
  ffmpeg, local-preview, and deploy *after* approval.
- 🟡 TWO mandatory gates in both modes: (1) the Phase 3 plan before building, and
  (2) **the deploy itself — ask immediately before every deploy, every time.**
  Approval for one deploy is never approval for the next. Default is local preview.
- 🔴 Never: invent fake credentials/keys; publish claims the user flagged as
  unverified without a disclaimer; enter the user's secrets into forms.
</execution_context>

<process>

<phase name="0_mode_and_brief">
## Phase 0 — Mode + brief
First token of the invocation (`auto`/`full`) sets the mode; the rest is the
brief. If no mode is given, ask once. Capture: who it's for, the goal, any
assets/links/voice. Thin brief → in `full` ask 1–2 sharpening questions; in
`auto` infer sensibly and record assumptions in the plan.
</phase>

<phase name="1_explore">
## Phase 1 — Explore (this is what makes it portable)
Detect what's actually on this machine before planning, quickly and in parallel:
- **Skills:** `frontend-design:frontend-design` (plugin), `design-taste-frontend`, `impeccable`,
  `jina-image-search`, `remotion-best-practices`, `higgsfield-generate`, `here-now`
  (`ls ~/.claude/skills` + plugin list).
- **MCP:** context7, higgsfield, any image/video servers.
- **CLI/runtime:** `node`, `npx`, `python3`, `ffmpeg`, `edge-tts`, `netlify`,
  and the **OS + version** (`sw_vers` — version matters; macOS < 15 needs the
  Remotion workaround in `references/remotion-video.md`).
Record what's present. Prefer live skills/tools when found; fall back to this
skill's baked-in references when not. Install nothing yet. When a step needs a tool, ask
Adam first (installing anything is his call), just before that step (Phase 5/6); the Netlify
CLI only at deploy.
</phase>

<phase name="2_design">
## Phase 2 — Design direction (the design stack, in order)
**All three run, every build. See `references/design-stack.md` for the full
detail, command list, and conflict table — read it now if you have not.**

0. **Pick the PROFILE before anything else.** Read `references/design-profiles.md`
   and state it in one line: *"Profile: creative-portfolio. Bending display-size
   ceiling, serif ban, scrim floor, conversion furniture. Craft floor unchanged."*
   The default is `local-service`; `creative-portfolio` covers photographers,
   designers and artists; `personal-agency` is Adam's own. The profile decides which
   of Adam's aesthetic rules are in force — the **craft floor never bends**, so
   WCAG 2.1 AA (`~/.claude/reference/accessibility.md`), 16px body,
   4.5:1 contrast, 44px taps, reduced-motion, schema, the sixteen social
   tags and the security headers apply no matter what the brief or a reference site
   does. Getting this wrong produces a trades site wearing a portfolio's photographs.

1. **Read `references/page-composition.md` first** (it is the difference between a
page that feels designed and one that feels empty), **then `references/world-kit.md`**
(added 2026-09-23: dig the client's world for 8 to 12 real objects and build every label,
progress marker, divider, diagram and order piece out of them, derived fresh per client;
`motion-vocabulary.md` for how it moves), then **invoke the `frontend-design:frontend-design`
skill before any markup** (the installed plugin; if it's missing, say so in the plan and work from
`references/aesthetics.md`, since the old bundled copy was stale and is gone).
2. **Invoke `design-taste-frontend`.** State its one-line design read
   ("Reading this as: <page kind> for <audience>, with a <vibe> language…") and set
   the three dials. Use taste-skill's own defaults and presets. **The one carve-out:
   its perpetual-motion unlock at MOTION_INTENSITY > 5 stays off** — no pulse,
   shimmer, float, typewriter, or infinite loops. Skip its React/Tailwind stack
   section on static builds.
3. **Impeccable** is already running: its hook fires on every write. Its commands
   are the Phase 7 gate.

Then use `references/aesthetics.md` as the theme/type/layout-derivation helper.
This is the anti-slop gate and the biggest quality lever. Commit to
a bold, brief-specific direction:
- One clear aesthetic, executed precisely; a distinctive font pairing (never
  Inter/Roboto/Arial); a cohesive palette as CSS variables.
- The *structure* — which sections, what hierarchy, the one memorable moment —
  derived from the brief. **Do not reuse the last site's shape.**
- Which capabilities fit, and which to leave out (see the Reference map). A
  simple brief may use none of the heavy effects; a flagship may use several.
Write a 3–5 line design brief to carry into the plan.
</phase>

<phase name="3_plan_and_approve">
## Phase 3 — Plan + approve (the one gate, both modes)
Present a tight plan: design direction, sections, capabilities you'll use, what
you'll **install/run**, what **spends credits** (AI media), and (in `full`) what
**needs the user**. In `auto`, also list likely skips. Approval here is the only
mandatory stop in `auto`.
</phase>

<phase name="4_media">
## Phase 4 — Media (per mode)
See `references/ai-media.md` and `references/images.md`.
- `auto`: jina for images (and try for embeddable/scrub video); MCP/Higgsfield
  if present and free; extract scroll-scrub frames from any clip with ffmpeg.
  No good video available → ship image-only (Ken-Burns) and flag the upgrade.
- `full`: best free media — Gemini images, Veo 3.1 Fast in Flow video (hand the
  user exact prompts) — plus everything `auto` can do.
Always: right dimensions, `object-fit`, lazy-load, the `img{height:auto}` rule,
and the before/after same-base edit trick when the brief wants it.
</phase>

<phase name="5_build">
## Phase 5 — Build the site
Write the site as self-contained HTML — one `index.html`, or a multi-page set
(see below) — with CDN libs via SRI'd `<script>` tags (nothing to install). Compose from the capability references chosen in Phase 2,
reading each only when you use it (see the Reference map). Stagger heavy effects
(one per viewport), lazy-init below the fold, keep the console clean, and match
implementation complexity to the aesthetic — restraint for minimal briefs,
elaboration for maximal ones. Two starting points, both rebuilt to the craft floor on Oct 13 2026 (self-hosted fonts, 14px floor, native
scroll, JSON-LD and the hash-based security headers, every gate passing on sample data):
`assets/templates/index-skeleton.html` for a one-pager, and **`assets/templates/terrain/`** for a multipage
home-services build (19 pages, photo headers, wave dividers, rotating masks, 120 skin variations via
`skin.py --slug <client>`). terrain's business facts live only in `site.json`, and `build.py` refuses to
build while a placeholder is left. Reshape both for the brief; keep terrain's composition rules.
**Drop-in pieces Adam has picked to reuse, unprompted, wherever they fit:** `assets/templates/fan-deck/`, a stack of real
pictures that fans out into a labeled spread on scroll, as a section or a hero (Adam, Oct 21 2026: "save it so i can
use it anytime"). Its README says when it fits and how to drop it in; its engine (`fx-scroll.js`) drives any
scroll-keyed layers.

**Impeccable's hook fires on every write.** Resolve its findings as they appear,
not in a pile at the end — each one either gets fixed or explicitly classified as a
false positive with a stated reason. Never inline-suppress a rule to skip fixing it;
suppression needs Adam's confirmation. After ~6 edits it goes quiet to avoid noise,
which is why the Phase 7 audit is a separate hard gate.

**Single-page vs multi-page.** A one-pager ships as a single `index.html`. A brief
with distinct audiences or real depth (a business site with patient / physician /
pricing / about sections, a marketing site with a Science page) earns a **multi-page**
set instead — separate `*.html` pages sharing one chrome. With no build step the
shared blocks are hand-copied, so **drift is a real bug**: keep the `<head>` (incl.
the no-FOUC theme snippet), nav, footer, and `<script>` tags byte-identical across
every page, and verify by hashing them before deploy — a page that quietly diverges
(different fonts, a missing toggle, a dead link) is the classic failure. Give each
page its own self-referential `canonical`/`og:url` + `<title>`/description, emit a
`sitemap.xml` + `robots.txt`, and `noindex` any private/app mockup pages. If the page
count or shared-block size makes hand-copying fragile, a tiny include step (Node
concat, or Eleventy/Astro) is a fair trade — but only when the brief earns it;
default to no-build.
</phase>

<phase name="6_video">
## Phase 6 — Promo video (optional)
**When the brief asks for a promo video — a "full shebang", "with video",
"VO/karaoke captions/music" — BUILD it here. Do NOT defer it to a MEDIA-PROMPTS
prompt.** The promo is my-tools work (edge-tts + ffmpeg + HyperFrames, all
free and local) and runs on whatever images the site already has — stock
placeholders are perfectly fine for it. Deferring-with-a-prompt is ONLY for
credit/paid AI media (Gemini stills, Veo clips). Confusing the two is a real
miss: on a "full shebang" build the promo must be rendered and embedded (a
click-to-play film section) before the site is called done.
If the brief wants a video, build it with the **HyperFrames kit** (Adam's call, 2026-09-23):
write a brief, then `promo.py build`, `render` (strict, in the background) and `finish`, per
`references/hyperframes-video.md`. The kit picks voice and music from the pools with rotation,
sets the music at a MEASURED 10.5 dB under the voice, and renders 16:9 and 9:16. **Look at the
contact sheet before the film goes anywhere.** Remotion is the fallback: full pipeline (VO →
karaoke captions → **sequence render with the voice → ffmpeg stitch**, incl. the macOS < 15
workaround, then the bed mixed in by `scripts/mix-measured.py --mp4`, which bisects its gain to a
MEASURED separation and outputs stereo) in `references/remotion-video.md`, using
`scripts/build-captions.py`, `scripts/render-video.sh` and `scripts/mix-measured.py`.
For a per-journey ROUTE film (animated map, camera per stop) see the 2026-09-14 section of
`references/remotion-video.md`.
Pick music, voice, SFX, footage and photos from `references/free-media-library.md` (labelled
FREE / CREDIT / COND / NO, with exact credit lines). 3D: WebGL inside the kit through its
`tools/chrome-gl.sh` shim (`references/hyperframes-video.md`), or `@remotion/three` in the fallback
(the 2026-09-23 section of `references/remotion-video.md`).
The kit needs Node (npx), edge-tts and ffmpeg; Remotion only for the fallback. In `auto`, a render
failure → skip + flag; in `full`, ask the user to help.
</phase>

<phase name="7_qa_and_deploy">
## Phase 7 — QA, then STOP. Deploy is gated.
Run `references/quality-checklist.md` (CSS collisions, JS TDZ, `img` stretch,
form detection, lazy-load timing, mobile pass, console-clean, reduced-motion).

**Font loading + reveal gate (hard gate, added 2026-08-05):**
```bash
python3 ~/.claude/skills/site-forge/scripts/audit-fontload.py <site-dir>   # exit 1 on HIGH
```
Catches the two fleet-wide defects: a font swap re-wrapping the page (30 of 33 sites, zero
fallback metrics) and a preloader gated on `window.load` (all 24 curtain sites). Self-host fonts,
emit metric-matched `'<Family> Fallback'` faces AND put them in the stacks, never wait on a
`loading="lazy"` image, and ship a `<noscript>` curtain fallback. When a curtain lifts is one rule:
`references/components.md#curtain-lift`. Measured tables: `references/performance.md`. The fixers
live in `~/money/_tools/`.

**Then these mechanical gates, all of which have caught real shipped defects** (what each one
checks and its traps: `references/quality-checklist.md`, "Static gates, probed"):
```bash
python3 <skill>/scripts/audit-seo.py <dir>             # SEO, local SEO, security. exit 1 on HIGH
python3 <skill>/scripts/audit-local-seo.py <dir>       # sticky call bar, AI-bot robots, city pages; --fleet ~/money
python3 <skill>/scripts/audit-voice-and-type.py <dir>  # voice, small tracked type, colours, CSS url() per sheet. exit 1 on HIGH
python3 <skill>/scripts/audit-comments.py <dir>        # privacy: no real names, client notes or TODOs in shipped comments; --fleet
python3 <skill>/scripts/fix-glued-text.py <dir>        # MUST run as a build step
python3 <skill>/scripts/audit-serp-text.py <dir>       # glued text + site-name signals
python3 <skill>/scripts/audit-output.py <dist>         # double-escaped entities, empty ?v=, UK spelling, digs, spelled-out numbers, count-ups at 0
python3 <skill>/scripts/audit-bands.py <dist>          # band tone and divider seams; fails loudly if it sees no dividers
python3 <skill>/scripts/audit-critical-css.py <dist>   # the giant-header-until-you-reload bug
python3 <skill>/scripts/audit-ios-aspect-ratio.py <dir>  # iOS-only grid collapse; run --probe, the static pass over-reports ~10x
python3 <skill>/scripts/audit-internal-links.py <PROJECT ROOT>  # orphan pages (and pages down to one inbound link); --fleet ~/money. exit 1 on any
python3 <skill>/scripts/audit-sitemap.py <site-dir>    # lastmod derived, no changefreq/priority. exit 1 on HIGH
python3 <skill>/scripts/audit-dead-targets.py <PROJECT ROOT>  # every href/src/poster/srcset, in-page anchors, banned link shapes; --probe self-tests
python3 <skill>/scripts/audit-dead-targets.py dist --host <domain>  # AFTER prune-dist: CSS url(), imagesrcset, absolute same-host URLs
python3 <skill>/scripts/audit-forms.py                 # Netlify form detection on + a notification recipient (fleet)
python3 <skill>/scripts/qa-static.py <dist> --probe    # 14 static gates; a clean run means nothing until the probe has failed
python3 <skill>/scripts/qa-static.py <dist> --bend-infinite=name,name   # only for endless animations Adam allowed for this build; printed every run, recorded in DESIGN.md
python3 <skill>/scripts/token-contrast.py --css styles.css --check ink:paper:text   # WCAG contrast for colour tokens, light and dark
node <skill>/scripts/scroll-perf.mjs <base> '/page=<section selector>'  # any scroll stage or scroll-written motion: style/script ms and jerky frames under a trace; run A B B A
python3 <skill>/scripts/fullpage-shot.py <url> --web   # a screenshot with the PHOTOS in it
python3 <skill>/scripts/preview.py 8096 dist --qa      # loopback QA server + /__qa/host.html for the iframe size sweep
<skill>/scripts/sweep-frames.js   # paste into evaluate_script from /__qa/host.html at 390/768/1440: overflow, text under 14px, hit boxes, edges, clipped text, broken images
<skill>/scripts/svg-labels.js     # same harness: every visible diagram/map label at its real on-screen px, outside or colliding
python3 ~/.claude/skills/diagrams/scripts/diagram-geometry.py page.html fig.svg   # SVG connectors and label masks (the diagrams skill)
python3 <skill>/scripts/lh-abba.py <before-url> <after-url>  # before/after Lighthouse INTERLEAVED; one Chrome at a time; the absolute phone score comes from pagespeed.web.dev (performance.md)
python3 <skill>/scripts/lh-sweep.py <base-url>   # a11y/best-practices/SEO on EVERY sitemap page; exit 1 under 100
zsh <skill>/scripts/solo-headless.sh node <skill>/scripts/axe-site.mjs <base-url>   # axe-core at WCAG 2.1 AA, every sitemap page + a 404, 1440 + 390; exit 1 on serious/critical. PERM's audit_axe.mjs fails on our strict CSP. Then a keyboard-only pass: Tab through every page, focus always visible, skip link works, no trap
node --check <dist>/assets/js/*.js                     # one syntax error in a bundle kills every page silently; wire it into the build
python3 <skill>/scripts/netlify-api-deploy.py --site <id> --dir dist --host <host>   # the deploy when the netlify CLI is missing (it is on this Mac since Nov 2 2026); checks the host before any upload
python3 <skill>/scripts/dist-vs-live.py <host> dist   # AFTER a deploy: live == dist, byte for byte; also the answer to "deploy everything" when nothing changed
python3 <skill>/scripts/contact-sheet.py <capture.png> <frame_h>   # cut a full-page capture into screen-height frames
```
**Only where the site has the markup they read:** `scripts/verify-scrims.py` (`--solve` finds the
LIGHTEST scrim that clears 7:1) on a site with scrimmed hero images and `assets/img/index.json`
(it exits 0 with a scope message otherwise; its scrim layers are gutter-demo's, so copy the site's
own gradient stops in first), and
`scripts/check-crops.py` and `scripts/colour-system.py`, which read the portfolio build's markup only (its frame
classes and its grey "contact sheet" rule): run elsewhere, `colour-system.py --write` would have
regreyed 23 to 101 photos per site.
**Text over a photo on a site with no `index.json`:** hide the text with the CSSOM, screenshot, and take the brightest
10% of pixels in each text box (`~/money/seafood-demo/qa/scrims/boxes.js` in chrome-devtools + `analyze.py`).
Measure at 390 too: the phone scrim is lightest at the top, where the breadcrumb sits (3.57:1 there on the seafood build).

**What the static gates can't see**, each in full where it lives:
- **iOS-only grid collapse**: an `aspect-ratio` child with no width shrinks or vanishes on WebKit
  only (a 259px hero on a 440px phone, a 3x2px map), so Chrome can't show it. Field lesson #229.
- **First paint shows the unstyled header** on iOS (1350px of header on a 390x844 phone):
  `fix-critical-css.py <site> --write` as the LAST build step, verified by disabling the
  stylesheets and measuring, `references/quality-checklist.md#critical-css`.
- **An outbound link is proved only in a real browser asserting the page TITLE** (Maps answers 200
  to every URL; Yelp, BBB, Angi and HomeAdvisor 403 a script): `references/verify-outbound-links.md`.
- **Never send Adam a screenshot from the automation tab**: it composites no images, so every
  photo is a grey box. Use `fullpage-shot.py --web` (field lesson #281).
- **Glued text** Google prints verbatim: `references/quality-checklist.md#glued-text`.
- **Site-name signals** on the homepage: `references/local-seo-and-ai-search.md#site-name`.
- **Click every interactive element** in a real browser and assert a state change, hit-tested with
  `elementFromPoint` at its own centre (a synthetic `.click()` skips hit-testing):
  `references/quality-checklist.md`.
- **If anything feels janky, TRACE it, don't sample it**: `references/scroll-performance.md`.

**Design-stack gate — hard, before deploy, no exceptions:**
1. `/impeccable critique` (UX review) then `/impeccable audit` (a11y, perf, responsive).
2. Every finding fixed, or classified a false positive with a stated reason. Never
   inline-suppress. Suppression needs Adam's confirmation.
3. Run taste-skill's own pre-flight checklist (its Section 14).
4. Grep the CSS for `infinite` animations and tinted `box-shadow`, and neutralize
   both. This catches the one taste-skill setting we deliberately override.

**Default is LOCAL.** Preview on `scripts/preview.py` only, never `python3 -m http.server` (no
HTTP Range, so video can't seek; no extensionless URLs; no custom 404). **Don't deploy unless the
user asks in that moment**, and batch every outstanding fix into ONE deploy per review round (38
per-fix deploys to one site exhausted a monthly Netlify allowance). Before the first deploy, run
mobile QA on the REAL PHONE over a LAN preview of `dist/` (`make-dist.py .`, then
`preview.py 8099 dist 0.0.0.0`), plus `emulate` at `390x844x3,mobile,touch` for the mechanical
checks (a true viewport; `resize_page` is floored around 500px): `references/deploy.md#lan-preview`.

**Never deploy the project root** (`.netlifyignore` isn't honoured by `netlify deploy --dir`; a
root deploy once published a client's home address and a tracker password). Every deploy, after
asking:
```bash
python3 <skill>/scripts/make-dist.py .        # withhold by TYPE: no .py/.md/package.json
python3 <skill>/scripts/prune-dist.py dist    # withhold by USE; refuses to empty assets/og|img|fonts
du -sh dist                                   # LOOK at it: tens of MB, not hundreds
netlify deploy --prod --dir dist --site <id>  # or scripts/deploy-netlify.sh dist <name>
<skill>/scripts/verify-published.sh <host> [owner-street-name]   # must print "clean"
```
`scripts/deploy-netlify.sh` refuses any folder that isn't a built `dist/` and installs nothing
(with no Netlify CLI it says how to install it and exits 1: ask before installing). Confirm `SITE`
equals the host you deployed to (`curl -s https://$H/robots.txt | grep Sitemap`): every SEO gate
passes when it names a domain that has never existed. Forms: `references/deploy.md#forms`. **Then
set up Cloudflare Web Analytics by default** (the user usually wants it): ask for a beacon token
for the deployed hostname, inject the snippet before `</body>` with NO SRI (Cloudflare rotates it,
the documented exception), and redeploy, asking first as for any deploy. In `auto`, surface it as
a "needs the user" item with the exact hostname. The full pre- and post-deploy checklists:
`references/deploy.md`.
Report the live URL, what was used, and (in `auto`) the Skipped / upgrade-later
list.
</phase>

</process>

## Reference map (read on demand — do NOT preload all of these)
Every script in the Phase 7 gate list is documented there, so this map lists the references
and the tools that aren't gates.

| Need | File |
|---|---|
| **Field lessons** cited by number in these files ("field lesson #229") are the author's post-mortems from a fleet of client sites. They aren't shipped, because each one is about a real business, and every rule here stands without them. Keep your own the same way: one numbered entry per shipped defect, read before the next build | your own notes |
| **Design profiles**: the craft-floor / aesthetic-default split, which genre bends what, the named bends (trap tags). **Read at Phase 2 before designing.** | references/design-profiles.md |
| **World kit: the method behind the build Adam loved** (things look like things; visual-heavy; built-in quotes; pacing; interaction that answers real questions; anti-template guardrails). **Read at Phase 2 on every build.** | **references/world-kit.md** |
| **Motion vocabulary**: 21 moments with trigger, timing, easing and reduced-motion state; native scroll by default | references/motion-vocabulary.md |
| **Signature pieces**: worked recipes from the seafood build (trap tags, rope rail that steps aside, date-aware timeline, weight-true diagram + text-filling calculator, pinned sideways strip, sticky photo story, live text bubble, drive-time map, NOAA tides, open-now, review loop, fuzzy 404, one-file packer) and the agency site (sticky phone story, your-business-name fill, tick-box receipt, day track to scale, once-per-session curtain under a strict CSP) | references/signature-pieces.md |
| **Real county geometry** (Census 1:500k, closed-ring-safe simplification, towns, market) | `scripts/census-map.py` |
| Profile: photographers, designers, artists, studios | references/profile-creative-portfolio.md |
| Profile: your own agency site (the brief, bends, world kit, reference evidence) | references/profile-personal-agency.md |
| **Your operation context**: live demo fleet + URLs, required head steps (favicon files, OG card, site-name signals), media policy, truth discipline | `site-prospector`'s `references/operation-context.example.md`, copied and filled in |
| Motion stack: native scroll by default, GSAP + ScrollTrigger, Lenis only when a brief needs inertial scroll; reduced-motion, CDN/SRI | references/stack-and-wiring.md |
| **Why a page feels full or empty: no text-only bands, layering, masks, dividers, service-area maps** | **references/page-composition.md** |
| **The layered visual system Adam signed off: offset blocks, tone panels, numbered spine, live calculator, film band, drawing kit** | **references/layered-visuals.md** |
| Scroll scrub (frames), the transformation hero (Flow), before/after, progress bar + back-to-top ring, step-driven stories, perf rules | references/scroll-effects.md |
| **Why a scroll effect janks**: TRACE don't sample, layout thrashing, lazy-loading forces decode, when promotion hurts, dropping GSAP | references/scroll-performance.md |
| **Scroll-drawn SVG line**: page-height path, stacking, per-band gradient, tangent-continuous loops, monotonic anchor | references/svg-line-work.md |
| **Any diagram, figure or schematic** (process, timeline, architecture, flow): the 45-type catalogue, 9 behaviour patterns, the budget (9 boxes, 12 arrows, 2 accents), connector rules, accessible SVG, phone sizing, and the connector checker | **the `diagrams` skill** (`~/.claude/skills/diagrams/`) |
| **SEO + security audit**, and the one security header set (`#security-headers`) | references/seo-security-audit.md |
| **Local SEO + AI search** (read at Phase 7 for any local business, and before indexing a new site): the six moves, the fleet audit, the sitemap fields Google reads, indexing a new client site, the Search Console quota (`#gsc-quota`), IndexNow, Ahrefs, site-name signals (`#site-name`), the snippet Google builds | references/local-seo-and-ai-search.md |
| **Voice + small type + stylesheet assets** (gate: `scripts/audit-voice-and-type.py`) | field lessons #256-#259, #262-#264, #268-#271; components.md (the small-label system) |
| Canvas pseudo-3D (no bundler, default) + Three.js (capability-gated) | references/interactive-3d.md |
| Carousel, video player, counters, Netlify Forms markup, nav and header, **preloader/reveal curtain and the lift rule** (`#curtain-lift`), action bar, galleries, **video/film bands**, social cards, the small-label system, grey tokens | references/components.md |
| **Mobile chrome**: menu welded to the header, sticky call bar, footer to one column, ring centring | references/mobile-chrome.md |
| **The design stack**: the `frontend-design:frontend-design` plugin + taste-skill + Impeccable, dials, commands, conflict table | references/design-stack.md |
| Theme system, fonts, deriving a unique look | references/aesthetics.md |
| Swipe file: real sites worth stealing from, what to copy vs leave (read at Phase 2 when the brief is a local trade) | references/reference-sites.md |
| AI image/video gen (auto vs full), free-vs-paid | references/ai-media.md |
| Image handling, height:auto fix, ffmpeg crop/scale, harvesting the client's own photos, favicons | references/images.md |
| **Promo video, the engine from 2026-09-23: the HyperFrames kit (brief → build → render → finish), formats menu, voice/music/SFX pools with rotation, measured music level, what the lint warnings mean** | **references/hyperframes-video.md** |
| Remotion VO→captions→render→measured mix, macOS fix (the fallback engine); **2026-09-23: the superseded stack decision, the 3D recipe, brag's method** | references/remotion-video.md |
| **"What's the list": every free music, voice, SFX, footage, photo, illustration, icon, science-image, AI-generator and 3D source, labelled FREE / CREDIT / COND / NO with exact credit lines** (Adam's rule: usable unless the source explicitly says no) | **references/free-media-library.md** |
| Bug checklist before shipping: critical CSS (`#critical-css`), glued text (`#glued-text`), the social card (`#social-card`), static gates, the rendered audit | references/quality-checklist.md |
| **Loading states, skeletons, a load curtain, page transitions, anything that "loads then flashes then loads"**: the 12 rules and the frame recorder (`scripts/film-load.mjs`, `film-sheet.py`, `header-heights.mjs`) | references/load-transitions.md |
| **Font loading, reveal gate, image fetch (the 2026-08-05 fleet fix)**, Lighthouse | **references/performance.md** |
| **Review and profile links**: the canonical Google, Facebook and Nextdoor forms, proved in a real browser | references/verify-outbound-links.md |
| **Legacy URL map** (a rebuild that 404s the URLs its predecessor served; reads the Wayback CDX index, so it sees what no crawl of the live site can) | `~/.claude/skills/site-prospector/scripts/audit-legacy-urls.py <old-domain> --live <host>` |
| Netlify deploy, Forms (`#forms`), the LAN phone preview (`#lan-preview`), robots.txt, rename | references/deploy.md |
| **Custom domain, DNS, HTTPS, DMARC, client email, handover** — read BEFORE buying a domain or touching a DNS panel | **references/domains-and-email.md** |
| **Social card verifier** (run after EVERY deploy) | `scripts/verify-og.py <host>` |

This is a toolkit, not a sequence. Use what the brief earns; ignore the rest.

<error_handling>
- Missing skill/tool → `auto` falls back to the baked-in reference and notes it;
  `full` offers to install or asks.
- Install fails / needs interaction → `auto` skips + surfaces; `full` asks.
- macOS < 15 Remotion render abort → sequence-render + ffmpeg-stitch path
  (`references/remotion-video.md`), never the direct mp4 mux.
- AI media unavailable / out of credits → `auto` ships image-only + flags
  upgrade; `full` routes to Gemini/Flow.
- Netlify form not detected → set `ignore_html_forms:false` via API + redeploy
  (`references/deploy.md#forms`).
</error_handling>

<success_criteria>
- [ ] Design is unique to the brief — not a reuse of a prior site's look.
- [ ] World kit written before markup (8 to 12 objects from the client's own world), and every label, progress marker, divider, diagram and order piece is one of them (`world-kit.md`). No more than two objects shared with the previous build.
- [ ] Visual-heavy: a photo, clip or drawn object in every band; their own footage as muted loops over real posters; dated captions.
- [ ] Every interactive piece answers a real customer question with real data, and produces a result elsewhere on the page.
- [ ] Social and review links use each brand's REAL logo from the brand's own files, in its real colors, rendered large and looked at.
- [ ] frontend-design applied (the `frontend-design:frontend-design` skill invoked, or its principles via aesthetics.md when it's missing).
- [ ] taste-skill applied: design read declared, dials set, its pre-flight run.
- [ ] `/impeccable critique` + `/impeccable audit` run; every finding fixed or classified.
- [ ] No `infinite` animations, no tinted `box-shadow` (grep-verified).
- [ ] Icons per the icon rule (Phosphor, `~/.claude/reference/ui-rules.md`): one family, one strokeWidth, no hand-rolled paths.
- [ ] Self-contained site (one index.html, or a multi-page set sharing byte-identical chrome); console-clean.
- [ ] Every Phase 7 gate clean, the probes failing where a gate has one (`qa-static.py --probe`, `audit-dead-targets.py --probe`), including `audit-output.py`, `audit-bands.py`, `audit-comments.py`, and `audit-dead-targets.py dist --host <domain>` after prune-dist.
- [ ] `verify-scrims.py` clean on EVERY photo header, not just the hero, on a site with scrimmed hero images and the `assets/img/index.json` image index.
- [ ] Mobile verified at a TRUE phone viewport via `emulate` (`390x844x3,mobile,touch`), not `resize_page`, AND on a real phone over a LAN preview of `dist/`, BEFORE the first deploy.
- [ ] A RENDERED audit ran over every page (real contrast, real 44px taps, real wrapping, real overflow, every control clicked) and printed clean. Static gates are blind to all of it.
- [ ] No bare `vh` sizing against the viewport (iOS reports the LARGE viewport); use `dvh`.
- [ ] `audit-fontload.py` clean: fonts self-hosted with metric-matched fallbacks IN the stacks, the curtain lifting by `components.md#curtain-lift`, `scrollbar-gutter:stable`, a real progress bar, a `<noscript>` curtain fallback, every `<img>` sized.
- [ ] `fix-critical-css.py <site> --write` wired as the LAST build step and `audit-critical-css.py <dist>` clean, verified by disabling the stylesheets and measuring the header (`quality-checklist.md#critical-css`).
- [ ] Only brief-earned capabilities included (no gratuitous effects).
- [ ] Plan approved before build (both modes).
- [ ] Deployed from an explicit `dist/`, NOT the project root, and `verify-published.sh` printed "clean" against the live host.
- [ ] The form is REGISTERED with Netlify (`listSiteForms` shows it, with its fields) and has a notification recipient: `audit-forms.py` clean (`deploy.md#forms`).
- [ ] **If this site replaces a previous one**, `audit-legacy-urls.py <old-domain> --live <host>` clean (exit 0; exit 2 means it couldn't check the old domain, which counts as a fail, never a pass), with `301!` in `_redirects` (a flat `dist/products.html` shadows a plain `301`), checked with `curl -sSI` after deploy.
- [ ] No heading-level skips (footer columns are `<h2>`, not `<h4>`).
- [ ] WCAG 2.1 AA (`~/.claude/reference/accessibility.md`, "Web pages"): axe clean at 2.1 AA or stricter on every page, a keyboard-only pass done, a visible pause button on every loop or animation over five seconds, captions on any film with speech, `alt` on every meaningful image, `lang` and a unique `<title>` on every page. Lighthouse 100 alone doesn't show it.
- [ ] Deployed; live URL reported; `auto` lists any skips/upgrades.
</success_criteria>

**CMS / "can I edit it myself?"** — read `references/cms-options.md` before answering. Short version: **default is NO CMS; content changes are included in the monthly, and that is a feature, not a gap** (a trade changes their site ~twice a year and will forget the login). If one is genuinely warranted, the only category that fits hand-written static HTML is a **git-based CMS** (Sveltia or Decap), never WordPress — we sell against WordPress explicitly. A CMS is a paid tier feature, never a default.

**Twilio / missed-call text-back / A2P 10DLC** — read `/site-prospector` `references/twilio-a2p-10dlc.md` before quoting or building it. Three things that decide everything: (1) **the reseller rule** — brand registrations carry the CLIENT's email and address, not ours; using ours caps the business at 10 clients, silently; (2) **campaign vetting takes WEEKS, not days** — start the day they sign; (3) **a live website + a business email on a real domain are REQUIRED FIELDS**, and our gmail-using prospects have neither, which makes the website a prerequisite for texting rather than a nice-to-have. That is the strongest sales argument in the ladder.
