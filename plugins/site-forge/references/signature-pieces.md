# Signature pieces: the seafood build, as worked recipes

Codified 2026-09-23. These are **worked examples of `world-kit.md`**, not a component kit.
Each recipe says what the piece is for, how it works, what broke, and how to re-skin it
for a different client's world. Full, tested source for every piece:
`~/money/seafood-demo/src/` (`template.html`, `styles.css`, `app.js`); the function
named in each heading is the one to read in `app.js`.

## Contents
1. Trap tags: labels and controls with a punched hole
2. The rope rail: scroll progress and section nav in one (`railInit`, `placeBuoys`, `onScroll`)
3. A date-aware timeline (`seasonInit`, `seasonCalc`)
4. A weight-true diagram plus a calculator that fills a text (`trayInit`, `renderTray`, `updateGuide`)
5. The pinned sideways strip (`haulInit`)
6. The sticky photo story (`storyInit`)
7. The live text-message bubble and the order form (`formInit`)
8. The drive-time map from real county lines (`mapInit`, `build/geo.py`)
9. Live tides from NOAA (`tidesInit`)
10. Open now, in the business's time zone (`nowET`, `updateStatus`)
11. The review loop (`carInit`, `build/build.py reviews_html`)
12. The "did you mean" 404 (`lostCheck`)
13. The hero: an arched clip with the logo loose
14. The one-file packer (`build/build.py`)
15. The sticky phone story: one phone, many screens (the agency site `src/app.js` story block)
16. "See it with your business name": one field fills every example on every page
17. The tick-box receipt: pick a plan, watch the total add up
18. A day track drawn to scale, positioned without inline styles
19. A once-per-session curtain with no flash, under a strict CSP
20. The fan deck: real pictures stacked like prints that fan out on scroll (a client site; a drop-in kit)

---

## 1. Trap tags: labels and controls with a punched hole

A label drawn as the plastic tag fishermen stamp and hang on traps. Used for eyebrows,
grade buttons and tabs. The hole shows the band's own background, so it reads as a hole.

```css
.tag{position:relative;padding:.5em .78em .5em 1.72em;border-radius:4px;
  font:700 .875rem/1.05 var(--f-body);letter-spacing:.06em;text-transform:uppercase}
.tag::before{content:"";position:absolute;left:.62em;top:50%;width:.52em;height:.52em;
  border-radius:50%;transform:translateY(-50%);background:var(--surface);
  box-shadow:inset 0 1px 1px rgba(0,0,0,.28)}
@keyframes swing{0%{transform:rotate(0)}30%{transform:rotate(-4deg)}60%{transform:rotate(2deg)}100%{transform:rotate(0)}}
@media (hover:hover) and (prefers-reduced-motion:no-preference){.grade:hover{animation:swing .7s var(--ease) 1}}
.grade{transform-origin:14px 50%}   /* swing from the hole, like a hanging tag */
```
- Every band must declare `--surface`, or the hole paints the wrong color.
- **Gotcha:** a rule like `.film-head p{color:...}` beats `.tag` on a `<p class="tag">`
  (0,1,1 over 0,1,0) and turned one tag's text invisible. Give section paragraphs their own
  class; never style bare `p` inside a header that can hold a tag.
- Re-skin: whatever the trade labels things with (nursery tags, load tickets, paint chips).

## 2. The rope rail: scroll progress and section nav in one

A vertical rope in the left gutter (shown at 1360px and up). Its twisted fill grows with
page progress; a buoy sits at each section's REAL position in the document and links to
it; the current section's buoy swells; hovering a buoy slides out its trap-tag label.

- Buoy position = `sectionTop / (scrollHeight - innerHeight)`, recomputed on resize and on
  `load` (a pinned section changes the document height).
- Rope texture: `repeating-linear-gradient(-58deg, rope 0 3px, rope-dark 3px 6px)`.
- **It steps aside** (opacity 0) whenever a full-bleed band crosses mid-screen: the pinned
  strip, the photo band, the review loop. Adam noticed and liked this specifically.
- Phones get a thin progress bar under the header instead (`.prog`).
- Re-skin: a stripe, a route line, stacked courses; markers from the same world.

