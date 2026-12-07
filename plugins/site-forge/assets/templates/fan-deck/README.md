# Fan deck: a stack of real pictures that fans out as you scroll

Adam's pick, Oct 21 2026, on a client site specimen-showcase hero: "its sick save it so i can use it anytime i do
anything else". Reach for it on any site that has several real pictures that belong together. Don't wait to be asked.

## The piece

A section pins to the screen. A stack of pictures sits in it like a pile of prints, the first one on top. As the visitor
scrolls, the cards slide out one after another into a loose spread. Each card then shows a caption naming what it shows and
where it came from. When the spread is done, the section lets go and the page carries on.

- **Section variant:** a text column on the left, the deck on the right. a client site uses it for "Two drugs, one after the
  other": the film's photograph, then the micrograph of each layer, then the cross-section, then day 28.
- **Hero variant:** a giant word behind the deck, no text column. the client's `/hero-showcase/` is the full version. It
  has 7 cards, an exit where the spread flies back and fades, and a closing line.

## Files

| File | What it does |
|---|---|
| `fx-scroll.js` | The engine. Each `[data-fx]` layer carries keyframes against its section's scroll share. Tracks are opacity, scale, x and y (vw, vh), rotation and a circular reveal. There's a phone path (`data-fx-sm`) and a still state for reduced motion (`data-fx-still`). No dependencies. |
| `fan-deck.css` | The layout, set through custom properties (`--fd-ground`, `--fd-ink`, `--fd-card`, `--fd-anchor-x/y`, `--fd-header`). It also covers the phone grid and reduced motion. |
| `fan_deck.py` | Writes the section's markup from a `deck.json`. It lays the cards out in rows when you don't give positions, and it refuses a card with no title or source. |
| `demo/` | A working page: `cd` to this folder, run `python3 -m http.server`, then open `/demo/`. |

## Using it

1. Copy `fx-scroll.js` and `fan-deck.css` into the site. Load the script once, deferred or at the end of `body`. Map the
   custom properties to the site's own tokens.
2. Write a `deck.json` (see the docstring in `fan_deck.py`), run `python3 fan_deck.py deck.json`, and put the section
   in the page. On a site with a build step, generate it there instead.
3. Look at it at the viewer's window, at 1440 x 900 and at 390 x 844, and with reduced motion on.

## Rules it was built to

- **Real pictures only, each labeled.** The caption title says what the picture shows. The source line says where it's
  from (a photographer, a patent figure, a license). If a picture isn't the product, the caption says so. A stack of
  stock filler defeats the point.
- **The first card is the product itself.** It sits on top of the stack and is the first thing anyone sees.
- **4 to 7 cards.** Fewer looks thin. More don't fit a 725 px tall window with captions. Captions are a title plus a
  short source; put long facts in the text column.
- **Phones get a plain two-column grid in reading order.** Nothing is pinned or animated there. The cards are written
  first to last, and the stack order comes from CSS z-index, so a screen reader also reads them in order.
- **Reduced motion shows the finished spread without the pin.**
- **Strict CSP:** the engine writes only through the CSSOM (transform, opacity, visibility, clip-path), and the markup
  has no inline styles.
- Keep the text column clear of a fixed header (`--fd-header`). The stack anchors right of center, so the spread
  never runs under the text.

## Tuning

- **Pace:** the section is `240svh`. Taller is slower. Each card moves from `p = .1 + i * .045` to `p = .4 + i * .045`,
  and its caption fades in as it lands (in `fan_deck.py`, `card()`).
- **Positions:** give `stacked` and `fanned` per card as `[x vw, y vh, degrees]` from the anchor. Otherwise the rows
  use `GAP_X` 17vw and `GAP_Y` 36vh.
- **An exit** (the hero version): add keyframes past `p = .7` that bring x and y back to 0, scale to .5 and fade
  opacity to 0. See the `card()` function in the client's `site/build/tools/hero_options.py`.

## Where it came from

A client's product showcase: the section variant on the home page, and a full hero
variant with 7 cards, a giant word, an exit and a closing line.

The demo was checked on Wed Oct 21 2026 at 1290 x 725 and 390 x 844 in headless Chrome: the stack, the half-fanned
state, the full spread and the phone grid, with a clean console.
