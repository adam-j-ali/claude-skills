# Aesthetics — derive a fresh look per brief

This is **direction, not a skin to reuse.** The single example below is one
finished palette; the job is to invent a *different* one every time. If two sites
from this skill look related, something went wrong. `frontend-design` (invoke it
in Phase 2) is the authority on the actual aesthetic decision — this file is the
mechanical scaffold for expressing whatever it decides.

`frontend-design` is one of three skills that run on every build. The other two are
`design-taste-frontend` (anti-slop discipline, dials, named bans) and Impeccable
(the detector and the pre-deploy audit). **See `design-stack.md`** for how they
interact, which taste-skill setting is deliberately overridden, and the conflict table.

## The anti-slop rules (non-negotiable, because they're what separates "designed" from "AI default")
- **Never** Inter / Roboto / Arial / system-ui as the display face. Never the
  purple-gradient-on-white cliché. Never the same layout twice.
- Commit to ONE bold aesthetic and execute it precisely — editorial, brutalist,
  luxury/refined, organic, retro-future, industrial, playful, art-deco… Pick an
  extreme; intentionality beats intensity. Minimal can be as striking as
  maximalist — match code complexity to the vision (restraint vs. elaboration).
- Vary the fundamentals across briefs: light vs dark, serif-led vs grotesk-led,
  dense vs airy, symmetric vs asymmetric. Surprise with layout (overlap,
  diagonal flow, grid-breaks) and atmosphere (gradient meshes, grain, layered
  transparency, dramatic shadows) instead of defaulting to flat solid colors.

## Type
Pair a **distinctive display font** with a **clean body font** — both characterful,
neither generic. **Self-host them** (a font CDN is a HIGH finding in `scripts/audit-fontload.py`,
and self-hosting is what makes metric-matched fallbacks and `rel=preload` possible:
`performance.md`, "Font loading"; `~/money/_tools/selfhost-fonts.py`). Derive the pairing from
the brief's tone: a law firm ≠ a skate brand ≠ a bakery.
**Read a free font's licence before self-hosting it (Oct 19 2026).** Fontshare's ITF Free Font License allows
self-hosting for your own site but forbids subsetting and format conversion and handing the files to anyone else's
site, which is what a client build does. Prefer SIL OFL faces (Google Fonts) for client work; they allow all three.

## Theme as CSS variables
Define the whole palette + type + motion once in `:root`, reference everywhere —
this is what makes a site feel cohesive and makes restyling trivial. Structure
(not the values) is the reusable part:

```css
:root{
  /* ink / surface / lines — derive 3-5 neutrals from the brand */
  --ink:#14202b; --ink-soft:#4a5866; --surface:#eef1f4; --line:#cdd4dc;
  /* one dominant accent + a deep (text-safe on the light surface) + a soft variant */
  --accent:#e3b505; --accent-deep:#7a6000; --accent-soft:#f6e3a1;
  /* type + motion */
  --display:"<Display>","<Display> Fallback",sans-serif; --sans:"<Body>","<Body> Fallback",sans-serif;
  --ease:cubic-bezier(.2,.8,.2,1);
  --shadow:0 30px 70px -34px rgba(0,0,0,.45);       /* neutral: a tinted shadow is the banned glow */
}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:var(--sans);color:var(--ink);background:var(--surface);-webkit-font-smoothing:antialiased;
  overflow-x:clip;overflow-y:visible}   /* a net only; `overflow-x:hidden` breaks position:sticky on iOS (field lesson #101) */
h1,h2,h3{font-family:var(--display);font-weight:700;line-height:1.05;letter-spacing:-.02em;
  padding-bottom:.1em}   /* tight display leading needs a descender reserve (field lesson #91) */
img{display:block;max-width:100%;height:auto}
.wrap{max-width:1280px;margin:0 auto;padding:0 32px}     /* tighten on mobile */
```
> The values above are ONE example (cool concrete and slate with a signal-yellow accent, for
> an industrial trade, grotesk-led). For a new brief, replace every value: pick fresh
> neutrals, a fresh accent, a fresh type pairing, a fresh mood. Keep the *structure*. (This
> example used to be a cream `#fbf6ee` surface, a terracotta `#c75d36` accent and Fraunces: the
> exact look this file lists below as an AI tell, so it was replaced on Oct 13 2026.)

## Motion
One well-orchestrated entrance lands harder than scattered micro-interactions, and
nothing above the fold animates in on a plain load (`load-transitions.md` rule 5); a
fade-up on every section is the generic default (`motion-vocabulary.md` has the inventory
of moments that earned their place). Add a few surprising hover states. Always gate motion behind `prefers-reduced-motion` (see
`stack-and-wiring.md`). Hover/transition discipline: transition specific
properties, not `all`; keep `will-change` only on elements that actually animate.

## Mobile
Generous, consistent gutters; lighter vertical rhythm than desktop; watch for
sections whose inner padding overrides `.wrap` (a real bug — a CTA `inner` with
`padding:Npx 0` had zero horizontal padding on phones, jamming text to the edge).
See `quality-checklist.md`.

---

## Recognising an AI-built site (added 2026-08-08, from two competitor teardowns)

Useful in both directions: it tells you what a prospect's "new" site actually is, and it
tells you which defaults our own builds must not land on.

**The tells, all observed live on example-business.com** (a Vite/React build whose asset scheme and
single monolithic bundle read as builder output rather than hand-authored):

- **Instrument Serif** or **Fraunces** as the display face. Both are on the taste skill's
  explicit banned-as-default list precisely because they are what a model reaches for.
- Cream/warm-paper background (`#F4F1EA` family) with a terracotta or brass accent, on a
  brief that has nothing to do with warmth or craft.
- A single ~1MB JS bundle for a site that is entirely static content.
- Tailwind utility soup in `class=` with Radix primitives underneath.
- A hero of centred display type over a soft gradient, and three equal feature cards.
- Decorative imagery shipped at whatever the generator emitted: **two 1.7MB JPEGs were 88%
  of that site's total page weight**, used as small card thumbnails.

**What this is worth commercially.** It is not a criticism to hand a prospect — plenty of
AI-built sites are fine, and websmart's loads in 820ms. It is a *diagnostic*: a site with
these tells was very likely built fast and never audited, which means the checkable defects
(canonicals, OG tags, oversized assets) are probably all present. Check them, then
**demonstrate** one rather than asserting a general "it's AI slop".

**And the discipline it implies for us.** Every one of those tells is a default, not a
choice. The rule already in force — read the brief, declare the design read, pick from the
subject's own world — exists to keep our builds off exactly this list. If a build of ours
would match three or more lines above, it was not designed, it was generated.
