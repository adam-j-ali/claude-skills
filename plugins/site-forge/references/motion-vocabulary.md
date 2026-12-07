# Motion vocabulary: the connected, smooth feel Adam loved

Codified 2026-09-23 from the seafood build build. Adam: *"the transitions and the
clean smooth connected effect on click on hover... I can't even say all but I love it."*
This is the inventory of what moved, why, and exactly how, so the feel can be rebuilt on
any client's own objects (`world-kit.md`). Source of every value below:
`~/money/seafood-demo/src/styles.css` and `src/app.js`.

## Contents
1. The principle
2. The inventory (21 moments)
3. Timing and easing tokens
4. Native scroll, no smoothing library
5. Rules that keep it clean
6. Verifying motion (the automation tab lies)

---

## 1. The principle

Motion does one of three jobs, and nothing moves without one:
- **Confirm** an action: the tag swings when you point at it, the button dips when pressed.
- **Connect** cause and effect: pick a grade and the tray re-packs; tap a town and the
  route draws to the market; type and the text bubble fills.
- **Orient** the visitor: the entrance stages the first screen, the rope fills as you
  scroll, the boat moves along the haul, the photo follows the story.

What makes it feel *connected* rather than busy: **one staged entrance per page, one
moment per section, and every interaction producing a result somewhere else.** Nothing
loops for attention. Nothing fades up merely because it scrolled into view.

## 2. The inventory

| # | Moment | Trigger | What moves | Timing | Reduced motion |
|---|---|---|---|---|---|
| 1 | Curtain lifts | first screen ready | panel `translateY(-101%)` | .74s `cubic-bezier(.76,0,.24,1)` | no curtain |
| 2 | Headline rises | curtain gone | each line from `translateY(105%)` inside a clipping line box | .9s ease, second line +.08s | static |
| 3 | Tags, lede, buttons, status | same | opacity 0 to 1, 16px rise | .7s ease, staggered .08s | static |
| 4 | Hero media reveals | same | `clip-path: inset(100% 0 0 0)` to `inset(0)` | 1.1s ease-io, +.1s | static |
| 5 | Logo swings in | same | rotate -40 to -9deg, scale .7 to 1 | .9s ease, +.7s | static |
| 6 | Boat to today | season line laid out | `translate()` along the rope | .9s ease | instant |
| 7 | Tag swing | hover on an interactive tag | rotate 0, -4, 2, 0deg around the punched hole | .7s, once | none |
| 8 | Nav underline | hover or current section | `scaleX` 0 to 1 from the left, back out to the right | .3s ease | instant |
| 9 | Press | pointer down | `translateY(1px) scale(.985)` | .15s | kept (tiny) |
| 10 | Diagram re-pack | grade change | each claw to its new spot, rotation and scale; new ones grow from 0, extras shrink out | .7s `back.out(1.4)`, .035s stagger; out .35s | instant set |
| 11 | Sideways strip | scroll through a pinned section | track `x` scrubbed; rope fill and boat follow progress | scrub .5 | native swipe strip |
| 12 | Rail steps aside | a full-bleed band crosses mid-screen | rail opacity to 0 | .35s | same |
| 13 | Story photo | a timeline entry crosses mid-screen | photo crossfade; knot fills coral | .7s ease | instant |
| 14 | Route draws | town tapped | `stroke-dashoffset` length to 0; tick overlay fades in after | .9s; .4s at +.5s | instant |
| 15 | Count-up | stat 60% visible | number eases to value | 1.3s cubic ease-out | final value |
| 16 | Photo band drift | band on screen, not hovered | a float position accumulated per frame and written to `scrollLeft`, wrapping at half. Never `scrollLeft += 0.5`: Chrome rounds `scrollLeft` to whole pixels, so a step under 0.5px never moves (`scroll-performance.md` 1). ~0.9px/frame (~56px/s) reads as a calm drift, 0.35 reads static (`page-composition.md`) | about 30px/s as the seafood build shipped it | no drift |
| 17 | Clip fade-in | video `playing` | opacity over a real poster image | .5 to .6s | poster only |
| 18 | Blur-up | image decoded | `blur(14px) scale(1.03)` to none | .6s ease | none |
| 19 | The buoy turns | scroll, and the pinned strip's progress | a WebGL trap float: spin, small tilts, a bob, ripple phase; drawn only when the pose changes | tracks scroll; no clock of its own | one still pose |
| 20 | Bubbles rise | a Gulf-teal section on screen, tab visible | flat rings with one highlight drift up and sideways (canvas 2D) | 10 to 26px/s, DPR capped 1.5 | drawn once, still |
| 21 | Coin turns over | first screen ready | the badge as a CSS 3D coin: rotateY -540deg to 0, edge made of six stacked discs, the buoy mark on its back | 1.6s `cubic-bezier(.16,.84,.24,1)`, +.55s | none |

