# Layered visuals: the system Adam signed off (2026-08-10)

Built on the land-clearing client. His words on the result: *"overall it looks so much
better esp the theme and styling of text with colors and visuals and ai media and layering
and movement and diagrams... codify so that its like this perfect from the very first time."*

His reference is **example-business.com**. Read this BEFORE laying out a marketing page; it sits
alongside `page-composition.md`, which is still the authority on band tone and dividers.

---

## 1. The five devices

**Offset block (`.pop`)** — a solid colour block sitting behind a card, no blur. The single
strongest device in the set.

```css
.pop{position:relative}
.pop::before{content:"";position:absolute;inset:0;z-index:0;
  transform:translate(12px,12px);background:var(--pop-c,var(--accent));border-radius:var(--r)}
.pop>*{position:relative;z-index:1;height:100%}
.pop-sm::before{transform:translate(7px,7px)}
```

> **It MUST be a wrapper.** A `::before{z-index:-1}` on the same element that carries the
> background paints AFTER that element's background inside its stacking context, so the block
> covers the card and every card renders as a solid slab of accent colour. Do not substitute a
> `box-shadow` — a coloured shadow is the banned glow.
> `height:100%` on the child is what keeps a row of them equal-height.

**Tone panels** — flat colour blocks carrying a kicker, an oversized numeral, a title and a
line of body. Rotate `ink / accent / tint / white` across a row so three panels never read as
three identical boxes.

**Tilted stamp** — one per section at most, `transform:rotate(-2.4deg)`, accent fill, ink
border. Good for "No charge to look", "Licensed and insured", "811 called first".
**Position it so it cannot cover content** — a `position:absolute` stamp pinned to a card
corner will sit on top of the card's own text at narrow widths. Give it its own row, or clamp
it to the card's outer edge with `overflow` room reserved.

**Numbered spine (`.flow`)** — replaces the row of 1-2-3 boxes, which is the thing Adam
rejects on sight. A vertical accent rail, circular numerals sitting on it, and every second
step indented. `.flow::before` draws the rail; `.flow-step:nth-child(even){margin-left:64px}`.

**Highlight bar (`.hl`)** — an accent bar behind part of a headline, drawn as a
background-image so it wraps with the text.

```css
.hl{background-image:linear-gradient(var(--accent),var(--accent));background-repeat:no-repeat;
    background-position:0 88%;background-size:100% .34em;padding-inline:.06em}
.dark .hl,.film .hl,.hero .hl{background-image:none;color:var(--accent)}
```
> On a dark band the bar covers only 0.34em, so inverting the text to ink makes the glyphs
> vanish everywhere the bar does not reach. On dark, drop the bar and colour the text.

## 2. Live calculator

A segmented control plus a range slider driving real arithmetic beats any amount of prose
about "every job is different". For a trade: service, how thick, how many acres, out comes a
range, days on site and truck loads. Rates live in one object at the top of the module so they
are auditable, and the output always says it is a range.

Verify it by exercising **every** control and asserting the output changed for each — a
calculator that only responds to the slider is a dead feature that looks alive.

## 3. Tone completeness (this shipped FIVE invisible-text bugs in one session)

Any class that sets a `background` must also set **`color`, `h1-h4`, `b/strong`, the oversized
numeral, `.eyebrow` and `.lede`**. The failures, all real:

| Bug | Cause |
|---|---|
| Ink panel's big numeral invisible | `.panel .panel-n{color:ink}` declared AFTER `.panel-ink .panel-n{color:accent}` at equal specificity |
| Ink panel's price invisible | global `b{color:var(--ink)}` inherited |
| Sand panel unreadable | no `color`, so it inherited the light text of the `.dark` section it sat in |
| Estimator eyebrow at 3.08:1 | ink surface using the light-background accent variant |
| Film-band headline invisible over video | `.film` not in the dark-family selector list |
| Map panel headings invisible | `.mappanel` not in that list either, same fall-back to `--ink` |

