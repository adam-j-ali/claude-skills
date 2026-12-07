# Mobile chrome: the header, the menu, the action bar, the floating button

Written 2026-08-11 after Adam reviewed a live build on his own phone and found four
structural defects in one pass, none of which any desktop check catches. Build these in
from the start rather than discovering them at demo time.

Read alongside `quality-checklist.md` (the mobile pass).

---

## 1. The mobile menu is a CHILD of the header

**Never a sibling pinned to a JS-published height.**

The failing pattern:

```css
.mnav{position:fixed; top:var(--hdr-h);}   /* --hdr-h republished on transitionend */
```

A scrolling header animates from tall (utility bar visible) to compact. `--hdr-h` only
updates when that transition *ends*, so for the entire animation the panel sits at the old
offset and the user sees straight through the gap to the page behind. Adam's words:
*"the header and hamburger menu isnt pristine, esp when scrolling, esp when scrolling from
very top and it shifts while menu open"*.

The fix is structural, not a faster variable:

```html
<header class="hdr">
  … utility row … nav row …
  <nav class="mnav" id="mnav">…</nav>   <!-- INSIDE the header -->
</header>
```

```css
.hdr{position:fixed; inset:0 0 auto;}          /* establishes the containing block */
.mnav{position:absolute; left:0; right:0; top:100%;
      max-height:calc(100dvh - var(--hdr-h)); overflow-y:auto;
      overscroll-behavior:contain;}
```

`top:100%` tracks the header's real bottom edge every frame, with no JS at all.

**Verify by sampling across the transition, not at rest:**

```js
const read = () => mnav.getBoundingClientRect().top - hdr.getBoundingClientRect().bottom;
window.scrollTo(0, 400);
for (let i = 0; i < 10; i++) { await new Promise(r => requestAnimationFrame(r)); samples.push(read()); }
// every sample must be 0.00
```

A single measurement after the animation settles will pass while the bug is fully present.

---

## 2. A phone gets a sticky action bar

Two actions, the same two the hero carries. It is a staple on Adam's builds; missing it is
a defect, not an omission.

```css
.ctabar{display:none}
@media (max-width:700px){
  .ctabar{
    display:grid; grid-template-columns:1.25fr 1fr; gap:.55rem;
    position:fixed; left:0; right:0; bottom:0; z-index:85;
    padding:.6rem var(--gut) calc(.6rem + env(safe-area-inset-bottom));
    background:rgba(10,11,12,.94); backdrop-filter:blur(10px);
    border-top:1px solid rgba(236,164,16,.28);
    transition:transform var(--dur) var(--ease);
  }
  body.menu-open .ctabar{transform:translateY(110%)}   /* or it covers the menu's links */
  .ctabar-a{min-height:50px; display:flex; align-items:center; justify-content:center}
}
```

**Measure its height into a variable rather than hardcoding a clearance.** The real height
is padding + button + the phone's safe-area inset, which you cannot know in CSS:

```js
function publishCta(){
  const h = ctabar && getComputedStyle(ctabar).display !== 'none'
    ? Math.round(ctabar.getBoundingClientRect().height) : 0;
  root.style.setProperty('--cta-h', h + 'px');
}
publishCta(); addEventListener('resize', publishCta);
```

Then everything that must clear it reads that one value:

```css
.ftr{padding-bottom:calc(var(--cta-h,74px) + .7rem)}
.totop{bottom:calc(16px + var(--cta-h,0px) + env(safe-area-inset-bottom))}
```

**Cascade warning:** if `.ftr` already sets `padding-block: X 0`, a `padding-bottom`
declared *earlier in the file* loses to that shorthand's end value no matter how specific
it looks. Declare the clearance after it. Assert the computed value.

**Give the footer's last block right padding too** (`.ftr-btm{padding-right:74px}`), or the
floating back-to-top button sits on top of the disclaimer text.

---

## 3. A footer grid must reach one column

A grid that stops at two columns collides on a phone: a 300px logo plate in a 177px cell
runs straight across the neighbouring link list.

```css
@media (max-width:960px){ .ftr-grid{grid-template-columns:repeat(2,minmax(0,1fr))} }
@media (max-width:700px){ .ftr-grid{grid-template-columns:minmax(0,1fr); gap:2.1rem} }
.ftr-plate{width:100%; max-width:300px}    /* never width:min(300px,86vw) inside a cell */
```

