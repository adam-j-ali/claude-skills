# Terra structural reference, measured 2026-07-28

Recreated: layout, section order, spacing rhythm, photo masks, dividers, button
shapes, type scale and colour roles. NOT reused: their copy, photos, reviews,
logo, business name. Those are swapped for the client's own.

## Palette (measured from computed styles)
- brand green  #0E803F   utility bar, dot bullets, seal fill
- CTA red      #EC2024   primary buttons, stat numerals
- ink          #000000 / #222222 / #333333
- muted        #565656
- band tint    rgba(80,65,54,.04)  alternating section background
- page         #FFFFFF

## Type
- display: high-contrast serif, h1 ~42px, h2 ~40px, h3 ~22-28px
- body: Roboto/sans, 14-17px (14 dominant: 207 occurrences)
- eyebrow: ~12-13px, uppercase, wide letterspacing, ○ glyph either side

## Section order (8 main bands + footer)
1. Hero: full-bleed photo, left copy, seal bottom-right, WHITE WAVE DIVIDER
2. Split: circular photo + floating "Trusted by" card / serif h2 + dot bullets + red CTA
3. Services: 2-col image cards, gradient overlay, serif title, circular arrow btn, "SEE ALL"
4. Split: striped list rows + TWO OVERLAPPING circular photos
5. Estimate form band
6. "The Terra Difference" band (tinted)
7. 3-column feature cards with vertical rules
8. Testimonials (tinted)
Footer: 4-col links, dark

## Signature devices to reproduce
- white organic wave dividers between bands
- photo masks: circle, arch (rounded top/flat bottom), blob, overlapping pair
- floating white cards overlapping photo edges (proof + stat)
- circular seal badge with curved text
- circular outlined arrow buttons on cards
- green dot bullets and green check-circle bullets (two distinct list styles)

## What the template deliberately doesn't copy from these measurements (2026-10-13)

The numbers above are the reference site as measured, kept as the record. Four of them sit under
our craft floor, so the template departs from them on purpose:
- **Body type.** The reference sets body copy at 14px (207 occurrences). terrain sets 16px body and
  nothing under 14px anywhere, labels and the seal's arc text included.
- **Eyebrow tracking and size.** ~12-13px uppercase with wide tracking became 14px at .1em; the
  floor is tracking at most .12em.
- **The CTA red.** #EC2024 behind white text measures under 4.5:1 at button size; every skin's
  accent is chosen to clear 5.0:1 under white and 4.6:1 on the tint.
- **The ○ glyph.** The eyebrow's rings are drawn in CSS, so no font has to carry the character.