Gate it: for each tone class, grep the stylesheet for `.<tone> h3`, `.<tone> b`, and a `color:`
inside its own rule. Report the class name, not just a count.

## 4. Full-bleed film band

A short silent clip behind a directional scrim. `autoplay muted loop playsinline preload="none"`
with a real `poster`, `aria-hidden` and `tabindex="-1"` (it is decoration, not content), and
`.film video{display:none}` under `prefers-reduced-motion`. Solve its scrim numerically against
the poster frame exactly like a photo header — the headline zone needs 7:1.

Two films across a site is right. One per page is noise.

## 5. Copy: answer first, price on the page

Adam, on a service page that opened by describing a disagreement: *"just says what ppl
disagree on? not even an answer or options?"*

- The first band after the header states **the options and the numbers**.
- Put **real ranges** on the page. A prospect who can reach a number without calling calls
  better informed, and it is the single most common unanswered question.
- **Banned construction: "it isn't X, it's Y."** State the thing.
- Never announce what the business lacks, never name a customer outside a quotation, never
  narrate the design.

## 6. Drawing kit

See `kit.py` / `dia.py` in any recent build. One language for every drawing on a site: ink
plate, accent hairline frame with corner ticks, corner title block (`FIG 03 / CUT AND FILL`),
hatched strata as real SVG `<pattern>` fills, dimension lines with end ticks and the figure in
a gap, tracked-caps labels, chips, one oversized display numeral.

- **Silhouettes are built from parts** and **register themselves as collision markers**.
  Comparing labels to labels and labels to pins, but never to a MACHINE, is how a label ends
  up printed across a dozer.
- **Derive shape sizes from real dimensions.** A 45 ft oak crown at 1.754 px/ft is 79px; if the
  helper draws ~100 units wide at scale 1, the scale is 0.79. A guessed multiplier put 410px
  trees inside a 366px acre.
- **Prose goes in HTML under the drawing**, never sliced into the SVG at fixed character counts.
- **Set the vertical budget once**, then draw. Nudging a label 4px at a time never converges.
- Leader lines: keep them short and orthogonal, and make sure the label they carry **fits
  inside the frame** — measure the text box, do not assume.

---

## Label collisions: register the artwork, then halo what must sit on it

Added 2026-08-11 after Adam spotted an unreadable map label.

**The label was gold `#E0A93C` on a coastline stroked in the same `#E0A93C`. Contrast
1.0:1 — not dim, invisible.**

The collision checker already tested labels against drawn lines and had passed it every
run, because **the coastline was emitted as a raw `<path>` and never registered**. It was
seeing 4 lines on that map; registering the rings took it to 357, and it immediately found
a second collision. Doing the same on the sibling map found six more.

**One reported bug was eight.**

```python
for r in _rings():
    proj = [xy(lo, la) for lo, la in r]
    b.append(f'<path d="M{" L".join(...)} Z" .../>')
    for k in range(len(proj) - 1):
        seg(*proj[k], *proj[k + 1])          # <-- the line that was missing
```

**Clip the registration to the same rect the art is clipped to**, or the gate flags labels
against geometry that is never painted and teaches you to ignore it.

### The halo, and why it beats moving the label

A coast label belongs ON its coast. A town pin belongs at its town. Moving them to satisfy
a checker breaks what the drawing means. Knock the glyphs out of whatever is behind them:

```python
def t(x, y, s, ..., halo=None):
    hl = (f' paint-order="stroke" stroke="{halo}" stroke-width="{max(2.6, size*0.36):.1f}"'
          f' stroke-linejoin="round"' if halo else "")
```

Then let a haloed label be **exempt from the drawn-line test only** (still enforce
label-vs-label and label-vs-marker). That is a documented answer to the overlap, not a
suppression.

Bump the fill a step lighter at the same time: `#F6C24E` over `#E0A93C` at 12px reads
11.88:1 against an ink halo.

## Brand marks: use the real artwork, and inset by geometry