Rows 19 to 21 are an owner-requested bend (3D and particles, the seafood build 2026-09-23), not defaults:
see `field-lessons.md` #358 for the rules that kept them clean.

Small ones that still matter: the FAQ caret rotates 180deg (.3s); the hamburger's bars
become an X (.28s); the in-page nav bar has its own element (`components.md`).

## 3. Timing and easing tokens

```css
--ease:    cubic-bezier(.22,.8,.26,1);   /* out: arrivals, UI response */
--ease-io: cubic-bezier(.65,0,.35,1);    /* in-out: reveals that travel */
/* curtain:  cubic-bezier(.76,0,.24,1) .74s */
```

- **Micro** (hover, press, underline, caret): 150 to 300ms.
- **Component** (swing, re-pack, route, crossfade, clip fade): 500 to 900ms.
- **Entrance**: 1.1s maximum per element, the whole sequence under about 2s.
- Overshoot (`back.out`) only where a physical object settles into place: the claws in
  the tray. Never on text.

## 4. Native scroll, no smoothing library

the seafood build shipped **without Lenis**, and it is the build Adam called smooth. Native scroll
plus CSS transitions, with GSAP ScrollTrigger only for the one pinned strip and `scrub: .5`
on it. What that avoided:
- Lenis hijacks the wheel, which kills horizontal trackpad scrolling in child scrollers
  unless every one carries `data-lenis-prevent` (`components.md`, carousel).
- Smooth-scroll libraries run on `requestAnimationFrame`, which never fires in the
  automation tab (`document.hidden: true`), so the page cannot be verified there.
- `html{scroll-behavior:smooth}` stays (reduced-motion guarded) for anchor jumps.

`stack-and-wiring.md` still documents GSAP plus Lenis. Choose Lenis only when a brief
needs inertial scroll-driven scenes, and say why in the plan.

## 5. Rules that keep it clean

- **The entrance is applied by JavaScript, never by default CSS.** Content is visible with
  scripts off. The script adds `.intro` before the curtain lifts and removes `.intro` and
  `.go` about 2.3s later, because a finished `clip-path` still clips the element's shadow.
- **The curtain has two failsafes**: a JS deadline armed first, and a 6s-delayed CSS
  animation that slides it away if the script died. The scroll lock is a class the script
  adds, so a dead script can never leave the page locked.
- **Loops are banned except pure-rotation spinners.** The skeleton shimmer was replaced by
  a rotating spinner inside a static skeleton.
- **Hover motion lives under `@media (hover:hover) and (prefers-reduced-motion:no-preference)`.**
- **A pinned horizontal strip clips with `overflow-x: clip`**, never `hidden`, which would
  also cut the shaped seam hanging above the section.
- **Fixed chrome steps aside for full-bleed content** (the rail over the pinned strip, the
  photo band and the review loop), and phones show back-to-top only on an upward scroll.
- **Reduced motion is a designed state**, not a switched-off one: native strips instead of
  pins, posters instead of clips, final numbers instead of count-ups, instant diagram swaps.

## 6. Verifying motion (the automation tab lies)

- The automation tab reports `document.hidden: true`: rAF never runs, CSS transitions stall
  and autoplay is refused. Verify **state** (classes, computed styles, `readyState === 4`,
  scroll positions) with `evaluate_script`, and let a screenshot force the paint.
- Test the reduced-motion path by overriding `matchMedia` in `navigate_page`'s `initScript`
  (the emulator cannot flip that media feature): assert no curtain, no pin, no drift, no
  autoplay, final numbers.
- Scroll the pinned strip by setting `scrollY` from `ScrollTrigger.getAll()` start and end,
  then read `progress`; screenshot the middle, not only the ends.