**Assert no two footer cells overlap** rather than eyeballing it:

```js
for (i<j) if (a.left<b.right-1 && b.left<a.right-1 && a.top<b.bottom-1 && b.top<a.bottom-1) fail
```

---

## 4. Centre a ring or overlay by transform, never by negative offsets

```css
/* WRONG: offsets measure from the PADDING box, so a 1px border throws it off centre */
.totop .ring{position:absolute; left:-4px; top:-4px; width:58px; height:58px}

/* RIGHT: cannot drift, whatever the border or box-sizing does */
.totop .ring{position:absolute; left:50%; top:50%; width:56px; height:56px;
             transform:translate(-50%,-50%) rotate(-90deg)}
```

Assert the centre offset is `0.00` on both axes. Read the progress circumference with
`getTotalLength()` so changing `r` needs no other edit.

---

## Checklist

- [ ] `.mnav` is a descendant of `.hdr`, positioned `top:100%`
- [ ] gap between header bottom and panel top is 0.00 across 10 rAFs of the scroll transition
- [ ] sticky action bar present below 700px, hidden while the menu is open
- [ ] `--cta-h` measured in JS; footer padding and back-to-top both read it
- [ ] footer grid reaches one column; 0 cell overlaps at 390px
- [ ] footer last block clears the floating button
- [ ] ring centre offset 0.00 on both axes
- [ ] zero controls under 44px at a true 390px viewport (use `emulate`, not `resize_page`)
- [ ] held sideways with a simulated notch (`Emulation.setSafeAreaInsetsOverride`, 59/59/0/21): header and bands reach
      both edges, the logo and every edge control sit clear of the inset, no sideways scroll (section 6)


## Verify it on the real phone, before the first deploy

Serve `dist/` on the LAN and open it on the device:
`python3 <skill>/scripts/preview.py 8099 dist 0.0.0.0`. Never the project root; the
guard in that script refuses it.

The mechanical half is still worth automating at a true `390x844x3,mobile,touch`
viewport, and these four assertions catch what actually breaks:

```js
// the sticky bar exists, is visible, and published its own height
getComputedStyle(document.querySelector('.ctabar')).display   // 'grid', not 'none'
getComputedStyle(document.documentElement).getPropertyValue('--cta-h')  // e.g. '70px'

// the menu is welded to the header across the WHOLE animation, not just at rest
// sample over ~12 consecutive rAFs; every frame must read 0 (or -1 for a 1px border)
mnav.getBoundingClientRect().top - hdr.getBoundingClientRect().bottom

// the footer and the back-to-top both clear the bar at the very bottom
ftrBtm.bottom <= bar.top && totop.bottom <= bar.top
```

**The bar being hidden is the failure that hides itself.** On the concrete-scanning client a global
`.ctabar{display:none}` placed AFTER the media query that enables it won on cascade
order, so the bar never appeared on any phone while the media query read perfectly.
Put the OFF default above the query, and assert the computed value rather than reading
the rule.


## 5. The `padding` shorthand wipes a gutter (the land-clearing client, 2026-08-11)

**THE `padding` SHORTHAND WIPED A GUTTER TWICE IN ONE SESSION.** `.util-in` carried `.wrap` (18px gutter) and set `padding:.5rem 0`, putting the utility text hard against both phone bezels — use `padding-block` when the element shares a class that owns the inline padding. Then a `.ftr{padding-bottom:...}` written at line ~240 did nothing because `.ftr{padding-block: X 0}` sits at line 517: **cascade ORDER beat how specific the rule looked.** Assert the computed value; a rule that loses silently looks exactly like a rule that worked.

## What else the land-clearing client live + mobile QA round found (2026-08-11)

The round that produced sections 1 to 4 also found these; each lives in full in its home:
- A video band's black strip is the DIVIDER, and a `poster` vanishes under reduced motion:
  `components.md`, "Video bands".
- Every gate read markup and none read the filesystem (a hardcoded image size shipped a 404):
  `quality-checklist.md`, "The asset-existence gate".
- A collision checker only sees geometry you register (4 lines seen of 357), and a label that
  must sit on artwork gets a halo: `layered-visuals.md`, "Label collisions", and field lesson #218.