## 3. A date-aware timeline

The season as a rope with buoys at its milestones and a boat parked at TODAY.
- Nodes are **equally spaced** (a sequence, not a scale); the boat is interpolated between
  the two milestones around today, so the spacing stays legible and the position stays true.
- Dates are computed in the business's time zone from `Intl.DateTimeFormat(...).formatToParts`,
  compared as whole-day numbers (`Date.UTC(y,m-1,d)/864e5`). Never `toISOString`, which is
  UTC and is already tomorrow after 8 PM Eastern.
- The "season year" is the year whose closing-day-plus-one most recently passed, so the
  cycle rolls correctly across New Year.
- Labels sit BELOW the rope (above-labels collided with the boat); a "Today" tag rides on
  the boat. Phones show only the selected buoy's label, first and last pinned to the edges.
- The headline line reads the countdown ("22 days until opening day, October 15.").
- Re-skin: mowing season, hurricane season, a school calendar, a tour season.

## 4. A weight-true diagram plus a calculator that fills a text

**The diagram.** Four grade buttons (trap tags). A tray shows ONE POUND as N claws, each
claw's AREA proportional to its weight, so every grade covers the same area: that is the
point the picture makes. Claw = one ellipse body plus a cream knuckle ellipse and a black
tip ellipse, both clipped by a shared `clipPath` in each claw's local coordinates.

```js
var K_RX = 135 / Math.sqrt(8);           // an 8 oz claw has rx 135; rx grows with sqrt(weight)
var oz = 16 / G.per, s = (K_RX * Math.sqrt(oz)) / 100;   // scale of a base rx=100 claw
gsap.to(claw, {x, y, rotation, scale: s, duration: .7, ease: 'back.out(1.4)', delay: i * .035});
```
Positions per grade are hand-placed in a 640x300 box. Give the "1 lb" tag its own strip
above the claws; placed inside the tray it covered a claw on phones.

**The calculator.** People stepper (1 to 40), serving segmented control (starter, dinner,
feast), output in pounds, claws and cost, and a button whose `href` is rebuilt on every
change into the client's own ordering format:

```js
function smsURL(body){ return 'sms:+1XXXXXXXXXX?&body=' + encodeURIComponent(body); }  // ?& works on iOS and Android
smsURL('Name: \nOrder: 4 lb large stone crab claws\nDay of pickup: ');
```
- Label every number's source on the page ("a pound a person is the my state Department of
  Agriculture's guide"; "last season's opening price, Oct 16, 2025 post").
- Re-skin: the trade's own measure (roof squares, yards of mulch, truckloads).

## 5. The pinned sideways strip

The process told as six numbered steps in a horizontal track, pinned while you scroll.
- Desktop only: `matchMedia('(min-width: 960px) and (min-height: 620px)')`, motion allowed.
  Otherwise a native `scroll-snap` strip with swipe (phones got a peek of the next card).
- `ScrollTrigger.create({trigger: sec, start: 'top top', end: () => '+=' + dist(), pin: true,
  scrub: .5, animation: gsap.to(track, {x: () => -dist(), ease: 'none'}), invalidateOnRefresh: true})`
  with `dist = track.scrollWidth - vp.clientWidth + 2 * paddingLeft`.
- Align the track's first card with the page column:
  `padding-inline: max(var(--gut), calc((100% - var(--wrap)) / 2 + var(--gut)))`.
- In pinned mode, size media by viewport height (`clamp(260px, 50vh, 460px)` with
  `aspect-ratio: 4/5`) or the pinned section outgrows a laptop screen.
- `overflow-x: clip` on the viewport (the track overflowed the document by 2,900px).
- Progress: a rope under the strip fills and a boat rides it; prev/next jump the window to
  the step's scroll position in pinned mode, `scrollBy` one card in native mode.
- Clips inside play only when 35% visible.
- Re-skin: any real sequence (build stages, a route's stops, a tour's days).

## 6. The sticky photo story

