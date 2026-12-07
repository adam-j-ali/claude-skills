# Images terrain needs

build.py refuses to run until every file below exists, and it writes each `<img>`'s `width` and
`height` from the file itself, so size them before the build, not after.

## Photos: `assets/img/`

| file | what | size |
|---|---|---|
| `hero.jpg` | the homepage photo header and three inner headers | 1800x1200 or wider, **landscape**: a portrait source crops to its middle and shows roofline |
| `mowing.jpg` | lawn care hub, mowing page, homepage circle and card | 1600x1200 |
| `tree-trimming.jpg` | tree hub and both tree pages, homepage card | 1600x1200 |
| `mulch.jpg` | mulch page, homepage arch and card | 1600x1200 |
| `edging.jpg` | shrub page, about circle, homepage pair | 1600x1200 |
| `pressure-washing.jpg` | pressure washing page, homepage card | 1600x1200 |
| `junk-removal.jpg` | cleanups hub, junk and storm pages, homepage pair | 1600x1200 |

The client's own job photos first. Stock is a stand-in, and when it ships the footer disclaimer
says so (`site.json` `disclaimer`). Compress to about 200 to 350 KB each (`references/images.md`).

## Brand files: `assets/`

| file | what |
|---|---|
| `icon-192.png`, `icon-512.png` | the logo mark, square; 192 shows in the nav and footer, 512 is the JSON-LD `logo` |
| `apple-touch-icon.png` | 180x180, no transparency |
| `favicon.svg` | the shipped one is a placeholder mark in the default palette: replace it |
| `og.jpg` | the social card, a real JPEG at 1200x630, rendered from the site's own type (`references/quality-checklist.md#social-card`) |
