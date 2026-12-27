# Is this .pptx actually valid? (python-pptx opening it is not evidence)

PowerPoint refused a deck with *"found a problem with content ... PowerPoint can attempt
to repair the presentation"* while python-pptx opened the same file without a murmur,
every XML part parsed, and a hand-written validator reported VALID. Three ways of being
sure were all wrong at once.

**The rule: a package is valid when a validator that has been shown to catch a real
defect says so. Not when a library can read it.**

## The two defects that caused it

### 1. Duplicate entries in the zip

Removing a slide via `prs.slides._sldIdLst` unlinks it but leaves the slide part and its
`.rels` in the package. A later `prs.save()` then wrote those orphans **twice**:

```
ppt/slides/slide26.xml          <- appears twice
ppt/slides/_rels/slide26.xml.rels
```

A zip with duplicate names is what PowerPoint was rejecting. Prune orphaned slide parts
after any slide removal (`clean.py` in Anthropic's pptx skill does it) and assert:

```python
n = zipfile.ZipFile(deck).namelist()
assert not {x for x in n if n.count(x) > 1}
```

### 2. Image bytes that disagree with the part name

Re-encoding a PNG part to JPEG to save space, while leaving it named `image19.png` and
declared `image/png` by the `<Default Extension="png">` rule, produces an invalid package.
PowerPoint tolerated it for a while and then stopped.

A format change must **rename the part and rewrite every reference**: each `.rels`
`Target="../media/..."`, plus a `<Default Extension="jpg" ContentType="image/jpeg"/>` in
`[Content_Types].xml` if absent.

## What to check

`scripts/pptx-validate.py` covers, in order of how much they have actually bitten:

1. duplicate zip entries
2. image bytes vs the part extension and its declared content type
3. every relationship Target resolves to a part that exists
4. every part extension has a Default or Override
5. well-formed XML in every `.xml`/`.rels`
6. on every slide, for hand-written transitions, builds and narration: children in
   schema order (cSld, clrMapOvr, transition, timing, extLst), no duplicate shape ids, no animation or
   audio cue aimed at a shape that isn't on the slide, no repeated timing ids, and every
   `mc:Choice Requires` prefix declared. Each was tested with a planted defect, and real
   animated decks pass.

**Probe it against a known-bad file before believing a clean run.** The validator written
during this incident passed the very file PowerPoint was refusing, because it checked
everything except duplicates.

## Two things that are NOT corruption

- **PowerPoint prompting to save a file you only opened.** It normalises XML written by
  other tools and flips the modified flag. Harmless; answer "Don't Save".
- **A transparent PNG going black.** That is `convert("RGB")` flattening alpha onto black,
  not a broken file. Composite onto white first:

```python
if im.mode in ("RGBA", "LA", "P"):
    im = im.convert("RGBA")
    im = Image.alpha_composite(Image.new("RGBA", im.size, (255,)*4), im)
```

It turned a blue Langerhans cell into a blue blob on a black square, and rendered a
rule-of-nines SVG as an unreadable black rectangle with invisible labels.
