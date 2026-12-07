# Images & media assets

> **Their own photographs come first, and they are usually reachable.** If the client's media lives on Facebook or Instagram, do not settle for stock or screenshots: `~/.claude/skills/site-prospector/references/social-harvest.md` has the `document.hidden` override that unlocks the lazy-rendered grid and the `read_network_requests` + strip-`&ctp=` route that returns originals up to ~2000px. One pass on the landscaping client yielded 49 usable full-res job photos.


How to place images so they never distort or cause layout shift, plus the ffmpeg
recipes for prepping them.

## Contents
- [The height:auto stretch fix (do this first)](#the-heightauto-stretch-fix)
- [object-fit & aspect-ratio](#object-fit--aspect-ratio)
- [Lazy-loading & CLS](#lazy-loading--cls)
- [ffmpeg: crop / scale / convert](#ffmpeg-crop--scale--convert)
- [Favicons (the one home: every size the file holds, Googlebot-Image, a stable URL)](#favicons)

---

## The height:auto stretch fix
**Always include this in your base CSS:**

```css
img{display:block;max-width:100%;height:auto}
```

Why it matters (this was a real shipped bug): if an `<img>` has BOTH `width` and
`height` HTML attributes (good — they reserve space and prevent layout shift) and
your CSS sets `width:100%` but **not** `height`, the browser keeps the *attribute*
height fixed while the width scales to the container — so the image renders
stretched (e.g. a 430×320 photo rendered 532×320, squashing faces sideways). The
one-liner `height:auto` lets the height follow the width and preserve the aspect
ratio. Put it on the base `img` rule so it can never recur; elements that truly
need a fixed box (`object-fit` covers, below) override it explicitly.

---

## object-fit & aspect-ratio
For any image that must fill a fixed box (hero background, card thumbnail,
before/after), give it an explicit height (or a sized parent) and `object-fit`:

```css
.hero .bg img{width:100%;height:120%;object-fit:cover}  /* fills, crops, never distorts */
.card img{width:100%;aspect-ratio:4/3;object-fit:cover} /* fixed box via aspect-ratio */
```

`object-fit:cover` scales to fill and crops the overflow — the correct default
for photos in a fixed frame. These rules set height explicitly, so they're immune
to the stretch bug above.

Keep the `width`/`height` **attributes** on the tag matching the file's real
pixels (e.g. `width="430" height="320"`) — the browser uses their ratio to
reserve space and avoid layout shift, even when CSS resizes the element.

---

## Lazy-loading & CLS
```html
<img src="photo.jpg" alt="descriptive alt" width="860" height="646"
     loading="lazy" decoding="async" />
```
- `loading="lazy"` on below-the-fold images; **omit it for the hero/LCP image**
  (lazy-loading the first paint hurts Largest Contentful Paint).
- `decoding="async"` keeps decode off the main thread.
- Real `width`/`height` attributes = reserved space = no Cumulative Layout Shift.

---

## ffmpeg: crop / scale / convert
Prep source images/video at native quality. `-q:v 2` is high-quality JPEG.

```bash
# Uniform upscale to a target width, height auto (even number) — NEVER distorts:
ffmpeg -y -i in.jpg -vf "scale=860:-2" -q:v 2 out.jpg

# Tight crop: crop=W:H:X:Y (region WxH starting at x,y). Native res, no upscale:
ffmpeg -y -i in.jpg -vf "crop=430:320:42:60" -q:v 2 out.jpg

# Match one image's dimensions to another (e.g. before/after pair):
ffmpeg -y -i worn.jpg -vf "scale=1920:1275" -q:v 2 worn-out.jpg

# Extract scroll-scrub frames from a clip (see scroll-effects.md for usage):
mkdir -p seq
ffmpeg -y -i clip.mp4 -vf "fps=12,scale=1200:-2" -q:v 3 "seq/frame_%03d.jpg"
```
Note `scale=W:-2` (uniform, height auto-even) vs `crop=W:H:X:Y` (cut a region).
Use `scale` to resize, `crop` to reframe — mixing them up is the usual cause of a
"stretched" or "cut wrong" image.

---

## Favicons

> **NEVER use a `data:image/svg+xml;base64,...` href.** It renders fine in a browser
> tab, so the bug hides — but Google's [favicon-in-search docs](https://developers.google.com/search/docs/appearance/favicon-in-search)
> require that *"Googlebot-Image must be able to crawl the favicon file"* and that
> `href` be a relative or absolute **URL**. A data-URI is neither, so **Google shows a
> generic globe next to the site in search results.** A 2026-07-24 fleet audit found
> 13 of 14 client sites broken this way. Ship real files, always.

Google's requirements: square (1:1), **at least 8x8**, they recommend **>48x48**, any
valid favicon format, and a **stable URL** (don't churn the path, and don't cache-bust it, which
contradicts the immutable-asset habit everywhere else). **Declare every size the file really
has:** an `.ico` holding a 48px frame but marked `sizes="32x32"` tells Google 32 (field lesson
"A favicon the markup undersells"). Verify the crawl with `curl -A "Googlebot-Image/1.0"`, not a
browser. This section is the one home for favicons in the skill.

`magick` (ImageMagick 7) handles SVG fine on this Mac. Generate the full set from one
brand SVG:

```bash
mkdir -p assets
magick -background none icon.svg -resize 512x512 assets/icon-512.png
for s in 192 180 96 48 32 16; do magick assets/icon-512.png -resize ${s}x${s} /tmp/i-$s.png; done
cp /tmp/i-192.png assets/icon-192.png
cp /tmp/i-180.png assets/apple-touch-icon.png
magick /tmp/i-16.png /tmp/i-32.png /tmp/i-48.png favicon.ico   # multi-size .ico
cp icon.svg assets/icon.svg
```
Fallback if `magick` renders a black square (older builds sometimes do), use Quick Look:
```bash
qlmanage -t -s 512 -o /tmp icon.svg      # -> /tmp/icon.svg.png
sips -z 180 180 /tmp/icon.svg.png --out assets/apple-touch-icon.png
```

Link them in `<head>` — `favicon.ico` at the **root**, which is also where Google and
every browser probe by default:
```html
<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">   <!-- every frame the .ico holds -->
<link rel="icon" href="/assets/icon-192.png" type="image/png" sizes="192x192">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#yourbrand">
```

`site.webmanifest` (192 + 512 + a maskable):
```json
{ "name":"Full Business Name", "short_name":"Brand", "start_url":"/",
  "display":"standalone", "background_color":"#bg", "theme_color":"#brand",
  "icons":[{"src":"/assets/icon-192.png","type":"image/png","sizes":"192x192"},
           {"src":"/assets/icon-512.png","type":"image/png","sizes":"512x512"},
           {"src":"/assets/icon-512.png","type":"image/png","sizes":"512x512","purpose":"maskable"}]}
```
**Netlify serves `.webmanifest` as `application/octet-stream`** unless you say otherwise.
Add to `_headers`:
```
/site.webmanifest
  Content-Type: application/manifest+json; charset=utf-8
```

**The favicon is the last thing Google updates.** On a client site (live Oct 25 2026, 7:08 PM EDT; indexing requested Oct 26),
the results 36 hours later already showed the new site name, description and five sitelinks, but a gray globe for the
icon. Every icon served 200 to `Googlebot-Image`, the `.ico` held 16/32/48, and Google's own favicon service still
returned 404 (`https://www.google.com/s2/favicons?domain=<host>&sz=64`, with agency.example returning 200 as the control).
That's Google catching up. Nothing on the site needs to change. Re-check that URL after a few days rather than changing
the icon. It still returned 404 on Thu Oct 29, 7:30 AM EDT (3.5 days after launch), with every icon serving 200 to the
"Google Favicon" user agent, Googlebot-Image and Googlebot. Google's own page ("Define a favicon to show in search
results", updated 2026-10-27) says crawling "can take anywhere from several days to several weeks", and recommends an
icon "larger than 48x48px". agency.example took two days, so don't promise a date. The property icon in Search Console
comes from the same cache, so it shows the globe too. On Oct 29 we added
`<link rel="icon" type="image/png" href="/icon-192.png" sizes="192x192">` (192 is a multiple of 48, and the file was
already made for the manifest) and requested indexing for the home page again. **Ship that link from the start on every
site:** an `.ico` that stops at 48 px is under Google's recommendation.
**A domain with a history is slower than a new one (checked Sun Nov 1 2026).** Seven days after launch Google's favicon
service still returned 404 for client.example while agency.example, permtracker.app, junkremoval-demo.example and
example-business.com returned 200. Everything we control matched agency.example (head order, icon files, headers, robots),
and Search Console showed the home page crawled Oct 29, 7:45 AM, seven minutes after the 192 px link went live. The
difference: client.example had been a Wix site since 2017 whose only icon was Wix's shared placeholder
(`static.parastorage.com/client/pfavico.ico`, a blank 16 px square), while agency.example was brand new and got its icon in
two days. Our reading (not confirmed by Google): the favicon system refreshes an old host's record on its own slower
cycle. When a rebuilt site's globe outlasts about four weeks, use Google's favicon feedback form from its favicon page;
never rename the icon files to force it.
**Checked Wed Nov 4 2026, from a Search Console Help thread Adam found (2023, a Product Expert's recommended answer):**
put `/favicon.ico` at the root with a 48px or larger frame, request indexing of the home page after any icon change,
and watch Search Console's crawl stats (Settings, Crawl stats, Googlebot type "Image") for the icon fetch. The asker's
icon appeared about a month later, and the expert called the favicon crawler "really low volume". The thread quotes the
old doc ("multiple of 48px", "Any valid favicon format"), which Google has since replaced. On a client site the image
crawler's sampled fetches through Nov 2 included `icon-512.png` (Oct 26) but no `/favicon.ico` or `/icon-192.png`:
Google hadn't fetched the icon yet. realfavicongenerator.net's checker gave a client site and agency.example the same single
error ("no 96x96 desktop PNG favicon"). Google shows agency.example's icon anyway, so that's their convention, not Google's
rule.

### Site name in Google results (ship with the favicon)
The signals and the markup live in one place: `local-seo-and-ai-search.md#site-name`.

---

## Harvesting a client's OWN photos: the three walls and how each one opens

Written 2026-08-12 on a landscaping client, which shipped with **25 real owner-shot
photos up to 4284x5712 and zero stock**. Every one came off a surface that blocks a
plain fetch. Do this before reaching for stock: a trade site lives or dies on whether
the photographs are theirs.

### 1. Google Business Profile — the richest source, and full-resolution

Open the profile in a real browser, click into the photo lightbox, then arrow
through. **The page URL carries the googleusercontent path AND the native pixel
dimensions** (`!7i3024!8i4032`). The size suffix on that path is **not signed**:

```
.../gps-cs-s/AHRPTW...=w203-h270-k-no     ->  the thumbnail Google served
.../gps-cs-s/AHRPTW...=s0                 ->  the ORIGINAL, 3024x4032, 2.2 MB
```

`=s0` returns the untouched upload. `=w2048` and `=w3024-h4032-k-no` also work;
`=w2048x2048` 400s. This turned 14 thumbnails into 14 phone originals, several of
them 4284x5712.

Walk the lightbox with the **Right arrow key** (a click on the next-arrow often does
not register) and read the URL out of the tab context after each press. One press per
photo; there is no bulk endpoint.

### 2. Facebook — `ctp` is unsigned too

`r.jina.ai` gets through the Facebook login wall where `WebFetch` returns only the
`<title>`. It hands back thumbnail URLs, but on fbcdn the **`ctp` sizing parameter is
not covered by the `oh` signature**, so it can be raised or dropped:

| URL | Result |
|---|---|
| as served, `ctp=s206x206` | 206x206, 11 KB |
| `ctp=s1536x1536` | **1536x1536, 450 KB** |
| `ctp` removed entirely | **1536x1536, 450 KB** |
| `stp` removed | 403 — that one IS signed |

Test with one asset before batching. Dropping `stp` or `cstp` breaks the signature;
only `ctp` is free. Send `Referer: https://www.facebook.com/` and a normal UA when fetching.
`mbasic.facebook.com` is retired (it 302s to `www`). The unauthenticated Graph API
`picture` endpoint returns the default silhouette whatever the page shows: 19KB for a
1290x1290 JPEG is the tell, and it identifies that FILE, never that the page has no
picture, so read identity off the rendered page.

### 3. What jina opens, and what it does not

`r.jina.ai` (keyless works) beats `WebFetch` on **Facebook business pages** (full
About, services, contact, page-transparency) and on **the state corporate registry**, which 403s every
direct curl regardless of headers. It does **not** beat Yelp, Bizapedia,
OpenCorporates or individual Facebook photo permalinks — those need a real browser.

### The rule that matters more than any of it

**ASK THE CLIENT FOR THE LOGO ARTWORK BEFORE SPENDING AN HOUR EXTRACTING ONE.** I deskewed, perspective-corrected, keyed and upscaled a phone photo of a foil-printed business card across many rounds and produced something unshippable. Adam then sent the **actual logo file** and it took four minutes to key, crop and wire into the header, footer, preloader and twelve social cards. **The first message to any client should ask for: logo (vector or big PNG), job photos, job video, and their price list.** Extraction is the fallback, never the plan. Same session: the **Facebook Graph picture endpoint returned the DEFAULT AVATAR SILHOUETTE** at 1290x1290 and I shipped it as "their real photo" until an OG card rendered a grey person-shape. **19KB for a 1290x1290 JPEG is the tell** — check the byte size and LOOK at any asset an API hands you.


**Ask the client for the originals first.** A previous build spent an hour deskewing
a foil business card into an unusable logo, then the owner sent the real file and it
took four minutes. Harvesting is the fallback for a demo they have not seen yet, not
the plan. The first message to any client asks for: logo (vector or large PNG), job
photos, job video, and the price list.

### Crops: `object-fit:cover` centres, and the subject usually is not centred

A turf gallery led with a photograph of a house because cover cropped the lawn out of
the bottom of a portrait frame. Keep a **per-image `object-position` focus map** in the
build and emit it from the `img()` helper, and cap any 2-wide feature cell at **2:1** —
8:3 turns a phone photo into a strip of sky.

## The primary-source rule (standing default, Adam 2026-08-13)

**Get every asset from the thing itself.** Brand logo from that brand's own SVG or favicon.
Brand colour by sampling their real artwork's pixels, never by naming a colour. Client photos
from the client, then stock, then diagrams, then ours. Font metrics by loading the real font
and measuring advances.

Drawing from memory produces something **plausible**, which is exactly what gets shipped.
Nextdoor's mark reproduced from recall used `#8ED500`, their old lime; the real brand green
is `#1B8751`, settled in one read by sampling their favicon.

**Then LOOK at it.** Render a mark at ~92px next to a known-good sibling; open the photo;
build a contact sheet. A 24px preview and a path string both hide the defect. And check what
you actually fetched: simple-icons ships wordmarks for some brands, a Graph `picture`
endpoint returns a default silhouette, and Facebook's Photos tab has served images belonging
to entirely different businesses.

## Owner photos: recover the originals, grade once, verify every label and crop (2026-09-14)

- **Messages is a primary source for the owner's photographs.** With Full Disk Access,
  `~/Library/Messages/Attachments` is readable. dHash every image attachment (HEIC via
  `/usr/bin/sips -s format jpeg -s formatOptions 100`) against the site's 480px renditions; 15 of
  25 owner originals came back at 3024x4032 with no name-to-number mapping. The unmatched
  attachments are the owner's personal pictures: hash them, look only to rule them out, say
  "personal photos and screenshots" in the report and never describe or keep them. Adam pointed
  at the threads himself; without that, do not open them.
- **A thumbnail from an old site cannot be sharpened.** Five owner photos exist only at 570x760
  in every build there is; bytes-per-pixel says the source is the cap. The deliverable is the
  list of slugs and a request for the originals, not a softer artefact.
- **Grade once, in the pipeline, under a new rev.** `media.py grade()`: auto-levels at 0.4/99.6
  percentiles, +8% contrast, +7% colour, warm midtones, unsharp; prove it on a before/after
  sheet; every rendition carries one look. Re-encode = rename (`--rev r4`), because
  `/assets/img/*` is immutable for a year.
- **Ladder 480/800/1200/1800/2400 plus the native width below 2400, quality 84.** The native
  width alone served a 3.4 MB 3024px file to retina laptops under `sizes=100vw`.
- **`sizes` is CSS pixels times DPR.** `(max-width:700px) 800px` made phones fetch 1440. Cap the
  SOURCE ladder to shrink phone bytes; never a px value bigger than the viewport.
- **Write the Commons credit BEFORE running media.py.** Credits attach at import time and five
  imports landed uncredited. Assert `all('credit' in media[s] for s in new)`.
- **Every label is a claim; verify it against the picture on a contact sheet.** A previous demo
  filed the Khafre pyramid as a "sunrise balloon"; alt text, place and caption would all have
  inherited it. Two sheets, every slug labelled, read once, before anything ships.
- **Crop sheets at BOTH widths.** Iframe inventory of every `object-fit:cover` image (box,
  natural size, `object-position`) at 1440 and 390, each drawn with PIL from the largest
  rendition. Desktop found a portrait felucca in a landscape arch and a portrait corridor in a
  3:1 band; the fix was a portrait SLOT for each (film plate; the arch took a landscape river
  shot), not focus points. `FOCUS = {slug: "x% y%"}` in content, emitted by `pic()`, for the
  ones that stay.
- **A gallery of "our trips" holds owner photos only** (filter on absence of a credit), minus
  the portrait; natural aspect (fixed height, `width:auto`, `object-fit:contain`) so nothing is
  cropped; the tile grows 1.22 on hover with vertical padding on the strip so growth is never
  clipped; `sizes` sized for the grown tile so retina picks the 1200 rendition.
- **Placement, not sourcing, is usually the "missing photos" complaint.** Map slug to pages
  before answering; 10 photos read as missing because they sat on inner pages while a
  competitor's demo showed all of its 21 in one strip.
- **Photograph the place the copy names.** Every mention of the Nile cruise got a Nile photo;
  Aswan is shown as a Nubian village, not another temple ("too many temple pics everywhere").
  Grep the copy for place names and check each has its own picture nearby.
