# PowerPoint geometry, and why a deck that "passes" still looks broken

Everything here was measured while rebuilding decks from a publisher's template, against
what PowerPoint actually drew.

## The measurement bug that caused every overlap

Building a PIL font at `pt * N` pixels and then converting widths back to inches by
dividing by `N * 96` is **wrong by a third**. A point is 1/72 inch, so the divisor is
`N * 72`.

```python
f = ImageFont.truetype(CALIBRI, int(pt * 4))
avail = (width_in - 0.20) * 72 * 4      # NOT * 96 * 4
```

Dividing by 96 makes every measured string 33% narrower than it really is, so text that
PowerPoint wraps is predicted to fit on one line, the block is measured too short, and
the figure placed below it lands on the words. Three separate "fixes" were built on top
of this bad number (bigger clearance, then fixed bands, then a safety multiplier) before
the arithmetic itself was checked.

**Keep the measuring and the drawing in ONE function.** The failure was two estimators
that disagreed: `pptx-render-check.py` drew text at `DPI/72` px per point (correct) while
the placement code measured at 96. Whenever a checker and a placer disagree, at least one
is wrong and you cannot tell which from a green run.

## What PowerPoint wraps at

Not the shape width. Subtract:

- **0.1in inset on each side** (the default `lIns`/`rIns`)
- **the bullet hanging indent**, about 0.35in per outline level

So a 9.0in body box wraps a level-0 bulleted line at roughly 8.45in and a level-1 line at
about 8.10in. Ignoring this made the shared render gate wrap later than PowerPoint, which
is why real overlaps passed it.

## Titles grow UPWARD

Some templates anchor the title placeholder to the bottom:

```xml
<a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0" anchor="b" anchorCtr="0"/>
```

A title one line longer than the box therefore grows off the TOP of the slide and the
first line is cut. No line-count estimate prevents this; the structural fix does:

```python
bodyPr.set("anchor", "t")        # now it grows down, into empty space
```

## Setting position on an inheriting placeholder zeroes the rest

A placeholder that inherits its geometry from the layout has no `<a:xfrm>`. Writing only
some of it makes python-pptx materialise a partial one and **left and width silently
become 0**:

```python
t.top = Inches(0.24); t.height = Inches(1.40)
t.width   # -> 0    and every later measurement is nonsense
```

Read all four first, then write all four. A whole pass of "every title needs shrinking to
22pt" came from measuring against a zero width.

## The footer band is real content

On one master the logo sat at **7.02in** and the copyright line at **7.03in**, on a slide 7.5in tall.
Content placed below ~6.90in sat on top of them. The layout's own body placeholder stopped
at 6.72in, which is the better guide. Anything computing "the bottom of the usable area"
must read the master, not assume.

## A reused source slide ignores added body text

Cloning a slide from the source deck and then writing `body=` onto it does nothing: the
text vanishes with no error anywhere. Either build the slide from a layout, or accept that
the reused one keeps exactly the text it came with. Gate it: assert every planned line is
findable in the saved file.

## Six more traps

More traps, each one found because PowerPoint's own render disagreed with a check:

- **Measure in the template's real font.** One theme was **Arial with zero insets**,
  and its master added about **15 pt of space before every paragraph**. Measuring in Calibri
  put text on pictures on ten slides in PowerPoint's PDF while the Calibri-based check
  passed. Read the theme fonts and the master's paragraph spacing before measuring.
- **A template can split words across runs** ("s" + "uperior"). Joining runs with spaces breaks
  words; join runs as-is and add spaces only between lines.
- **A PowerPoint crop (`srcRect`) makes the exported PDF report the UNCROPPED image box**, so
  an overlap check flags text the picture never covers. Crop the pixels instead (JPEG q95):
  it also cut the deck from 32 to 24 MB.
- **A connector added with python-pptx carries the theme's line style, shadow included.**
  Remove `p:style` and add an empty `a:effectLst`, or every leader line gets a drop shadow.
- **Moving a label without redrawing its leader line** leaves lines crossing and pointing at
  nothing. Read the line's target first, then draw a new line to it.
- **PowerPoint's PDF export fails with -609 from a folder it was never granted**; export
  from one it already has access to, and delete the temporary copy afterwards.

And one about looking: **review at full size, four slides per sheet.** Twelve 500-px
thumbnails per sheet passed slides whose crossed lines were obvious at full size.