A timeline column scrolls while a photo frame beside it stays pinned and crossfades to
each entry's picture. Adam: *"the section that scrolls while pic stays and changes."*
- `position: sticky; top: header + 32px; aspect-ratio: 4/5; max-height: 100vh - header - 64px`.
- `IntersectionObserver` with `rootMargin: '-42% 0px -52% 0px'` marks the entry crossing the
  middle band; its knot fills and its photo gets `.on` (opacity .7s). That band is 6% of the screen
  tall, wide enough to survive the toolbar difference that broke a 1px band on iOS Chrome (Oct 7,
  `scroll-effects.md#step-stories`), but check it on a real iPhone; measuring on scroll (recipe 15)
  is the safer default for a new build.
- Every photo has a dated caption. Phones drop the frame and show each photo inline.
- Check the rope line and knot centres actually align after any grid change (they were
  16px apart on the first render).

## 7. The live text-message bubble and the order form

The form composes the client's exact text format (theirs: "Name, Order, Day of Pickup").
Beside it, a message bubble shows what will be sent, updating as the visitor types, with
placeholders in italics until each field is filled, and a reply bubble underneath.
- Fields: name; order (textarea plus quick-add chips that append with a comma); pickup day
  (a `<select>` of the next 12 days with that day's hours, today dropped after closing).
- Submit validates, focuses the first empty field, then sets `location.href = smsURL(...)`.
  Fallbacks: copy to clipboard (Clipboard API, then a hidden textarea plus `execCommand`),
  and `mailto:` with the same body.
- Say plainly that nothing is sent from the page.
- Build the bubble with `createTextNode`, never `innerHTML` (it holds visitor input).

## 8. The drive-time map from real county lines

- Geometry: the national Census cartographic boundary file
  `https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_us_county_500k.zip`, read with
  `pyshp` (installed). It gave a real coastline; the plotly FIPS GeoJSON is the 20m set
  (the rural county was 32 points). Generic script: `scripts/census-map.py`.
- Project with `cos(mid-latitude)`; frame on the towns; neighbouring counties drawn lighter.
- Douglas-Peucker on a CLOSED ring must split at the farthest point first, or the chord from
  a point to itself has zero length and the ring collapses to two points.
- Towns: OSRM public router drive times, no traffic, stated on the map.
- Pins are HTML buttons positioned by percentage (accessible, 44px hit area); label sides
  set by hand around dense clusters (`field-lessons.md` #13).
- SVG text shrinks with the viewBox: county labels use `font-size: calc(14px * var(--k))` (the seafood build
  shipped 13.5px; the floor is 14px)
  with `--k = viewBox width / rendered width`, set by script on resize. Minor county labels
  are hidden on phones.
- Tapping a town draws a curved route (quadratic, control point offset perpendicular) with
  `stroke-dashoffset`, and the panel says "34 minutes by car, 20.7 miles".

## 9. Live tides from NOAA

- Station: the nearest one with a predictions product. **Subordinate stations publish highs
  and lows only.** A request for `interval=30` or `h` returns HTTP 200 with
  `"No Predictions data was found. Please make sure the Datum input is valid."`, which reads
  like a datum problem and is not.
- Fetch `interval=hilo` from yesterday to tomorrow; draw the curve between extremes with
  `h = a + (b - a) * (1 - cos(pi * t)) / 2`, mark the extremes, mark now, and say on the page
  that the curve between NOAA's highs and lows is drawn smooth.
- CORS is `*`. States: spinner in a static skeleton, then chart and the next four
  highs and lows, or an error line with Retry and a link to NOAA's page. 9s timeout.
- Axis labels are HTML under the SVG (SVG text at 13 units rendered 7px on a phone).

## 10. Open now, in the business's time zone

```js
var fmt = new Intl.DateTimeFormat('en-US', {timeZone: 'America/New_York', year: 'numeric',
  month: 'numeric', day: 'numeric', weekday: 'short', hour: 'numeric', minute: 'numeric', hourCycle: 'h23'});
```
Minutes since midnight against each day's hours; "Open now until 5 PM today", "Closed now.
Opens today at 11 AM", or "Opens tomorrow at 10 AM". Refresh every minute; mark today's row
in the hours table. Every day-dependent piece (pickup days, the season) uses the same parts.

## 11. The review loop

- Native `overflow-x: auto`, three sets (clones `aria-hidden`, their links `tabindex=-1`),
  recentred at 0.5 and 1.5 set widths (`components.md`).
- **Open aligned to the page column**, not the screen edge: after setting `scrollLeft = W`,
  add `firstCard.left - columnLeft`.
- Cards are equal height, so pick reviews under about 400 characters. Swap long ones out;
  never trim a quote.
- Names shortened to first name and initial; "2 months ago on Google"; every card links
  to the listing; selected owner replies shown as "Karri replied" excerpts, asserted at
  build time to be a prefix of her real reply.
- Build asserts every review appears byte-identical to the harvested JSON.

## 12. The "did you mean" 404

Single page: an unknown `#hash` opens an overlay. Multi-page: the 404 page reads
`location.pathname`. Suggestions score `1 - levenshtein / maxlen` against each section's
id and a keyword list (prices to claws, hours and directions to visit, video to film),
threshold .6, top three; fallback links otherwise. Use the client's own photo and one plain
line ("Nothing tied up at that dock."). Focus the heading; Escape returns to the top.

## 13. The hero: an arched clip with the logo loose

- The clip sits in an arch: `border-radius: 50% 50% 16px 16px / 34% 34% 16px 16px` at 4:5.
- A real poster image sits UNDER the video (`components.md`: never rely on `poster=`); the
  video fades in on `playing`.
- The round badge, circle-masked with alpha, overlaps the arch's lower-left edge at -9deg
  with a neutral drop shadow. This is the "cute, not square" logo use.
- Caption under it dates the footage.
- Size the headline from the column: measure each line's em-width with canvas
  (`measureText`), then clamp so `column >= em-width x size` at every breakpoint (two lines
  at 1440 needed `5.5vw`; single-column layouts use `10vw`).

## 14. The one-file packer

When the deliverable must be ONE html file (Adam asked for that first):
- Every picture and clip is base64 inside an inert `<script type="text/plain" id="m-KEY">`;
  images get a 24px LQIP `src` and swap to a data URL on intersection; clips become Blob
  URLs (Safari will not play a `data:` video).
- A meta CSP with sha256 hashes of every inline `<style>` (including the `<noscript>` one)
  and the one inline script. No `style=""` attributes anywhere, including in HTML the
  script injects: a hashed `style-src` blocks them. CSSOM writes (`el.style.x = ...`) are fine.
- Fonts inline as base64 woff2, with metric-matched fallback faces computed by fontTools.
- 7.66MB for 44 images, 5 clips and the film. The multi-file build replaces all of this
  with real files, `srcset` and caching.

## 15. The sticky phone story: one phone, many screens (the agency site, 2026-10-04)

Mechanism: the same as the sticky photo story (6), with a drawn phone instead of a photo. A grid of
`360px 1fr` (phone LEFT, at Adam's call); the phone is `position:sticky`, centred
(`top: calc(50vh - 330px + header/2)`); eight `.sc` screens stacked absolutely inside its `.screen`,
crossfaded by `[data-step="n"] .sc-n{opacity:1}`; steps are `min-height:56vh`, and **the active step is
measured on scroll** (rAF-throttled): take `visualViewport.height`, compute the trigger line from the sticky
phone's live `getBoundingClientRect().bottom`, and set `data-step` to the last step whose top is above it. This
recipe (Oct 4) first used an IntersectionObserver band (`rootMargin:'-45% 0px -45% 0px'`, phones
`'-64% 0px -16% 0px'`); on Oct 7 a 1px band computed from `innerHeight` stuck on step one in iOS Chrome, so the
observer went (`scroll-effects.md#step-stories`). Pips under the phone show progress. the agency site told the whole offer this way: search, profile, site, quote form, the owner's
notification, the review text, the 5-star review, the reply.

On phones: the phone goes above the steps, sticky under the header, rendered at full 300px and
scaled with `transform:scale(.6)` plus a negative bottom margin (shrinking its width would reflow
every screen inside). The trigger line sits BELOW the phone (the measured line above does that, since it's
read from the phone's own bottom edge) or the active step's text sits hidden behind it. Inactive steps are recoloured, not faded (field lesson 385).

**The frame itself (every drawn phone, Oct 29 2026):** pin the screen to the bezel with `position:absolute;
inset:<bezel>` inside the `position:relative` frame that carries `aspect-ratio` and the padding. Never
`height:100%`: on iPhones (WebKit, Chrome included) a `height:100%` screen inside an aspect-ratio grid item came out
about 45px taller than the frame and hung off its bottom, while every desktop browser drew it right (field lesson
467). Screenshots shown inside the frame: check their edges for padding before shipping them.

## 16. "See it with your business name": one field fills every example on every page (the agency site)

One input (`data-name-input`); every example slot carries `data-biz` (`="title"` for title case),
plus `data-initial` (avatar letter) and `data-domain` (a made-up `name.com`). On input: fill every
slot, store the name in `localStorage` (wrapped in try/catch), flash the changed slots once
(`.flash [data-biz]` background, reduced motion off), and on every later page load paint them from
storage. The audit form's business field follows the name box until the visitor types their own
(`data-synced`). It answers the question every prospect has ("what would this look like for me?")
and makes a mock lock screen, Google card, review text and receipt feel like theirs.

## 17. The tick-box receipt: pick a plan, watch the total add up (the agency site)

A real receipt object: off-white paper, rotated 1.5deg, a perforated bottom edge from a repeating
radial-gradient mask, "Prepared for <business name>". Checkboxes (styled `.pick` labels) and a
monthly/own-it radio drive `render()`: line items, an "included" sub-line, a bundle saving shown with
a true minus sign, the total and a note that changes ("a month, cancel any time" / "once, then $67 a
month" / "pick a plan"). Lines are built with `createElement` + `textContent`, never innerHTML.
Verified by clicking every combination ($87, $127, $497 once then $67, $497, $0).

## 18. A day track drawn to scale, positioned without inline styles (the agency site)

"After every job": day 0, 1, 3, 7 on a 0 to 8 day axis, markers at their true positions with a card
above (or below, when two would collide). The CSP (`style-src 'self'` plus hashes) blocks `style=""`
attributes, so positions come from attribute selectors: `.tk[data-day="3"]{left:37.5%}`. Below 760px
the axis becomes a plain ordered list (`.track-list`), because a 4-stop axis on a phone is unreadable.

## 19. A once-per-session curtain with no flash, under a strict CSP (the agency site)

Markup at the top of `<body>` on the home page only; its styles reach the inline critical block
automatically (it sits above `<main>`). A five-line inline HEAD script adds `no-cur` to `<html>` when
`sessionStorage` says it played this session or reduced motion is on, so a repeat visit never
flashes it; that script's sha256 is added to `script-src` by the build, exactly like the critical-CSS
style hashes. The deferred script lifts it once the first screen's faces load
(`document.fonts.load` on the two specs, never `document.fonts.ready`) with a 1000ms deadline and a
700ms minimum (the newest statement of the lift rule, which lives in `components.md#curtain-lift`),
then sets the session flag; the hero entrance waits for the lift. Failsafes: a CSS
animation slides it away at 3.2s if scripts die, and `<noscript>` hides it. Verified: first visit
shows it, the second load doesn't, reduced motion never does.

## 20. The fan deck: real pictures stacked like prints that fan out on scroll (a client site, Oct 21 2026)

Adam's favorite of three hero options for a client site ("its sick save it so i can use it anytime"), now a drop-in kit:
**`assets/templates/fan-deck/`** (README, `fx-scroll.js`, `fan-deck.css`, `fan_deck.py`, a demo). The section pins.
The pictures sit as a stack with the product's own photo on top, then slide out one after another into a labeled
spread: each card names what it shows and where it came from. Two variants: a text column plus the deck, or a giant
word behind the deck as the hero. It shines when a client has several real pictures that belong together (the
product, its parts, its evidence). It's the wrong tool for stock filler. Phones get a plain two-column grid in reading
order. Reduced motion shows the finished spread. The engine writes only through the CSSOM, so a strict CSP is fine.
The engine is the general one: any `[data-fx]` layer keyed to a section's scroll (opacity, scale, x, y, rotation,
circular reveal), with a phone path. the client's three hero options all ran on it.

