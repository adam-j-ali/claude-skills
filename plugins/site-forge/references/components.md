# Components

Drop-in, framework-free components — each is HTML + CSS + a self-contained JS
IIFE. All guard for missing elements (`if (!el) return`) so you can include the
JS even when the section isn't on the page. Generalize the copy/classes to the
brief; the JS hooks (ids) are what matter.

## Contents
- [Testimonial / review carousel](#testimonial--review-carousel)
- [Video player](#video-player)
- [Animated counters](#animated-counters)
- [Netlify Forms](#netlify-forms)
- [Nav links — growing-underline hover (both states)](#nav-links)
- [Mobile hamburger — animated 3-lines-to-X (all scroll states)](#hamburger)
- [Header: transparent + compact at top, solid + taller on scroll](#header-scroll)
- [Mobile submenu — the `0fr` accordion that will not collapse](#submenu)
- [Preloader — logo, bar, slide-up reveal (static builds)](#preloader-static)
- [Hero stamp / seal that interrupts a divider](#seal)
- [Hero scrim, readable text over a bright photo](#hero-scrim)
- [Ghost button, inverts to solid white on hover](#btn-invert)
- [`<button class="btn">` — the UA `buttonface` trap](#btn-ua)
- [Fixed mobile action bar — iOS + Android safe area](#actionbar)
- [A flex row that becomes a column at a breakpoint](#direction-flip)
- [Long labels in a pill: two rules that both have to be true](#pill-truncate)
- [Photo wall — uniform grid, never `column-count`](#photo-wall)
- [Gallery page — filters + spotlight viewer](#gallery)

**Components learned on the portfolio build (2026-07-31)**
- [Lightbox: `max-height:100%` silently does nothing](#lightbox-max-height100-silently-does-nothing)
- [Film strip: perforations are ROUNDED RECTANGLES](#film-strip-perforations-are-rounded-rectangles)
- [Polaroid: the giveaway is an even border](#polaroid-the-giveaway-is-an-even-border)
- [Multi-row marquee: run the middle row backwards](#multi-row-marquee-run-the-middle-row-backwards)
- [Embedded video: match the band and drop the chrome](#embedded-video-match-the-band-and-drop-the-chrome)
- [A scroll-following section background: sticky, never fixed](#a-scroll-following-section-background-sticky-never-fixed)
- [Styling SVG children: match the element or lose to the container rule](#styling-svg-children-match-the-element-or-lose-to-the-container-rule)
- [Embedded promo film (autoplay, loop, and controls that actually work)](#film)
- [Back-to-top with a scroll-progress ring](#totop)
- [Nav loading state (2026-08-01: both live sites had it broken, in the same way)](#nav-loading-state-2026-08-01-both-live-sites-had-it-broken-in-the-same-way)
- [Page reveal (preloader)](#page-reveal-preloader)
- [The transparent header must solidify from CONTENT, not a fixed scroll distance](#the-transparent-header-must-solidify-from-content-not-a-fixed-scroll-distance)
- [Every hand-authored page rots. Regenerate its chrome and CSS from source.](#every-hand-authored-page-rots-regenerate-its-chrome-and-css-from-source)
- [Preloader / reveal curtain (rewritten 2026-08-05)](#preloader)
- [Photo headers: solve every one, not just the hero](#photo-headers-solve-every-one-not-just-the-hero)
- [Header sizing: three bugs that all present as "the logo is broken"](#header-sizing-three-bugs-that-all-present-as-the-logo-is-broken)
- [An `fr` track floors at its child's min-content](#an-fr-track-floors-at-its-childs-min-content)
- [Technical diagrams of real objects (added 2026-08-08)](#technical-diagrams-of-real-objects-added-2026-08-08)
- [Maps: change the frame, never the geography](#maps-change-the-frame-never-the-geography)
- [One logo everywhere, on a plate where the surface is dark](#one-logo-everywhere-on-a-plate-where-the-surface-is-dark)
- [`text-align:center` does not centre the box](#text-aligncenter-does-not-centre-the-box)
- [Two `<label for>` on one input kills the handler](#two-label-for-on-one-input-kills-the-handler)
- [`requestIdleCallback(fn, 1)` throws](#requestidlecallbackfn-1-throws)
- [Icons: size lives on the ELEMENT, never only in ancestor CSS](#icons-size-lives-on-the-element-never-only-in-ancestor-css)
- [Social cards: full-bleed, not a half panel](#social-cards-full-bleed-not-a-half-panel)

**Video bands (film sections)**
- [1. The divider below a video band must move INSIDE it](#1-the-divider-below-a-video-band-must-move-inside-it)
- [2. The still goes UNDER the clip as a real picture, never in `poster=`](#2-the-still-goes-under-the-clip-as-a-real-picture-never-in-poster)
- [3. Cover, do not letterbox](#3-cover-do-not-letterbox)
- [4. Verify by reading the composited page, not the element](#4-verify-by-reading-the-composited-page-not-the-element)
- [5. Weight](#5-weight)
- [Social cards (og:image): the billboard layout](#social-cards-ogimage-the-billboard-layout)
- [The small-label system: tracking is the tax, not size](#the-small-label-system-tracking-is-the-tax-not-size)
- [A text style reads its colour from the SURFACE](#a-text-style-reads-its-colour-from-the-surface)
- [Grey tokens, chosen against every surface](#grey-tokens-chosen-against-every-surface)
- [A hover lift inside a horizontal scroller gets clipped](#a-hover-lift-inside-a-horizontal-scroller-gets-clipped)
- [Seam dividers that inherit the band; whole-card links; a natural-aspect gallery rail (2026-09-14)](#seam-dividers-that-inherit-the-band-whole-card-links-a-natural-aspect-gallery-rail-2026-09-14)

---

## Testimonial / review carousel
Native scroll-snap track (momentum + accessible) with arrows and generated dots.
No library. Why scroll-snap over a JS slider: it's GPU-smooth, keyboard/touch
native, and degrades gracefully.

> **PREFERRED for infinite + smooth mobile: a NATIVE `overflow-x:auto` scroll
> container with 3 cloned card-sets — do NOT hand-roll a transform drag.** A custom
> pointer-drag / wheel-translate carousel feels glitchy on touch (no native
> momentum) and is a nest of gotchas (photo ghost-drag, pointer-capture eating the
> click, double-tap-zoom). Native scroll gives real momentum on touch, trackpad
> two-finger, and horizontal wheel for free, and clicks Just Work. (Learned the
> hard way on a lawn-care client 2026-07-21 — the transform version below was glitchy on
> mobile and broke the desktop click; the native rebuild fixed all of it.)
>
> Build it: `.car-vp{overflow-x:auto;overflow-y:hidden;scrollbar-width:none;
> -webkit-overflow-scrolling:touch;overscroll-behavior-x:contain}` (+ hide the
> webkit scrollbar); rail = `display:flex;width:max-content`.
> **Seamless infinite:** clone the full card set TWICE so the rail is
> `[clonesL][originals][clonesR]` (3 identical sets); `vp.scrollLeft = setW` to
> start on the real middle set; on `scroll` (throttled with ONE rAF) if
> `scrollLeft < setW*0.5` → `scrollLeft += setW`, else if `> setW*1.5` →
> `scrollLeft -= setW` (invisible jump — content one set over is identical). Strip
> `.reveal`/`.cut` (any hide-until-in-view class) off the clones and
> `aria-hidden`+`tabindex=-1` them. Arrows = `vp.scrollBy({left:±cardW,behavior:'smooth'})`.
> `setW` = sum of the n original card widths + gaps.
>
> **Lenis eats the horizontal wheel** (it hijacks `wheel` for smooth vertical), so
> trackpad/two-finger sideways scroll dies unless you put **`data-lenis-prevent`**
> on the scroll container — then Lenis leaves it to native scroll. (The old "go
> transform-based, Lenis cancels native scrollBy" advice was wrong for a *child*
> overflow container: Lenis only drives the root, so the child's native scroll +
> `scrollBy` are independent once `data-lenis-prevent` is set.)
>
> **Clickable cards → lightbox:** capture the lightbox `shots` from the ORIGINAL
> cards BEFORE cloning, then **delegate** the click on the rail
> (`e.target.closest('.car-card')`, read a `data-*` index) — delegation covers the
> clones automatically, and there's no pointer-capture retarget problem.
>
> **Two must-haves or it looks broken:** `img{-webkit-user-drag:none;
> pointer-events:none}` on card images (else the browser ghost-drags the photo when
> you swipe), and `touch-action:manipulation` on buttons/links (else a double-tap on
> an arrow ZOOMS the whole page on mobile).
>
> (Only hand-roll a transform stepper for a NON-scrollable, non-infinite case; if
> you do, don't `setPointerCapture` on pointerdown — capture only after a real drag
> `|dx|>~6`, or it retargets the desktop click off the card and the lightbox "works
> on mobile, dead on desktop.")

```html
<div class="carousel">
  <button class="car-nav" id="revPrev" aria-label="Previous">‹</button>
  <div class="car-track" id="revTrack">
    <article class="car-card"><!-- one slide --></article>
    <article class="car-card"><!-- … --></article>
  </div>
  <button class="car-nav" id="revNext" aria-label="Next">›</button>
</div>
<div class="car-dots" id="revDots" aria-hidden="true"></div>
```

```css
.car-track{display:flex;gap:24px;overflow-x:auto;scroll-snap-type:x mandatory;
  -webkit-overflow-scrolling:touch;scrollbar-width:none}
.car-track::-webkit-scrollbar{display:none}
.car-card{flex:0 0 min(420px,80%);scroll-snap-align:center}
.car-nav{width:48px;height:48px;border-radius:50%;cursor:pointer;display:grid;place-items:center}
.car-dots{display:flex;gap:8px;justify-content:center;margin-top:24px}
.car-dots button{width:8px;height:8px;border-radius:50%;border:0;background:var(--line);cursor:pointer;transition:all .3s}
.car-dots button.on{width:22px;border-radius:4px;background:var(--accent)}
@media (max-width:760px){.car-card{flex:0 0 100%}}
```

```js
(() => {
  const track = document.getElementById('revTrack');
  if (!track) return;
  const cards = [...track.querySelectorAll('.car-card')];
  const dotsWrap = document.getElementById('revDots');
  const prev = document.getElementById('revPrev'), next = document.getElementById('revNext');
  const step = () => (cards[0] ? cards[0].offsetWidth + 24 : track.clientWidth); // card + gap
  prev && prev.addEventListener('click', () => track.scrollBy({ left: -step(), behavior: 'smooth' }));
  next && next.addEventListener('click', () => track.scrollBy({ left:  step(), behavior: 'smooth' }));
  cards.forEach((c, i) => {
    const b = document.createElement('button');
    b.setAttribute('aria-label', 'Go to item ' + (i + 1));
    b.addEventListener('click', () => track.scrollTo({ left: i * step(), behavior: 'smooth' }));
    dotsWrap.appendChild(b);
  });
  const dots = [...dotsWrap.children];
  const sync = () => {
    const idx = Math.min(dots.length - 1, Math.round(track.scrollLeft / step()));
    dots.forEach((d, i) => d.classList.toggle('on', i === idx));
  };
  track.addEventListener('scroll', sync, { passive: true }); sync();
})();
```

---

## Video player
Muted ambient autoplay while on screen; first click unmutes and hands over the
browser's native controls (scrub/volume/fullscreen).

**Gate autoplay, then actually buffer it.** Autoplay pulls the whole file the
moment the page opens, which on a phone is usually the single slowest thing on
the site. Earn it: wide screen, not `saveData`, not 2g/3g, and only once the
player is on screen. But **`preload="metadata"` plus an immediate `play()` on
intersect fails** — the call lands against an empty buffer. On the autoplay path
set `preload='auto'` so the file is buffering on approach, use a low IO threshold
(~0.15, not 0.35 — a tall player may never reach 35%), and retry once on
`canplay` before giving up:

```js
var conn = navigator.connection || {};
var slow = conn.saveData === true || /^(slow-)?2g$|^3g$/.test(conn.effectiveType || '');
var mayAuto = !reduce && !slow && matchMedia('(min-width:900px)').matches;
if (!mayAuto) { vid.removeAttribute('autoplay'); vid.preload='none'; vid.controls=true; }
else {
  vid.removeAttribute('autoplay'); vid.preload='auto';
  var tryPlay=function(){
    var pr=vid.play();
    if(pr&&pr.catch) pr.catch(function(){
      vid.addEventListener('canplay',function once(){
        vid.removeEventListener('canplay',once);
        var again=vid.play(); if(again&&again.catch) again.catch(function(){});
      });
    });
  };
  new IntersectionObserver(function(es,obs){es.forEach(function(e){
    if(e.isIntersecting){obs.disconnect();tryPlay();}
  });},{threshold:0.15}).observe(vid);
}
```
**A custom overlay must not cover the native control strip.** A play button at `inset:0`
and a sound button at `bottom:14px` both sit on top of the scrubber, so the controls render
but cannot be operated. Adam reported it as "scrub is there but locked i cant move it".

```css
.playbtn{position:absolute;left:0;right:0;top:0;bottom:48px}  /* clears the control strip */
.sndbtn{position:absolute;right:14px;top:14px}                /* not bottom */
```

**Sync the sound button to the ELEMENT, not to its own state.** The native controls can mute
too, and a button tracking its own boolean silently drifts out of sync:

```js
vid.addEventListener('volumechange', function () {
  var m = vid.muted || vid.volume === 0;
  snd.setAttribute('aria-pressed', m ? 'false' : 'true');
  snd.querySelector('b').textContent = m ? 'Sound off' : 'Sound on';
});
```

**Autoplay cannot be verified in an automation tab** — it reports
`document.hidden: true` and Chrome refuses gesture-free playback there, so
`play()` always rejects no matter how correct the code is. Confirm
`vid.readyState === 4` (buffered) as evidence the plumbing works, and say plainly
that playback itself needs a real browser. Why this pattern: muted
autoplay is allowed everywhere, native controls beat any custom UI for
scrub/fullscreen, and there's exactly one play affordance (no double-button
desync). Keep it calm — no glow/pulse on the button.

```html
<div class="vframe">
  <video id="promo" poster="poster.jpg" muted loop playsinline preload="none">
    <source src="promo.mp4" type="video/mp4" />
  </video>
  <button class="play" id="playBtn" aria-label="Play with sound">▶ Play with sound</button>
</div>
```

```css
.vframe{position:relative;border-radius:16px;overflow:hidden}
.vframe video{width:100%;height:100%;object-fit:cover;display:block}
.play{position:absolute;inset:0;margin:auto;width:max-content;height:max-content;cursor:pointer}
.play.hide{opacity:0;pointer-events:none;transition:opacity .4s}
```

```js
(() => {
  const v = document.getElementById('promo'), playBtn = document.getElementById('playBtn');
  if (!v) return;
  let engaged = false;
  // ambient muted autoplay while in view (until the user engages)
  new IntersectionObserver(es => es.forEach(e => {
    if (engaged) return;
    if (e.isIntersecting) v.play().catch(() => {}); else v.pause();
  }), { threshold: .4 }).observe(v);
  // click -> play WITH SOUND and hand over native controls
  playBtn && playBtn.addEventListener('click', () => {
    engaged = true; v.muted = false; v.controls = true; v.currentTime = 0;
    v.play().catch(() => {}); playBtn.classList.add('hide');
  });
})();
```

---

## Animated counters
Counts up when scrolled into view. Decimal-aware (`data-count="4.3"` → one
decimal; `data-count="20"` → integer) and respects reduced motion. Needs GSAP +
ScrollTrigger (see `stack-and-wiring.md`).

```html
<span data-count="20" data-suffix="+">0</span>      <!-- 20+    -->
<span data-count="4.3" data-suffix="★">0</span>     <!-- 4.3★   -->
<span>$<span data-count="0">0</span></span>          <!-- $0     -->
```

```js
document.querySelectorAll('[data-count]').forEach(el => {
  const raw = el.dataset.count, end = +raw, suf = el.dataset.suffix || '';
  const dec = raw.includes('.') ? 1 : 0;                 // decimals only if the source has them
  if (RM) { el.textContent = end.toFixed(dec) + suf; return; }
  ST.create({ trigger: el, start: 'top 90%', once: true, onEnter: () => {
    const o = { v: 0 };
    gsap.to(o, { v: end, duration: 1.4, ease: 'power2.out',
      onUpdate: () => { el.textContent = o.v.toFixed(dec) + suf; } });
  }});
});
```

---

## Netlify Forms
A working contact/lead form with **zero backend** — Netlify captures the POST and
emails the lead to any address (no recipient verification). Three things make
detection work: `data-netlify="true"`, a hidden `form-name` matching the form's
`name`, and (for SPA-style AJAX) posting URL-encoded form data back to `/`. The
honeypot (`netlify-honeypot` + a hidden field) kills bots without a CAPTCHA.

> Deploy gotcha: new Netlify sites default `ignore_html_forms:true`, so the form
> won't be detected until you set it false + redeploy. See `deploy.md`.

> **Photo uploads (2026-11-27, the junk-removal client and the truck client, both paying clients):** Netlify keeps ONE file per
> field and refuses any submission over 8 MB with an empty 400, which a phone shows as a blank page
> (docs: "Only one file upload per field", "maximum size limit of 8 MB", "time out after 30
> seconds"). So `<input type="file" multiple>` loses the lead as soon as someone picks two phone
> photos. The fix: declare `photos2`..`photos5` as hidden file inputs so Netlify registers them,
> shrink each photo in the browser to a 1600px JPEG (a `data:` URL into an `<img>`, since the CSP
> blocks `blob:`; drawing an `<img>` keeps the phone's rotation), one per field, send by `fetch`,
> and show an error with the phone number if it fails. Reference build: `junkremoval-demo`
> `assets/js/site.js` ("estimate form") plus the form in `build/pages.py`. Three 10 MB photos
> went out as a 1 MB request.

```html
<form name="contact" method="POST" data-netlify="true"
      netlify-honeypot="company-website" id="lead-form">
  <!-- honeypot: humans never see it; bots fill it and get dropped -->
  <p hidden><label>Don't fill this out:
    <input name="company-website" tabindex="-1" autocomplete="off" /></label></p>
  <!-- required for AJAX detection: must equal the form's name -->
  <input type="hidden" name="form-name" value="contact" />
  <input type="hidden" name="subject" value="New lead from {{SITE}}" />

  <label>Name<input type="text" name="name" required autocomplete="name" /></label>
  <label>Phone<input type="tel" name="phone" required autocomplete="tel" /></label>
  <label>Email<input type="email" name="email" required autocomplete="email" /></label>
  <label>What do you need?
    <select name="service"><option>Option A</option><option>Option B</option></select>
  </label>
  <label>Message<textarea name="message" rows="3"></textarea></label>

  <button type="submit" class="ef-submit">Send</button>
  <p class="ef-status" id="ef-status" role="status" aria-live="polite" hidden></p>
</form>
```

```js
(() => {
  const form = document.getElementById('lead-form');
  if (!form) return;
  const statusEl = document.getElementById('ef-status');
  const btn = form.querySelector('.ef-submit');
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const orig = btn.textContent;
    btn.disabled = true; btn.textContent = 'Sending…';
    statusEl.hidden = true; statusEl.className = 'ef-status';
    try {
      const res = await fetch('/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams(new FormData(form)).toString()   // includes form-name
      });
      if (!res.ok) throw new Error('bad response');
      form.reset();
      statusEl.textContent = 'Thanks! We got it and will reach out shortly.';
      statusEl.classList.add('ok');
    } catch (err) {
      statusEl.textContent = 'Sorry, something went wrong — please try again.';
      statusEl.classList.add('err');
    } finally {
      statusEl.hidden = false; btn.disabled = false; btn.textContent = orig;
    }
  });
})();
```

```css
.ef-status{margin-top:12px}
.ef-status.ok{color:#1a7f4b}
.ef-status.err{color:#b3402a}
```

### Never collapse success + error (the silent-lost-lead bug)
The submit handler above branches on `res.ok` on purpose — keep it that way. The
tempting one-liner is the trap:

```js
fetch('/', opts).then(done).catch(done);   // WRONG — reports "sent" on a 4xx/5xx
```

`fetch` only rejects its promise on a *network* failure (offline, DNS, CORS). An
HTTP 400/403/404/500 still *resolves* — so a single `.then(done)` (or
`.then(done).catch(done)`) flashes "Thanks, we got it!" while the lead is gone.
For a lead form on a site you're pitching, that's the worst possible failure: it
looks like it works and you never know leads are being dropped. So:

- **Capture the button label first** (`const orig = btn.textContent`) — you need
  it to restore on failure; "Sending…" stuck forever is its own bad signal.
- **Throw on `!res.ok`** so a real HTTP error lands in `.catch`, not the success
  path: `.then(res => { if (!res.ok) throw new Error(res.status); showSuccess(); })`.
- **In `.catch`, recover visibly**: re-enable the button, restore `orig`, and
  show a real `.ef-status.err` message. A silent re-enable looks like a no-op.

### Netlify detection requires all four hooks
For a static form you submit via `fetch` (no full-page POST), Netlify only wires
up capture if the **static HTML** carries every one of these — they can't be
added by JS at runtime, since Netlify scans the deployed HTML at build time:

| Hook | Where | Why |
|---|---|---|
| `name="contact"` | `<form>` attr | names the form in Netlify's dashboard |
| `data-netlify="true"` | `<form>` attr | opts the form into capture |
| `netlify-honeypot="company-website"` | `<form>` attr | bot trap, no CAPTCHA |
| `<input type="hidden" name="form-name" value="contact">` | inside `<form>` | must equal `name`; matches the AJAX POST to the form |

Then the **JS POST body must include `form-name`** too — the
`new URLSearchParams(new FormData(form))` above already does, because the hidden
input is part of the form. If you build the body by hand, add `form-name`
explicitly or detection silently fails. See `deploy.md` for flipping
`ignore_html_forms` so Netlify actually scans the form on deploy.

---

## Nav links — growing-underline hover (both states) {#nav-links}

**Every build's nav links get an animated growing-underline on hover** (an
accent bar that wipes in left→right) plus a color shift. Non-negotiable, and it
must work in BOTH nav states: transparent-over-hero AND scrolled-solid.

```css
.nav-links a{position:relative;color:var(--ink-2);transition:color .22s}
.nav-links a::after{content:"";position:absolute;left:0;right:0;bottom:-6px;height:2px;
  background:var(--accent);transform:scaleX(0);transform-origin:left center;
  transition:transform .3s cubic-bezier(.2,.7,.2,1)}
.nav-links a:hover::after,.nav-links a:focus-visible::after{transform:scaleX(1)}
.nav-links a:hover{color:var(--accent)}                 /* solid-state hover */

/* transparent-over-hero state */
.nav:not(.solid) .nav-links a{color:rgba(255,255,255,.9)}
.nav:not(.solid) .nav-links a:hover{color:#fff}         /* REQUIRED — see gotcha */

/* mobile dropdown: kill the underline so it doesn't clash with divider borders */
@media (max-width:720px){ .nav-links a::after{display:none} }

/* footer/secondary TEXT links get the same growing underline (scope to the link
   lists — NOT social-icon or brand-mark links, which keep their own hover) */
.footer ul a{position:relative;display:inline-block}
.footer ul a::after{content:"";position:absolute;left:0;right:0;bottom:-2px;height:1.5px;
  background:var(--accent);transform:scaleX(0);transform-origin:left center;
  transition:transform .28s cubic-bezier(.2,.7,.2,1)}
.footer ul a:hover::after,.footer ul a:focus-visible::after{transform:scaleX(1)}
```

**Consistency rule:** every TEXT link on the page uses this growing-underline hover
— nav links AND footer column links. Icon-only links (socials) and the brand mark
keep their own hover (bg tint / color). The fleet's older footers only color-shifted;
the standard since 2026-07-22 is the growing underline for both nav + footer text links.

### The specificity gotcha (hit on a lawn-care client, 2026-07-22)
If you only write `.nav-links a:hover{color:…}`, the hover works when the nav is
solid but **does nothing at the very top of the page**. Why: the transparent-state
rule `.nav:not(.solid) .nav-links a` has specificity (0,3,1) and *outranks*
`.nav-links a:hover` (0,2,1), so the base transparent color wins over hover. Fix:
give the transparent hover its OWN rule `.nav:not(.solid) .nav-links a:hover` (0,4,1).
The `::after` underline animates fine regardless because it's a separate property,
not competing on `color`.

### Legibility over a bright hero photo/video
Nav text, eyebrows, and pill badges sitting over a bright hero wash out. Add a
**dark `text-shadow`** for legibility (`0 1px 16px rgba(0,0,0,.6)`), and give pill
badges a **semi-dark background fill** (`background:rgba(14,26,18,.42)`) so the
text pops. That's a readability halo, not a glow — allowed. (a lawn-care client hero eyebrow.)

**An accent-COLORED eyebrow/label (blade-green, gold, etc.) over a bright hero
needs the pill treatment, not just a shadow.** A text-shadow alone is not enough
when the text itself is a mid-tone accent over a light photo — it stays low
contrast, worst on mobile. Wrap it in a semi-dark pill:
`display:inline-block;background:rgba(20,33,26,.55);border:1px solid rgba(<accent>,.4);
padding:8px 15px;border-radius:999px;backdrop-filter:blur(3px)`, and lean the hero
gradient overlay darker when the photo is bright. (a landscaping client "SERVING the metro
SINCE 1998" in blade-green over a beige house was invisible until it got a pill.)

## Mobile hamburger — animated 3-lines-to-X (all scroll states) {#hamburger}
The burger must **morph to an X on open** and stay **visible + tappable in every
state** — including at the very top where the nav is transparent. Two bugs to
avoid (both hit on a landscaping client):

1. **Light-on-light disappearance.** At the top the nav is transparent so the bars
   are the light hero color (`--bone`). When the menu opens over the light/bone
   dropdown, the bars vanish and never form an X. Fix: force the open bars dark
   regardless of nav-solid state — `.burger.open span{background:<ink>}`.
2. **Dropdown covers the burger.** The fixed open dropdown paints over the burger
   so you can't tap it to close. Fix: burger `z-index` above the dropdown
   (e.g. burger 130 / `.nav-links` dropdown 120).

The JS must toggle `.open` on the **burger element itself**, not only the menu.

```css
.burger{background:none;border:0;padding:10px;cursor:pointer;position:relative;z-index:130;width:44px;height:44px}
.burger span{display:block;width:24px;height:2px;background:var(--bone);border-radius:2px;margin:5px auto;
  transition:transform .32s var(--ease),opacity .2s var(--ease),background .25s var(--ease)}
.nav.solid .burger span{background:var(--ink)}      /* dark when scrolled */
.burger.open span{background:var(--ink)}            /* dark when open, ANY scroll pos */
.burger.open span:nth-child(1){transform:translateY(7px) rotate(45deg)}
.burger.open span:nth-child(2){opacity:0}
.burger.open span:nth-child(3){transform:translateY(-7px) rotate(-45deg)}
/* in the mobile media query, give the dropdown a lower z-index than the burger */
@media(max-width:900px){ .nav-links{position:fixed;top:0;z-index:120; /* ...slide-down... */ } }
```
```js
burger.addEventListener("click", function(){
  var open = menu.classList.toggle("open");
  burger.classList.toggle("open", open);      // <-- the .open the X transform needs
  burger.setAttribute("aria-expanded", open ? "true" : "false");
});
// close on link tap: also clear the burger's .open
menu.querySelectorAll("a").forEach(function(a){ a.addEventListener("click", function(){
  menu.classList.remove("open"); burger.classList.remove("open"); burger.setAttribute("aria-expanded","false");
}); });
```

---


## Header: transparent + compact at top, solid + taller on scroll {#header-scroll}
*Adam's preferred header, ported from a client rebuild and requested by name since. Ships on every
build.* Three behaviours, and all three are the point:

1. **The page opens with the utility strip just out of frame**, so the nav sits at the very top.
2. **At the top the bar is transparent and compact**, sitting over the hero photo, with white
   text and enough padding that nothing reads cramped.
3. **On scroll it solidifies and grows**, with a border and a soft shadow.

```css
:root{--navh:78px; --navpad:66px}            /* solid height, transparent height */
@media (max-width:900px){:root{--navpad:60px}}

.nav{position:sticky;top:0;z-index:200;background:transparent;border-bottom:1px solid transparent;
  transition:background .28s var(--ease),border-color .28s var(--ease),box-shadow .28s var(--ease)}
.nav .wrap{min-height:var(--navh);transition:min-height .28s var(--ease)}

/* transparent state: smaller, white, slightly shrunken logo and buttons */
.nav:not(.solid) .wrap{min-height:var(--navpad);padding-top:10px}
.nav:not(.solid) .brand b,.nav:not(.solid) .menu > li > a{color:#fff}
.nav:not(.solid) .brand small{color:rgba(255,255,255,.74)}
.nav:not(.solid) .burger span{background:#fff}
.nav:not(.solid) .phpill{color:#fff;border-color:rgba(255,255,255,.62)}
.nav:not(.solid) .brand img{transform:scale(.88);transition:transform .28s var(--ease)}
.nav:not(.solid) .navcta .btn,.nav:not(.solid) .navcta .phpill{padding-top:11px;padding-bottom:11px}
.nav.solid{background:var(--paper);border-bottom-color:var(--line);box-shadow:0 2px 16px rgba(0,0,0,.07)}

/* the hero runs UP under the bar so the photo is edge to edge */
.hero,.phero{margin-top:calc(-1 * var(--navpad))}

/* the open mobile menu is always solid, at any scroll position */
.nav.open{background:var(--paper);border-bottom-color:var(--line)}
.nav.open .brand b,.nav.open .menu > li > a{color:var(--ink)}
.nav.open .burger span{background:var(--ink)}
```

```js
var nav = document.getElementById('nav');
var util = document.querySelector('.util');
var utilH = util ? Math.round(util.getBoundingClientRect().height) : 0;
/* open with the util strip just out of frame. Only on a genuine fresh load at the very
   top, so browser scroll restoration and #anchors still win. */
if (utilH && !location.hash) {
  var nudge = function () { setTimeout(function () { if (scrollY === 0) scrollTo(0, utilH); }, 60); };
  /* the script is deferred, so `load` may ALREADY have fired. Cover both paths. */
  if (document.readyState === 'complete') nudge();
  else addEventListener('load', nudge);
}
/* the trip point is MEASURED from the page's first line of hero text: a constant
   `utilH + 70` was right on the home page and broke on all 19 inner pages
   (#header-solid-trip below has the measurement and the two traps) */
var solidH = 84, GAP = 14, trip = utilH + 70;
var measure = function () {
  var first = document.querySelector('.hero .eyebrow, .phero .crumb, .crumb, .hero h1, .phero h1');
  if (!first) return;                         /* check the selector matches THIS site's markup */
  var top = first.getBoundingClientRect().top + scrollY;
  trip = Math.max(8, Math.min(utilH + 70, top - solidH - GAP));
  nav.dataset.trip = trip;
};
var set = function () { nav.classList.toggle('solid', scrollY > trip); };
measure(); addEventListener('load', measure); addEventListener('resize', measure);
addEventListener('scroll', set, { passive: true });
set();
```

**The trap that costs a round every time.** `margin-top:-var(--navpad)` pulls the hero under
the bar, so the hero's own `padding-top` has to grow by the same amount or the first line of
content sits 6px under the nav. **Declare that padding AFTER the base `.hero .wrap` rule**, and
on generated pages put the `.phero` version in the LATER stylesheet (EXTRA_CSS), or the base
rule wins on equal specificity and you get a cramped header with no obvious cause:

```css
.hero .wrap{padding-top:clamp(56px,8vw,104px)}                       /* base */
.hero .wrap{padding-top:calc(var(--navpad) + clamp(46px,6.4vw,88px))} /* AFTER it, so it wins */
```

**Verify by measurement, both states and both breakpoints:**

```js
// on load
scrollY === utilH && !nav.classList.contains('solid')
firstContent.getBoundingClientRect().top - nav.getBoundingClientRect().bottom   // want 40px+
// after scrolling past the trip
nav.classList.contains('solid') && getComputedStyle(nav).backgroundColor !== 'rgba(0, 0, 0, 0)'
```

---

## Mobile submenu — the `0fr` accordion that will not collapse {#submenu}
Nav items with children need an accordion on mobile. The `grid-template-rows:
auto 0fr → auto 1fr` technique is right (never `max-height`), but it has a
prerequisite that is easy to miss and produces a spectacular failure.

**The bug (a client rebuild, 2026-07-29).** Every submenu rendered permanently open,
overlapping the link beneath it, burying the top three nav items under floating
panels and making the carets unreachable. The JS was fine. Devtools showed
`grid-template-rows: 61.7px 0px` — the track WAS collapsing — while the `.sub`
inside it measured 140px.

**The cause.** `.menu > li` carried `align-items:center` from the desktop nav row.
A grid item that is `center` or `start` aligned is sized to its own content
instead of being stretched to its track, so it overflows a 0px row and the
`overflow:hidden` on it never clips anything. Only `stretch` (the default, but
easily overridden) makes the item adopt the track height.

```css
@media (max-width:1080px){
  .menu > li{display:grid;grid-template-rows:auto 0fr;
    align-items:stretch;                 /* REQUIRED — resets the desktop row's center */
    transition:grid-template-rows .26s var(--ease)}
  .menu > li.sub-open{grid-template-rows:auto 1fr}
  .sub{position:static;min-height:0;overflow:hidden;   /* both REQUIRED */
    box-shadow:none;min-width:0;margin:0;opacity:1;visibility:visible;transform:none}
}
```

Three things must ALL be true or the accordion silently no-ops:
`align-items:stretch` on the parent, `min-height:0` on the child (grid items
default to `min-height:auto` and refuse to shrink below content), and
`overflow:hidden` on the child.

**The caret is its own button, and it must be `position:absolute`.** A separate
`<button>` sibling of the `<a>` is correct for tap targets (the name navigates,
the caret toggles), but as a static sibling it becomes a THIRD grid item and
lands in an implicit auto-sized row, which breaks the two-row layout. Absolute
positioning takes it out of flow so the grid stays `[link, sub]`.

```css
@media (max-width:1080px){
  .menu > li{position:relative}
  .menu > li:has(.sub) > a{padding-right:60px}   /* keep the label clear of the caret */
  .subtoggle{position:absolute;right:0;top:0;width:56px;height:56px;display:grid;
    place-items:center;background:none;border:0;color:var(--ink-2);
    -webkit-tap-highlight-color:rgba(125,194,66,.2)}
  .subtoggle::before{content:"";position:absolute;left:0;top:50%;transform:translateY(-50%);
    width:1px;height:24px;background:var(--line)}   /* hairline so it reads as its own control */
}
.menu > li.sub-open .subtoggle svg{transform:rotate(180deg)}
```
Also give `.subtoggle` an explicit colour for the **transparent** nav state, or
it renders black-on-dark and looks missing: `.nav:not(.solid) .subtoggle{color:#fff}`.

**Verify by measurement, not by eye** (in a real mobile viewport, see the
quality checklist's automation section):
```js
// closed must be 0, open must be >0, and no two links may share a top
const li=document.querySelector('.menu > li');
li.querySelector('.sub').getBoundingClientRect().height        // 0 when closed
const tops=[...document.querySelectorAll('.menu > li > a')].map(a=>a.getBoundingClientRect().top);
tops.some((t,i)=>i>0 && t<=tops[i-1])                          // must be false
document.elementFromPoint(cx,cy)===caret                       // caret is the top hit
```

---

## Preloader — logo, bar, slide-up reveal (static builds) {#preloader-static}
For the GSAP/Lenis variant see `stack-and-wiring.md#preloader`. On a plain static
build, this is the whole thing. Adam's stated preference: **logo plus a progress
bar, with a small spinner — not a big spinning wheel.**

**The logo must be inlined as a data URI.** A normal `<img src="/assets/logo.png">`
is a network request that has not finished when the panel paints, so the mark
visibly pops in a beat after the panel it sits on — which reads as broken.
Shrink it and inline it (a 128px webp is ~1.5KB, ~2KB as base64):
```bash
sips -Z 128 logo.jpg --out /tmp/pl.png && cwebp -q 82 /tmp/pl.png -o /tmp/pl.webp
python3 -c "import base64,pathlib;print('data:image/webp;base64,'+base64.b64encode(pathlib.Path('/tmp/pl.webp').read_bytes()).decode())"
```
Only inline the *preloader's* copy. Inlining full-size art on every page is how
you trade a fast first paint for a fat HTML document.

**Reveal by sliding the panel up, not by fading it.** A fade cross-dissolves into
the hero and reads as a flash; a slide uncovers the hero from underneath.
```css
.preloader{position:fixed;inset:0;background:var(--ink);z-index:200;display:grid;place-items:center;
  transform:translateY(0);transition:transform .62s cubic-bezier(.76,0,.24,1),visibility .62s}
.ready .preloader{transform:translateY(-100%);visibility:hidden}
.pl-in{display:grid;justify-items:center;gap:14px}
.pl-in img{width:64px;height:64px;border-radius:9px;display:block}
.pl-row{display:flex;align-items:center;gap:12px}
.pl-bar{width:150px;height:3px;background:rgba(255,255,255,.16);border-radius:2px;overflow:hidden}
.pl-bar i{display:block;height:100%;width:100%;background:var(--accent);transform-origin:left;
  transform:scaleX(var(--pl-p,.08));transition:transform .2s var(--ease)}   /* counts real work */
.pl-spin{width:14px;height:14px;flex:none;border-radius:50%;
  border:2px solid rgba(255,255,255,.18);border-top-color:var(--accent);animation:plspin .7s linear infinite}
@keyframes plspin{to{transform:rotate(360deg)}}
@media (prefers-reduced-motion:reduce){.preloader{display:none}}
```
```js
var go=function(){
  document.documentElement.classList.add('ready');
  var pl=document.getElementById('preloader');
  if(pl) setTimeout(function(){pl.remove();},600);   /* stop it eating clicks */
};
/* WHEN to call go(): the first-screen gate (#curtain-lift); `load` is the wrong signal. The installer
   (~/money/_tools/add-preloader.py) writes the gate, which publishes window.__preProgress */
var bar=document.querySelector('.pl-bar i');
var tick=setInterval(function(){ if(bar) bar.style.setProperty('--pl-p', window.__preProgress||.08); },120);
__whenFirstScreenReady(function(){ clearInterval(tick); go(); });
setTimeout(go,1200);                                  /* never leave the hero hidden */
```
(This recipe used to dismiss on `window.load` with a timed 1.1s bar fill. Both were wrong:
[#preloader](#preloader) has why.)
The two loading spinners here (`plspin`, and a form-submit spinner) are the ONLY
sanctioned `animation:…infinite` on a build. They are progress indicators, not
decoration, and are exempt from the no-pulse rule.

**Homepage only, unless asked.** A preloader on every internal click is a tax on
navigation, not a flourish. Adam explicitly reverted a site-wide version.

---

## Hero stamp / seal that interrupts a divider {#seal}
A circular stamp straddling the hero's bottom divider is a cheap, high-value
signature element. Three things make or break it.

**1. Give it a knockout ring in the page background colour** so it reads as
embedded and the divider visually stops against it, rather than the tape running
underneath a floating disc:
```html
<circle cx="100" cy="100" r="100" fill="#FBFAF6"/>   <!-- knockout, page bg -->
<circle cx="100" cy="100" r="88" fill="none" stroke="#16181A" stroke-width="2"/>
```

**2. Anchor it to the DIVIDER, not to the hero's box.** If the divider is a curved
wave, the hero's `bottom` edge and the line you actually see are tens of pixels
apart at the stamp's horizontal position — anchoring to the box put the stamp
almost entirely below the visible tape. Lift it to the curve, then hang a third
of its OWN height below:
```css
.seal{position:absolute;right:clamp(14px,5vw,86px);bottom:clamp(30px,4.6vw,66px);
  transform:translateY(33%);z-index:5;width:clamp(96px,11vw,150px);pointer-events:none}
```
`translateY(%)` resolves against the element's own size, so the 2/3-on / 1/3-off
split holds at every width; a percentage `bottom` would resolve against the hero
and drift. Ensure `.hero` is NOT `overflow:hidden` or the overhang is clipped —
move the clip to the background layer (`.hero-bg{overflow:hidden}`) so photos
still crop.

**3. Curved text needs room on BOTH sides of its band.** Set the `textPath` radius
so the glyph band sits centred between the inner disc and the outer rule. Rotated
glyphs on the diagonals reach further out than the ones at top-centre, so text
that looks clear at 12 o'clock can still touch the ring at 2 o'clock.

**Measuring curved text: `getBBox()` LIES.** On a `<text>` containing a
`<textPath>` it returns the layout box, not where the glyphs land — it will
happily report an unchanged radius after you have moved the arc. Use
`getExtentOfChar(i)` per character (still axis-aligned boxes of rotated glyphs,
so it over-reports the outer radius), and for a real verdict clone the SVG into a
420px box and look at it:
```js
const c=document.querySelector('.seal svg').cloneNode(true);
const w=document.createElement('div');
w.style.cssText='position:fixed;left:40px;top:40px;width:420px;height:420px;z-index:9999;background:#FBFAF6';
c.style.cssText='width:100%;height:100%'; w.appendChild(c); document.body.appendChild(w);
```

---

## Hero scrim, readable text over a bright photo {#hero-scrim}

A bright hero photo (beige house, pale sky, snow, sand) eats hero copy. The wrong
fix is darkening the whole image: it kills the photo you chose the hero for. The
right fix is a **feathered radial-gradient anchored under the text block**, as its
own layer between the photo and the copy, so the text sits on contrast while the
rest of the image stays bright.

a landscaping client hero (2026-07-23) needed two passes before it read cleanly. Once the
scrim carries the contrast, **lighten the base full-bleed overlay** or the hero
goes muddy.

```html
<section class="hero">
  <img class="hero-photo" src="assets/hero.jpg" alt="">
  <div class="hero-scrim" aria-hidden="true"></div>
  <div class="hero-copy"> ... </div>
</section>
```

```css
.hero{position:relative;isolation:isolate}
.hero-photo{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}

/* base full-bleed overlay: keep it LIGHT once the scrim exists */
.hero::before{content:"";position:absolute;inset:0;background:rgba(20,33,26,.18);z-index:1}

/* the scrim: feathered, anchored under the text block (desktop = left/lower third) */
.hero-scrim{
  position:absolute;inset:0;z-index:2;pointer-events:none;
  background:radial-gradient(145% 108% at 30% 80%,
    rgba(20,33,26,.92) 0%,
    rgba(20,33,26,.30) 56%,
    transparent 80%);
}
.hero-copy{position:relative;z-index:3}

/* mobile: hero text is bottom-anchored, so a full-width bottom ramp beats a radial */
@media (max-width:760px){
  .hero-scrim{
    background:linear-gradient(to top,
      rgba(20,33,26,.94) 0%,
      rgba(20,33,26,.72) 34%,
      rgba(20,33,26,.20) 66%,
      transparent 100%);
  }
}
```

Tune the `at X% Y%` origin to wherever the copy actually sits. Swap `20,33,26` for
the brief's ink. This is a readability layer, not a glow: it must stay a neutral
dark, never an accent tint.

---

## Ghost button, inverts to solid white on hover {#btn-invert}

Adam's stated preference for an outline/ghost button over a dark hero: on hover it
**inverts to a solid white fill with dark text** rather than lightening or glowing.
Clean, high-contrast, and it reads as a real state change on a photo background.

```css
.btn-invert{
  background:transparent;
  color:var(--bone);
  border:1.5px solid rgba(255,255,255,.55);
  transition:background .18s ease,color .18s ease,border-color .18s ease;
}
.btn-invert:hover,
.btn-invert:focus-visible{
  background:#fff;
  color:var(--ink);
  border-color:#fff;
}
```

No colored box-shadow on hover: elevation shadows stay neutral dark, per the
no-glow rule.


---

## `<button class="btn">` — the UA `buttonface` trap {#btn-ua}
*Learned the hard way on a junk-removal client, 2026-07-28. Shipped a white-on-white button.*

A `.btn` class written for `<a>` almost never declares a `background`, because
anchors have none. The moment you reuse it on a real `<button>`, the browser's
own stylesheet fills it with `buttonface` (light grey), and light button text
becomes invisible.

**The symptom is a button that looks white-on-white and only in the one place
you used a real `<button>`.** Every anchor version looks fine, which is why it
survives review.

```css
/* whenever .btn can land on a <button>, not just an <a> */
button.btn{
  background:transparent;              /* kills UA buttonface */
  font-family:inherit;                 /* UA also overrides font */
  cursor:pointer;
  -webkit-appearance:none;appearance:none;
}
button.btn-primary{background:var(--accent);color:var(--ink)}
button.btn-ghost{color:var(--fg);border-color:var(--line)}
```

**Rule:** any shared button class must set `background`, `font-family` and
`appearance` explicitly, or be documented as anchor-only. Grep for
`createElement('button')` and `<button class="btn` before shipping.

---

## Fixed mobile action bar — iOS + Android safe area {#actionbar}
*Two separate bugs, two separate engines. Both present as the bar "hovering".*

A fixed call/text/quote bar is the highest-converting element on a local-service
phone page. It has five failure modes: four that look like a floating bar, and
one where it vanishes outright.

### 1. Content scrolls underneath it
`position:fixed` removes it from flow, so nothing reserves its height and the
last of the page hides behind it.

```css
:root{--actionbar-h:60px}
@media (max-width:800px){
  body{padding-bottom:calc(var(--actionbar-h) + var(--sa-max-bottom))}
}
```

### 2. iOS — the safe-area strip renders in the WRONG COLOUR
On iOS, `env(safe-area-inset-bottom)` is **0 while the browser toolbar is
visible** and jumps to ~34px the moment it hides on scroll. If the bar draws its
dividers from a grid `gap` over a container background, that inset suddenly
paints a 34px band **in the divider colour** under the buttons. It reads exactly
like the bar is floating above a gap.

```css
/* WRONG: container bg shows through the safe-area padding */
.actionbar{background:var(--line);gap:1px;padding-bottom:env(safe-area-inset-bottom)}

/* RIGHT: bar bg matches the buttons; dividers come from borders */
.actionbar{background:var(--surface);gap:0}
.actionbar a + a{border-left:1px solid var(--line)}
```

### 3. Chrome Android — never put a safe-area inset in `padding`
Chrome's [edge-to-edge guide](https://developer.chrome.com/docs/css-ui/edge-to-edge)
states it directly: when Chrome detects `env(safe-area-inset-*)` inside a
`padding`, it drops off its fast path and **will not slide its bottom chin
away**. Use the *static* `safe-area-max-inset-bottom` for padding and let a
negative `bottom` track the live inset.

```css
:root{
  /* nested fallback: Chrome 135+ gets max-inset; iOS falls back to the live
     inset; everything else gets 0 */
  --sa-max-bottom:env(safe-area-max-inset-bottom, env(safe-area-inset-bottom, 0px));
}
.actionbar{
  padding-bottom:var(--sa-max-bottom);
  bottom:calc(env(safe-area-inset-bottom, 0px) - var(--sa-max-bottom));
}
```

### 4. Match the breakpoints of everything that shares the corner
A back-to-top FAB offset at `760px` while the bar appears at `800px` leaves a
40px-wide window where they overlap. **Any two fixed elements that avoid each
other must use the same breakpoint and the same height variable.**

```css
@media (max-width:800px){          /* SAME query as the bar */
  .to-top{bottom:calc(var(--actionbar-h) + var(--sa-max-bottom) + 12px)}
}
```

### 5. The bar DISAPPEARS on an upward scroll (iPhone)
*Three rounds on screenrepair-demo, 2026-08-04. Two confident fixes, both wrong, in
opposite directions.*

**The symptom names the cause.** Present while scrolling DOWN, gone while
scrolling UP, and about the **last direction, never the scroll position**. Only
one thing on a phone behaves that way: the browser's own bottom toolbar, which
hides on a downward scroll and slides back in on an upward one. Nothing the page
does is direction-sensitive, so if a user describes direction, stop looking at
the page. **Ask "direction or position?" first: it is the single question that
separates a browser-chrome problem from a page problem.**

No desktop engine reproduces it. Every emulator measurement said pinned, opaque,
hit-testable and flush at every scroll position while the phone disagreed.

**Two derivations of the offset, both wrong:**

```js
innerHeight - visualViewport.height     // read 0 on iOS Chrome -> bar stayed buried
```
The toolbar overlays without changing anything that formula can see.

```css
.actionbar{bottom:calc(100lvh - 100dvh)}   /* lifted it FAR too high */
```
`lvh - dvh` is the **total** chrome that hides on scroll, top bar **and** bottom
bar. Only the bottom part obscures this element, so it over-lifts by roughly the
top bar's height. **There is no CSS unit for "bottom chrome only"**, which makes
this a dead end rather than a tuning problem.

**The fix is to stop deriving the cause and close a loop on the effect.** Measure
where the bar *actually renders* against the bottom of the visible area and
correct by the error. It needs no theory about which viewport anything is
anchored to, and self-corrects whether the browser under- or over-reports.

```js
const vv = window.visualViewport, bar = document.querySelector('.actionbar');
if (vv && bar) {
  // Read the offset back out of the DOM. A version that tracked it in a
  // variable could not recover once the two desynced: it computed the right
  // correction, saw its own counter already equalled it, skipped the write, and
  // stayed stuck forever -- indistinguishable from the bug it fixes.
  const current = () => {
    const t = getComputedStyle(bar).transform;
    const m = t && t !== 'none' && t.match(/matrix\(([^)]+)\)/);
    return m ? -Math.round(parseFloat(m[1].split(',')[5])) : 0;
  };
  const place = () => {
    if (vv.scale > 1.01) { if (current()) bar.style.transform = ''; return; }
    const max = document.documentElement.scrollHeight - innerHeight;
    if (scrollY < 0 || scrollY > max + 1) return;   // rubber-band reports nonsense
    // both are in layout-viewport coordinates, so they are directly comparable
    const err = Math.round(bar.getBoundingClientRect().bottom
                           - (vv.offsetTop + vv.height));
    if (Math.abs(err) < 1) return;
    const next = Math.min(200, Math.max(0, current() + err));
    if (next !== current()) bar.style.transform = next ? `translateY(${-next}px)` : '';
  };
  vv.addEventListener('resize', place);
  vv.addEventListener('scroll', place);
  addEventListener('scroll', place, { passive: true });
  place();
}
```

**Test a feedback loop by INJECTING a wrong value, both directions.** Set
`translateY(-90px)` (too high) and `translateY(70px)` (buried), fire a tick, and
assert it returns flush each time. The bookkeeping bug above passed every other
check and only failed this one.

**When you cannot measure the device, put the measurement ON the device.** A
readout behind `?barinfo=1`, pinned to the TOP so it cannot suffer whatever the
bottom is suffering, printing `innerHeight`, `visualViewport.height/offsetTop`,
the bar's rect, its computed transform, the scroll direction, and a plain
`VISIBLE: yes/no`. One screenshot beats three inferences.

---

## A flex row that becomes a column at a breakpoint {#direction-flip}

**The bug.** Reported as *"mobile has alot of stuff cut off sidways and i cant scroll
or anything to get to it."* Measured: the card's main column rendered **6,972px inside
a 362px card**, with 6,627px clipped away by the card's own `overflow:hidden`. Every
page-level overflow check read a clean `0px`, because nothing scrolled — it was simply
gone.

**The cause.** One declaration, correct in one direction and wrong in the other:

```css
.chead{ display:flex; align-items:flex-start; }   /* desktop ROW: top-aligns 2 columns */

@media (max-width:720px){
  .chead{ flex-direction:column; }                /* now flex-start governs WIDTH */
}
```

In a row, `align-items` is vertical. Flip to a column and the **same property is now
horizontal**, so children stop stretching to the parent's width and are sized to their
own `max-content` instead. Nothing warns you, and the two things you would reach for
both fail:

- `flex:1 1 auto` governs the **main** axis, which is now vertical. Irrelevant to width.
- `min-width:0` only helps something that is being **shrunk**. This is being **sized to
  content**, so there is nothing to shrink.

**The fix** — reset the alignment in the branch that flips the direction:

```css
@media (max-width:720px){
  .chead{ flex-direction:column; align-items:stretch; }
  /* a child that must keep its own width uses align-self, which beats align-items */
  .cside{ align-self:flex-start; }
}
```

**This is the flex twin of the `0fr` submenu bug** (see
[#submenu](#submenu)): there, `align-items:center` leaked in from the desktop nav row
and sized a grid item to its content so it could never collapse into a 0px track. Same
mechanism, same cause, different axis. Whenever a component changes `flex-direction` or
`grid-auto-flow` at a breakpoint, **re-read every alignment property on it** and ask
which axis it now points at.

**Verify it, do not eyeball it.** A component wider than its container inside a
clipping ancestor is invisible to every page-level check:

```js
// nearest CLIPPING ancestor, then test the element against ITS edges
const clipperOf = el => { let n = el.parentElement;
  while (n && n !== document.documentElement) { const c = getComputedStyle(n);
    if (c.overflowX === 'auto' || c.overflowX === 'scroll') return null;   // reachable
    if (c.overflowX === 'hidden' || c.overflowX === 'clip') return n;
    n = n.parentElement; } return null; };
```

Full gate with its six tuned exclusions: `scripts/audit-rendered.js` → `clipped-overflow`.

---

## Long labels in a pill: two rules that both have to be true {#pill-truncate}

A single over-long link pill overflowed its row and was clipped. Two separate facts:

1. **`flex-wrap` moves items to a new line, it cannot break one item.** One pill wider
   than the row overflows no matter how the parent wraps.
2. **`text-overflow:ellipsis` cannot reach a bare text node inside an `inline-flex`
   box** — the text becomes an anonymous flex item. The property looks correct in the
   stylesheet and does nothing.

```css
.weblink, .chiplink{ max-width:100%; min-width:0 }              /* cap the pill */
.weblink .lbl, .chiplink .lbl{                                   /* truncate the LABEL */
  overflow:hidden; text-overflow:ellipsis; white-space:nowrap; min-width:0 }
```

```html
<a class="chiplink"><span class="lbl">very-long-label-here</span></a>
```

**And never let a short load-bearing fact sit after free text in a truncating chip.**
`Next: <free text> by <date> (overdue)` ate the date, the time and the overdue flag on
every phone, and looked fine doing it, because a working ellipsis is what truncation is
supposed to look like. Give the short fact its own chip.

---

## Photo wall — uniform grid, never `column-count` {#photo-wall}
*a junk-removal client shipped a genuinely ugly section this way.*

CSS multi-column looks like free masonry until real client photos arrive with
wildly different aspect ratios (portrait phone shots next to landscape). Add a
`max-height` clamp to control the height and you get columns of wildly different
lengths with a dead zone below the short ones.

```css
/* WRONG */
.wall{column-count:6;max-height:430px;overflow:hidden}

/* RIGHT — every cell identical, bottom edge always straight */
.wall{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}
.wall figure{margin:0;aspect-ratio:4/5;border-radius:8px;overflow:hidden}
.wall figure picture{display:contents}     /* <picture> would break the fill */
.wall img{width:100%;height:100%;object-fit:cover;display:block}
/* cap the visible rows, reveal the rest via a link to the gallery page */
.wall:not(.all) figure:nth-child(n+13){display:none}
@media (max-width:1000px){.wall{grid-template-columns:repeat(4,1fr)}}
@media (max-width:600px){
  .wall{grid-template-columns:repeat(3,1fr)}
  .wall figcaption{opacity:0}   /* never burn captions over mobile thumbnails */
}
```

**Two rules that came out of client feedback:**
- **Never show captions permanently over mobile thumbnails.** At thumbnail size
  the text covers the photo and the user cannot tell the cell is tappable. Photo
  only; the caption belongs in the opened viewer.
- Past ~15 photos, stop toggling in place and **link to a real gallery page**.

---

## Gallery page — filters + spotlight viewer {#gallery}

When a client has 30+ real job photos, they are the strongest proof asset on the
site and deserve their own indexable page: grouped by trade, filterable, each
opening in a viewer. Self-contained, no library.

```css
.ggrid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
.gcell{margin:0;position:relative;aspect-ratio:4/5;overflow:hidden;cursor:zoom-in}
.gcell img{width:100%;height:100%;object-fit:cover;transition:transform .5s}
.gcell:hover img,.gcell:focus-visible img{transform:scale(1.06)}
.glb{position:fixed;inset:0;z-index:300;background:rgba(0,0,0,.96);display:none;place-items:center}
.glb.on{display:grid}
@media (max-width:700px){.ggrid{grid-template-columns:repeat(2,1fr)}}
```

```js
(function(){
  var cells=[].slice.call(document.querySelectorAll('.gcell')), live=[], idx=0;
  var lb=document.createElement('div'); lb.className='glb';
  lb.setAttribute('role','dialog'); lb.setAttribute('aria-modal','true');
  lb.innerHTML='<button class="glb-x">&#10005;</button><button class="glb-p">&#8249;</button>'+
               '<button class="glb-n">&#8250;</button><figure><img alt="">'+
               '<figcaption></figcaption><span class="glb-i"></span></figure>';
  document.body.appendChild(lb);
  var im=lb.querySelector('img'), cap=lb.querySelector('figcaption'), cnt=lb.querySelector('.glb-i');
  function show(){
    var c=live[idx], s=c.querySelector('img');
    im.src=s.currentSrc||s.src; im.alt=s.alt;      // currentSrc keeps the <picture> choice
    cap.textContent=c.dataset.cap;
    cnt.textContent=(idx+1)+' / '+live.length;
  }
  function open(i){
    live=cells.filter(function(c){return c.closest('.gsection').hidden!==true}); // respect the filter
    idx=live.indexOf(cells[i]); if(idx<0){live=cells;idx=i;}
    show(); lb.classList.add('on'); document.body.style.overflow='hidden';
    lb.querySelector('.glb-x').focus();
  }
  function close(){lb.classList.remove('on');document.body.style.overflow='';}
  function step(d){idx=(idx+d+live.length)%live.length;show();}
  cells.forEach(function(c,i){
    c.addEventListener('click',function(){open(i)});
    c.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();open(i)}});
  });
  lb.querySelector('.glb-x').addEventListener('click',close);
  lb.querySelector('.glb-p').addEventListener('click',function(e){e.stopPropagation();step(-1)});
  lb.querySelector('.glb-n').addEventListener('click',function(e){e.stopPropagation();step(1)});
  lb.addEventListener('click',function(e){if(e.target===lb)close()});
  addEventListener('keydown',function(e){
    if(!lb.classList.contains('on'))return;
    if(e.key==='Escape')close();
    if(e.key==='ArrowLeft')step(-1);
    if(e.key==='ArrowRight')step(1);
  });
})();
```

**Details that matter:** `tabindex="0"` + Enter/Space on each cell (keyboard
parity), `currentSrc` so the viewer reuses the already-decoded responsive
source, filter-aware prev/next (the counter must read `1 / 7` when a filter is
on, not `1 / 30`), and `overflow:hidden` on body while open. On mobile the
viewer must clear the fixed action bar: `padding-bottom:calc(var(--actionbar-h) + var(--sa-max-bottom))`.

---

# Components learned on the portfolio build (2026-07-31)

## Lightbox: `max-height:100%` silently does nothing

A lightbox rendered a 2000x3000 frame at **1360x2040 inside a 661px viewport**.
The user reported it as "a super zoomed in random crop", which is exactly what it
looks like.

Cause: the image's parent was a grid item with an **indefinite height**, and a
percentage `max-height` against an indefinite height resolves to `none`. The rule
was in the stylesheet, looked correct, and had never applied.

```css
/* WRONG: max-height resolves to nothing, image overflows massively */
.lb-img     { display:grid; place-items:center; min-height:0 }
.lb-img img { max-width:100%; max-height:100%; object-fit:contain }

/* RIGHT: size the BOX definitely, let object-fit letterbox inside it */
.lb-img     { position:relative; min-height:0; overflow:hidden }
.lb-img img { position:absolute; inset:0; width:100%; height:100%;
              object-fit:contain; max-width:none; max-height:none }
```

Verify by opening several frames at different native ratios and asserting the
painted box fits inside its container. Do not eyeball one landscape image.

## Film strip: perforations are ROUNDED RECTANGLES

Every CSS film strip on the internet uses `radial-gradient(circle ...)` for the
sprocket holes, and that single wrong shape is most of why they read as clip art.
Real 35mm perfs (Kodak KS-1870) are rounded rects, ~2 x 2.8mm.

Cut them with a mask so the band behind shows through the holes rather than
painting a lighter colour to fake them:

```css
.strip{
  --perf:url("data:image/svg+xml;charset=utf-8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='34' height='14'%3E%3Crect x='7' y='2' width='20' height='10' rx='2.4' fill='%23000'/%3E%3C/svg%3E");
  -webkit-mask-image:linear-gradient(#000 0 0),var(--perf),var(--perf);
  mask-image:linear-gradient(#000 0 0),var(--perf),var(--perf);
  mask-size:100% 100%,34px 14px,34px 14px;
  mask-position:0 0,0 4px,0 calc(100% - 4px);
  mask-repeat:no-repeat,repeat-x,repeat-x;
  mask-composite:exclude;
}
```

**The film base must contrast with its band.** A near-black base on an ink band
means the rebates, strip edges and perforations are all black on black and simply
cannot be seen. A white base reads as a contact print on a light table.

Frames butt together with a thin rebate (`border-inline`), never a grid `gap`.

## Polaroid: the giveaway is an even border

A real SX-70 print is 88 x 107mm around a 79 x 79mm **square** image: sides and
top ~4.5mm, chin ~24mm. Getting that one ratio right is most of the effect.

```css
.pol            { padding: 5.1% 5.1% 27.3%; transform: rotate(var(--rot,0deg)) }
.pol > .frame   { aspect-ratio: 1 }
```

Set `--rot` per instance so a cluster never lines up, and overlap them on a grid
row rather than laying them out as three equal columns.

**A polaroid can carry meaning, not just texture.** On a page about the portfolio build images,
three of them clearing from a flat grey-green at staggered delays as the band
enters the viewport *demonstrates* the paragraph instead of decorating it. A real
SX-70 clears from grey-green, not from black, and it clears unevenly.

## Multi-row marquee: run the middle row backwards

Three rows all drifting the same way reads as a conveyor belt: the eye locks onto
one photograph and rides it. Counter-run the middle row and the wall reads as
moving. Vary the row heights too, or three rows become one striped block, and
seed each row at a different scroll offset so the vertical seams never line up
into a grid.

One rAF loop drives every row. Three loops is three times the per-frame work for
nothing. See `scroll-performance.md` §1 for the `scrollLeft` rounding trap that
will otherwise freeze whichever row you gave the slowest speed.

## Embedded video: match the band and drop the chrome

To make a film read as part of the page rather than an embed sitting on it:
frame it at the video's **exact** aspect ratio, `autoplay muted loop playsinline`,
no `controls`, background matching the band, and a feathered mask on the edges.

```css
.film   { aspect-ratio: 16/9; background: var(--bg) }
.film-v { mask-image: radial-gradient(126% 132% at 50% 50%, #000 66%, transparent 100%) }
```

A frame ratio that does not match the film crops it before it reaches the screen:
a 16:9 film in a 2.4:1 frame under `object-fit:cover` loses 26%.

Sound is opt-in, and the toggle **syncs to the element** via `volumechange`, never
to its own state. Pause the video when it leaves the viewport.

<a id="section-bg"></a>
## A scroll-following section background: sticky, never fixed

A background image that follows the scroll behind a long list (a catalogue where
hovering a row swaps the image) has three candidate positions and two of them are
wrong.

- `absolute` pins it to the top of the section, so it scrolls out of view while
  you are still reading the list.
- `fixed` follows correctly **but is positioned against the VIEWPORT and is not
  clipped by its section at all.** This hides while the element only appears on
  hover. The moment it is given a resting image it covers every band below,
  including the contact section and the footer, and it also shows through above
  the section. Both reported as separate bugs; one cause.
- `sticky` follows the scroll exactly like fixed and is bounded by its parent.

```css
.band{position:relative; overflow:clip}
.band .bg{position:sticky; top:0; height:100vh; margin-bottom:-100vh; z-index:0}
```

The negative margin cancels the 100vh the element would occupy in flow.

**`overflow:clip`, not `overflow:hidden`.** `hidden` creates a scroll container,
which breaks the very stickiness it is meant to bound. `clip` does not, so sticky
still resolves against the viewport and keeps working. Verify BOTH behaviours:
that it stays pinned mid-list, and that it is gone below the section.

Related trap: `getBoundingClientRect()` does not account for clipping by an
ancestor, so a clipped element still reports its full box. Confirm containment
with a screenshot, not a measurement.

<a id="svg-specificity"></a>
## Styling SVG children: match the element or lose to the container rule

`.chart .layer rect { fill:none; stroke:currentColor }` is specificity (0,2,1).
A later `.chart .bar { fill:#333 }` is (0,2,0) and **loses**, so every bar renders
as a hollow outline while the CSS looks correct.

Add the element to tie the specificity so source order decides:
`.chart .layer rect.bar { ... }`. Same family as the duplicate-selector bug: when
a rule that plainly should apply does not, count specificity before rewriting it.

---

## <a id="film"></a>Embedded promo film (autoplay, loop, and controls that actually work)

Shipped on the truck client 2026-08-01. Adam reported it twice as "locked", and it
was two independent causes.

### Never chamfer a corner of an element that owns controls

`clip-path` clips the **hit region**, not just the pixels. A 34px bottom-left
chamfer on the `.film` wrapper cut away exactly where the native play/pause button
sits. Everything else worked, the video autoplayed, and the whole player read as
frozen because the one control anyone reaches for first was dead.

```css
/* WRONG: the bottom-left chamfer eats the play button */
.film{clip-path:polygon(0 0,calc(100% - 34px) 0,100% 34px,100% 100%,34px 100%,0 calc(100% - 34px))}
/* RIGHT: chamfer the top only, away from the control strip */
.film{clip-path:polygon(0 0,calc(100% - 34px) 0,100% 34px,100% 100%,0 100%)}
```

Verify with `elementFromPoint` at each control, not by looking:

```js
const r = v.getBoundingClientRect();
for (const [k,[x,y]] of Object.entries({
  'play':       [r.left+16,  r.bottom-16],   // the one that gets clipped
  'timeline':   [r.left+r.width/2, r.bottom-14],
  'fullscreen': [r.right-20, r.bottom-16],
})) console.log(k, document.elementFromPoint(x|0, y|0)?.tagName);  // want VIDEO
```

### `python3 -m http.server` cannot serve a seekable video

It does not implement HTTP Range: a range request comes back `200` with the whole
file and no `Accept-Ranges`, so the browser cannot seek and the scrubber snaps
back to 0. **This is not a site bug and Netlify supports Range**, but locally it is
indistinguishable from a broken player. Preview with the vendored server:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/preview.py 8155 .
curl -sI -H "Range: bytes=0-99" http://localhost:8155/assets/promo.mp4   # want 206
```

### Markup and the sound toggle

Autoplay muted with real controls, and a sound button at the **top** so it can
never overlap the scrubber. Sync it off the ELEMENT via `volumechange`: the native
controls can mute too, and a button tracking only its own clicks drifts out of step.

```html
<div class="film">
  <video autoplay muted loop playsinline controls preload="auto" poster="...">
    <source src="/assets/promo.mp4" type="video/mp4">
  </video>
  <button class="film-snd" aria-pressed="false" aria-label="Unmute the film">…</button>
</div>
```
```js
b.addEventListener('click', () => { v.muted = !v.muted; if (!v.muted) v.play(); });
v.addEventListener('volumechange', () => {
  const on = !v.muted && v.volume > 0;
  b.setAttribute('aria-pressed', on ? 'true' : 'false');
});
v.play().catch(() => {});   // autoplay is refused on some setups; fail visibly, not silently
```

---

## <a id="totop"></a>Back-to-top with a scroll-progress ring

**This shipped as a dead feature**: seven CSS rules, six JS references, and no
markup at all. The existing dead-feature check only ran one direction (does every
control have a handler) and is blind to the inverse. Run both:

```python
# every handler must have markup somewhere
sels = set(re.findall(r"\$\$?\('([.#\[][^']+)'\)", js))
missing = [s for s in sels if class_of(s) not in all_html]
```

The ring is a second `<svg>` inside the button, so a generic `.totop svg{width:21px}`
sizes it like the icon. Scope it:

```css
.totop .ring{position:absolute;inset:0;width:100%;height:100%;transform:rotate(-90deg)}
.totop .ring circle{fill:none;stroke:var(--amber);stroke-width:2.5;stroke-dasharray:var(--dash,0 999)}
```
```js
const RING = 2 * Math.PI * Number(ring.getAttribute('r'));
ring.style.strokeDasharray = (RING * pct).toFixed(1) + ' 999';
```

On mobile it must clear the fixed action bar: `bottom:calc(72px + env(safe-area-inset-bottom,0px) + .75rem)`.

---

## Nav loading state (2026-08-01: both live sites had it broken, in the same way)

Three faults, all invisible in source review and in a screenshot:

1. **The loading bar shared an element with the scroll progress.** `.prog` has its
   width/transform rewritten inline on the very next scroll frame, so a
   class-driven loading animation on it is wiped instantly. **Give the loading
   bar its own element.**
2. **`.pending` was set by JS with no CSS rule at all.** A dead feature: the class
   went on, nothing rendered, every verifier passed.
3. **No `pageshow` reset**, so a bfcache back-button could leave a spinner
   running on a button indefinitely.

```css
/* its own element, never .prog */
.navload{position:fixed;inset:0 0 auto;height:3px;z-index:130;pointer-events:none;
  opacity:0;transition:opacity .2s}
.navload i{display:block;height:100%;width:100%;background:var(--accent);
  transform:scaleX(0);transform-origin:left}
.navload.on{opacity:1}
.navload.on i{animation:navload 8s cubic-bezier(.12,.72,.26,1) forwards}
@keyframes navload{0%{transform:scaleX(0)} 12%{transform:scaleX(.32)}
  40%{transform:scaleX(.62)} 75%{transform:scaleX(.84)} 100%{transform:scaleX(.94)}}
```

```js
function reset(){ if(pending){pending.classList.remove('pending');pending=null;}
  if(bar){bar.classList.remove('on');
    var i=bar.querySelector('i'); if(i){i.style.animation='none';void i.offsetWidth;i.style.animation='';}} }
document.addEventListener('click', function(e){
  var a=e.target.closest('a[href]');
  if(!a||e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey) return;
  if(a.target==='_blank'||a.hasAttribute('download')) return;
  if(/^(#|tel:|mailto:|javascript:)/.test(a.getAttribute('href')||'')) return;
  if(a.origin&&a.origin!==location.origin) return;
  reset(); pending=a; a.classList.add('pending'); if(bar) bar.classList.add('on');
});
addEventListener('pageshow',reset); addEventListener('pagehide',reset); addEventListener('popstate',reset);
```

**Exercise it, do not assume:** click and assert exactly one pending; click a
second link and assert the first cleared and the count is still one; scroll and
assert the bar is still on (that is the shared-element bug); fire `pageshow` and
assert zero. Block navigation for the test in the **bubble** phase, not capture,
or your own `defaultPrevented` guard makes the handler bail and the test reads as
a failure.

**A rotation-only spinner is not the banned infinite animation.** The
no-perpetual-motion rule targets decorative pulse/breathe/shimmer. Encode that in
the gate: allow `infinite` only when the referenced keyframes are pure rotation.

## Page reveal (preloader)

An ink curtain painted by CSS immediately (so there is no flash of unstyled
content), with a **hard cap** so a slow asset can never strand a visitor on a
blank screen. `display:none` under `prefers-reduced-motion`. All content stays in
the markup, so crawlers and JS-off visitors never see it. This entry used to
remove it on `window.load`; that's wrong (see [#preloader](#preloader)). When it
lifts is the one rule at [#curtain-lift](#curtain-lift).

<a id="header-solid-trip"></a>
## The transparent header must solidify from CONTENT, not a fixed scroll distance

A constant trip point cannot be right for both a tall home hero and a short
inner-page header. Measured on a live client site: the trip was `utilH + 70`
(110px), but the breadcrumb slid under the bar at ~92px, so for roughly 18px of
scroll the crumb passed beneath a **transparent** bar and collided with the
brand lockup. It looked fine on the home page and broke on all 19 others.

Derive it from the first line of hero text instead:

```js
var solidH = 84, GAP = 14;                 // solid bar height, clearance
var measure = function () {
  var first = document.querySelector(
    '.hero .eyebrow, .phero .crumb, .crumb, .hero h1, .phero h1');
  if (!first) return;
  var top = first.getBoundingClientRect().top + scrollY;   // document-relative
  trip = Math.max(8, Math.min(utilH + 70, top - solidH - GAP));
};
measure(); addEventListener('resize', remeasure); addEventListener('load', remeasure);
```

Result across 21 pages: home 110 (keeps its transparent hero), inner pages ~59,
a tight 404 at 17. Zero overlaps anywhere.

**The floor must be 8, not `utilH + 8`.** Holding the bar transparent until the
util strip scrolls away is a constraint the CONTENT does not care about: on a
page whose hero text sits high it forced the trip to 48 when the content needed
17, leaving a 6px window where the crumb passed under a transparent bar.

**Remeasure on `load` and `resize`.** Images and webfonts move hero text after
first paint, and a value measured once is wrong from then on.

<a id="unbuilt-pages-rot"></a>
## Every hand-authored page rots. Regenerate its chrome and CSS from source.

A generator that writes every page except the ones it reads FROM leaves those
frozen. Two on one site:

- **index.html** is where `build.py` reads nav/footer/CSS, so it was never
  rewritten. After CSS moved to `assets/source.css` the homepage kept a stale
  inline snapshot: edit the stylesheet and all 19 other pages update while the
  home page silently does not.
- **404.html** was worse. It carried **42.5KB of pre-split inline CSS** and a
  **4,719-byte nav** against the canonical 1,826-byte one, frozen from whenever
  it was last hand-edited. At 1440px its bar rendered the stacked mobile menu,
  289px tall.

Fix: at the end of the build, loop over the hand-authored pages and rewrite
their critical `<style>`, their stylesheet link, and their nav/util/footer from
the same constants every generated page uses. Idempotent, so it is safe every
run. Grep for pages the generator does not emit and put every one in that list.

### Two things that make the content-derived trip fail on a NEW site

Both hit on the second site the pattern was applied to, and both are silent.

**1. The selector list is site-specific.** One site marks up `.crumb`, the next
`.crumbs`. A list written for the first falls through to `h1` further down the
page and computes a trip that is far too late: 99 where the content needed ~21.
Nothing errors; the bar just solidifies late again. **Verify the selector
actually matches** before trusting the number, and keep the list generous.

**2. Desktop passing does not mean mobile passes.** The bar is a different
height at 390px and the hero text sits differently, so the same trip can be
correct on desktop and wrong on a phone. On the second site desktop was 0
overlaps while mobile was 35, from the same code. **Sweep both viewports.**

Expose the computed value as `nav.dataset.trip`. It costs nothing, and it is
the difference between "the bar feels late" and "trip is 99, should be 21".

---

## <a id="preloader"></a>Preloader / reveal curtain (rewritten 2026-08-05)

Home page only. Brand mark, wordmark, a real progress bar, a spinner; then the
inner block fades and the panel translates Y -101% off the hero.

Install with `~/money/_tools/add-preloader.py <site>` (external CSS/JS) or
`add-preloader-inline.py` (single-file builds). Both emit the corrected pattern
below; do not hand-roll it.

**What dismisses it.** Not `window.load`. That waits for every below-fold image
and does not reliably wait for fonts, so the curtain is slow *and* still lets the
typeface swap after the reveal. Gate on the two things that change the first
screen: the font faces the first screen actually renders in (read from computed
styles, NOT `document.fonts.ready`, which waits for the whole document) and the
above-the-fold images decoded.

<a id="curtain-lift"></a>
**When the curtain lifts: the one rule** (every other file points here). Start the gate at
DOMContentLoaded, then lift when the first screen is ready:
- the faces the first screen renders in: `document.fonts.load()` on their computed specs;
- the hero image too, **only when it IS the page's LCP element** (read Lighthouse's
  `lcp-breakdown-insight` `node.selector` per site); when the LCP element is text, fonts only;
- a deadline of its own, a CSS failsafe that slides it away if the script dies, and the
  `<noscript>` rule below;
- never `window.load`, never a `loading="lazy"` image.

How it got here, newest last, and the newest wins where they differ: Aug 5 2026 (this rewrite:
fonts plus above-the-fold images, never `window.load`; `add-preloader.py`'s gate still waits for
both, with a 2500ms deadline), Sep 23 2026 (field lesson #373: the hero image only when it's the
LCP element; on the junk-removal client it was, on the truck client it wasn't), Sep 30 2026 (`load-transitions.md` rule 12: a
server-rendered curtain, lifted at DOMContentLoaded at the earliest), Oct 5 2026
(`signature-pieces.md` 19, the agency site: `document.fonts.load` on the first screen's two specs, a 1000ms
deadline and a 700ms minimum, once per session).
Oct 22 2026 (a client site, a card that hides heavy scenes, 3D and WebGL, rather than fonts): the card waits for every scene's
own "ready" (each piece registers a step), shows on **every load** (Adam: "loading screen preloader should wait for it to
load fully"; once a session let a reload show the 3D film building), its cut-offs count **only visible time** (a
background tab gets no animation frames), and its CSS failsafe stands down once the script runs. Detail and the test:
`load-transitions.md`, "A loading card's cut-off must count only visible time".

**Four things that will bite:**

1. **Never wait on a `loading="lazy"` image.** Nothing scrolls while the curtain
   is up, so it is never fetched, the gate never resolves and the curtain never
   lifts. Deadlock, observed on a junk-removal client-junk.
2. **The gate needs its own deadline.** A gate that *can* hang ships a blank page.
3. **`html{scrollbar-gutter:stable}` is part of the component.** The curtain locks
   scrolling, which removes the scrollbar; restoring it on reveal narrows the
   viewport by 15px and re-wraps every line.
4. **The bar must count something.** `Math.random()` is a lie, and counting
   `document.images` reads near zero because they are lazy. Use the gate's own
   `window.__preProgress`, with a 0.08 floor so it is never empty.

**After the reveal**, warm the rest at idle: flip `loading` to `eager` (that is
what starts the fetch; `decode()` alone never resolves on an unfetched lazy
image) and decode nearest-first. Skip under 900px, or a phone evicts under the
decoded bitmaps and the NEXT decode fails.

**`<noscript>` fallback is mandatory**: `<noscript><style>#preloader{display:none
!important}</style></noscript>`, read from the page's own curtain selector. Never
a `0s`-duration CSS animation, which applies its end state on the first frame and
disables the preloader outright.


<a id="photo-headers"></a>
## Photo headers: solve every one, not just the hero

Solving the home hero to 7:1 and shipping **6 of 7 inner `.phero` headers failing,
worst 2.40:1**, is a real outcome from 2026-08-07. The verifier only looked at one
image.

- A **flat top-to-bottom wash cannot cope** with a bright sky where the copy sits.
  Use a **directional** gradient: dark in the copy column, clear where the photo breathes.
- **The nav needs its own layer.** It spans full width into the bright side of the
  frame, so the side gradient never reaches it — it failed at 3.01:1 while every
  other zone passed. Give `.hdr` its own background so it never depends on the photo.
- Measure the **99th-percentile** pixel. Mean and p95 both pass while the bright
  patches under the headline fail. Target **7:1**, not the 4.5 floor.

```css
.phero-media::after{content:"";position:absolute;inset:0;
  background:linear-gradient(100deg,rgba(8,8,6,.86) 0,rgba(8,8,6,.81) 38%,
    rgba(8,8,6,.40) 64%,rgba(8,8,6,.12) 86%,rgba(8,8,6,.10) 100%),
    linear-gradient(to bottom,rgba(8,8,6,.30) 0,rgba(8,8,6,.06) 16%,rgba(8,8,6,0) 34%),
    rgba(8,8,6,.36)}
```
Gate: `scripts/verify-scrims.py` (hero + every inner header, exit 1 on any zone under target), on a
site with scrimmed hero images and the `assets/img/index.json` image index; without one it exits 0
with a scope message. Its scrim layers are gutter-demo's (`site.css`): copy the site's own stops in.

<a id="header-sizing"></a>
## Header sizing: three bugs that all present as "the logo is broken"

1. **A logo plate's height is its width over its aspect ratio**, so "add padding"
   makes an overflow WORSE. A 5.16:1 mark at 276px wide is 53px of image before any
   padding; measured 71px inside a 64px nav, hanging 3px out of both edges. **Size
   the ROW to the plate**, or cap the width.
2. **If you stack two logo variants for a light/dark swap and then hide one, delete
   the `position:absolute;inset:0` from the survivor.** It fills the padding box and
   ignores padding entirely — which is exactly what "I added padding and it
   overflowed" looks like.
3. **`--hdr-h` (live) and `--hdr-max` (tall) are different variables.** JS publishes
   the current height, which SHRINKS when the utility strip collapses; clearance
   keyed to it is smallest exactly when the header is biggest, so hero copy slides
   under the nav at the top of the page. Also: a `position:fixed` header takes **no
   flow space**, so a `margin-top:calc(-1 * var(--hdr-h))` copied from a sticky
   recipe cancels its own clearance padding to zero. And `align-items:safe flex-end`
   bottom-aligns while refusing to overflow the start edge.

<a id="fr-collapse"></a>
## An `fr` track floors at its child's min-content

`grid-template-rows:1fr -> 0fr` with `.child{height:34px}` resolves the track to
**34px**, so a collapsing header strip never collapses and it looks like the scroll
handler is broken. `fr` tracks carry an automatic minimum of `auto`. Use
**`minmax(0,1fr)` -> `minmax(0,0fr)`** and size the child from padding, never an
explicit height. Same family as the `align-items:center` bug that kept mobile
submenus permanently open.


## Technical diagrams of real objects (added 2026-08-08)

**A diagram can be valid XML, pass every label-collision check, look tidy, and be
completely backwards.** A hung gutter presents its FLAT wall to the fascia and
its ogee face outward. Mine was mirrored, and the roof edge terminated *behind*
the gutter instead of overhanging the trough, so water fell outside it. Wrong in
**four diagrams at once**, and spotted instantly by the client's eye, not by any
gate.

Before drawing any real object, write one sentence down: **which side faces the
building, which way the water goes, which face is decorative.** Then check the
render against that sentence, not against whether it looks neat.

```python
def _kprofile(x, y, inches, ppi, fill, stroke, sw=2, flip=True):
    # flip=True puts the FLAT wall on the left, for a drawing where the house is
    # on the left and the roof falls left to right. Mirror about the centre
    # rather than re-authoring the path.
    X = lambda fr: x + ((1 - fr) if flip else fr) * inches * ppi
```

**A stroke has no interior to fill.** A sagging run drawn as a 15px stroke has no
inside, so a water rect clipped to it renders as a flat line under the pipe.
Build the pool as a real region: a LEVEL top surface (water is level even when
the gutter is not, which is the whole point) closed by the curve sampled
underneath, bounded by the trough's INNER surfaces (centreline ± half the inner
stroke) so the corners taper to nothing ON the surface instead of floating half
way through the pipe wall.

**Auto-tighten the viewBox to measured ink, and clip anything drawn past the
frame.** A viewBox authored wider than its content renders the drawing small
inside its own padding: one diagram went 700 → 400 units wide and finally filled
its column. Rasterise and measure; do not estimate, because text advance widths
are unguessable. And if a layer draws outside the intended frame (county polygons
extending past a cropped map), **clip it** or the tighten measures its real ink
and expands the frame straight back out.

## Maps: change the frame, never the geography

the metro is 1.7 degrees of latitude against 0.8 of longitude, so a true-scale
service map is very tall. **Widen the longitude WINDOW** (more surrounding water
and land in frame) and crop to the towns plus a margin. Never compress
vertically: that distorts real coastline. Aspect went 0.52 → 0.91 with the
geometry untouched.

Reconfirmed: **Census CARTOGRAPHIC boundaries, never TIGER/Line** — the coastal county
measured 336 sq mi against TIGER's 866, because TIGER includes territorial water.
Area-check every ring against the published land area before drawing it.

## One logo everywhere, on a plate where the surface is dark

Two artworks swapped by header state (a plain mark and a keylined one) is a mark
that visibly changes as you scroll, and it was rejected on sight. Ship a single
asset; give it a white rounded plate on dark surfaces. Same fix rescues a navy
crest on a navy footer. The favicon takes a **transparent** background so the
browser's own tab colour shows through.

```css
.brand .mark,.foot-brand .mark{display:inline-flex;background:#fff;
  border-radius:10px;padding:6px 9px}
.hdr.solid .brand .mark{background:transparent;padding:6px 0}
/* position:static on the img is deliberate: an inherited position:absolute
   makes it fill the padding box and ignore the padding entirely. */
```

## `text-align:center` does not centre the box

With `:where(p,li){max-width:70ch}` in force, a `.center` paragraph keeps a 70ch
box pinned left and centres the text inside it, which reads as misaligned under
a centred diagram. Centre the box too, and cover BOTH selectors — the descendant
case and the element-itself case are different, and the second was still broken
after the first fix.

```css
.center :where(p,.lede,h1,h2,h3),
p.center,.lede.center{margin-inline:auto}
```

Diagram captions belong INSIDE the figure as a `<figcaption>`, not as a sibling
`<p>`, so they inherit the figure's capped, centred width.

## Two `<label for>` on one input kills the handler

`querySelector('label[for="x"]')` returns the FIRST match. A descriptive label
above a themed file control meant the filename swap targeted the wrong element,
`lab.querySelector('b')` was null, and the control was silently dead. Select the
styled one (`label.filelabel[for=...]`) and assert exactly one `label[for]` per
input.

## `requestIdleCallback(fn, 1)` throws

The second argument is an options object (`{timeout: 400}`), not a delay. A
number raises `TypeError` and takes the whole callback chain with it — here, the
entire post-load decode warm-up, silently, behind one console error.

---

## Icons: size lives on the ELEMENT, never only in ancestor CSS

Added 2026-08-08 after Adam asked *"this always happens why? plz codify fully"*.
It is one root cause with two faces, which is why it kept being patched locally.

**Blowout.** Size lived only in `.card .go svg{width:15px}`. The first time that
icon appeared in `.icard` it matched no rule, and **an inline SVG with no
intrinsic size expands to fill its flex parent** — ~130px on a 404 page. Shipped
earlier as `.rev .src` putting a 60px chevron on the reviews page.

**Squash.** `.totop svg{width:19px}` was written for the arrow and also matched
the **scroll-progress ring**, a decorative SVG that must be 58px around a 50px
button. It rendered 19px pinned to `inset:-4px` and read as a stray arc.

```python
def icon(name, cls="", size=18):
    c = f"ico {cls}".strip()
    return (f"<svg class='{c}' width='{size}' height='{size}' viewBox='0 0 256 256' "
            f"fill='currentColor' aria-hidden='true' focusable='false'>{ICON[name]}</svg>")
```
```css
.ico{width:18px;height:18px;flex:none}      /* base, always present  */
.btn .ico{width:18px;height:18px}            /* overrides, not the only defence */
```
Gate it: every `<svg>` carrying the icon viewBox must have `.ico` **and** both
dimension attributes.

**Three traps on the same element:**
- A global `img,svg,video{max-width:100%}` **caps any SVG that must EXCEED its
  parent**. The ring's computed width came back `50px` while the rule said `58px`,
  which reads as the stylesheet being ignored. Needs `max-width:none`.
- **Never combine `inset` with an explicit `width`/`height`** — they conflict and
  the ring came out 58x50 offset -4px. Set `left`/`top`.
- Verify by measuring **concentricity** (`dx`/`dy` of the two centres < 0.6px),
  never by looking.

## Social cards: full-bleed, not a half panel

A raw hero photo is not a card (shipped on 17 pages once). A flat opaque
half-panel is thin. The fleet pattern:

- full-bleed photo under a **directional** scrim so the photograph survives
- left accent stripe, mark on a white plate, two-line wordmark
- headline (wrapped to the panel), subline
- footer line `Location · Phone` with an accent bar

**Render the card as HTML in the site's own fonts** (an `ogcard.html` at 1200x630, then a
screenshot): the method, the tag set and the verifier live in `quality-checklist.md#social-card`,
and field lesson #151 has why PIL lost (no brand mark, system fallback fonts, a murky panel).
Name each card by a hash of its bytes (field lesson #397).

**Only if a script still composes a card in PIL:** Google self-hosts each family as several
unicode-range subsets sharing one `name` record. Picking the first filename match gets
**latin-ext, which has no basic Latin**, and every card renders as tofu while still passing
`verify-og`. Select on `getBestCmap()` coverage, then assert ink in the headline band:
```python
band = card.crop((58, 190, 700, 190 + 72 * len(lines)))
assert sum(1 for v in band.convert("L").getdata() if v > 170) > 400
```
Check the phone against the site's own `tel:` link before drawing it.

**Layout: treat it as a billboard.** A card is consumed at thumbnail width. **Phone number and
CTA get the bottom third and the largest type on the canvas**; the headline is the element
that shrinks to fit. Fixed budget on 1200x630: brand mark 56..144, headline 170..452 (stepped
down until it fits), 4px accent rule at 452, action band to the foot with the phone at ~72px
and a solid CTA pill right-aligned. Ramp the photo scrim ~150 -> ~246 alpha so the band keeps
contrast. Assert headline-vs-band, headline-vs-mark, pill-vs-phone. Generate them as part of
the build, never as a manual step, then `verify-og.py <host>` after deploy. Full post-mortem:
field-lessons 228. Why the budget exists (the land-clearing client, 2026-08-11): the logo overlapped the
headline on all twelve cards, because a 330px mark at that artwork's 0.5546 aspect is 183px
tall (y=44 to 227) while the headline began at y=196. Derive the layout from a vertical
budget and assert the headline block doesn't reach the rule and the mark doesn't reach the
headline.

---

# Video bands (film sections)

Written 2026-08-11. A band with a looping clip behind it is **not** a photo band, and two
things break that never break on a photo.

## 1. The divider below a video band must move INSIDE it

A divider normally sits at the TOP of the LOWER section, painting a slab of the UPPER
band's colour before curving into the lower one. Invisible over a photo or a flat colour.
Over video it is a ~74px block of flat ink with a hard horizontal edge under the picture,
and it reads as **the clip having stopped early**.

Do it as a build pass, not a call-site rule:

```python
def move_film_dividers(h):
    """A divider on a seam below a film band moves into the film section as a
    bottom divider, unflipped, painted in the LOWER band's colour. The picture
    then runs to the seam and the shape bites up into it."""
```

Then let the normal `fix_dividers()` repaint pass set the fill from the real neighbour.
Order matters: move first, repaint second.

`.dv-b` must sit above the media and below the copy:

```css
.film-media{z-index:0}  .film-scrim{z-index:1}  .dv{z-index:2}  .film .wrap{z-index:3}
```

## 2. The still goes UNDER the clip as a real picture, never in `poster=`

```html
<div class="film-media">
  {picture(poster, "100vw", title)}          <!-- srcset pipeline -->
  <video autoplay muted loop playsinline preload="none" aria-hidden="true" tabindex="-1">
    <source src="/assets/video/clip.mp4" type="video/mp4">
  </video>
</div>
```

```css
.film-media{position:absolute;inset:0;overflow:hidden}
.film-media picture{position:absolute;inset:0;z-index:0}
.film-media video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:1}
@media (prefers-reduced-motion:reduce){ .film-media video{display:none} }
```

**Why:** a `poster` belongs to the `<video>` element, so under `prefers-reduced-motion` the
clip is `display:none` and the poster goes with it — the band renders **empty**. A sibling
`<picture>` survives, and because it runs through the srcset pipeline it can only ever
reference files that were actually built (a hardcoded `-1400.jpg` shipped a live 404).

## 3. Cover, do not letterbox

Band aspect is usually wider than a 16:9 clip, so `object-fit:cover` crops a little off the
top and bottom and fills the width. That is the right trade: Adam's rule is *"small parts
of vid cut off is ok"*, blank space is not. Absolutely position the video against the media
layer; a plain block sized `100%/100%` only fills if the parent has a resolved height at
that moment, which is not reliable.

## 4. Verify by reading the composited page, not the element

Measuring the `<video>` rect says "fills the band" and is true and useless when the defect
is in a sibling. Scan every row of a screenshot for **uniform across x AND dark** — that is
the signature of a flat slab. Real picture content shows a spread of 230+.

```python
slab = [y for y,(mean,spread) in enumerate(profile) if spread < 8 and mean < 45]
# runs of 6+ rows below the header = a dead band
```

## 5. Weight

`preload="none"` does not stop `autoplay` from fetching. A 1.3 MB clip in a below-fold band
is 1.3 MB every visitor pays for. Gate the `<source>` on an IntersectionObserver when the
band is not in the first viewport.


## Social cards (og:image): the billboard layout
Merged into "Social cards: full-bleed, not a half panel" above (its layout budget is there now).

## The small-label system: tracking is the tax, not size

Twenty-two distinct styles on one site were uppercase mono, 13px, weight 500, `.14em`–`.20em`
tracking. Adam sent ten screenshots: *"hard to read cause of color, font, size, thickness."*
Every one of them passed a naive size check. **Uppercase + monospace + heavy tracking + light
weight is four legibility taxes at once and tracking is the largest.**

```css
:root{ --t-xs:.875rem }                 /* 14px, never 13 */
.eyebrow{ font:600 var(--t-xs)/1 var(--f-mono); letter-spacing:.10em; text-transform:uppercase }
.brand i{ font:600 .82rem/1 var(--f-mono); letter-spacing:.11em }   /* was .66rem / .20em */
```

Gate it statically or it drifts back: fail under 14px (the floor), fail any `letter-spacing` over
`.12em`. (`qa-static.py` and `audit-voice-and-type.py` fail under 14px since Oct 13 2026; they allowed 13.5px before.)

## A text style reads its colour from the SURFACE

`.eyebrow` defaulted to a light-ground amber with one `.dark .eyebrow` override, so every dark
surface that was not literally `.dark` rendered it at **3.11:1**. A per-style `.dark X` override
has to be written once per style *and* per surface class, so it is guaranteed to be incomplete.

```css
:root{--eyebrow:var(--amber-ink)}                          /* light ground */
.dark,.hero,.phero,.film,.hero-card,.sheet,.map-p,.stat{--eyebrow:var(--amber)}
.eyebrow{color:var(--eyebrow)}                             /* reads, never guesses */
```

Same shape as the ghost-button contract. **Any class that sets a background declares every colour
it overrides.** Verify by measuring every text node on every page, not by reading the rules.

## Grey tokens, chosen against every surface

Seven hardcoded near-identical greys is what makes a palette look arbitrary. One token per
emphasis level, each picked by **measured contrast against the worst surface it can land on** -
here three dark grounds (#14171A page, #1D2227 panel, #252C35 card), and two of the seven greys
only cleared 4.5:1 on the page.

```css
--dk-1:#E8EDF1;  /* worst 11.95:1  primary  */
--dk-2:#C6CDD4;  /* worst  8.78:1  secondary/lead */
--dk-3:#A9B3BC;  /* worst  6.62:1  labels/meta    */
--steel:#4A545E; /* light-ground body; was #5C6873 at 4.7:1 */
```

## A hover lift inside a horizontal scroller gets clipped

`overflow-x:auto` forces the other axis to clip, so `transform:translateY(-3px)` on hover is
sliced along the top edge of every card.

```css
.rail-vp{ padding-block:6px; margin-block:-6px; overflow-x:auto; overflow-y:hidden }
```

Headroom inside the clip, pulled back out so the layout does not move. **Grep for the pair
whenever you add a lift:** every `:hover`/`:focus` rule with a negative `translateY`, against
ancestors whose `overflow` is not `visible`. Verify by measuring `card.top - clip.top` in both
states, and check the other things sharing that container did not move.

## Seam dividers that inherit the band; whole-card links; a natural-aspect gallery rail (2026-09-14)

Reference: `~/money/tours-demo/build/site.py` (`dv()`, `fix_dividers()`, `gallery_rail()`,
`divisions()`) and `assets/css/site.css`.

**Divider = the band's own background, masked.** `<div class="dv dv-b dv-wave">` with
`background:inherit; background-blend-mode:inherit` (inherit alone drops the blend and the grain
paints as grey noise), cut by a data-URI SVG `mask-image`, hung past the band edge with
`top/bottom:calc(100% - 1px)`. Colour, pattern and grain come along, so nothing can mismatch
the palette. Per seam, decided in a post-pass: drop unless exactly one side is dark or a photo;
photo below, the band above extends DOWN (`dv-b`); otherwise the band below extends UP (`dv-t`,
inserted after the opening tag via `index('>')+1`, never at `m.end()`). Three shapes (wave,
slant, arc) rotate; a patterned band anchors its tile at the bottom
(`background-position:0 calc(100% - 1px)`) so the pattern continues into the divider.

**Whole card clickable, one anchor.** `<a class="card card-a" href=...>` wraps the card; the
former "Read more" becomes `<span class="lnk">` (a nested `<a>` is invalid and the SEO gate
flags it); the key fact (`From $2,450`, or the meta for unpriced cards) is a `.card-tag` top
right; route facts fold in as `.card-facts` rows (`<b>10 days, from $2,450:</b> stops`); one
`.card-note` carries the pricing disclaimer. Hrefs come from an explicit slug-to-URL map
(`DIV_HREF`), clean canonical form with the trailing slash on directory pages. A flex-row
card's height follows its image unless the image is `position:absolute` inside a
`position:relative; min-height:0` mask.

**Gallery rail, uncropped.** `.rail-item .mask{height:clamp(300px,30vw,420px); width:auto}`,
`img{height:100%; width:auto; object-fit:contain}`; `figure{margin:0}` (UA margin is
`1em 40px`); hover AND `:focus-within` on the same selector list for `transform:scale(1.22)`
and `z-index:3`; `.rail-vp{padding-block:clamp(36px,4.6vw,52px)}` so growth is not clipped; a
`.rail-cap` place caption; click opens the lightbox, whose close handler blurs the active
element. Titled "Hidden gems", first band after the hero; the owner called the photographs
"the selling point".