An icon library's "facebook-logo" is a generic circled f — an approximation of a logo, not
the logo. Use the real mark: the brand disc plus the real letterform.

When a mark needs padding inside its own disc, **grow the disc around the untouched path**
rather than wrapping the path in a `transform`. Same picture, no `transform=` for an icon
audit to flag, and the official artwork keeps its own coordinates.

```python
_CX = (6.187 + 18.188) / 2      # the glyph's OWN bbox centre, not the viewBox centre
_R  = 24.0 / 0.76 / 2           # glyph height / its share of the disc
_VB = f"{_CX-_R:.3f} {-_R+12:.3f} {2*_R:.3f} {2*_R:.3f}"
```

Render 3-4 candidate insets side by side at ~150px against both a light and a dark ground
before picking one. Do not reason about it from numbers.

---

## The drawing kit's collision gate: what it could not see (2026-08-11)

The gate registers labels (`_BOX`), drawn segments (`_SEG`), markers (`_PIN`) and solids
(`_RECT`), then asserts label-vs-label, label-vs-marker, label-vs-solid and label-vs-line.
It reported `0 issue(s)` across eight figures while four of them had a corner block
painted over their content. **Everything below is about what a checker cannot see.**

**Anything drawn LAST must reserve its area FIRST.** A title block appended at the end
with `register=False` on all of its own strings is not in any list, so nothing avoids it
and nothing reports it. Split geometry from drawing:

```python
def tb_geom(w, h, title, subject, scale):   # -> x, y, BW, BH, no side effects
def tb_reserve(...):                        # registers _RECT, returns the markup
    #   TB = tb_reserve(W, H, ...)   <- top of the figure
    #   o.append(TB)                 <- bottom of the figure
```

**Register every shape a label must avoid, and dim by colour rather than opacity** so it
can go through `box()` instead of a raw `<rect>`. Ghost antennas emitted raw because they
needed `stroke-opacity` had a label printed straight through them.
`#2FB6C9 at 55% over #0B0D0C == #1F6A74`.

**Derive layout numbers from the reserved furniture, never hand-pick them.**
- `foot_w(x)` -> `_TB[0] - pad - x` for a footer note's measure.
- `legend(x, y, items)` laying swatches on MEASURED label widths, closing its gaps before
  it wraps, and applying the corner limit **only when its own y overlaps the corner**.

**A wrapper and its emitter share one width model.** `para()` wrapping at `size*0.50`
while `t()` measured at `size*0.55` made every wrapped paragraph 10% too wide.

**`place()` only avoids what already exists**, so emit fixed furniture first and
solver-placed labels last.

### Detail bubbles: the ring must contain what the bubble shows

Both bubbles in the set were drawn by eye and both were lying — one drew a surface its
ring never reached, the other was at 1.2x inside a ring implying 2.24x. Map everything:

```python
MAG = R / SRC_R
def dx_(x): return CX + (x - SRC_X) * MAG
def dy_(y): return CY + (y - SRC_Y) * MAG
# then print the factor in the caption so the claim is checkable
```
Validate by asking of every item: **is it inside the ring at the source?** If the
neighbouring bar is 62px away and the ring is r=44, one bar is correct — that reasoning
proves the drawing rather than merely passing it.

### Labelled units and drawn pixels must come from one scale
Making a bubble honest exposed a section where the tendon was 82px down labelled
**2.1 in** and the anchor 62px down labelled **3.5 in**: deeper in pixels, shallower in
inches, so the overlap the figure existed to show could not occur. Set `PPI` once, derive
every depth from it, and **generate the label from the geometry**
(`f"{(ty-SY)/PPI:.1f} in"`) instead of typing a number beside a shape.

### The build loop must check content, not count
A rewrite clipped one figure's `return svg(...)`; `build_all` printed "8 diagrams" and
wrote an empty section, and that figure's nine real collisions stayed hidden because its
`assert_clean` never ran.
```python
if not isinstance(v, str) or "<svg" not in v:
    raise SystemExit(f"{k}: returned {type(v).__name__}, not an svg")
```