- An icon library's brand glyph isn't the brand's artwork: `layered-visuals.md`, "Brand marks".
- The OG logo overlapped the headline on all twelve cards: `components.md`, social cards.
- Local SEO, add what you can source and invent nothing: `quality-checklist.md`, "Local SEO".
- Security headers: `seo-security-audit.md#security-headers` (this round's note said nine).
- Deploy cadence: `deploy.md#lan-preview`.

## Phone chrome on a full-screen photo hero (the tour-company build, 2026-09-14)

Reference: `~/money/tours-demo/assets/css/site.css` (`.ctabar`, `.mobile`, `.hero-scrim`)
and `assets/js/site.js` (`set()`, `navh()`).

- **The sticky action bar stays OFF the hero.** `transform:translateY(112%)` until the header
  solidifies; the same 70px check toggles nav `.solid` and bar `.is-up`, and `--cta-h` is
  published only while up so nothing reserves space for a hidden bar. Owner: "menu should only
  pop up same time when header solidifies... better hero effect".
- **The bar is solid: no `backdrop-filter`, no `will-change`.** An iPhone painted the fixed bar
  mid-screen during the Safari toolbar collapse. Both properties promote a fixed element to its
  own compositing layer, the known WebKit repaint fault during toolbar resize. Removing them is a
  fix by known cause, not a measured one (no WebKit here): say so in the report and ask for the
  phone check.
- **The phone menu is a full-height sheet, not a dropdown with a scroll lock.**
  `position:absolute; top:100%` inside the sticky header, `height:calc(100dvh - var(--navh))`,
  its own `overflow:auto`; `--navh` is published by JS from the measured header. Buttons inside
  it inherit the menu's link colour: set `.mobile .btn-solid{color:#fff}` and the outline
  variant explicitly. The dropdown + `html{overflow:hidden}` version was "wonky and buggy".
- **`html{touch-action:manipulation}` kills double-tap zoom and keeps pinch.** Never
  `user-scalable=no`.
- **Scrims and shadows carry the palette too.** After the warm-palette move the phone hero
  scrim, every page hero's `.fb-scrim` and both elevation shadows still held the old lapis rgba;
  the owner noticed the phone lacked the "golden warm hue" of desktop. Grep for the old hex AND
  its rgba forms.
- **`theme-color` matches the page ground** (limestone `#F1E9D6`), not the brand blue.
- **The hero is `min-height:calc(100dvh + 96px)`** (phone +48px) so the divider below it is not
  visible until the first scroll; owner's call.
- **A grown gallery tile needs `z-index` on the SAME selector list as its transform.** iOS
  reaches the state through `:focus-within` (a tap focuses the button inside), so a tile with
  z-index only on `:hover` sat over its left neighbour and under its right. Blur the active
  element when the lightbox closes or the tapped tile stays grown.
- **Cross-size sweep before saying "checked all sizes".** Same-origin iframes at 320, 360, 390,
  414, 768, 1024, 1440 and 1920 from one page: report `scrollWidth - clientWidth`, boxes past the
  right edge, interactive elements under 43px, text under 14px. It found 320px overflows (a
  `1fr` grid and a long email) no phone screenshot showed.

## 6. Phones with a notch, held sideways (PERM Tracker, 2026-10-24)

`viewport-fit=cover` is in the skeleton; the other half is keeping content clear without moving anything on devices
that have no notch. Give each wide content column a transparent border the width of the device's own inset:

```css
.wrap:not([class*="border"]) {
  border-left: env(safe-area-inset-left, 0px) solid transparent;
  border-right: env(safe-area-inset-right, 0px) solid transparent;
}
```

It's zero wherever the device reports no inset (every phone held upright, every desktop), and sits inside the column
(`box-sizing: border-box`), so nothing else changes. Don't use margins (they change content-sized flex items) or
padding (it overrides the column's own gutter). Fixed controls on a side add the inset to their offset:
`right: calc(16px + env(safe-area-inset-right, 0px))`. **Chrome on iPhone ignores all of it in landscape**: it insets
every page to the safe area itself (Chromium `AdjustInsetsForSafeArea`, crbug 40199143), and the strips take the page
background. Those strips are Chrome's own frame, so leave them and test the result in Safari. Detail:
`~/.claude/reference/ui-rules.md`, "Phones with a notch".
