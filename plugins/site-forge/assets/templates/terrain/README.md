# terrain: the "not empty" multipage template

A multipage template for home-services trades: lawn and landscape, tree work, junk removal,
pressure washing, screens, gutters, roofing, pools. It exists because five earlier fleet builds
were described as feeling **empty**; the diagnosis is `../../references/page-composition.md`, and
this template is that doctrine already built.

**The template locks the composition. `skin.py` forces the skin to vary.** The part that makes it
good is reusable; the part that would make it repetitive isn't.

Rewritten on 2026-10-13 to meet the craft floor: self-hosted fonts with metric-matched fallbacks,
16px body and nothing under 14px, tracking at most .12em, 44px tap targets, every image sized from
its file, no inline styles, a hash-based CSP with no `'unsafe-inline'`, JSON-LD on every indexable
page, the sixteen social tags, absolute chrome links, Phosphor icons, and a publish step that only
ever ships `dist/`.

---

## Use it

```bash
SF=~/.claude/skills/site-forge
cp -R $SF/assets/templates/terrain ~/money/<client-slug> && cd ~/money/<client-slug>
mkdir -p build && cp $SF/scripts/fix-glued-text.py $SF/scripts/fix-critical-css.py build/
cp /path/to/client/photos/*.jpg assets/img/      # names and sizes: assets/img/README.md
python3 skin.py --slug <client-slug>             # a palette, type pairing and wave no other site has
# fill site.json from the client's own materials; rewrite the example copy (below)
python3 build.py                                 # every page, sitemap, robots, manifest, _headers
python3 $SF/scripts/make-dist.py .               # withhold by type: no .py, .md, .json, src/, build/
python3 $SF/scripts/prune-dist.py dist           # withhold by use: media nothing references
python3 $SF/scripts/preview.py 8096 dist         # look at it; a phone over the LAN: add 0.0.0.0
```

Then the gates on `dist/` (each exits non-zero on a finding; a clean run means something only
after its probe has failed):

```bash
python3 $SF/scripts/qa-static.py dist --probe
python3 $SF/scripts/audit-fontload.py dist
python3 $SF/scripts/audit-voice-and-type.py dist
python3 $SF/scripts/audit-dead-targets.py . && python3 $SF/scripts/audit-dead-targets.py dist --host <domain>
python3 $SF/scripts/fix-glued-text.py dist --check
python3 $SF/scripts/audit-seo.py dist
python3 $SF/scripts/audit-local-seo.py dist
```

**Deploying is the owner's call, every time** (SKILL.md Phase 7). With the go, and only `dist/`:

```bash
$SF/scripts/deploy-netlify.sh dist <site-name>   # refuses any folder that isn't a built dist/
$SF/scripts/verify-published.sh <host>
```

---

## Where things live

| file | what it holds |
|---|---|
| `site.json` | **every business fact**: name, phone, towns, hours, payment, the seal's words, reviews (verbatim). Each value ships as a `{{placeholder}}` and `build.py` refuses to run while one is left. An empty value drops that element and its links (`data-needs` in `src/home.tpl`) |
| `src/home.tpl` | the homepage body AND the only source of the chrome: utility bar, nav, footer, phone action bar, cut out by its at-sign markers and stamped on all 19 pages. Edit chrome here only |
| `build.py` | the inner pages (`PAGES`, `about`, `gallery`, `areas`, `contact`, `thanks`, legal, 404), the one `<head>` every page gets, JSON-LD built from the same data as the visible copy, then glued-text, critical CSS and `_headers` |
| `assets/css/site.css` | the stylesheet. `skin.py` rewrites only the skin tokens at the top |
| `assets/js/site.js` | curtain, menu, action-bar height, reveal, form. Deferred, no inline handlers |
| `assets/fonts/` | self-hosted woff2 plus `fonts.css` with the `'<Family> Fallback'` faces |
| `src/icons/` | the Phosphor icons in use, straight from `@phosphor-icons/core` 2.1.1 (MIT). `{{i:name}}` inlines one; add a name by copying its SVG from the package |
| `skin.json` | the shipped skin and the divider curve `build.py` draws |

## The example copy isn't the client's

Everything a visitor reads outside `site.json` is a worked example for a lawn crew, in house voice.
**Rewrite it from the client's own words before a build is shown to anyone.** The process claims in
it (prices from a photo, numbers back the same day, recurring rates holding, one crew on one visit)
are examples until the client confirms them: confirm each or cut it. Rename the hubs and children in
`build.py`'s `PAGES` for another trade: a roofer becomes `/roofing/` with `shingle-repair`,
`flat-roof`, `storm-damage`; the skeleton doesn't change.

## What ships

```
/                     /about/        /gallery/     /service-areas/  (map embed)
/lawn-care/         → mowing-edging, shrub-trimming
/tree-care/         → tree-trimming, palm-trimming, storm-cleanup
/cleanups/          → junk-removal, pressure-washing
/mulch-and-beds/
/contact/  /thanks/ (noindex)  /privacy-policy/  /terms/  /404.html (noindex)
```