## the land-clearing client (2026-08-10) and the landscaping client (2026-08-12): the session notes

What these two sessions taught that's visual stays here in full. Everything else already
has a home of its own, so it's a pointer (the full text of each was checked against that
home before this section was shortened on Oct 13 2026):
- The offset block must be on a wrapper, since a `::before{z-index:-1}` paints over its
  own element's background: section 1.
- Five invisible-text bugs from tone classes that didn't set every colour: section 3.
- A highlight bar on a dark band: drop the bar and colour the text, section 1.
- "it isn't X, it's Y" is banned: section 5.
- The site speaks as the business, the contraction rule and the voice gate: field lessons
  #263, #264, #268, #269, #270 and #271.
- Asking for the logo first, and an API-supplied asset that's really a default avatar:
  `images.md`, "The rule that matters more than any of it".
- Facebook's lazy-render wall, full-resolution originals by stripping `&ctp=`, the Graph API
  silhouette and Instagram's public embed: `~/.claude/skills/site-prospector/references/social-harvest.md`
  (the `images.md` header points there; `images.md` section 2 has the three details it lacks).
- Form notifications that only the site knows, and form detection off by default:
  `deploy.md#forms`.
- Clean URLs as a post-build step, a component that must state every colour it overrides,
  card images pinned by height, `elementFromPoint` returning null outside the viewport, and a
  font declared but never loaded (with the measured Impact ratio): field lesson #407 (the landscaping
  session) holds each in full. The label solver that must measure and refuse is below.
- A "cold" measurement taken in a tab you've been browsing: `performance.md`, "Measuring a
  site you did not build".

### The visual lessons in full

**FIT A LOGO TO THE NAV ROW BY HEIGHT, NEVER BY WIDTH.** A 2:1 badge lockup at `width:208px` is 105px tall and made a 117px nav bar out of a 64px design. `height:58px;width:auto` and size `--nav-h` to suit. (Restates the plate-overflow rule; this is the same arithmetic from the other direction.)

**REPAINT EVERY DIVIDER AT BUILD TIME FROM THE BAND IT ACTUALLY MEETS, AND DROP DOUBLE SEAMS IN THE SAME PASS.** Passing a neighbour's tone into `cta(above_tone=...)` at each call site is a rule you will break the moment you insert a band; nine dividers were painting the wrong colour. A build-time pass that reads each section's own class list, rewrites `fill=` to the neighbour's tone, deletes any divider on a light-to-light seam, and deletes a `dv-t` whose predecessor already has a `dv-b`, took a 9-issue page set to 0 and cannot regress.

**ONE DRAWING SYSTEM, NOT NINE SKETCHES.** Adam on the first set: *"all the svgs are so low effort lazy boring slop, fix ALL 5, every single one."* They were geometrically correct and visually flat: no depth, no texture, no type hierarchy, no focal point. What fixed it was a shared **survey-sheet language** in `build/kit.py`: ink plate, gold hairline frame with corner ticks, a corner title block (`FIG 03 / CUT AND FILL`), **hatched soil strata as real SVG `<pattern>` fills**, dimension lines with end ticks and the figure in a gap, tracked-caps labels, gold chips, and one oversized Anton figure per drawing. Gold lands only on the thing the drawing is about.
- **Machine and plant silhouettes are built from parts** (tracks, house, boom, stick, toothed bucket; fronds fanning from a crown), and **each one registers itself as a collision marker**. Asserting label-vs-label and label-vs-pin while never comparing a label to a MACHINE is how "FILL" ends up printed across a dozer. It caught three real clashes immediately.
- **Derive shape sizes from real dimensions**: a 45 ft oak crown at 1.754 px/ft is 79 px, and `oak()` draws ~100 units wide at scale 1, so the scale is 0.79. Guessing `0.9 * sc * 2.6` gave 410px trees inside a 366px acre and every label collided.
- **Prose belongs in HTML, not in the SVG.** Slicing sentences at fixed character counts to fit panel columns overflowed and collided; moving the descriptions to a real `<ol>` under the drawing fixed it permanently and made them selectable and responsive.
- **Set a vertical budget once** (title 30, figure plate 78-146, arc 170-236, ground line 300, notes 470-500) instead of nudging a label 4px at a time.

