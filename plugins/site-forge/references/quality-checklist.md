# Quality checklist — run before shipping

Every item here is a bug that actually bit on a real build. Walk the list after
the site looks done but before deploy. Each is: **the symptom → why → the fix.**

## Contents
- [Layout & CSS](#layout--css)
- [JavaScript](#javascript)
- [Images & media](#images--media)
- [The first-paint gap: critical CSS](#critical-css)
- [Glued text: invisible to you, printed by Google](#glued-text)
- [Forms & deploy](#forms--deploy)
- [Local-service conversion (added 2026-07-28)](#local-service-conversion-added-2026-07-28)
- [The sticky header that dies only on a phone (added 2026-07-30)](#the-sticky-header-that-dies-only-on-a-phone-added-2026-07-30)
- [When the emulator and the phone disagree (added 2026-08-04)](#when-the-emulator-and-the-phone-disagree-added-2026-08-04)
- [Run the impeccable detector directly, do not wait for the hook (added 2026-07-30)](#run-the-impeccable-detector-directly-do-not-wait-for-the-hook-added-2026-07-30)
- [Static gates, probed (added 2026-09-23)](#static-gates-probed-added-2026-09-23)
- [Motion & loading](#motion--loading)
- [Multi-page consistency](#multi-page-consistency)
- [Final sweep](#final-sweep)
- [Design-stack gate](#design-stack-gate)
- [Measure, don't eyeball](#measure)
- [SEO + deploy verification, on the LIVE site](#seo-live)
- [Content must exist in the HTML, not only after JavaScript](#crawlable-html)
- [Structured data is not optional](#structured-data)
- [The social card is a staple, not an afterthought](#social-card)
- [The "Adam always wants this" audit](#always-wanted)
- [Verifying in an automation browser](#automation-verify)
- [Generated-page build bugs](#generated-pages)
- [Third-party widgets (added 2026-07-30, from the BadgerLayer teardown)](#third-party-widgets-added-2026-07-30-from-the-badgerlayer-teardown)
- [Narrow schema types (added 2026-07-30)](#narrow-schema-types-added-2026-07-30)

**Checks added after the portfolio build (2026-07-31)**
- [Dead features ship silently. Test the interaction, not the markup.](#dead-features-ship-silently-test-the-interaction-not-the-markup)
- [A JS-contract check belongs in the verifier](#a-js-contract-check-belongs-in-the-verifier)
- [Full-page screenshots lie about anything reveal-gated](#full-page-screenshots-lie-about-anything-reveal-gated)
- [Namespace every modifier class, and let the duplicate-selector check run](#namespace-every-modifier-class-and-let-the-duplicate-selector-check-run)
- [Crop checking is per-frame and blind to rows](#crop-checking-is-per-frame-and-blind-to-rows)
- [Preload must match the srcset the browser resolves](#preload-must-match-the-srcset-the-browser-resolves)
- [Tap targets fail by fractions](#tap-targets-fail-by-fractions)
- ["It does not scroll sideways" is not "it fits"](#clipped)
- [When you REMOVE a section, re-check what it was silently carrying](#when-you-remove-a-section-re-check-what-it-was-silently-carrying)
- [`element.click()` does NOT prove a control is clickable](#elementclick-does-not-prove-a-control-is-clickable)
- [`complete: false` does not mean broken. It often means mid-decode.](#complete-false-does-not-mean-broken-it-often-means-mid-decode)
- [A hover-pause is not a freeze](#a-hover-pause-is-not-a-freeze)
- [Checks added 2026-08-01 (the truck client review round)](#checks-added-2026-08-01-the-truck-client-review-round)
- [The gates themselves must be re-verified (2026-08-01, four were lying at once)](#the-gates-themselves-must-be-re-verified-2026-08-01-four-were-lying-at-once)
- [Fleet-level checks a per-site gate cannot see](#fleet-level-checks-a-per-site-gate-cannot-see)
- [Our own audit scripts gave two confident false readings. Both now fixed.](#our-own-audit-scripts-gave-two-confident-false-readings-both-now-fixed)
- [Load, fonts and the reveal (added 2026-08-05, all measured on live sites)](#load-fonts-and-the-reveal-added-2026-08-05-all-measured-on-live-sites)
- [Pre-deploy, added 2026-08-07 (a land-clearing client)](#pre-deploy-added-2026-08-07-a-land-clearing-client)
- [Post-build output gate (added 2026-08-08, all six shipped at least once)](#post-build-output-gate-added-2026-08-08-all-six-shipped-at-least-once)
- [Gates themselves (the meta-check)](#gates-themselves-the-meta-check)
- [Mobile (the checks a desktop emulator cannot make)](#mobile-the-checks-a-desktop-emulator-cannot-make)
- [When the checker is the thing that is wrong (added 2026-08-08)](#when-the-checker-is-the-thing-that-is-wrong-added-2026-08-08)
- [The rendered gate: what markup gates are structurally blind to (added 2026-08-08)](#the-rendered-gate-what-markup-gates-are-structurally-blind-to-added-2026-08-08)
- [Gates added 2026-08-08 (all caught something real on a live site)](#gates-added-2026-08-08-all-caught-something-real-on-a-live-site)
- [The asset-existence gate (added 2026-08-11, after a live 404)](#the-asset-existence-gate-added-2026-08-11-after-a-live-404)
- [Local SEO: what you may add, and what you must not invent](#local-seo-what-you-may-add-and-what-you-must-not-invent)
- [Security headers: the current set](#security-headers-the-current-set)
- [Ship a RENDERED audit, not just static gates](#ship-a-rendered-audit-not-just-static-gates)
- [Legacy URLs: a rebuild inherits its predecessor's address book](#legacy-urls)
- [First paint is not load: the unstyled header](#first-paint-is-not-load-the-unstyled-header)
- [The per-site gate file: what earned its place on the truck client (2026-08-18)](#the-per-site-gate-file-what-earned-its-place-on-the-truck-client-2026-08-18)
- [Two findings that were the gate's fault, not the site's](#two-findings-that-were-the-gates-fault-not-the-sites)
- [Three sweeps added 2026-09-14 (the tour-company build review rounds)](#three-sweeps-added-2026-09-14-the-tour-company-build-review-rounds)
- [When the iframe width sweep returns null documents (2026-09-16)](#when-the-iframe-width-sweep-returns-null-documents-2026-09-16)
- [Film the load before shipping (2026-09-30)](#film-the-load-before-shipping-2026-09-30)


## Layout & CSS

**Content touching the screen edge on mobile** — A more-specific rule silently
clobbered the gutter. e.g. `.wrap{padding:0 32px}` gives the gutter, but a
section did `.cta .inner{padding:110px 0}` (note the `0` horizontal) which, being
more specific, won set horizontal padding to 0. On desktop the centered max-width
hid it; on mobile the text jammed the edge.
*Fix:* give every full-bleed inner its own horizontal padding at each breakpoint
(`padding:84px 32px` → `60px 20px` → `52px 16px`), and grep for `padding:.* 0}`
on layout containers.

**Duplicate / overriding rules** — Two rules set the same property on the same
selector; the later one wins by accident. *Fix:* one source of truth per
property; search the stylesheet for the selector before adding a second rule.

**Inconsistent spacing system** — Random px values everywhere read as sloppy.
*Fix:* a small spacing scale (or CSS vars) and reuse it; comfortable mobile
gutters (16–20px) and section rhythm.

**CSS class-name collision across components** — The same class name carries two
unrelated rulesets, and whichever loads/applies last wins. Real failure: an
image-fade helper named `.pre` collided with a preloader `.pre`
(`position:fixed; inset:0`) — loading images briefly rendered as **full-screen
overlays** on first paint, then "fixed itself on reload" because cached images
skip the JS that adds the class, so the collision never re-triggered.
*Fix:* grep every class for use by two different components; namespace component
classes so they can't clash (`.imgfade`, not a generic `.pre`).

**Mobile nav dropdown hides its own links** — Stacking the open menu as two
`position:absolute` blocks pinned at the same `top` overlaps them, so the CTAs
cover the nav links. *Fix:* on open, lay the menu out with flex-wrap and
full-width rows so links stack above CTAs in normal flow
(`.nav.open .container{flex-wrap:wrap}` + full-width children), not two absolute
layers at one offset.

### Before you edit a CSS rule — three greps {#css-collisions}
*Five collisions in one a junk-removal client build. This is the dominant bug class in a
hand-written stylesheet, not an occasional one, and every instance cost more than
the grep would have.*

**1. Is this selector declared more than once, and is my override AFTER the base rule?**
The last one wins, so an edit to the first is dead on arrival. **This includes media
queries: a media rule placed ABOVE the base rule it overrides never fires.** Equal
specificity, earlier position, base wins. `@media(max-width:1320px){.phpill{display:none}}`
written above `.phpill{display:inline-flex}` left the nav overflowing every phone viewport.
```bash
grep -n '^\.hero{\|[ ,]\.hero{' index.html    # expect exactly ONE top-level hit
```
Three competing `.hero{}` rules silently re-added an `overflow:hidden` that had
just been removed; the fix "didn't work" twice before the duplicate was found.

**2. Does a rule exist for a component that no longer exists?**
Delete a component's CSS when you delete the component. A dead `.seal` (an old
badge) kept `height:64px` on a stamp whose SVG rendered at 150px, so every
`getBoundingClientRect()` was against a box less than half the real size and
three position fixes in a row landed wrong.
```bash
# for each generic-sounding class, confirm it still has a user
for c in seal badge stamp card rev pre; do
  echo "$c: $(grep -c "class=\"[^\"]*\b$c\b" *.html) users"
done
```

**3. Does this component have a mobile branch that relies on the property I am changing?**
A fix at one breakpoint can silently break the other. Adding `align-items:center`
to `.menu > li` fixed a caret wrapping on desktop and broke the entire mobile
menu, because the mobile branch collapses submenus with `grid-template-rows` and
that only works on stretched grid items. Both rules read as correct alone.
```bash
grep -n '\.menu > li' index.html     # see EVERY branch before editing one
```
After changing a shared component rule, **re-verify the other breakpoint** before
shipping.

**Symptom → cause, when a CSS fix appears to do nothing:**

| Symptom | Look for |
|---|---|
| Edit has no effect at all | Duplicate selector later in the sheet |
| Measurements disagree with what you see | Dead rule pinning `width`/`height` |
| Works on desktop, broken on mobile (or vice versa) | Shared rule with two breakpoint branches |
| Track collapses but child does not | Grid item not `stretch`-aligned / missing `min-height:0` |
| Element clipped at a container edge | An ancestor `overflow:hidden` you did not write |

---

## JavaScript

**"Cannot access 'X' before initialization"** (temporal dead zone) — A function
defined early referenced a `let`/`const` declared later in the same scope (e.g.
`resize()` used `let dirty` before its line). Hoisting doesn't save `let`/`const`.
*Fix:* declare state (`let dirty=true, visible=false`) **before** any function
that closes over it.

**A ScrollTrigger/effect that never runs** — It was gated on a condition that
never becomes true (e.g. "build only after all frames loaded", which never
fired). *Fix:* build the trigger immediately and degrade gracefully (draw the
nearest-loaded frame), don't gate setup on a load that may not complete.

**Console must be clean** — Open devtools; any red error or repeated warning is a
ship-blocker. Fix the cause, don't silence it.

## Images & media

**Image looks horizontally stretched** — The `<img>` had `width`/`height`
attributes (good for layout-shift) but CSS set `width:100%` with **no**
`height:auto`, so the height stayed pinned at the attribute value while the width
scaled → wrong aspect ratio. *Fix:* a global `img{max-width:100%;height:auto}`
(cover images that need a fixed box override with explicit `height:100%;
object-fit:cover`).

**Soft / warped photo from upscaling** — Scaling a small source way up looks
mushy and "off." *Fix:* crop at native resolution; don't upscale a 512px source
to 860px. See `images.md`.

**Layout shift as images load** — *Fix:* set `width`/`height` (or
`aspect-ratio`) so the browser reserves the box; `loading="lazy"` below the fold,
`decoding="async"`.

**`<video>` won't seek or autoplay locally** — Python `http.server` answers
`200` and ignores HTTP Range requests; `<video>` needs `206 Partial Content` to
seek/buffer, so the clip looks broken on the dev server — but works in production
(Netlify and most hosts honor Range). *Fix:* test video on a Range-capable server
(`npx http-server`, or a tiny Node Range handler). Don't "fix" a video whose only
fault is a Range-blind dev server.

**Pictures and film, WCAG 2.1 AA (`~/.claude/reference/accessibility.md`).**
- Every meaningful `<img>` has `alt` that says what it shows for this page; decoration gets `alt=""`.
- **A muted loop, hero video or animation that moves for more than five seconds needs a visible
  pause button** (2.2.2: "a mechanism for the user to pause, stop, or hide it"). Honouring
  `prefers-reduced-motion` is still required and doesn't count as that control. The 44px tap target
  and a visible focus ring apply to the button.
- A film with speech has captions (`<track kind="captions">` or burned in) and nothing in it
  flashes more than three times a second.
- Text over a photo meets 4.5:1 on the real pixels behind it (`verify-scrims.py`).

## The first-paint gap: critical CSS {#critical-css}

**Symptom, verbatim from Adam 2026-08-11:** *"the background title image thing at the
top is huge? when u refresh it fixes itself?"* Reported on **Safari/macOS**.

**Cause is never the hero CSS.** That was correct on every affected site. The cause is
that ALL of it lived in `site.css` and nothing was inlined, so until that file arrives
over the network the page lays out unstyled:

- the media wrapper is a static block instead of `position:absolute;inset:0`
- so the hero `<img>` falls back to its **`width="2400"` attribute** and renders ~2400px
  wide, blowing the document out sideways
- and `.pre` is not `position:fixed`, so the preloader that should have masked the whole
  thing covers nothing

A cached stylesheet applies before first paint; a cold one does not. That is the entire
"fixed itself on refresh" behaviour. **Safari shows it most readily** because it is the
strictest about `preload` and render ordering.

**A fleet sweep found FIVE sites with it. Every markup gate passed all five**, because
the markup was never wrong.

```bash
python3 ~/.claude/skills/site-forge/scripts/audit-critical-css.py dist
```

**It's the HEADER as often as the hero.** WebKit lays out and paints before a pending
`<link rel=stylesheet>` arrives, so Safari and every iOS browser show the raw markup for a
moment: a logo at its `width`/`height` attributes and the nav `<ul>` stacked with every
submenu open. Measured on real fleet sites at 390x844: a **2450px** header with **2208px of
horizontal overflow** (trucks-demo), a **1350px** header with the hero pushed to y=1392
(gutter-demo, on the sixteen pages with no preloader over it), a logo painting at
**1317x346** (the concrete-scanning client). It "fixes itself" on reload because the second load has the
stylesheet cached, which is why it gets reported as an intermittent mystery rather than a bug.

**The fix: generate the inline block, never hand-write it.** A hand-written subset covered
the hero, missed the header, and shipped twice.

```bash
python3 <skill>/scripts/fix-critical-css.py <site-dir>            # dry run
python3 <skill>/scripts/fix-critical-css.py <site-dir> --write    # inject
```

It derives the class list from the site's own markup (everything above `<main>` plus the
first section inside it) and pulls the matching rules out of the site's own stylesheet
(copied, never invented), so it needs no configuration. It inlines the block in `<head>`,
before the main stylesheet. Sitting *between* `fonts.css` and `site.css` is correct and not a
defect: the block is parsed immediately so it bridges the gap, while `site.css` still lands
later and wins the cascade with its fuller rules. Only a block placed after EVERY stylesheet
is wrong — it can then only override, never bridge.

- [ ] `fix-critical-css.py <site> --write` runs as the **last build step**, with the script
      copied into `<site>/build/` so a rebuild cannot drop it. All 13 multi-page fleet sites
      run it this way.
- [ ] `python3 <skill>/scripts/audit-critical-css.py <dist>` clean (the static backstop).
- [ ] **Verified by measurement, not by reading the CSS.** In the browser:
      `document.querySelectorAll('link[rel=stylesheet]').forEach(l=>l.disabled=true)`
      then compare the header height, the logo box and `scrollWidth` against the
      styled values. They should match within a pixel or two.
- [ ] The block carries `:root` if it uses `var(--`. A leading `@import` (which
      ends at a semicolon, not a brace) silently ate every variable on three
      sites; fonts fell back to Times at 16px and nothing errored.
- [ ] Pages that already inline more CSS than they link are correctly SKIPPED —
      they have no render-blocking window to protect.

**Two traps when adding it to a generator:**
- The head template is almost always an **f-string**, so every CSS `{` and `}` must be
  **doubled** or you get `NameError: name 'position' is not defined`.
- A nested at-rule legitimately produces `}}` in the OUTPUT. Checking the emitted HTML
  for `}}` as an escape-failure signal gives a false positive on
  `@media (prefers-reduced-motion:reduce){.pre{display:none}}`.

**Verify the mechanism in a browser ONCE**, then assert the artefact statically on every
other site. Do not launch a browser per site — that is what crashed the machine (see
CLAUDE.md).

<a id="glued-text"></a>
## Glued text: invisible to you, printed by Google {#glued-text}

`<b>Northeast <State></b><span>Junk Removal</span>` with zero characters between the tags
reads as one word to every extractor that walks the DOM, and Google reproduced it verbatim in a
client's search listing. CSS hides it because the children are block or flex. Measured
2026-08-23: **1,922 joins across 36 of 38 fleet sites** (field lesson #275).

- [ ] `python3 <skill>/scripts/fix-glued-text.py <dir>` runs **as a build step**, the last one
      before critical CSS, the way the junk-removal client does; a checklist item is too late.
- [ ] `python3 <skill>/scripts/audit-serp-text.py <dir>` clean (glue plus the site-name
      signals). It imports `fix-glued-text.py`'s `find_joins()`, so the two gates agree on
      what a join is, and it walks every folder. **`fix-glued-text.py` itself reads only the
      site root plus one folder level** (`*.html` and `<dir>/index.html`): on lawn-study that
      misses 127 of 282 joins, so run it on each deeper folder too.
- [ ] **JSX does this by default** (it strips whitespace between elements across a newline),
      so React and Next sites get the defect for free and need `{" "}` rather than a post-build
      pass.
- [ ] What the fixer deliberately leaves alone is fixed at the source generator:
      uppercase meeting uppercase (`Hometown, ST</a></li><li><a>Junk` reads "STJunk") by joining
      list items with `"\n".join(...)` instead of `"".join(...)`, and a citation by writing
      `<cite>{name}</cite> ` with a trailing space. `option -> option` left in an audit is the
      correct end state (`<select>` text is never read as prose). Before trusting the tool on a
      new pattern, confirm both sides are block or flex.

The predicate's history and its 11 probe fixtures: field lesson #298. Auditing with true
`textContent` semantics (a tag-strip that inserts spaces invents the very whitespace that's
missing): `local-seo-and-ai-search.md`, "Audit glue with textContent semantics".

## Forms & deploy

**Run the fleet form gate. Two failure modes, neither visible from the site:**

```bash
python3 ~/.claude/skills/site-forge/scripts/audit-forms.py           # whole fleet
python3 ~/.claude/skills/site-forge/scripts/audit-forms.py <site>    # one site
```

1. **`processing_settings.ignore_html_forms: true` 404s every submission.** Netlify only
   creates the endpoint if it DETECTS the form at deploy time. The visitor gets "Page not
   found". Markup is irrelevant — `data-netlify`, honeypot and hidden `form-name` were all
   correct on every affected site. **The tell is `listSiteForms` returning 0 for a site that
   visibly serves a form.** Fixing needs a settings PATCH **and a redeploy**.
2. **A working form with no notification hook** puts leads in a dashboard nobody opens.

The 2026-08-11 sweep of 37 sites found **5 broken** (one with zero submissions ever) and
**8 silent**. When probing a form by hand, note a headless POST is correctly filed as
**spam** — check `?state=spam` before concluding it dropped, and delete the test row.


**Netlify form not detected (`Forms: []`)** — New Netlify sites default
`ignore_html_forms:true`, so the build-time form scraper is off and submissions
404. *Fix:* `netlify api updateSite` → `ignore_html_forms:false`, then redeploy.
See `deploy.md`. Also keep the hidden `form-name` input, the honeypot, and the
real `name=` attributes.

**SRI integrity present** — Every CDN `<script>`/`<link>` should carry an
`integrity=` + `crossorigin` so a tampered CDN file can't run. Verify the hashes
match the pinned version. (The Cloudflare Web Analytics beacon is the one
documented no-SRI exception — Cloudflare rotates `beacon.min.js`.)

**Favicon as REAL CRAWLABLE FILES, never a data-URI (hard rule, fixed 2026-07-24)** —
A site with no favicon reads as unfinished, but the bigger trap is shipping one
Google cannot use. Google's favicon-in-search docs require that **Googlebot-Image
can crawl the favicon file** and that `href` is a real URL. A
`data:image/svg+xml;base64,…` href is not a URL, so **Google renders a generic
globe next to the site in search results.** It looks perfect in the browser tab,
which is exactly why it hid on **13 of 14 fleet sites** until an audit caught it.
Ship the full set from one brand SVG:
`/favicon.ico` (multi-size 16/32/48), `/assets/icons/icon.svg`,
`apple-touch-icon.png` (180), `icon-192.png`, `icon-512.png`, plus a
`site.webmanifest` — and add `Content-Type: application/manifest+json` for the
manifest in `_headers`, or Netlify serves it as `application/octet-stream`.
Keep `<meta name="theme-color">` alongside. Google also wants square, >48x48, and
a **stable URL** (don't churn the path). Recipe in `images.md`.

**Designed OG social-share image (default, every build)** — `og:image` is the
picture that appears when someone pastes the link into a text, DM, Slack, or FB.
Leaving it as a **raw job photo looks unfinished and off-brand**. Ship a designed
**1200x630 branded card** (brand-color background + logo/mark + the headline +
phone) and wire `og:image` + `og:image:width/height` + `og:image:alt` +
`twitter:image` + `twitter:card=summary_large_image`. Render it as HTML in the site's
own fonts and screenshot it ([#social-card](#social-card)); the older advice here (reuse the
Remotion promo's final-card frame when ImageMagick can't draw text) is retired. Verify it's
reachable (HTTP 200) after deploy.

**No glow, no pulse — grep for it (hard brand rule, every build)** — banned:
colored/tinted `box-shadow` (a shadow carrying the accent color reads as a glow
halo — a gold button with `box-shadow:… rgba(gold,.28)` is the classic slip; use
a **neutral dark** shadow), `filter: blur/brightness/drop-shadow(<color>)` used to
glow, and any `animation … infinite` that pulses/breathes. A dark `text-shadow`
purely for legibility over a photo is fine. Before deploy: `grep -oE
"box-shadow:[^;}]*" index.html` and neutralize any non-black tint; `grep -n
infinite` and remove pulse loops.

**Data-entry pages: the four mobile defects (learned 2026-07-28 on the lead
tracker + meeting sheet)** — any page a human actually fills out on a phone
needs all four, or it is unusable one-handed:

1. **Every `input`/`select`/`textarea` is `font-size:16px` or larger.** Below
   16px iOS Safari auto-zooms on focus and **never zooms back out**, so the user
   is stranded at 1.4x for the rest of the session. This is the single most
   common complaint and it is invisible on desktop. Grep: `grep -nE
   "font-size:\s*1[0-5]px" index.html` and check none of the hits are inputs.
2. **A polling/auto-sync page must not rebuild the DOM under the user's thumb.**
   Gate the re-render: skip it while an input is focused or a form/card/menu is
   open, and restore `pageYOffset` after any rebuild that changes height.
   ```js
   function busy(){ var a=document.activeElement;
     if(a && /^(INPUT|SELECT|TEXTAREA)$/.test(a.tagName)) return true;
     return !!document.querySelector(".addform.open, .cbody.open, .menu-pop.open"); }
   function render(){ var y=window.pageYOffset; renderInner();
     if(window.pageYOffset!==y) window.scrollTo(0,y); }
   ```
   Same rule for incoming sync data: defer the merge while `busy()`, or you
   overwrite what they are mid-way through typing.
3. **Collapsing a section must anchor the heading.** Measure the header's
   `getBoundingClientRect().top` before and after the toggle and `scrollBy` the
   delta, otherwise closing a long section throws the user somewhere random.
4. **`viewport-fit=cover` + `env(safe-area-inset-*)` padding, 44px minimum tap
   targets, `touch-action:manipulation`, and `scroll-padding-top` matching any
   sticky header** so anchors and focused fields don't land underneath it.

A tall fixed header eats the whole viewport on a phone — make it collapsible
rather than sticky-tall.

**CSS brace balance (run this, it is not optional)** — A single stray `}` silently
kills every rule after it. On a junk-removal client this made **every image on the page vanish**
while the HTML, the files and the network were all fine, and it came from
string-replacing a rule while anchoring on the selector WITHOUT its closing brace.
Extract the `<style>` block and assert the count matches and depth never goes negative:

```bash
python3 - <<'EOF'
import re
css = re.search(r'<style>(.*?)</style>', open('index.html').read(), re.S).group(1)
d = 0
for ch in css:
    d += (ch == '{') - (ch == '}')
    assert d >= 0, "stray } before this point"
assert d == 0, f"unclosed rule, depth {d}"
print("css balanced")
EOF
```
When you string-replace a CSS rule, always include its closing brace in the anchor.

**`<picture>` wrappers need `picture{display:contents}`** — Adding WebP `<source>`
elements inserts an inline `<picture>` box between each `img` and its real parent,
which breaks percentage heights (`.marquee img{height:100%}`) and flex/grid behaviour.
`display:contents` removes the wrapper from the layout tree so every existing
`.parent img` rule keeps resolving against the true parent. Check for direct-child
selectors (`.x > img`) first: those break outright and `display:contents` will not
save them.

**Serve images at the size they RENDER, not the size they were shot** — Re-compressing
an already-optimised JPEG buys almost nothing (a junk-removal client: 10MB to 9.5MB). Generating
WebP at the displayed width does (same set: 2.1MB). Ship
`<picture><source type="image/webp" srcset="w700/x.webp 700w" sizes="..."><img src="x.jpg" width= height=></picture>`
and set intrinsic `width`/`height` on every img to kill layout shift.

## Local-service conversion (added 2026-07-28)

Pretty is not the bar. **99.2% of home service websites convert under 1%.** Getting to 4-5%
yields roughly **3x the leads from identical traffic**, before any SEO or ads. Frame:
`value = (dream outcome x perceived likelihood) / (time delay x effort)`. Almost every build
works only the numerator. The denominator is where the compounding is, and it is all
template work, built once.

**Raise value (most builds do this already):**
- **Dream outcome in the H1.** "Lawn care in a nearby town" is a *category*. "Your lawn cut this
  week, flat rate, no contracts" is an *outcome*. Same visitor, different conversion rate.
  Audit every hero for this: if the H1 names the category, rewrite it.
- Reviews on the homepage (real ones only), before/after photos, owner named and pictured,
  named guarantees, licensed and insured, certifications.

**Cut friction (usually missing, ship all of these):**
- **Sticky mobile action bar** that follows the scroll: call / quote / text / book.
- **Address autocomplete** on the form.
- **Photo upload from the phone.** Huge for visual trades (torn screen, flooded basement,
  storm damage). It also pre-qualifies the lead for the owner.
- **Honest price ranges page.** Not exact quotes, ranges. Removes the biggest hesitation.
- **Emergency / after-hours availability on the homepage**, not buried in a footer.
- Online booking with visible availability where the client has a calendar to expose.
- **Phone AND form, both, always.** Some need it now; some will not talk to anyone yet.
  Most local sites offer one.

**Map embeds: the rule depends on the business type, and getting it wrong leaks an address:**
- **Storefront** (barbershop, salon, retail, diner, shop): embed a **street-address pin**, and
  put `streetAddress` in the LocalBusiness schema. People need to find the door.
- **Service-area business** (lawn, junk, window cleaning, plumbing, screen repair): **never
  pin their home address.** Embed a **regional view** instead (`?q=the metro+Bay,+my state&z=9`)
  or no map at all, and use `areaServed` with `"@type": "City"` entries in schema, with **no
  `streetAddress`**. Pinning a SAB's house contradicts the address they hide on their Google
  profile, and it publishes where they live.
- **A map embed is NOT a ranking factor.** Widely repeated, never substantiated. Embed it for
  trust and orientation, not for SEO.
- **Always `loading="lazy"`** on the iframe, and add the frame origin to that site's CSP
  `frame-src` (see `deploy.md`).

*Audited 2026-07-28: all 22 sites already follow this correctly, and all 4 map iframes are
lazy-loaded. Written down so it does not drift.*

**If the business wants COMMERCIAL work, that is a separate page, not a section.** A property
manager needs different proof and a different CTA than a homeowner: name the buyer types in the
copy (property management groups, project managers, superintendents, contractors, HOAs), show
**insurance limits, workers comp, crew count, response-time commitment and property case
studies** instead of homeowner reviews, and make the CTA **"Request a bid"** or **"Get on our
vendor list"**, never "free quote". Add a downloadable capability sheet, because they forward it
internally. Qualify the client first (net-30-to-60 terms and a $1M COI disqualify most
one-truck operators). Method: `~/.claude/skills/site-prospector/references/commercial-b2b.md`

**Full detail, plus the ranking side:**
`~/.claude/explanations/20260724_valstratis-replication/SEO-PLAYBOOK.md`

## The sticky header that dies only on a phone (added 2026-07-30)

**`body { overflow-x: hidden }` breaks `position: sticky` on iOS Safari.** It turns body into a
scroll container, so the sticky nav has nothing to stick to and scrolls away on a phone while
looking perfect in desktop Chrome — which is why it survives every desktop check. Reported by
Adam as "on mobile the header doesn't stay there when i scroll".

**Use `overflow-x: clip` instead.** `clip` contains the same overflow without establishing a
scroll container, so sticky keeps working:

```css
body{ overflow-x:clip; overflow-y:visible }   /* NOT overflow-x:hidden */
```

Verify by walking the scroll and asserting the nav stays pinned, and by listing any ancestor
that is a scroll container:

```js
const nav = document.querySelector('.nav'); const tops = [];
for (const y of [0, 900, 2400, 4800]) { window.scrollTo(0, y);
  await new Promise(r => setTimeout(r, 200)); tops.push(Math.round(nav.getBoundingClientRect().top)); }
tops.every(t => Math.abs(t) < 2)          // must be true
// and nothing above the nav may be a scroll container:
let n = nav.parentElement; while (n) { const cs = getComputedStyle(n);
  if (!['visible','clip'].includes(cs.overflowX)) console.warn('breaks sticky:', n.tagName, cs.overflowX); n = n.parentElement; }
```

`overflow-x:hidden` is usually added defensively against a horizontal-scroll bug. Fix the
overflow at its source instead, then `clip` is only a safety net.

---

## When the emulator and the phone disagree (added 2026-08-04)

*Three deploys went out fixing one bottom bar, each confident and wrong, because I kept
deriving the cause on a machine that could not reproduce it.*

### Ask "direction or position?" before anything else
Anything reported as appearing or disappearing on scroll splits cleanly in two:

| The user says | Cause |
|---|---|
| "gone when I scroll **up**, back when I scroll **down**" | the **browser's own toolbar**. Keyed to the last direction. Nothing a page does is direction-sensitive. |
| "only there once I'm **down the page**" | a scroll-**position** threshold in your own JS |

One word ends the search. Ask it in round one.

### Two failed fixes in opposite directions means stop deriving, start measuring
Both attempts at computing a bottom-toolbar offset were wrong:

```js
innerHeight - visualViewport.height   // 0 on iOS Chrome; the toolbar overlays invisibly
```
```css
bottom: calc(100lvh - 100dvh)         /* TOTAL chrome, top bar AND bottom bar -> over-lifts */
```

There is no CSS unit for "bottom chrome only". **Close a loop on the effect instead**: measure
where the element actually renders against the visible bottom and correct by the error. Full
recipe with the working code: `components.md#actionbar`, failure mode 5.

### Test every feedback loop by injecting a wrong value in BOTH directions
```js
bar.style.transform = 'translateY(-90px)';  // too high
dispatchEvent(new Event('scroll'));         // must return flush
bar.style.transform = 'translateY(70px)';   // buried
dispatchEvent(new Event('scroll'));         // must return flush
```
The first version of that loop tracked its offset in a **variable**, so once the variable and
the DOM desynced it computed the right correction, saw its counter already matched, skipped the
write, and stuck at the wrong offset permanently. **Read the applied value back out of the DOM.**
It passed every other check and only failed this one.

### Put the measurement ON the device
When you cannot reproduce it locally, ship a readout behind a query param rather than guessing
again. Pin it to the **opposite edge** from the bug so it cannot suffer the same fault:

```js
if (location.search.includes('barinfo=1')) { /* fixed; top:0; z-index:9999 */ }
```

Print the element's rect, its computed `transform`/`display`/`opacity`/`position`, `innerHeight`,
`visualViewport.height`/`offsetTop`/`scale`, the scroll **direction**, and a plain
`VISIBLE: yes/no`. One screenshot from the real phone beats three rounds of inference, and the
param keeps it invisible to real visitors.

### Hit-test overlaps, don't eyeball them
A full-screen mobile menu at `z-index:88` over an action bar at `87` buries the primary Call
button. No screenshot or CSS read shows it; `elementFromPoint` at the bar's own centre returns
`COVERED by btn btn-out`. Raise the bar above the overlay and give the menu `padding-bottom`
clearing the bar height plus the safe-area inset.

---

## Run the impeccable detector directly, do not wait for the hook (added 2026-07-30)

The write-hook goes quiet after ~6 edits and truncates its list, so late findings are invisible.
Run it yourself over the whole build and read the real output:

```bash
# Impeccable 4.3.1+ (2026-09-23): one self-contained launcher replaced detect.mjs
~/.claude/plugins/cache/impeccable/impeccable/<ver>/skills/impeccable/scripts/impeccable detect dist/
# older installs: node .../scripts/detect.mjs *.html assets/css/site.css
```

Scan the BUILT output, not templates with placeholder styles, and measure every contrast
finding against the render before believing it: the static scan scores a label against the
section behind it, not its own fill (`design-stack.md`, the 4.3.1 section).

**It reports only ONE font per file**, so a second flagged face stays hidden until you fix the
first. On a barber client it flagged `Instrument Sans`; fixing that revealed `Geist Mono` behind
it. Re-run until it prints nothing. Both were replaced (Hanken Grotesk, Spline Sans Mono) after
testing candidates against the detector rather than guessing which faces are on its list.

**Real findings it caught that a screenshot never would:**
- `transition:width` on the scroll progress bar, whose width is set **every scroll frame** —
  layout thrash on the hottest path in the page. Fixed with `translateX` on a full-width
  striped bar (`scaleX` would have distorted the barber-pole stripes).
- Two transitions on properties that **never change** (`.nav .row` min-height, `.brand img`
  width/height) — dead code that also happened to be flagged.
- `border-left:3px solid <accent>` on a callout. The checklist's own rule applies: a side bar
  on a **card** is the tell; on a `blockquote` it is a typographic convention. The callout was
  restyled to a hairline border plus tint; the quote got a hanging quotation mark instead.

---

## Static gates, probed (added 2026-09-23)

`scripts/qa-static.py <page.html | dist/> --probe` runs fourteen mechanical gates on the built
output, following each page's linked CSS and JS: JS parses, CSS braces, CSP hashes cover inline
code, no `style=""`, no em or en dashes in visible text, no exclamation marks outside quotes,
rotation-only infinite animations, neutral shadows, no duplicate top-level selectors, the type
floor (14px, tracking at most .12em; raised from 13.5px on Oct 13 2026, so a site with
`.85rem` labels now fails until they move to `.875rem`), alt + unique ids + safe `_blank`, one-file media blocks,
JS hooks with markup, no template tokens. `--probe` first runs a deliberately broken copy and
prints how many gates failed; on the seafood build the probe failed the gates it was built to trip.
**A clean run means nothing until the probe has failed.**

**Notes on the gate list in SKILL.md Phase 7** (moved here from its comments on 2026-10-13):
- `audit-voice-and-type.py` checks three things. VOICE: the site speaks AS the business (no
  "not X it's Y", no page-talk, no named customers; field lessons #263-#264, #268-#271). TYPE:
  label scale at or over the floor, letter-spacing at most .12em, no one-off text colours (the
  floor is 14px, and the script fails under it since Oct 13 2026). CSS: every `url()`
  resolves RELATIVE TO ITS OWN STYLESHEET (the pruner got this wrong and deleted 7 of 10 font
  files from a dist, field lesson #256).
- `audit-sitemap.py`: Google IGNORES `<changefreq>` and `<priority>` and reads `<lastmod>` only "if
  it's consistently and verifiably accurate". Measured 2026-09-05: 28 of 36 fleet sitemaps had NO
  lastmod, 24 shipped changefreq, 30 shipped priority. A WRONG lastmod is worse than none (it
  teaches Google to discount the field), so the gate separates hardcoded (a frozen literal),
  stamped (now() on every build) and derived (a per-page content hash, the only correct one).
  More: `local-seo-and-ai-search.md`, "The sitemap ships the two fields Google ignores".
- `audit-internal-links.py` and the first `audit-dead-targets.py` run point at the PROJECT ROOT,
  where `build/site.py` writes `<slug>.html`, never at `dist/`, which is a `make-dist.py` artifact
  and goes stale silently. The second dead-target run is on `dist` with `--host`, AFTER
  `prune-dist.py`, because it checks what the pruner may have eaten (fonts through CSS `url()`,
  `imagesrcset`, absolute same-host URLs in `og:image`, JSON-LD and the sitemap).
- `preview.py` sends `Cache-Control: no-cache` and re-reads `_headers` when it changes, so a
  preview needs no restart after a rebuild (field lesson #362).
- `token-contrast.py` flattens translucent colours before measuring, in light and dark; `--pair FG
  BG` checks one pair.

Then the rendered sweep at 390, 768 and 1440. Serve the publishable copy with
`preview.py 8096 dist --qa` (loopback only; it allows same-origin framing and serves
`/__qa/host.html`, a blank page WITH a viewport meta), open the host page, `emulate` the width,
and paste `scripts/sweep-frames.js` into `evaluate_script`. It reads `/sitemap.xml`, adds a path
that must 404, and reports per page: document overflow, own text under 14px, EFFECTIVE hit boxes
under 43x40 (the element plus any absolutely positioned `::before/::after`; a link is exempt only
when its parent holds other text), elements past the edge that are not inside a scroller or
clipper, clipped text and broken images. **Check that `W` equals the width you set**: a host page
without a viewport meta lays out at 980 and the whole sweep measures the wrong width (field
lessons #327, #349, #363). If the browser loaded an older build on that port, re-check on a port
it has never loaded (#362). Then click every control and assert its result elsewhere on the page
(the tray redraws, the text message updates, the route draws), and run the reduced-motion path
with an init-script `matchMedia` override (`motion-vocabulary.md`); prove the check can see
motion first: on the seafood build a canvas that must hold still changed 0 pixels in a second under reduced
motion and 5,417 with motion on. Then `lighthouse_audit` (mobile) through the same browser, which
starts no second instance (#364). And look, with your own eyes, at the 404 and any page whose top
is light: a transparent header over a light background is invisible and no gate sees it (#352).

## Motion & loading

**Loading state** — A preloader (or at least reserved space + reveal-on-load)
prevents a flash of unstyled/janky content and a "pop" as fonts/images arrive.

**`prefers-reduced-motion`** — Honor it: gate scroll-scrub/parallax/3D behind
`gsap.matchMedia()` or a media query and present a static, fully-usable layout.
Some users get motion sick; some are on weak devices.

**Programmatic scroll desyncs Lenis** — Browser-extension or scripted
`scrollTo` can fight Lenis and blank the screen in screenshots/automation. Not a
real-user bug, but don't panic-debug it; verify with native scrolling. Same
applies to reveal-on-scroll: a jump past a `ScrollTrigger.batch` onEnter may not
fire it, leaving content at `opacity:0` — force-reveal to check layout, but trust
a normal wheel-scroll for the real behavior. This IS a real bug, though, for
**in-page nav links** (`<a href="#services">`) — a plain hash-jump with Lenis
active can leave the destination section's `.reveal` content invisible for a
real user too, since no real scroll event fires. Fix it, don't just note it:
route every same-page anchor click through Lenis —
```js
document.querySelectorAll('a[href^="#"]').forEach(a => a.addEventListener('click', e => {
  const t = document.querySelector(a.getAttribute('href')); if (!t) return;
  e.preventDefault();
  window.__lenis ? __lenis.scrollTo(t, { offset: -navHeight }) : t.scrollIntoView({ behavior: 'smooth' });
}));
```

**Mobile nav burger animates but shows nothing** — Toggling `.nav.open` to spin
the icon into an X is not the same as verifying an actual dropdown panel
appears. Check that `.nav.open .nav-links` is a real, fully opaque,
correctly-sized panel — not just that the icon changed. A `position:fixed`
panel with `top` and `bottom` both set does not reliably auto-stretch its
height in every case (seen collapsing to ~20px with no explicit cause); prefer
an explicit `height:calc(100vh - <navheight>px)` (`100dvh` as a fallback line
after it) over relying on top+bottom inference.

**`filter:brightness(0) invert(1)` only works on flat single-color icons** —
applied to a real multi-color raster/photo logo (to force it "white" for a dark
footer), it crushes the whole image to a blank box. Put the real logo on a
small opaque background chip instead of trying to recolor it.

**A canvas frame-scrub reads "broken" in the first screenshot** — the hero
sequence loads asynchronously, so a shot taken in the first moment shows the
canvas's background color, not a frame. Don't chase a non-bug: sample a center
pixel (`getImageData` ≠ the background color) to confirm it drew, then re-shoot.
A hero scrub loads on page load (not lazily), so keep the frame budget lean
(~64 frames, recompressed) — it's the one sequence you can't defer.

**When Claude-in-Chrome isn't connected, don't reach for raw headless-Chrome
CLI flags** — use `puppeteer-core` pointed at the existing Chrome install
instead:
```js
const puppeteer = require('puppeteer-core'); // npm i puppeteer-core --no-save in a scratch dir
const browser = await puppeteer.launch({
  executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: 'new',
});
// ...page.goto, page.evaluate(() => window.scrollTo(0,y)) in real increments,
// page.click on nav links, page.screenshot, page.on('console'/'pageerror')...
await browser.close();
```
This gives real scroll events (so `ScrollTrigger.batch` reveals fire correctly,
unlike a hash-jump), reliable console-error capture, and click-testing on nav
links — plus you hold the exact browser handle to close, so no process cleanup
guesswork. The raw CLI (`chrome --headless --window-size=W,H --screenshot=`) is
a trap for anything with `vh`-based CSS: inflating `H` to fake a "full page"
capture also inflates every `vh` rule (a `height:280vh` section balloons to
`280×H`), producing garbage. Use a realistic viewport height and scroll/click
programmatically instead. **Never `pkill` Chrome by a broad pattern** (e.g.
`pkill -f "Google Chrome"`) to clean up test instances — it kills the user's
real running browser too; either scope the match tightly (`--headless` in the
string) or just `browser.close()` the handle you launched.

## Multi-page consistency

**Hand-copied chrome drifts between pages** — On a multi-page site where the
head, nav, footer, and script blocks are copied by hand, edits land on some
pages and not others: a page with a different font setup, a missing dark-mode
toggle, a dead link. This is a real bug — it bit the auth pages on a real build.
*Fix:* hash each shared block (head/nav/footer/scripts) across every page and
confirm they're byte-identical; reconcile any page that differs.

## Final sweep

- [ ] Mobile pass at ~390px: gutters present, nothing edge-touching, headings
      not cramped, tap targets ≥ 44px.
- [ ] Console clean (no red, no repeated warnings).
- [ ] Every image correct aspect (no stretch), lazy below the fold.
- [ ] Form (if any) detected after deploy + a test submission arrives.
- [ ] Reduced-motion gives a clean static experience.
- [ ] No duplicate/overriding CSS; one spacing system; no class-name collisions
      across components.
- [ ] Mobile nav opens and shows all links (no overlapping absolute blocks) — AND the
      link text has contrast against the dropdown background. Trap: a transparent-over-hero
      nav sets links to white; the open mobile dropdown has a light/cream background, so the
      white links vanish until you scroll and the nav flips to its solid dark-text state.
      Force dark link color inside the mobile dropdown regardless of scroll state.
- [ ] Video (if any) seeks/autoplays on a Range-capable server, not just the prod host.
- [ ] Multi-page: shared head/nav/footer/script blocks byte-identical across pages.
- [ ] All CDN tags have SRI integrity (Cloudflare beacon is the one exception).
- [ ] Favicon shipped as REAL FILES (favicon.ico + icon.svg + apple-touch + 192 + 512 + webmanifest with the right Content-Type). NEVER a data-URI, Google shows a globe.
- [ ] Social card: `verify-og.py <host>` exits 0. All 16 tags on every page including
      **twitter:title and twitter:description**, self-referential og:url, jpeg/png not webp.
- [ ] No glow / no pulse: no colored box-shadows, no glow filters, no infinite pulse loops
      (grep the CSS). Neutral dark elevation shadows only.
- [ ] Carousels: native `overflow-x:auto` scroll (NOT hand-rolled transform drag), seamless
      infinite (3 cloned sets), scroll on trackpad/two-finger + horizontal wheel
      (`data-lenis-prevent` on the container), click opens the lightbox (delegated so clones
      work), no photo ghost-drag (`img{-webkit-user-drag:none;pointer-events:none}`), no
      double-tap zoom on arrows (`touch-action:manipulation`). See components.md.

## Design-stack gate

Runs after the list above, before deploy. Full detail in `design-stack.md`.

- [ ] `/impeccable critique` run (UX review), every finding resolved.
- [ ] `/impeccable audit` run (a11y, perf, responsive), every finding resolved.
- [ ] Findings were **fixed or explicitly classified as false positives with a stated
      reason**. No inline `impeccable-disable` comments. Suppressing a real finding
      needs Adam's confirmation first.
- [ ] taste-skill pre-flight (its Section 14) walked, not skimmed. Watch the mechanical
      ones: max 1 eyebrow per 3 sections, no three equal feature cards, no 3+ consecutive
      image-text splits, hero headline ≤ 2 lines, bento cell count matches item count.
- [ ] The override held: no `infinite` animations, no tinted `box-shadow`. taste-skill's
      default motion dial permits perpetual loops and we do not. Grep, do not trust.
- [ ] Icons per the icon rule (Phosphor, `~/.claude/reference/ui-rules.md`): one family, one
      global strokeWidth, no hand-rolled icon paths.

**The detector is mechanical.** It cannot tell decoration from function. A 3px accent
border on a callout is a real tell; the same border marking the selected item in a tab
list is doing a job. Read each finding, do not auto-apply.


---

## Measure, don't eyeball {#measure}
*Added 2026-07-28. Every one of these caught something a screenshot did not.*

Design targets stated as numbers can be **verified as numbers**. Run these in the
console on the deployed page, not locally.

### Type ramp — count the distinct sizes
A page should live on 5-6 type levels. Real builds drift to 20+ without anyone
noticing, because each individual size looked fine when it was written.

```js
const RAMP=[11,14,16,21,32,48];   // your ramp
const all=[...document.querySelectorAll('h1,h2,h3,p,li,span,a,label,b,strong')]
  .filter(e=>e.children.length===0&&e.textContent.trim());
const sizes=all.map(e=>Math.round(parseFloat(getComputedStyle(e).fontSize)*100)/100);
console.log({
  onRampPct:Math.round(100*sizes.filter(x=>RAMP.includes(x)).length/sizes.length),
  offRamp:[...new Set(sizes.filter(x=>!RAMP.includes(x)))].sort((a,b)=>a-b)
});
```

**Then build the fix from the LIVE DOM, not from guessed class names.** Writing
`.rev, .svc-body, .tally-lab {…}` from memory silently misses half the elements
and the count barely moves. Dump the real offenders with their selectors first:

```js
const off={};
[...document.querySelectorAll('*')].filter(e=>e.children.length===0&&e.textContent.trim())
 .forEach(e=>{
   const px=Math.round(parseFloat(getComputedStyle(e).fontSize)*100)/100;
   if(RAMP.includes(px))return;
   const own=typeof e.className==='string'&&e.className.trim()
     ? e.tagName.toLowerCase()+'.'+e.className.trim().split(/\s+/).join('.')
     : (e.parentElement?.className||'').split(' ')[0]+' > '+e.tagName.toLowerCase();
   const k=own+'  @'+px; off[k]=(off[k]||0)+1;
 });
console.log(off);
```

**Never let body text go below 16px to buy page height,** and check form inputs
separately (`input,select,textarea` at 16px minimum or iOS zooms on focus).

### Section rhythm — count the distinct paddings
```js
[...new Set([...document.querySelectorAll('body > section')]
  .map(s=>getComputedStyle(s).paddingTop))]
```
More than 2 values (one being the hero's `0`) means the vertical rhythm is
accidental rather than designed **on an article or documentation page**.

**Do NOT apply this to a marketing page.** Collapsing every band to one padding
value is what flattened three fleet builds into spreadsheets. A marketing page
wants deliberate rhythm: a tall hero, a medium split, a tight card grid, a tall
photo band. If every band measures within 10% of the others the page reads flat
no matter how good the content is. See `page-composition.md`.

### Sibling pages — are they a template with the nouns swapped?
The doorway-page test, as a number. Jaccard word overlap between sibling pages:

```python
def jac(a,b):
    A,B=set(a.split()),set(b.split()); return len(A&B)/len(A|B)
```
**>70% = template-y, fix it.** Shared nav/footer/form alone puts a floor around
30-40%, so target under ~55% for area pages and under ~40% for service pages.
Also count repeated `<h2>` text across pages — identical headings on 4+ pages is
boilerplate even when the body copy differs.

### Fixed-element collisions
List everything `position:fixed` and confirm each pair that shares a screen
corner uses the **same breakpoint** and the same height variable. A bar shown at
`800px` and a FAB offset at `760px` overlap in a 40px window nobody tests.

---



## SEO + deploy verification, on the LIVE site {#seo-live}
*Added 2026-07-29. Every item here was wrong or missing on a build that "looked done"
locally. Source of truth is the live response, never the file on disk.*

**The URL itself is a local-SEO asset.** Name the Netlify site `business + city`
(`lawncare-demo`, `smallengine-demo`), not `business-demo`. Do the
rename BEFORE the SEO pass, then rewrite every `canonical`, `og:url`, `sitemap.xml` and
`robots.txt` entry to the new host in one sweep, or half the site points at a dead name.

```bash
netlify api updateSite --data '{"site_id":"<id>","body":{"name":"<business><city>"}}'
```

**Netlify Forms are NOT detected by default.** The parser is off until you turn it on, and a
form that renders perfectly will silently swallow every lead:

```bash
netlify api updateSite --data '{"site_id":"<id>","body":{"processing_settings":{"html":{"ignore_html_forms":false}}}}'
# then REDEPLOY (the parser runs at deploy time), then confirm:
netlify api listSiteForms --data '{"site_id":"<id>"}'      # must list the form name
```

Wire the notification and **submit a real test post**, do not assume:

```bash
netlify api createHookBySiteId --data '{"site_id":"<id>","body":{"type":"email",
  "event":"submission_created","data":{"email":"<inbox>","form_id":"<form-id>"}}}'
curl -X POST https://<host>/ --data-urlencode "form-name=<name>" --data-urlencode "name=Test" ...
netlify api listFormSubmissions --data '{"form_id":"<form-id>"}'   # must show it
```

**Metadata limits, measured not guessed.** Titles ≤ 62 chars, descriptions ≤ 165, exactly one
`<h1>`, no duplicate titles or descriptions across the site. A build shipped with titles up to
79 chars and descriptions up to 189, all of which truncate in results.

```python
for p in pages:
    t=re.search(r'<title>(.*?)</title>',s,re.S).group(1)
    d=re.search(r'<meta name="description" content="(.*?)"',s,re.S).group(1)
    assert len(t)<=62 and len(d)<=165 and s.count('<h1')==1
```

**The 404 must be `noindex,follow` and must not appear in the sitemap.** Set it in the head
server-side; a JS-injected meta is not reliable. Verify the live page returns a real 404
status AND serves the fuzzy matcher:

```bash
curl -s -o /dev/null -w '%{http_code}' https://<host>/nope     # must be 404
curl -s https://<host>/golf-cart | grep -o 'Did you mean'      # matcher present
curl -s https://<host>/nope | grep -o '<meta name="robots"[^>]*>'
```

**Check security headers on the live response, not in `_headers`.** Expect CSP,
`x-frame-options`, `x-content-type-options: nosniff`, `referrer-policy`,
`permissions-policy` and HSTS. A CSP missing `frame-src` silently blanks any map embed and
only shows up live.

```bash
curl -sI https://<host>/ | grep -iE "content-security|x-frame|x-content|referrer|permissions|strict-transport"
```

**Keep build artefacts out of the deploy** with `.netlifyignore` (the stock image library,
research notes, `*.py`), and `Disallow:` them in robots.txt as a backstop.

### Confirm you deployed to the site you think you did {#deploy-target}
`netlify deploy` reports **"Deploy is live!"** whether or not it went where you intended.
Three ways that goes wrong, all seen on 2026-07-30 on one site:

**1. The directory is linked to a different site.** `~/money/own-site` was linked to
`frolicking-crisp-95ec14`, so four consecutive "successful" deploys published a full copy of
the personal site to a stray URL while `<persona>.netlify.app` sat unchanged. Check before
deploying, and pass the ID explicitly:

```bash
netlify status | grep -i "current project"
netlify deploy --prod --dir dist --site <SITE_ID>     # ID, not name; --site <name> 404s
```

**2. A `[build] publish` directive inside the deployed folder.** Deploying `--dir dist` makes
`dist` the site root, so a `publish = "dist"` in the `netlify.toml` you just copied into it
sends Netlify looking for `dist/dist`. It reports success and **quietly keeps serving the
previous deploy.** Omit `[build]` from any toml that ships inside the publish directory.

**3. Headers split across `netlify.toml` and `_headers`.** A `[[headers]]` block in the toml
wins **outright**; `_headers` is then ignored entirely, silently dropping anything only it
defined. On the operator's own site that meant the CSP, COOP and X-DNS-Prefetch-Control never shipped on a
single response despite being written down. **Put all headers in ONE file.**

**Always confirm against the live host, never the deploy log:**

```bash
curl -sI https://<host>/ | grep -i content-security-policy     # a header only you set
curl -s https://<host>/ | grep -c 'application/ld+json'        # something you just added
```
If the thing you changed is not visible live, the deploy did not land where you think.

---


---


#
## Content must exist in the HTML, not only after JavaScript {#crawlable-html}
*Added 2026-07-29 after an audit found 93 causes of high-intent copy, five service headlines
and four statistics that no crawler could see.*

The common criticism of AI-built sites is that they are JavaScript applications rendering
HTML, so the content only exists once code runs. Our static builds are the opposite by
default. **But the moment you put copy in a JS array and inject it, you have reintroduced
exactly that problem for that block.**

Three real instances, all shipped and all fixed:

| What | Symptom |
|---|---|
| a small-engine client symptom diagnostic | 6 machines x 27 symptoms x 93 causes lived in a `DIAG` object. Raw HTML was 5,023 chars; none of it indexable. Fixed: 14,522 chars. |
| a client rebuild hero slideshow | Only `haul junk.` was in the markup. *Tree work, yard and sod, handyman and demo* were JS-only, so four of the five services the shop sells were invisible. |
| Count-up statistics | Markup said `<b data-count="92">0</b>`. Crawlers indexed **"0 Manufacturer certifications"**. Worse than missing: actively wrong. |

**The rule.** Copy ships in the markup. JavaScript may *filter, toggle or animate* what is
already there; it must not be the only source of it.

```html
<!-- WRONG: JS is the only source -->
<div class="chips" id="dSymptoms"></div>
<b data-count="92">0</b>

<!-- RIGHT: markup is the source, JS enhances -->
<button class="chip" data-m="golf-cart" data-s="golf-cart-wont-hold-a-charge" hidden>Won't hold a charge</button>
<article class="dcase" id="golf-cart-wont-hold-a-charge" hidden>...93 causes ship here...</article>
<b data-count="92" data-suffix="%">92%</b>   <!-- JS blanks it to 0 then animates -->
```

**Generate the markup from one source of truth** so copy cannot drift between the HTML and
the JS. a small-engine client uses `diag_data.json` + `make_diag.py`; a junk-removal client slideshow reads
the headlines back out of the DOM instead of duplicating them in a `SLIDES` array.

**The CSS trap.** `[hidden]` is a UA rule with almost no specificity, so **any** `display`
declaration beats it and every hidden variant renders at once. a junk-removal client hero stacked all five
headlines. Declare the scoped rule AFTER the component rule:

```css
.hero h1 .verb{display:inline-block}        /* 0,2,1 */
.verbs .verb[hidden]{display:none}          /* 0,3,0 — after it, and wins */
```

**Audit any build with this**, comparing what curl returns against what the browser renders:

```bash
curl -s https://<host>/ | sed 's/<script[^>]*>.*<\/script>//g; s/<[^>]*>/ /g' | grep -i "<phrase>"
```
Probe every phrase that lives in a JS array, plus every count-up value. Anything absent is
invisible to Google and to every social scraper, none of which run JavaScript.

**Hidden-behind-a-click content is indexed**, just weighted a little lower than visible copy.
That is vastly better than not being in the document at all.

---

## Structured data is not optional {#structured-data}
A fleet audit on 2026-07-29 found **15 of 23 live sites with no LocalBusiness-family schema
at all**. That is a bigger local-SEO gap than anything JavaScript-related, because
`LocalBusiness` is how you hand Google the name, phone, hours, service area and rating in a
form it can consume without guessing.

Every build ships, minimum:
- One `LocalBusiness` subtype (`AutoRepair`, `MovingCompany`, `HairSalon`, `RoofingContractor`…) with `name`, `telephone`, `url`, `areaServed`, `openingHoursSpecification`, `sameAs`
- `BreadcrumbList` on every inner page
- `Service` on each service page
- `FAQPage` wherever there is a FAQ

**Only assert `aggregateRating` if the rating is verifiable.** a small-engine client shipped
`4.42 / 31 reviews` sourced from an aggregator that marked the profile unclaimed; when the
listing could not be found, the whole block came out.

**Audit the fleet with `@graph` handling** or you will get false negatives: a site can carry a
perfectly good `LocalBusiness` inside `@graph` and a naive `j.get("@type")` reads `None`.

---

## The social card is a staple, not an afterthought {#social-card}
Pointing `og:image` at a hero photo is not a social card, and pointing it at a **WebP** is
worse: the scrapers want JPG or PNG and several ignore WebP entirely. Build a real one.

**Render it with the site's own typography** rather than drawing it in PIL: write a
`ogcard.html` at exactly 1200x630 using the same fonts and palette, then screenshot it. This is
the one home for the method; the layout budget is in `components.md` (social cards), and each
card is named by a hash of its bytes, because platforms cache a preview by the image URL (field
lesson #397).

```
chrome-devtools: resize_page(1200,630) -> navigate(/ogcard.html) -> take_screenshot(filePath: assets/og.jpg)
```

Put on it: logo, business name, the one-line positioning, service towns, the phone, and a
real proof number if there is one. Then ship the FULL tag set on every page, absolute URLs:

```html
<meta property="og:type"           content="website">          <!-- article on inner pages -->
<meta property="og:site_name"      content="Business Name">
<meta property="og:locale"         content="en_US">
<meta property="og:url"            content="https://<host>/this-page.html">  <!-- SELF-referential -->
<meta property="og:title"          content="...">
<meta property="og:description"    content="...">
<meta property="og:image"          content="https://<host>/assets/og.jpg">
<meta property="og:image:width"    content="1200">
<meta property="og:image:height"   content="630">
<meta property="og:image:type"     content="image/jpeg">
<meta property="og:image:alt"      content="...">
<meta name="twitter:card"          content="summary_large_image">
<meta name="twitter:title"         content="...">   <!-- MISSED FLEET-WIDE until 2026-07-30 -->
<meta name="twitter:description"   content="...">   <!-- MISSED FLEET-WIDE until 2026-07-30 -->
<meta name="twitter:image"         content="https://<host>/assets/og.jpg">
<meta name="twitter:image:alt"     content="...">
```

**Ignore SEO tools that demand `og:logo`. It does not exist.** Checked against ogp.me on
2026-07-30: the Open Graph protocol defines exactly 23 properties and **`og:logo` is not one of
them** (zero occurrences in the spec). No scraper consumes it. Cheap audit tools invent it and
report it as "missing", which is a false positive, not a gap.

The logo IS handled, by the mechanism Google actually documents: **`logo` on the
`Organization`/`LocalBusiness` JSON-LD node**, pointing at a square, crawlable raster.
Do not add fake tags to silence a bad validator — that is how markup rots.

```bash
curl -s https://<host>/ | grep -o '"logo":"[^"]*"'    # this is the real one
```

**Verify with the script, not by eye. `curl | grep` on one page is how this stayed broken.**

```bash
python3 ~/.claude/skills/site-forge/scripts/verify-og.py <host>     # non-zero exit = broken
```

It walks every page in `sitemap.xml` (plus 404 and thanks) and asserts: the full 16-tag set,
absolute image URLs, a **self-referential `og:url` per page**, no duplicate `og:title`, the
image resolves as **jpeg or png** (webp is rejected: several scrapers ignore it), and the
declared `og:image:width/height` match the file's **real pixels**.

**A fleet run on 2026-07-30 found the tag set incomplete on every site checked.** The cause was
that the documented list itself omitted `twitter:title` and `twitter:description`, so they were
never written anywhere. `junkremoval-demo` — live in front of a paying client — was additionally
missing `og:image:width`, `og:image:height`, `og:image:type`, `og:image:alt` and `twitter:image`
on all 23 pages. A partial set still renders, just badly and differently per platform, which is
precisely why nobody spots it.

**Keep `ogcard.html` out of the published output** (see below) so the source never indexes.

---

### Deploy from a clean `dist/`, never from the project root {#clean-publish}
**`.netlifyignore` is NOT honoured by `netlify deploy --dir .`.** Deploying the project root
published the build scripts, the 86-image stock library, and `research/BRIEF.md` — which
contained the OWNER'S HOME ADDRESS, the exact thing the whole build was careful never to
print on a page. It was live until caught.

Build an explicit publish directory containing only the pages plus the assets those pages
actually reference, and deploy that:

```python
pages=[p for p in R.rglob('*.html') if 'dist' not in p.parts and p.name!='ogcard.html']
refs=set()                       # parse src/href/content AND every srcset candidate
for p in pages: refs |= extract_asset_urls(p.read_text())
# copy only pages + referenced assets + app.js, sitemap.xml, robots.txt, _headers
```

Then **prove the exclusions on the live host**, because a local check proves nothing:

```bash
for f in /research/BRIEF.md /build.py /STATE.md /ogcard.html /assets/stock/x.jpg; do
  curl -s -o /dev/null -w "$f %{http_code}\n" https://<host>$f      # every one must be 404
done
curl -s https://<host>/ https://<host>/about/ | grep -ic "<owner street name>"   # must be 0
```

Research notes routinely hold exactly what must never ship: home addresses, negative reviews,
unverified claims, passwords. Treat the research directory as private by construction.

**Use the scripts, do not hand-roll it:**

```bash
python3 ~/.claude/skills/site-forge/scripts/make-dist.py .
netlify deploy --prod --dir dist
~/.claude/skills/site-forge/scripts/verify-published.sh <host> [owner-street-name]
```

`verify-published.sh` exits non-zero if ANY private path returns 200, so it can gate a deploy.

**Fleet audit, 2026-07-29.** All 26 live sites were checked. **8 were publishing files they
should not have been.** One was serious: `leadtracker/tracker.py` was world-readable
and hardcoded the tracker password plus its `/api/store` endpoint, which was enough to read and
write the CRM. The other seven exposed `build.py`, `pages.py`, `optimize.py` or `package.json`,
which on inspection contained only the client's public phone number. All 26 now audit clean.

The lesson is not "be careful." It is that **`--dir .` reads as correct on a no-build static
site**, because the directory holding `index.html` is also the directory holding `build.py` and
`research/`. Any recipe that says `--dir <the site directory>` will produce this bug eventually.
Publish a directory that never contained the private files.

---

## The "Adam always wants this" audit {#always-wanted}
*Added 2026-07-29 after a build shipped without a service-area map, without clickable
reviews, and without a preloader, all of which were standing requests. Run this list
BEFORE calling any build done. A missing standing request is a defect, not a variation.*

| Staple | Pass condition |
|---|---|
| Preloader | Logo (INLINED as a data URI, never a network `<img>`), progress bar, SMALL spinner. Homepage only. |
| Reveal | Panel **slides up** (`translateY(-100%)`), never fades. A fade cross-dissolves into the hero and reads as a flash. |
| Nav loading state | Top bar + pending-link spinner. **One at a time**: a new click clears the previous pending link, and a timeout clears it so it can never hang. |
| Service-area map | Interactive SVG, hover + focus + click pins, live info panel. A photo where the map goes is a miss. |
| Review carousel | Seamless-infinite (cloned track, wrap at `scrollWidth/2`), pointer-drag, wheel, AND prev/next buttons. |
| Reviews are links | Every card links out to its source platform, plus a "see all reviews" button. |
| Review count | As many real 4- and 5-star reviews as exist. Not a curated three. |
| Scroll header | Opens with the util strip out of frame; transparent + compact at top over the hero; solid + taller on scroll. Recipe: `components.md#header-scroll`. |
| Social card | Real 1200x630 **JPG/PNG** (never WebP, never a raw hero photo), rendered in the site's own type. **All 16 og:/twitter: tags on every page**, including `twitter:title` and `twitter:description`. Self-referential `og:url`. Gate it with `verify-og.py <host>`. |
| Marquee | Same engine, drift ~0.9px/frame, drag, no buttons. |
| Count-up stats | Real, checkable numbers only. |
| Scroll progress + back to top | Both. |
| Themed form controls | Custom select, label-as-button file input. |
| Every card grid has images | A grid of text boxes is the "empty" failure. Town/area cards included. |

**Verification, not eyeballing:**
```js
// no label in an SVG map may overlap another
const t=[...document.querySelectorAll('.mpin text')].map(e=>{const b=e.getBBox();
  return {n:e.textContent,x1:b.x,x2:b.x+b.width,y1:b.y,y2:b.y+b.height}});
for(let i=0;i<t.length;i++)for(let j=i+1;j<t.length;j++){const a=t[i],b=t[j];
  if(a.x1<b.x2&&b.x1<a.x2&&a.y1<b.y2&&b.y1<a.y2) console.warn('overlap',a.n,b.n)}

// reviews really loop and really link
const track=document.getElementById('revTrack'), rail=document.getElementById('revRail');
rail.scrollLeft = track.scrollWidth/2 - 5; rail.dispatchEvent(new Event('scroll'));
// scrollLeft should snap back near 0
[...track.querySelectorAll('.rev')].every(c=>c.tagName==='A'&&c.href)   // must be true

// mobile, at a REAL viewport (chrome-devtools resize_page, not Claude-in-Chrome)
document.documentElement.scrollWidth > innerWidth   // must be false
[...document.querySelectorAll('a.btn,button')].filter(b=>{const r=b.getBoundingClientRect();
  return Math.min(r.width,r.height)>0 && Math.min(r.width,r.height)<44})   // must be empty
```

---

## Verifying in an automation browser {#automation-verify}
*Claude-in-Chrome and similar report `document.hidden: true`. This fakes a whole
class of bugs and hides real ones. Learned repeatedly; write it down.*

| Symptom in the automation tab | Reality |
|---|---|
| Images render as blank boxes | Compositing artifact. The image is usually fine. |
| `requestAnimationFrame` never fires | `document.hidden` is true. rAF-driven code stalls. |
| Wheel scroll does nothing | Same cause when a rAF-driven smooth-scroll lib (Lenis) is in use. |
| Screenshots identical before/after scroll | Same cause. |

**Never `await` a rAF loop in that tab** — the promise never resolves and the
renderer hangs until the CDP call times out (~45s):

```js
await new Promise(r=>{const l=()=>{...requestAnimationFrame(l)};requestAnimationFrame(l)}); // HANGS
```

**To prove an image is actually fine, read its pixels** rather than trusting the
screenshot. Same-origin images will not taint the canvas:

```js
const img=document.querySelector('.wall img');
const c=document.createElement('canvas'); c.width=c.height=8;
const x=c.getContext('2d'); x.drawImage(img,0,0,8,8);
console.log([...x.getImageData(0,0,8,8).data].slice(0,12));  // real colour = it paints
```
Also check `img.complete && img.naturalWidth>0` and walk the ancestor chain for
`opacity`/`visibility`/`display` before blaming CSS.

**Corollary — do not "verify" smooth scroll with `lenis.scrollTo()`.** That
bypasses the wheel path, which is exactly where the failure lives. Use a real
wheel event or `window.scrollTo` and read `scrollY`.

**Mobile viewports are not reliable here** (fixed ~1440px render regardless of
window size, and `resize_window` does not change the render viewport).

**For a mobile-only bug, switch tools — do not reason from the CSS.** The
chrome-devtools MCP genuinely reflows and fires the mobile media queries:

```
new_page(url) → resize_page(390,844) → evaluate_script(...) → take_screenshot()
```

This is the one carve-out from the Claude-in-Chrome preference, and it earns its
place: it reproduced a completely broken mobile nav on a client rebuild in one shot,
on a page where every desktop check passed and where reading the CSS had already
produced four wrong hypotheses. **When a bug is reported as mobile-only, go here
first.**

Two caveats:
- `resize_page` is floored by the OS window minimum — asking for 390px yielded
  500px. That still trips `max-width:900px` breakpoints, but it is NOT a
  phone-width check. Read back `innerWidth` and say which width you actually
  tested. Below ~500px, confirm on a real phone.
- It cannot tell you about iOS Safari toolbar behaviour, `env(safe-area-inset-*)`,
  or touch/momentum scrolling. Those still need the phone.

Never claim a mobile pass you did not observe; state the width you tested at.

---

## Generated-page build bugs {#generated-pages}
*From the `build.py`/`pages.py` generator pattern.*

- **A concatenated-string page body joined with `,` becomes a tuple.** If
  `blocks` is built as `block(...) + section(...) + ...` and you insert a new
  item with a trailing comma, Python quietly makes a 2-tuple and the rendered
  HTML contains a literal `', '` between the halves. **Assert the type:**
  ```python
  for p in PAGES: assert isinstance(p["blocks"], str), p["slug"]
  ```
- **Never regex-strip a call by bare function name** — the pattern matches the
  `def` too and turns `def steps(items):` into `def:`. Anchor on the call site
  (`+ steps(` / `\n        steps(`) or skip any match preceded by `def `.
- **Grep the built HTML for Python artifacts** before deploy, but exclude
  `<script>`/`<style>` or your own JS string literals produce false positives:
  ```python
  stripped=re.sub(r'<(script|style)[^>]*>.*?</\1>','',html,flags=re.S)
  re.findall(r"', '|\(&#39;|None<|\[\(&", stripped)
  ```
- **Balance-check the CSS after every string surgery** (`{` vs `}`). One stray
  brace silently kills every rule after it — on a junk-removal client it took out every image
  on the page.
- **SVG maps: check label collisions by coordinate,** not by looking. Extract
  every `<text x= y=>` and compare; a county label at `(500,105)` and a town
  label at `(496,115)` overlap. Hide town labels below ~620px where they become
  illegible anyway, and give all map text a dark `paint-order:stroke` halo.

## Third-party widgets (added 2026-07-30, from the BadgerLayer teardown)

**A single third-party widget can undo an otherwise flawless design system, and it does the most
damage exactly where the money is.**

Verified live at a 500px viewport on a competitor agency: a live-chat widget auto-opened a proactive
bubble plus three quick-reply chips that **covered the hero paragraph and part of both hero CTAs**,
then **followed the scroll and permanently obscured the right half of the pricing cards**, hiding
tier feature lists on the single highest-intent section of the page. It was also the only rounded,
animated, off-palette element on a page with radius 0 and one accent colour.

**Rules:**
- Any chat/booking/review widget ships **disabled on mobile by default**, or at minimum with the
  **proactive auto-open turned off** below 900px.
- Test every widget at **≤500px against the pricing and contact sections specifically**, not just
  the hero. Those are the sections it will cover and the ones that cost money.
- Check the widget against the shape and colour system before shipping. A rounded gold pill on a
  square single-accent page reads as a bolt-on because it is one.
- The site's own design can be perfect and still fail this. **Audit what you embed, not just what
  you write.**

## Narrow schema types (added 2026-07-30)

**Use the narrowest schema.org type that fits, never generic `LocalBusiness`.** A competitor's HVAC
client build ships `HVACBusiness`; narrower types are more eligible for rich results.

Common trade types: `HVACBusiness` · `Plumber` · `Electrician` · `RoofingContractor` ·
`HousePainter` · `MovingCompany` · `Locksmith` · `GeneralContractor` · `LandscapingBusiness` ·
`AutoRepair` · `PestControlBusiness` · `SelfStorage` · `DryCleaningOrLaundry`.

For trades with no exact type (junk removal, pressure washing, screen repair), use
`HomeAndConstructionBusiness` or `ProfessionalService` rather than bare `LocalBusiness`.

**Competitor gap worth beating:** their client build had **0 images with `loading="lazy"`, 0 with
`width`/`height`, and 0 in webp/avif** — on a site whose sales page markets "performance-optimized
images". All three are already mandatory on our builds; keep it that way, it is measurable
differentiation.

### Schema: verify the type against the CONTENT, not the business name (added 2026-07-30)

**Narrow to the most specific type that ACTUALLY FITS.** "a small-engine client" reads like
motorcycles; `MotorcycleRepair` looked like an obvious upgrade over `AutoRepair`. The page has
**zero** motorcycle mentions — 48 ATV, 45 UTV, 50 mower, 22 golf cart, plus generators and
chainsaws. `AutoRepair` was already the closest available type and narrowing would have been wrong.
**Grep the copy before changing a schema type.**

**Never ship `FAQPage` without a real, visible FAQ.** Schema has to match what a visitor sees.
Neither a junk-removal client-v2 nor smallengine-demo has a true FAQ section, so neither gets FAQPage — the
fix is to build a real FAQ first, not to mark up headings that aren't questions.

**Type arrays are valid and often correct** for multi-service trades:
`"@type": ["LocalBusiness","MovingCompany"]`.

**Pre-deploy schema check:**
```bash
grep -c 'application/ld+json' index.html          # must be >= 1
grep -o '"@type": *"[^"]*"' index.html | sort -u  # must not be ONLY LocalBusiness
```

---

# Checks added after the portfolio build (2026-07-31)

## Dead features ship silently. Test the interaction, not the markup.

Three features shipped with **complete markup, complete CSS and zero JavaScript**:
an FAQ accordion, four archive filter buttons, and a map panel. Every one of them
looked finished in the source and in a screenshot. Nothing in the build caught it,
because nothing was broken: the handler simply never existed.

**Before calling a build done, click every interactive element in a real browser
and assert a state change.** Cheap and mechanical:

```js
const btns = [...document.querySelectorAll('.faq > div > button')];
const h0 = btns[1].nextElementSibling.getBoundingClientRect().height;
btns[1].click(); await sleep(600);
const h1 = btns[1].nextElementSibling.getBoundingClientRect().height;
// h0 < 4 && h1 > 20  or the accordion is decoration
```

Inventory every `<button>` and every `data-*` attribute the JS reads, and diff
against the handlers that exist. A `data-filt` with no listener is a dead
affordance the visitor will click.

## A JS-contract check belongs in the verifier

`pick()` read `data-img`, `data-t`, `data-m`, `data-d` off elements that carried
only `data-place`, so it assigned a null src on init and the panel shipped
visibly broken. The asset checker could not see it: a src assigned by JS is
invisible to a markup scan.

Assert that every element JS reads from carries the attributes it reads. Exempt
`aria-hidden` copies (decorative clones), and prove the check FAILS when you break
it before trusting it.

## Full-page screenshots lie about anything reveal-gated

A stitched full-page capture does not fire IntersectionObserver, so every
`.rv { opacity: 0 }` element photographs as a blank rectangle. Three separate
"missing image" panics this session were all this artifact: the images were
loaded, complete, and at `opacity: 1`.

**Verify by reading DOM state, or with viewport screenshots at real scroll
positions.** Only trust a full-page capture for layout and rhythm.

## Namespace every modifier class, and let the duplicate-selector check run

`.sel` was introduced for "selected frame, keeps its colour" while `.sel` already
meant the custom `<select>` wrapper. The duplicate-selector check caught it before
it shipped; without it, one of the two silently loses and the failure looks like
three unrelated bugs. Renamed to `.keep`.

## Crop checking is per-frame and blind to rows

`check-crops.py` (the portfolio build's markup only) tests each image against its own frame and has no
concept of a row. It passed clean while a three-card row shipped with two 0.67 portraits and
one 1.50 landscape, visibly ragged. The client caught it, not the tool.

**Card grids enforce ONE shared ratio.** Matching each frame to its own photograph
is right for a standalone image and wrong inside a row.

## Preload must match the srcset the browser resolves

`<link rel=preload as=image href=hero-2400.webp>` with no `imagesrcset` downloads
the 2400 on a phone, where the browser then picks the 1200 from the srcset. 191KB
wasted, and Chrome warns about it in the console if you look.

```html
<link rel="preload" as="image" href="hero-2400.webp"
      imagesrcset="hero-1200.webp 1200w, hero-2400.webp 2400w"
      imagesizes="100vw" fetchpriority="high">
```

## Tap targets fail by fractions

Footer links measured **43.6px** against the 44px floor: `font-size:16px` at
`line-height:1.6` plus `padding-block:9px`. Four tenths of a pixel is invisible to
every visual review and is a real failure. Measure, do not look.

Also worth measuring rather than eyeballing: body copy under 16px (exclude labels
and eyebrows, which legitimately run 12-13px), and horizontal overflow, checking
each element's ancestors for a scroll container before reporting it.

<a id="clipped"></a>
## "It does not scroll sideways" is not "it fits" {#clipped}

**The single most misleading measurement in this file.** `scrollWidth - clientWidth`
answers *does the page scroll horizontally*. It does **not** answer *does the content
fit*, and treating the two as the same is how a real defect shipped:

> *"mobile has alot of stuff cut off sidways and i cant scroll or anything ot get to it"*

My check had reported `pageOverflowPx: 0` and I passed it. The **same output** listed
elements at 396px in a 390px viewport. Those two readings together do not mean "fits",
they mean **clipped**: an ancestor with `overflow:hidden` — which every card with a
border-radius has — absorbs the excess. Nothing scrolls, so the page-level number is a
perfect 0, and the content is simply **unreachable**. Measured: 6,627px of card header
gone.

**The right question is not "wider than its parent" either.** An element overflowing a
parent that does not clip paints fine and loses nothing. Ask the question the user is
actually asking — *can I see it?* — by finding the nearest ancestor that **clips** and
testing against **its** edges.

Run it: `scripts/audit-rendered.js` → `clipped-overflow`, in a real
`390x844x3,mobile,touch` viewport.

### Six exclusions, each learned from a different real site

A naive version of this check fires on every site we build. Do not re-derive these:

| Excluded | Why it is not a bug |
|---|---|
| parent is `display:contents` | It has **no box**, so it measures 0 wide. `picture{display:contents}` is our own standard, so every responsive `<img>` looked like a 390px overflow |
| `position:fixed` | Anchored to the viewport, not the parent, on purpose |
| parent does not clip | A 46px burger in a 38px cell paints fine; nothing is lost |
| SVG internals | Laid out by `viewBox`, not the CSS box model; the `<svg>` often measures 0 |
| entirely off-canvas | `left:-9999px` skip links, closed drawers, carousel clones |
| **begins at/past the clipper's far edge** | A carousel's next slide, parked off-frame |

That last row is the subtle one. **Fraction-visible cannot separate a parked slide from
the bug** — the real defect was 95% hidden, *more* than the parked slide. The
discriminator is **where the element begins**: lost content starts *inside* the clipper
and runs out; a parked slide starts at or past its far edge.

### Validate any layout gate 0 → N → 0, and on REAL data

Tuning record for this one, which is the standard to hold a new gate to:

| Site | Inspected | Lost |
|---|---|---|
| junkremoval-demo | 481 | 0 |
| screenrepair-demo | 359 | 0 |
| own site | 216 | 0 |
| lead tracker, fixed | 415 | 0 |
| **lead tracker, original CSS injected back** | 413 | **12** |

Injecting the bug back in is what proves the gate can still see; three clean sites is
what proves it is not crying wolf.

**And tune on real records, not seed data.** The same defect measured **351px on seed
data and 6,627px on the real 138-lead database**, and a second defect (link pills
overflowing by 2-35px) did **not reproduce on seed data at all** — it needed a real
698-character field and a 155-character URL. Copy production records into the local
preview before believing any layout gate.

<a id="regression"></a>
## When you REMOVE a section, re-check what it was silently carrying

Deleting a band is never a local edit. Two failures from one removal, 2026-07-30:

- **Cutting a 20-card client grid left the portfolio showing no client work at
  all** until a visitor hovered a catalogue row, and a phone visitor never
  hovers. The grid had been the only always-visible proof; the catalogue's
  hover-reveal was designed as a *second* look at work already seen.
- The catalogue's heading, **"Blank until you look."**, became false the moment
  it was given a resting image. Copy that describes an interaction has to be
  re-read whenever that interaction changes.

Same class, same session: a four-colour legend keyed to a particle map stayed on
the page after the map was replaced by an ambient field, so it pointed at
something that no longer existed.

Checklist after removing or changing any band:
- What did it prove that nothing else now proves?
- Does any copy elsewhere describe the old behaviour? Grep the headings.
- Does any legend, key or count refer to it?
- **Delete its CSS**, and grep the modifier classes it used for collisions.

## `element.click()` does NOT prove a control is clickable

The lightbox close button shipped unclickable. Escape worked, so it read as "the X
is broken" rather than as a stacking problem. It had passed a test that called
`document.querySelector('.lb-x').click()` and saw the lightbox close.

**A synthetic `.click()` dispatches straight at the node and skips hit-testing
entirely.** It cannot tell you whether a real pointer would ever reach the
element. Only `elementFromPoint` at the control's own centre can:

```js
function unreachable(scope) {
  const bad = [];
  scope.querySelectorAll('a[href],button,input,select,textarea,[role="button"]').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return;
    if (r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) return;
    const hit = document.elementFromPoint(r.left + r.width/2, r.top + r.height/2);
    if (!(hit && (hit === el || el.contains(hit) || hit.contains(el)))) {
      bad.push({ el: el.className || el.tagName,
                 blockedBy: hit ? (hit.className || hit.tagName) : 'nothing' });
    }
  });
  return bad;
}
```

Run it on the page AND inside every overlay, drawer and modal while it is open,
which is where the covering elements live.

**The cause here is worth knowing on its own.** Two positioned siblings with
`z-index: auto` paint in DOM order. The close button sat before the image in the
DOM, so the moment `.lb-img` gained `position: relative` (to fix an unrelated crop
bug) it began painting over the button. Nothing about that change looks like it
touches a button.

> Adding `position` to ANY element can silently bury an earlier sibling that was
> relying on being painted last. After introducing `position` anywhere, hit-test
> the controls near it.

### Clip the rect against every ancestor, or the hit test lies back

The first version of the sweep above flagged five controls that were perfectly
fine: the collapsed mobile menu. A child of a `grid-template-rows:0fr` +
`overflow:hidden` parent still reports its FULL layout rect, so the test looked at
a 435x62 box, hit the hero behind it, and called it unreachable.

Walk the ancestors and intersect the rect with every scrolling or hidden one
before deciding an element is on screen:

```js
if (['hidden','clip','auto','scroll'].includes(c.overflow) || ...) {
  const p = n.getBoundingClientRect();
  const top = Math.max(r.top, p.top), bottom = Math.min(r.bottom, p.bottom);
  if (bottom - top < 2) return null;          // clipped away, not a defect
  r = { top, bottom, ... };
}
```

Run the sweep in both states: menu closed AND menu open. With the menu open,
controls underneath it SHOULD be unreachable, so expect those and ignore them.

## `complete: false` does not mean broken. It often means mid-decode.

Twice in one session a check reported broken images that were fine:

- "36 broken images" was lazy images not yet scrolled into view.
- "1 broken image" reported `complete: false` while simultaneously reporting
  `naturalWidth: 640` and returning HTTP 200. It was mid-decode when sampled.

Before reporting a broken image, do all three:

1. scroll the page fully so nothing is merely un-fetched
2. `await img.decode()` and re-check
3. HEAD the URL and confirm the status

The authoritative check is the third one. Fetch every distinct image the markup
names and assert 200:

```bash
curl -s $H/ | grep -oE 'assets/img/[A-Za-z0-9_-]+\.(webp|jpg|png)' | sort -u |
  while read -r p; do
    code=$(curl -s -o /dev/null -w '%{http_code}' "$H/$p")
    [ "$code" != "200" ] && echo "FAIL $code $p"
  done
```

## A hover-pause is not a freeze

A drifting carousel that pauses on `pointerenter` will read as frozen in any
automated check that just clicked something inside it: the synthetic pointer is
still parked there. Blur, move the pointer away, or measure before clicking. This
produced two false "the gallery is broken" reports.

---

## Checks added 2026-08-01 (the truck client review round)

Adam raised 36 items across two rounds. Three root causes explained 29 of them,
and every one of those three was mechanically detectable.

### 1. A bullet list rendered one word per line, on four pages

`display:grid` on an `li` to place its own marker. `::before` took cell one, `<b>`
took cell two, and the **plain text after the `<b>` became a third anonymous grid
item** that wrapped into the 24px marker column. One bullet measured 340px.

```js
// gate: no bullet should be this tall
[...document.querySelectorAll('.ticks li')].map(l => Math.round(l.getBoundingClientRect().height))
  .filter(h => h > 90)      // want []
```

The marker is decoration, not a column: `position:relative;padding-left:2.15rem`
plus an absolutely positioned `::before`.

### 2. Diagram labels sat on leader lines

The SVG audit compared **text against text**, passed all five diagrams, and Adam
then sent three screenshots of labels on lines. Text can collide with `line`s,
with `rect` plates, and with the `viewBox` edge. Check all four, and exclude the
deliberate cases or the check cries wolf:

- a numeral inside its own marker `circle`
- a label carrying `paint-order:stroke` (a deliberate knockout)

Fixes, in order of preference: move the label to a clear band; give the guide a
gap; knock the line out behind the text with `paint-order:stroke` in the panel
colour; move the label to the legend. **If a label has nowhere to sit inside the
drawing, it belongs in the legend** and the artwork keeps its guide unbroken.

### 3. Handlers with no markup (the inverse dead-feature check)

See `components.md#totop`. Run the diff in BOTH directions.

### The two that are only visible on a real phone

- **A fixed element whose height changes cannot be followed with a constant.**
  The mobile menu was pinned at `nav-h + util-h`; once the header goes solid the
  utility strip collapses and the nav grows, so the menu opened 26px below the
  header over a gap. Publish the measured height as `--hdr-h` and update it on
  **`transitionend`**, not a `setTimeout` that races the animation.
- **iOS overscroll paints the BODY background.** With a dark footer and a paper
  body, the rubber-band flashed a light band past the footer and reads as
  "I can scroll way past the end". If both ends of the page are dark, set
  `body{background:var(--ink)}` and move the paper onto `main`.

### Preview server

Any build with video: preview on `scripts/preview.py`, not `python3 -m http.server`,
or scrubbing is impossible and looks like a broken player.

### iOS inflates iframes (the one a desktop emulator can never catch)

iOS Safari sizes an iframe to its CONTENT, ignoring width, height and CSS. A
Google Maps embed inflated one page's `scrollHeight` by over a thousand pixels
and the page scrolled far past the footer into black. Chrome's engine does not do
this at any width, so the emulator measured `0` extra height and reported clean
while the phone was visibly broken.

```css
.embed{position:relative;aspect-ratio:4/3;overflow:hidden}
.embed iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
```
plus `scrolling="no"` on the iframe.

**Diagnostic order:** measure `scrollHeight - footerBottom`. If desktop says 0 and
the phone disagrees, look for an iframe before anything else.

**Do NOT reach for `overscroll-behavior:none`.** It was used here to suppress this
symptom and it disables pull-to-refresh, which users expect. It also masked the
real bug for another round. If overscroll looks wrong, the answer is usually that
the body background does not match the band at that end of the page. And do not chamfer
the bottom corners of an embed wrapper: `clip-path` clips the hit region, and the
embed's own controls live down there.

### Case study: four rounds on "I can scroll past the footer"

Kept because the CSS lesson is small and the method lesson is large.

| Round | Measured | Shipped | Cause? |
|---|---|---|---|
| 1 | 60px overrun | action-bar reserve moved from `body` to `.ft` | no, but a real fix |
| 2 | `scrollPastFooter: 0` at 500px | body background to ink | no, but a real fix |
| 3 | still 0 | `overscroll-behavior-y:none` | **no. suppressed it and broke pull-to-refresh** |
| 4 | screenshot filename named the page | iframe out of flow | **yes** |

The cause was iOS resizing one Google Maps iframe to its content height, on one
page. Everything before round 4 was global CSS applied to a per-page bug.

**Run this order instead:**

1. `scrollHeight - footerBottom` on the reported device class.
2. If desktop reads 0 and the phone disagrees, **stop reading CSS.** Go looking for
   an element the page does not lay out itself: iframe, video, embed, canvas.
3. **Ask which page.** One page means a per-page cause. Diffing the pages is faster
   than diffing the stylesheet.
4. Two failed fixes in a row means the model is wrong. Re-derive, do not patch again.
5. Never ship a suppressor (`overscroll-behavior`, `overflow:hidden`, a fixed
   height) to make a symptom go away. It buys one round and costs you the bug.

---

## The gates themselves must be re-verified (2026-08-01, four were lying at once)

A checker you trust and never re-test becomes the thing hiding the bug. All four
of these reported clean, or crashed, while a real defect sat behind them.

| Gate | How it lied | What it was hiding |
|---|---|---|
| `verify-og.py` | crashed on a valid **progressive** JPEG: its parser mishandled standalone markers (SOI/EOI/RST carry no length field), desynced, read past EOF | **9 pages declaring og:image 1100x825 while serving 567x756, 756x756, 899x437** |
| `audit-seo.py` | counted `&amp;` as five characters | flagged a compliant 60-char title as 64; a third-party SEO tool made the identical mistake an hour later |
| `make-dist.py` | published a `qa/` folder and reported **"0 withheld"** (jpg is on the keep-list) | a 7,746px full-page screenshot shipped into `dist` |
| my SVG collision audit | ran on **one page**, excluded `<path>`, and excluded any halo'd label from *every* shape check | **27** collisions on the other pages, plus a caption sitting on a palm trunk |

**Rules that fall out of it**

- **Measure what RENDERS.** `html.unescape()` before any length check on a title
  or description. Entities are one character on screen.
- **Run every page-level check over EVERY page**, and print the page count so a
  scope gap is visible in the output.
- **Check text against `path` too**, not just line/rect/circle. Exclude a
  `paint-order` label only from its OWN marker, never from all shapes.
- **`str.replace()` that does not match fails SILENTLY.** `assert old in s` on
  every scripted edit, or the script prints `ok` while changing nothing.
- **`fetch()` in an audit loop serves cached pages.** Pass `{cache:'no-store'}`.
- **A directory allowlist only protects directories someone thought of.**

## Fleet-level checks a per-site gate cannot see

`python3 ~/.claude/skills/site-forge/scripts/audit-fleet.py` (feed it hostnames on
stdin). It found, across 25 live sites, what no single-site run ever had:

- **8 sites publishing `MEDIA-PROMPTS.md`**, which names the owner, states the
  photos were taken from his Yelp listing, and admits the hero scrim exists
  "to hide softness". Commercially damaging on prospect-facing demos.
- **13 sites with no JSON-LD at all**, 9 with no `og:image`, 6 missing security
  headers, 16 with titles over the SERP cut.
- **2 sites on a hand-bumped `?v=<int>`**, which never busts on edit.
- **2 sites whose internal links did not match their own canonical**, caused by
  Netlify Pretty URLs rewriting `href="/x.html"` to `href='/x'` on serve.

**After ANY deploy: curl `/` and assert 200.** A dist built from the project root
of a site whose HTML lives in `site/` nested `index.html` and took the homepage
down.

<a id="tooling-lies"></a>
## Our own audit scripts gave two confident false readings. Both now fixed.

2026-08-05, both inside one hour, both would have driven fleet-wide work off
fabricated findings. A green or red result is only worth what its target
selection is worth.

**`verify-og.py` audited a different website entirely.** It read the sitemap and
followed the absolute URLs inside it. The site under audit shipped a
placeholder domain, so every URL pointed at `www.example.com` and the script
dutifully fetched that, then reported *all 16 social tags missing on all 10
pages* with no indication anything was wrong. Fixed: paths come from the
sitemap, the **host always comes from the argument**, and a foreign host in the
sitemap now prints a warning (it is also a real defect worth reporting, since
those URLs are what search engines index).

**`audit-seo.py` audited leftover files.** It globbed `*.html` from the current
working directory. Run from `/tmp`, it found unrelated HTML from earlier tasks
and produced a detailed, plausible, entirely irrelevant report, including
policy violations attributed to the wrong site. Fixed: it accepts a directory
argument, exits if there is nothing to read, and **prints the filenames it is
about to audit** before any findings.

**The general rule this earns:** an audit tool must state its target in its own
output. Anything that infers the target silently will eventually infer wrong,
and the failure mode is not an error, it is a confident wrong answer that
survives review because the format looks authoritative.

Before trusting any sweep, read the first two lines: which host, which files.

---

## Load, fonts and the reveal (added 2026-08-05, all measured on live sites)

Run the gate; it exits 1 on any HIGH:

```bash
python3 ~/.claude/skills/site-forge/scripts/audit-fontload.py <site-dir>
```

Manual checks it cannot make:

- [ ] **Curtain lifts on first-screen readiness, not `window.load`.** `window.load`
      waits for every below-fold image and does not reliably wait for fonts.
      Measured on the portfolio build: 17,323ms on Slow 4G, so the failsafe always won and
      revealed a page whose typeface had not arrived.
- [ ] **The gate never waits on a `loading="lazy"` image.** Nothing scrolls while
      the curtain is up, so an above-fold lazy image is never fetched and the
      gate deadlocks. This stranded a junk-removal client-junk completely.
- [ ] **The gate has its own deadline** as well as the caller's failsafe.
- [ ] **`html{scrollbar-gutter:stable}`.** Without it the viewport widens while
      scrolling is locked and every line re-wraps 15px when the curtain lifts.
- [ ] **The progress bar counts something real.** No `Math.random()`, and no
      counting `document.images` (they are lazy and never complete in time).
- [ ] **`<noscript>` fallback hides the curtain.** With JS off it never lifts.
      Never a `0s`-duration CSS animation: that applies its end state instantly.
- [ ] **Below-fold images warmed at idle AFTER the reveal**, flipping
      `loading` to `eager` (that is what starts the fetch), skipped under 900px.
- [ ] **Every `<img>` has width+height**, derived from the file, never a constant.
- [ ] **Metric-matched `'<Family> Fallback'` faces exist AND are in the stacks**,
      including inline SVG `font-family=` and the `font:` shorthand in `style=`.
- [ ] **`line-height:1` on display type needs a descender reserve**
      (`padding-bottom` in em), or an italic `y` collides with whatever follows.
- [ ] **Compile every JS file with node after any scripted edit.** A regex that
      consumes too little of a call orphans `});` and breaks the file silently.

Detail and the measured tables: `references/performance.md`.


## Pre-deploy, added 2026-08-07 (a land-clearing client)

Every item below is a defect that shipped on a build that had already passed all
the other gates.

- [ ] **Every photo header solved, not just the hero.** `scripts/verify-scrims.py`, on a
      site with scrimmed hero images and `assets/img/index.json` (it exits 0 with a scope
      message without one; its scrim layers are gutter-demo's, so copy the site's own gradient
      stops in first). 6 of 7 inner headers failed at up to 2.40:1 while the hero was clean.
- [ ] **Band tone alternates and dividers match their neighbour.** `scripts/audit-bands.py`.
      11 real faults, invisible to any per-seam check.
- [ ] **No heading-level skips.** Footer columns as `<h4>` skipped h2→h4 on **10 of 12
      pages**. They are top-level groupings in the `<footer>` landmark, so `<h2>`.
      `assert not any(h[i+1]-h[i] > 1)` per page.
- [ ] **Buttons in dark bands are not yellow-on-yellow.** `.dark a{color}` is (0,1,1)
      and beats `.btn{color}` at (0,1,0). Scope it: `.dark a:not(.btn)`.
- [ ] **Every icon that can land in a button is size-constrained.** An inline SVG with
      no intrinsic size inside a flex button expands to fill it — a submit arrow
      rendered at ~300px. `.btn svg,.phpill svg,.rail-btn svg,.filelabel svg{width:16px;height:16px;flex:none}`
- [ ] **Run the impeccable detector AFTER the fixes, not only before.** It caught a
      side-tab border I had added minutes earlier while fixing something else, plus
      three layout-thrashing transitions every other gate passed.
- [ ] **File inputs are size-capped and checked client-side.** An unconstrained upload
      fails at the host with no message and reads as "the form is broken".
- [ ] **Netlify: verify the form is actually detected** (`netlify api listSiteForms`),
      not just that the markup is right. Detection is OFF by default, will not flip via
      the API, and forms are parsed at DEPLOY time so it needs a redeploy after enabling.

## Post-build output gate (added 2026-08-08, all six shipped at least once)

Run `python3 ~/.claude/skills/site-forge/scripts/audit-output.py .` before every
deploy. It catches the class of defect that is invisible in source review because
it only appears in a rendered tab, a social preview or a returning visitor's cache:

- [ ] **No double-escaped entities.** A title holding `&amp;` gets escaped again
      and ships `&amp;amp;`, rendering literally as "Materials &amp; Colors".
      15 shipped across 5 pages once.
- [ ] **No empty or unreplaced cache buster.** `?v=` with nothing after it never
      changes, so a returning visitor keeps a stale script forever. Caused by a
      helper taking a `cssv` argument the caller never passed.
- [ ] **US spelling for a US business**, and match the client's own spelling
      wherever they have published one. 96 "colour" and 42 "aluminium" shipped
      for the metro company whose own yard sign says COLORS and Aluminum. It also
      breaks the 404 matcher: `/colors` cannot match a page slugged `/colours`.
- [ ] **No competitor digs, no self-congratulation.**
- [ ] **No spelled-out numbers** in headings. "Nine hundred and eighty-six
      reviews" is one of the clearest AI tells there is.
- [ ] **Count-up stats carry the real value in the MARKUP**, and a YEAR is never
      thousands-grouped (`2007` must not render `2,007`).

## Gates themselves (the meta-check)

- [ ] Every gate **prints what it found before it prints a verdict**, and fails
      loudly when the count is zero but the subject exists. `audit-bands.py`
      matched ZERO dividers on fifteen pages and printed "0 issues" fifteen times.
- [ ] Every gate **derives the site's vocabulary and palette from the site**.
      Hardcoding one project's class names produced 29 false findings on a
      correct build; an absolute luminance cutoff then called `#F7F5F2` a tint on
      a site where it is the paper, inventing 16 more.
- [ ] **Fleet-test a new or changed gate across 8+ builds and read every finding
      before codifying it.** Read the findings, not the counts.

## Mobile (the checks a desktop emulator cannot make)

- [ ] Use `emulate` with `viewport:"390x844x3,mobile,touch"` for a TRUE phone
      viewport. `resize_page` is floored at ~500px by the OS window minimum and
      will hide real bugs.
- [ ] **No bare `vh` on anything sized against the viewport.** iOS (Safari AND
      Chrome, both WebKit) reports `vh` against the viewport with the browser
      chrome HIDDEN, so a `48vh` header measured 380px in the emulator and ate
      60% of a real phone. Use `dvh`, and on phones drop the viewport-height
      floor entirely on a band that already sits under a fixed header.
- [ ] Assert real page content is visible on the first screen of every inner page.

---

## When the checker is the thing that is wrong (added 2026-08-08)

Another entry for the tooling-lies file, from a competitor audit rather than one of our
own builds.

**A naive tag stripper is not a text extractor, and its errors present as findings.**
`re.sub(r'<[^>]+>', ' ', html)` fails two ways:

1. **It leaves HTML comment BODIES in the output**, where they read as page copy. A
   competitor's dev note (`WIN $100 WEBSITE AUDIT`, `SIDE CONTACT BUTTONS ABOVE`) was
   reported as visible text on **all 153 of their pages** and had to be retracted after a
   browser check showed it was inside `<!-- -->`. Strip `<!--.*?-->` **first**, before
   anything else.
2. It cannot survive an attribute value containing `>`.

**The tell that it is your extractor and not their build:** a finding that would mean the
target shipped something absurd on *every single page*. Real defects cluster; extractor
bugs are perfectly uniform. Before reporting anything of that shape, confirm it against
the rendered DOM.

In this case the pollution turned out to be ~13 words/page and did not move the underlying
duplication conclusion — but that was luck, not process. **Verify first, then report the
number, then say whether the correction mattered.**

**Corollary for any duplication metric:** subtract the chrome before you believe it. Drop
every sentence appearing on >40% of pages, report **unique body words per page**, and only
then compute pairwise overlap. A raw "85% of page-pairs are >55% identical" is
uninterpretable; "median 104 unique words per page, and the 36 city pages overlap 94.6%"
is a finding.

---

## The rendered gate: what markup gates are structurally blind to (added 2026-08-08)

`audit-seo.py`, `check-crops.py` and `colour-system.py` read files (the last two only work on
the portfolio build's markup: SKILL.md Phase 7). Four craft-floor
rules need **layout**, so no amount of regex will ever check them. An audit on 2026-08-08
found all four ungated:

| Rule we had written down | Gate we had |
|---|---|
| 44px standalone tap targets | **none** — the string `tap` in `audit-seo.py` was a substring of "staple" |
| lazy below the fold | **none** |
| images sized to their box | **none** |
| page weight / oversized single assets | **none** |

**Gate:** `scripts/audit-rendered.js`. Paste the function body into chrome-devtools
`evaluate_script` after:

```
new_page <url>
emulate         viewport: "390x844x3,mobile,touch"    # required; resize_page floors at ~500px
navigate_page   type=reload  ignoreCache=true         # cold, or the weight numbers are fiction
evaluate_script <function body>
```

Then run it again **warm**. Cold-vs-warm is a diagnosis, not a repetition: still slow at
near-zero transfer means the cost is execution, not payload.

Checks: tap targets · image oversizing (intrinsic px vs CSS box at this DPR) ·
eager-below-fold · page weight + breakdown by initiator type + biggest assets ·
horizontal overflow · `scrollbar-gutter` · **rendered** canonical and `og:url`
self-reference (the SPA trap) · h1 count · skipped heading levels.

### Two things it got right only after being tuned

Per the never-act-on-a-gate's-first-output rule, it was run against a live client site
before being written down, and the first run was wrong in both directions.

**It cried wolf.** 2 of its 7 tap-target hits were the **`opacity:0` native `<select>` and
file `<input>` that our own standard requires** under a themed control. Those are proxies,
not tap targets. Excluding them left 5 genuine violations.

**Then the fix nearly made it blind.** Excluding everything at `opacity:0` would silently
swallow every `.rv{opacity:0}` scroll-reveal block, and a gate measuring a third of a page
reads exactly like a pass. Two safeguards:

1. **Name the ancestor doing the hiding.** `self` vs `UL.menu` vs `.rv` is what makes an
   exclusion auditable. On the real run it separated a themed-select proxy from a closed
   mobile submenu from genuine blindness, in one output.
2. **Return `BLIND` when >15% of controls are hidden**, so a partial measurement can never
   present as a clean one.

Walk effective opacity **up the ancestors** — the wrapper is usually what hides a control,
not the element itself.

### The finding that justified the whole exercise

First live run, on a **paying client's** homepage, cold at 390x844:

- 5 hero rotator dots (`.sdots button`) at **16x30** against a 44px floor
- `promo.mp4` at **3,259KB — 71% of a 4,598KB page**, on a phone
- no `scrollbar-gutter: stable`

None of it visible to any gate we had.

---

## Gates added 2026-08-08 (all caught something real on a live site)

Run these in addition to `audit-seo.py`, `audit-output.py` and `audit-rendered.js`
(plus `check-crops.py` and `colour-system.py` on the portfolio build, the one site whose markup they read).

**Build-time asserts (put them in the generator, not in a separate script):**

| Assert | What it caught |
|---|---|
| every icon `<svg>` has `.ico` + `width`/`height` attrs | a 130px chevron on the 404, a 60px one on reviews |
| no divider on a light-to-light seam | 15 shipped, read as rendering faults |
| banned-copy phrase list (16 entries) | "Why the list is short", "worth reading twice" |
| a customer name only inside a quotation | a section eulogising a named reviewer |
| every map pin slug has a photo on disk | a silent 404 on the panel image |
| OG headline band contains real ink | every card rendering as tofu boxes |
| SVG label boxes vs **pins**, paths and viewBox edge | names printed across dots |

**Browser gates (run against the LIVE host, cold cache):**

- tap targets ≥44px at a real 390x844 viewport, **printing the count inspected**
- contrast sweep over every text node, per page, against the real cascade
- every centred block: box centred, not just text
- every interactive control clicked, asserting a state change

**A gate must never be hosted in a hidden container.** Injecting pages into a div
styled `visibility:hidden` makes every child inherit it, so a tap-target sweep
skipped all 462 controls and printed **"0 failures"**. Use `left:-20000px`, print
the count, and return **BLIND** rather than OK when the count is implausibly low.

**Deploy checks (live host, never the deploy log):**
- all routes 200, `/no-such-page` → 404
- 7/7 security headers on the live response
- `verify-og.py <host>` PASS
- leak check: `research/BRIEF.md`, `build/*.py`, `*.md` → 404
- Netlify Forms registered (`listSiteForms`) after the deploy that follows
  setting `ignore_html_forms:false` — it applies at deploy time, not on save

---

## The asset-existence gate (added 2026-08-11, after a live 404)

Every gate in that build read **markup**. None read the **filesystem**. So a hardcoded
`poster="...-1400.jpg"` — a size the image pipeline never generated — passed every check
and shipped, and the only thing that found it was the deployed page's console.

```python
def check_assets_exist(pages):
    """Every local src/href/poster/srcset entry must resolve to a real file."""
    seen, missing = set(), []
    for f in pages:
        h = open(f).read()
        urls = set(re.findall(r'(?:src|href|poster)="(/[^"]+)"', h))
        urls |= {u.strip().split()[0] for u in
                 " ".join(re.findall(r'srcset="([^"]+)"', h)).split(",") if u.strip()}
        for u in sorted(urls):
            base = os.path.basename(u.split("?")[0])
            if u.startswith("//") or "." not in base:
                continue                                  # extensionless route, not an asset
            path = u.split("?")[0].split("#")[0]           # cache-buster is not part of the path
            seen.add(path)
            if not os.path.exists("." + path):
                missing.append((f, u))
    print(f"  assets: {len(seen)} referenced file(s) checked, {len(missing)} missing")
    return len(missing)
```

**It will cry wolf on its first run** — mine flagged every `site.css?v=...` until I stripped
the query string. That is the normal life-cycle of a new gate; fix it before trusting it.

### Related pipeline traps found the same day

- **A source between two ladder steps tops out at the lower one.** A 1280px still with a
  400/800/1400/2000 ladder built only 400 and 800, then got upscaled to 1425 on screen.
  Emit one extra variant at the native width, **but only when the source is below the
  ladder max** — otherwise every 2600px stock photo starts emitting a 2600 variant and the
  payload balloons.
- **`images.py` rewrites the index from scratch and wipes `ogcards.py`'s entries.** Run
  images, then ogcards. Any "delete files not in the index" cleanup must run after both, or
  it deletes all the social cards (mine did).
- **Never edit a generated file.** `_headers` is emitted by the build; editing the output
  is silently reverted on the next run. Change the generator.

---

## Local SEO: what you may add, and what you must not invent

Adding schema is easy and the honesty line matters more than the coverage. On a real
business you can usually add, truthfully:

- `geo` — the town's coordinates (**not** a yard you cannot source; if the only addresses on
  file are residential, publish the town, and say so in a comment)
- `logo` — their real artwork
- `areaServed` — enumerate the actual counties **the site already names**, plus the state as
  an umbrella. Eight entries beat one.
- `hasOfferCatalog` — the real service list with their real URLs

You must **not** invent:

- `openingHoursSpecification` — unless the client told you their hours
- `aggregateRating` — never, and especially never when no reviews exist anywhere
- `founder` — a specific claim; "the two names on the business card" is not a source

Anything you cannot source goes on the client-ask list, not into the JSON-LD.

## Security headers: the current set

The set and its count live in one place: `seo-security-audit.md#security-headers` (eight on
the newest builds, Oct 2026; the junk-removal client's nine added `X-Permitted-Cross-Domain-Policies: none`).
**Do not add COEP** if the page carries a Google Maps embed; it breaks the iframe.


## Ship a RENDERED audit, not just static gates

*Added 2026-08-11 after the concrete-scanning client passed every static gate with four defects live.*

A markup-level gate cannot see what a visitor sees. On a build where the SEO, output,
crop, asset, link, alt, form, canonical, tone and heading gates were ALL green:

- the stats band rendered brand lime at **1.15:1** and its labels at **2.05:1**, because
  the band set a background and the classes kept their dark-ground colours
- the logo was **invisible on every dark surface** (their wordmark is black), including
  the header, footer, preloader and all 9 social cards
- the **sticky call bar was hidden on every phone**, because an equally specific
  `.ctabar{display:none}` sat AFTER the media query that turned it on
- **every video scene after the first clipped to nothing**, because `useCurrentFrame()`
  inside a `<Sequence>` is already relative and the absolute offset drove it negative

None of those is visible in the source. Build `qa/audit.html`: load every page in a
same-origin iframe at desktop width and assert, per page:

| check | how, and the trap |
|---|---|
| contrast | computed colour vs the real composited ancestor background. Only elements with their OWN text node, or a wrapper gets judged on its child's colour |
| body size | 16px floor, exempting label registers (`.eyebrow`, `.crumb`, `.mono`, breadcrumbs) by class, not by guessing |
| tap targets | 44px on standalone controls. Skip `.vh` honeypots, and skip links genuinely inline in a sentence |
| wrapping | count real line boxes with `Range.getClientRects()`. Measuring an inline-flex button's own height measures `min-height` and flags every button |
| overflow | `scrollWidth - clientWidth` on the documentElement |
| dead controls | click the FAQ, the rail, every toggle, and assert a state change |

Seventeen pages audited in one browser call. It found real defects on its first run and
kept finding them after each fix, which is what a working gate looks like.

**And verify the gate itself with a known-bad probe.** A scripted em-dash cleanup once
rewrote the em-dash INSIDE the ban pattern, turning `r"—|–"` into `r": |-"`, after which
the gate matched every file it was meant to protect. Store forbidden characters as
escapes (`\u2014`), and after touching any gate feed it one input that must fail and one
that must pass.

## Legacy URLs: a rebuild inherits its predecessor's address book {#legacy-urls}

If the site you are building replaces one that was live at the same domain, **every URL
the old site served is a promise the new one has to keep.** Google has them indexed,
customers have them bookmarked, directories link to them. A rebuild that ignores them
converts eleven years of indexing into 404s on deploy day. A#1 Seamless Gutters did exactly
this to themselves on 2026-08-08: five URLs live since 2015, all dead, no redirects.

**The list exists in exactly one place: the Wayback CDX index.** No crawl of the live site
can produce it, because the evidence is in what the domain *used* to serve.

```bash
python3 ~/.claude/skills/site-prospector/scripts/audit-legacy-urls.py <old-domain> --live <staging-host>
# exit 0 clean, 1 findings, 2 couldn't check (no archive answer): treat 2 as a fail
```

Each archived path comes back redirected / reachable-but-unmapped / DEAD. It returns
**BLIND** rather than clean when Wayback rate-limits, which it does freely (429 and 503) —
a throttled lookup otherwise reads exactly like a pass.

**Write the map with `301!`, not `301`.** Netlify processes `_redirects` *after* static
files. `make-dist` ships flat `products.html`, so `/products.html /products 301` is silently
shadowed and the old URL keeps serving 200. Not broken, but a canonical is a hint where a
301 is a directive, and it leaves the outcome to a platform default that can change.

```
/index.html          /              301!    # a real file shares the name -> force it
/products.html       /products      301!
/colors.html         /materials     301     # no same-named file -> plain 301 is fine
/awards.html         /about         301
```

**Point each old URL at the page that actually took over its content**, never all of them
at `/`. A colour chart belongs on the materials page; an awards page belongs wherever the
awards are now stated. A blanket redirect to the homepage is treated as a soft 404.

**Verify after deploy, not before** — redirect rules cannot be exercised without the platform:

```bash
for p in /index.html /products.html /colors.html; do
  curl -sSI "https://$HOST$p" | head -1
done
```

## First paint is not load: the unstyled header

Merged into [#critical-css](#critical-css) above, which is the one home for the first-paint
bug, its fix (`fix-critical-css.py` as the last build step) and how to verify it.

## The per-site gate file: what earned its place on the truck client (2026-08-18)

A fleet script cannot know one site's vocabulary, and a fleet script is not where a site's own
invariants belong. `src/qa.py` in each project, run after the build, exit non-zero on failure.
Every check below exists because that exact defect shipped. **Each one prints what it inspected
BEFORE its verdict**: a gate that cannot see its subject reads exactly like a gate that passed.

| Check | What it catches |
|---|---|
| review floor | the shown `50+` must be `<=` the exact verified count, and the exact figure must not appear in copy |
| link shapes | `?q=place_id:`, `/maps/place/<name>/@lat,lng`, `/maps/search/`: Maps returns 200 for all of them |
| brand marks | official colours present, exactly one of each, and **`fill`/`d` not swapped** |
| map | every pin ray-cast against water, 10 pins / 10 hit discs / 10 slots / 10 buttons |
| assets | every local `src`/`href`/`poster`/`srcset` resolves **on disk** |
| **css assets** | every `url()` in every shipped stylesheet resolves, **relative to that stylesheet** |
| csp | inline executable scripts checked against the `script-src` hash list |
| copy | clause-final contractions, US spelling |
| **voice** | speaks as the business: no "not X it's Y", no page-talk, no named customers |
| **type** | `--t-xs >= 14px` (the floor; this the metro gate tested 13.5px), `letter-spacing <= .12em`, no text colours outside the palette |
| privacy | do-not-publish addresses, tracker passwords, personal gmail |
| seo | one h1, unique title, meta description |

**Probe every gate with a deliberately broken input and confirm it FIRES.** All of these were, and
two behaved unexpectedly in ways worth knowing:

- The **review floor** fails at *build* time, not gate time: the assertion lives beside the
  constant in `chrome.py`, so a bad floor cannot even produce a page. Better than a gate.
- The **pin-in-water** probe failed to fire on the first attempt because `sed` did not match
  (seven spaces, not six), and then failed *again* after restore because of a stale `.pyc`.
  **`rm -rf src/__pycache__` after restoring any probed source file.**
- The **type gate** fired on its very first real run, catching a `.2em` on the preloader
  sub-label that had survived a full manual read of the stylesheet.

**Scope voice checks to our own words.** Customer quotes are verbatim: strip `&ldquo;…&rdquo;`
before matching, or the gate will demand you rewrite a review. Same for the legal disclaimer,
which says "on this page" on purpose.

## Two findings that were the gate's fault, not the site's

Both cost real time, and both are the documented "a new gate's first run cries wolf" pattern.

- **`audit-local-seo.py` reported HIGH "no fixed/sticky element containing a tel: link"** on a
  site whose call bar is `position:fixed`, 390x61, with a **60px** tel: tap target. The gate
  looks for class names it knows; this site calls it `.actbar`. **Measure before believing a
  fleet gate about one site.**
- **`prune-dist.py` REFUSED to run** ("would empty assets/fonts") and that refusal was read as a
  false alarm. It was a **true signal**: nothing referenced those fonts because every page linked
  the Google CDN instead. A safety refusal is evidence about the site, not noise.

## Three sweeps added 2026-09-14 (the tour-company build review rounds)

1. **Dead targets.** `python3 <skill>/scripts/audit-dead-targets.py <root>` after every build.
   Every `href`/`src`/`poster`/`srcset` must resolve under Netlify's static rules. Run `--probe`
   (built-in broken fixture) before trusting a clean run.
2. **Cross-size iframe sweep.** From one page on the local server, append a same-origin iframe
   per page at each width (320, 360, 390, 414, 768, 1024, 1440, 1920), wait for load, force
   `loading=lazy` eager, report `scrollWidth - clientWidth`, boxes past the right edge,
   interactive elements under 43px, text under 14px. Three evaluates cover ten pages at eight
   widths. It is the only thing in this file that has found a 320px overflow.
3. **Crop sheets at two widths.** Inventory every `object-fit:cover` image (box, natural size,
   `object-position`) at 1440 and 390 through the same iframes, then draw each crop with PIL
   from the largest rendition onto one labelled sheet per width. Read the sheet;
   `check-crops.py` measures nothing about subjects. Fix by moving a photo to a slot that fits
   its aspect first, focus points second.

Two rules the rounds re-proved: **"fits one screen" is measured against `innerHeight` at
`emulate 1440x815`** (the owner's laptop), band by band; and **a label inherited from any prior
build is verified against the picture** before it ships as alt text.

**When the site refuses frames** (`X-Frame-Options: DENY`, as permtracker sends even from `pnpm dev`), the
iframe sweep returns null documents. Run the same measurements in one headless browser instead
(field-lessons.md #393): only the page's own scroll width is a verdict, the off-screen menu drawer and
links clipped in truncated rows are not, and hiding each section of `<main>` in turn names the culprit.

## When the iframe width sweep returns null documents (2026-09-16)

A site that ships frame-denying headers (`X-Frame-Options`, `frame-ancestors`) blocks
its own same-origin iframe sweep: every `contentDocument` is null. The fallback is the
chrome-devtools MCP: `emulate` with `390x844x3,mobile,touch`, `768x1024x2,mobile,touch`
and `1440x900x1` (plus `colorScheme` for dark), then one `evaluate_script` per width that
reports `scrollWidth > clientWidth`, elements past the right edge outside any
`overflow-x: auto` ancestor, interactive targets under 43px (inline links excepted), text
under 14px, and SVG label heights. Two calls per width; a screenshot only where the
numbers say to look. Save screenshots under `node_modules/.cache/qa/`, the one place the
MCP will write that a build does not wipe. Full entry: field-lessons #327.

## Film the load before shipping (2026-09-30)

"It loads, flashes, then loads again" is invisible to every static gate and to a single
screenshot. Before shipping any change to loading states, skeletons, a curtain, page
transitions or entrance motion, film a hard load and a link click on desktop and a phone
with `scripts/film-load.mjs` and look at `scripts/film-sheet.py`'s contact sheet: the number
of distinct pictures is the answer (blank, skeleton or curtain, content). More than that, or a
skeleton after real text, is the defect. Measure a placeholder against the loaded element's
real `getBoundingClientRect` before shipping it; guessed skeleton sizes were off by 28 to 60px
on four of five widgets. Rules and method: `references/load-transitions.md`.

## Six checks a client site build earned (2026-10-20)

Detail and evidence in `field-lessons.md` #448 to #456.
- [ ] **Look at every social card** as one contact sheet at full size. A 200 and the right dimensions passed nine blank
  cards (a token parser read the navy band's overrides). Same for icons and the manifest colours.
- [ ] **Read which rules `--probe` failed**, not how many: on a strict-CSP site (no `<style>`) the old probe never tested
  the infinite-animation or tinted-shadow rules.
- [ ] **Older browsers:** every `svh` has a `vh` twin before it (custom properties use vh); `requestSubmit` and
  `showModal` are guarded; the bundle targets es2020.
- [ ] **Scroll scenes on a phone:** an unpinned scene runs over the element's whole trip up the screen; check at a real
  phone's height, ideally on the phone.
- [ ] **A scroll hero with a closing beat** keeps the header, reading bar and back-to-top out of the way until it leaves.
- [ ] **Plain copy:** script-find sentences over 28 words or with 3+ commas (skip citations) and split them; define each
  term where it first appears; the product's name and what it does lead the home page.

- [ ] **Everything that moves on its own has the pause switch** (header on desktop, menu on phones), loops a script
  starts included; `axe-site.mjs` clean; `node --check` on the built bundle in the build. (the seafood build, Nov 2 2026)
- [ ] **One list for numbers that repeat** (prices, grades): one build constant feeds the table, the copy, `llms.txt`
  and the script (a JSON data block); five hand-typed copies had drifted apart.
- [ ] **An interactive figure carries no instruction text**: it loops, responds, or both (Adam, Nov 2 2026).
