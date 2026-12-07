"""Write a fan deck's markup from a small JSON file: a stack of real pictures that fans out as the section scrolls.

    python3 fan_deck.py deck.json > deck.html        # then paste or include it; load fan-deck.css and fx-scroll.js

deck.json:
    {
      "variant": "section",                 # "section" (text column + deck) or "hero" (giant word + deck, no column)
      "id": "film",                         # the section's id
      "label": "The film, up close",        # aria-label, used when there's no heading id
      "heading_id": "film-h",               # optional: the id of the h2 inside copy_html (aria-labelledby)
      "copy_html": "<h2 id=\"film-h\">...</h2><p>...</p>",   # section variant: the text column, as HTML
      "word": "ElutiGLASS",                 # hero variant: the giant word behind the deck
      "cards": [
        {"src": "/img/a.webp", "alt": "What the picture shows.", "title": "The film itself", "source": "Photograph: a client site",
         "stacked": [2, 1, -4], "fanned": [-15, -17, -2]}
      ]
    }

stacked and fanned are [x in vw, y in vh, rotation in degrees] from the stack's anchor (fan-deck.css --fd-anchor-x/y).
Leave fanned out and the cards are laid out in rows of three (then two) around the anchor. Every card needs a title
and a source: a picture on the page says what it is and where it came from.
"""
import html
import json
import sys

ROW = 3                       # cards per row when laid out automatically
GAP_X, GAP_Y = 17, 36         # vw between columns, vh between rows
TILT = [-2, 1.5, -1.5, 1.5, -1, 2, -2.5]
STACK = [(2, 1, -4), (3, 0, 3), (4, 1, -2), (3, 2, 5), (2, 1, -6), (3, 0, 4), (4, 2, -3)]


def auto_layout(n: int) -> list[tuple[float, float, float]]:
    """Rows of ROW cards (the last row centred), the whole block centred on the anchor."""
    rows = [list(range(i, min(n, i + ROW))) for i in range(0, n, ROW)]
    out = []
    for r, row in enumerate(rows):
        y = (r - (len(rows) - 1) / 2) * GAP_Y
        for c, i in enumerate(row):
            x = (c - (len(row) - 1) / 2) * GAP_X
            out.append((round(x, 1), round(y, 1), TILT[i % len(TILT)]))
    return out


def card(i: int, c: dict, fanned: tuple, hero: bool) -> str:
    a = c.get("stacked") or STACK[i % len(STACK)]
    b = c.get("fanned") or fanned
    t0, t1 = .1 + i * .045, .4 + i * .045
    fx = (f"x: {t0} {a[0]}, {t1} {b[0]}; y: {t0} {a[1]}, {t1} {b[1]}; r: {t0} {a[2]}, {t1} {b[2]}; "
          f"s: {t0} {1.06 if i == 0 else 1}, {t1} 1")
    cap_fx = f"o: {round(t1 - .06, 3)} 0, {round(t1 + .02, 3)} 1"
    first = ' fetchpriority="high"' if (hero and i == 0) else ' loading="lazy"'
    e = html.escape
    return (f'<figure class="fd-card" data-fx="{fx}" data-fx-sm="o: 0 1">'
            f'<img src="{e(c["src"])}" alt="{e(c["alt"])}"{first}>'
            f'<figcaption data-fx="{cap_fx}" data-fx-sm="o: 0 1"><b>{e(c["title"])}</b>{e(c["source"])}</figcaption></figure>')


def build(d: dict) -> str:
    cards = d["cards"]
    for c in cards:
        missing = [k for k in ("src", "alt", "title", "source") if not c.get(k)]
        if missing:
            sys.exit(f"card {c.get('src', '?')}: missing {', '.join(missing)}")
    hero = d.get("variant") == "hero"
    lay = auto_layout(len(cards))
    # cards in reading order, so a phone's grid and a screen reader take them first to last; the stack's order comes
    # from fan-deck.css (the first card on top), with no inline style for a strict CSP to allow
    deck = "\n      ".join(card(i, c, lay[i], hero) for i, c in enumerate(cards))
    label = f'aria-labelledby="{d["heading_id"]}"' if d.get("heading_id") else f'aria-label="{html.escape(d.get("label", "Pictures"))}"'
    if hero:
        inner = f'<p class="fd-word" aria-hidden="true">{html.escape(d["word"])}</p>\n    <div class="fd-cards">\n      {deck}\n    </div>'
    else:
        inner = f'<div class="fd-copy">\n      {d["copy_html"]}\n    </div>\n    <div class="fd-cards">\n      {deck}\n    </div>'
    cls = "fd fd--hero" if hero else "fd"
    return f'<section class="{cls}" id="{d.get("id", "deck")}" {label} data-fx-scope>\n  <div class="fd-stage">\n    {inner}\n  </div>\n</section>\n'


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(build(json.loads(open(sys.argv[1]).read())), end="")