**LEAD WITH THE ANSWER AND THE PRICE.** Adam on a service page: *"the first section is a picture of some shrubbery? and just says what ppl disagree on? not even an answer or options?"* The fix is structural, not stylistic: the first band after the header states the options and the numbers. Land clearing now opens *"Three ways to clear an acre. Pick one"* with three priced panels. **Put real ranges on the page** (mulch $650-3,200/acre, grub to grade $2,200-6,500/acre, house pad $3,500-9,000, fill $14-22/cu yd, machine and operator $150-250/hr) and add a **live estimator** — service, density, acres sliders returning a range, days on site and truck loads. A prospect who can get to a number without calling is a prospect who calls better informed.

### Not visual, kept here on purpose

The client-side password lesson stays where it was written (it quotes a credential, and
moving it would copy that line into another file; `seo-security-audit.md` has the rule):

**A CLIENT-SIDE PASSWORD IS NOT A GATE, AND TWO LIVE SITES WERE SERVING THE TRACKER PASSWORD TO ANYONE (found 2026-08-12).** `a junk-removal client-meeting-sheet` and `gm-meeting-sheet` each shipped a "password protected" page whose check runs in JavaScript. The **entire document** (118KB and 93KB) is in the HTML that every visitor receives; the password only decides what the browser paints. Both were publicly serving **Adam's personal gmail AND `<tracker password: ~/.config/adam-private/passwords.md>`, the Lead & Call Tracker password**, which opens a CRM holding 139 leads with names and phone numbers. Fixed by deleting both strings and redeploying, then re-fetching unauthenticated to confirm `grep -c` returns 0.
- **Never put a credential in a document that is served, whatever gate sits in front of it.** Not a password, not an API key, not a private address.
- **Verify a gate by fetching the URL with no session and grepping the raw body**, never by loading it in a browser and seeing a prompt.
- **A password that has been publicly fetchable is burned.** Changing the file does not un-publish it; rotate it.
- Real options: Netlify's built-in password protection (server-side), or a function that checks before returning content.

### Two more visual lessons, from the landscaping client half

**MEASURE, DO NOT ESTIMATE, AND MAKE THE SOLVER REFUSE RATHER THAN FALL THROUGH.** Three separate defects in one map:
- A label solver estimated text at **6.5px per character**, underestimated a 15-char town name, and drove it through a pin. **Measure real advance widths with the shipped font** (`PIL.ImageFont.truetype(...).getlength()`); it is deterministic and costs nothing.
- The same solver **detected the collision and then placed the label anyway**, because the `for/else` fallback shipped the preferred position when nothing fit. **A solver must raise on failure.** Once it did, it correctly refused, which is how the missing halo rule was found.
- Font fallback metrics were **hardcoded from memory** (Impact at 0.7593; it is actually **0.4151**), which would have shipped `size-adjust:54%` and rendered the fallback at half size. Measure the local font, and `assert 0.75 < size_adjust < 1.35`.

**ANYTHING DRAWN LAST MUST RESERVE ITS SPACE FIRST.** A map info panel positioned over the drawing covered whichever pin sat under it; moving it bottom-left to bottom-right just moved the problem from one town's pin to another's. **Reserve a strip in the viewBox and make the label solver treat it as out of bounds.** Same rule as the generated corner block that painted over four figures.

Recon sources (search engines through jina, the state corporate registry, Nextdoor, confirming an owner's name) moved to
`/site-prospector` `references/fact-verification.md`, "Recon sources" (Oct 13 2026).