Plus `sitemap.xml` (lastmod from each page's own `<main>` hash, in `build/lastmod.json`),
`robots.txt`, `site.webmanifest`, and `_headers`: the eight-header set from
`references/seo-security-audit.md`, a CSP whose `script-src` and `style-src` list a sha256 for every
inline block exactly as written, `X-Robots-Tag` on the noindex pages, long cache on hashed assets.

JSON-LD: the business (the `schema_type` subtype, `areaServed`, address without a street, hours,
`sameAs` only when real, no `aggregateRating`) and `WebSite` on the home page; `Service`,
`BreadcrumbList` and `FAQPage` on every service page, the FAQ generated from the same list as the
visible questions; `WebPage` and `BreadcrumbList` elsewhere. The business name rides inside the
home `<h1>` as its kicker, the site-name signal Google corroborates its schema against.

The home page carries a once-per-session curtain (server markup first in `<body>`, a hashed head
script that skips it on a repeat visit or under reduced motion, lifted when the hero's faces and
photo are in, with a 1000ms deadline, a 700ms minimum, a CSS failsafe at 3.2s and a `<noscript>`
rule: `references/components.md#curtain-lift`). Below 1081px a phone action bar holds the hero's
two actions; the footer clears its measured height.

## Re-skinning

```bash
python3 skin.py --list
python3 skin.py --slug a lawn-care client-lawn                       # registry-backed, the normal route
python3 skin.py --skin harbor-rust --font slab --wave 3   # a manual pick
python3 skin.py --slug a lawn-care client-lawn --no-fonts            # palette and wave only, no network
```

6 palettes x 5 type pairings x 4 divider curves = **120 combinations**, assigned through a
**fleet-wide** registry (`~/money/_tools/terrain-skins.json`, or `$TERRAIN_SKIN_REGISTRY`) so two
live sites can't share one until all 120 are used. Every palette was measured on 2026-10-13: white
on the primary at least 7.4:1, white on the accent at least 5.0:1, the accent on white and on the
tint at least 4.6:1 (`scripts/token-contrast.py --base paper`).

### Fonts

The template ships `condensed` (Archivo over Source Sans 3) self-hosted: the files and `fonts.css`
were copied from `~/money/gutter-demo/assets/fonts`, where the fleet's `~/money/_tools/selfhost-fonts.py`
wrote them on 2026-08-08 (Google Fonts, SIL OFL 1.1, latin and latin-ext). Picking another pairing
makes `skin.py` fetch it the same way, with that tool's own functions: the woff2 files, a fresh
`fonts.css`, and `'<Family> Fallback'` faces measured from the files so the swap can't re-wrap the
page. It needs the network and `~/money/_tools/selfhost-fonts.py` (or `$SELFHOST_FONTS`); without
them, use `--no-fonts`, which keeps the stacks on the pairing `assets/fonts/` actually holds.
`build.py` preloads the latin file nearest each first-screen weight.

## The rules this template encodes

Don't undo these when customising. Full reasoning in `page-composition.md`.

1. **No band is text-only.** Every section carries a photo, a masked image, an illustrated card
   grid or a layered composition.
2. **A photo-background header on every page**, inner pages included, each ending in an organic
   wave divider.
3. **Rotate the photo masks**: circle, arch, blob, overlapping pair, never one rounded rectangle
   twice in a row.
4. **One deliberate overlap per major section** (a card straddling a photo edge, the seal crossing
   the wave). Overlap reads as composition.
5. **Vary band heights.** If every section measures within 10% of the others the page reads flat.
   Don't collapse this to one padding value; that target belongs to article pages and is what
   flattened the earlier builds.
6. **Card grids need images in their cells.** The 2x2 photo-card grid is the strongest pattern
   here; a grid of text boxes is the weakest.
7. **Utility bar + hover dropdowns stay.** They're a scope signal: they tell a visitor there are
   nineteen pages behind them.

## Gotchas already handled

- **Hero images must be landscape.** A portrait source in a landscape band crops to its middle.
- **The seal's arc text is 16 units in a 200 box and the seal never draws under 176px**, so its
  smallest letter is 14.1px. `build.py` refuses a top line over 16 characters, a bottom line over
  19 or a centre over 6. Measured with `getComputedTextLength()`: 16 capitals take 154 of the top
  arc's 226 units, so the limits leave room for wide letters and keep text off the side dots.
- **The chrome's links are absolute** (`/#how`, `/#reviews`, `/contact/`, `/service-areas/`): the
  same bar ships on every page, and `#areas` on an inner page points at nothing.
- **The mobile menu is a child of the sticky nav at `top:100%`**, so it tracks the bar's real
  bottom edge with no script. A sibling pinned at a fixed 78px overlapped the bar whenever the
  utility row was showing.
- **The reveal hides only what starts below the fold, and only from script**: nothing on the first
  screen animates in, and with scripts off every band shows.
- **`fix-glued-text.py` reads the root and one directory level**, so the seven nested service pages
  are outside its reach. The markup is written with whitespace between every text-bearing element
  so there's nothing for it to fix; measured with the fixer stubbed out: 0 joins on all 20 pages.
- `<button>` styles reset `appearance` and `background`; every form control is 16px so iOS doesn't
  zoom on focus; form-field borders are 4.5:1 against white.
