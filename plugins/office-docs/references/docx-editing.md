# Editing an existing .docx without wrecking it

`docx-js` cannot open an existing document and `python-docx` rewrites more than you think, so the
reliable route for editing someone else's file is: unzip, edit `word/document.xml`, rezip.

```bash
SK=<Anthropic's docx skill folder>       # from its document-skills plugin: merge_runs.py and validate.py
unzip -q in.docx -d unpacked/
find unpacked -type l -delete
python3 $SK/scripts/merge_runs.py unpacked/
# edit unpacked/word/document.xml IN PLACE - never reformat or pretty-print it
(cd unpacked && rm -f ../out.docx && zip -qXr ../out.docx .)
python3 $SK/scripts/office/validate.py out.docx --original in.docx
```

## The traps, in the order they bite

**1. The text you can see is not in the file.** Word fragments a phrase across many `<w:r>` runs
carrying revision ids and spell-check state. Measured on a real schedule: `'Aug. 23' in xml` was
**False** while the document plainly displayed `Aug. 23`. `merge_runs.py` coalesces adjacent
runs that share formatting; it changes run count, never rendering. Run it FIRST, then re-check
contiguity before relying on any string operation.

**2. A short date is a substring of a longer one.** `"Nov 1"` occurs twice in a document whose
only literal `Nov 1` is one cell, because `"Nov 15"` contains it. Global replace corrupts the
second and looks successful. **Address the node, not the string.** Walk to the cell, assert its
current text, assign. Same family as the standing `str.replace()`-matches-nothing trap, but
worse: this one matches too much rather than too little.

**3. Assert the prior value on every edit.** If the document is not what you assumed, you want a
traceback, not a silently mangled file.

```python
ts = tc.findall(f'.//{W}t')
assert len(ts) == 1, f"{len(ts)} text nodes, expected 1"
assert ts[0].text == expected, f"expected {expected!r}, got {ts[0].text!r}"
ts[0].text = new
```

**4. Derive, do not transcribe.** Generate dates with `datetime` and assert the invariant that
matters (`assert d.weekday() == 4` for "must be a Friday"). Sixteen typed dates is sixteen chances
to be quietly wrong. Encode the RULE, not the answers: "due the day before the next meeting that
actually happens" survives a holiday skip; a hand-typed list does not.

**5. Adding paragraphs.** Insert before the target element with lxml's `addprevious`. Match the
document's own defaults - check `docDefaults` in `styles.xml` for the base size (`w:sz` is
HALF-points, so `24` = 12pt) and check what the existing table runs actually use. Setting text via
lxml's `.text` escapes `&` for you; hand-built XML strings do not.

**6. `zip -X` matters.** Without it you add extra attributes; `-r` from INSIDE the unpacked dir so
paths are relative. Delete the target first, `zip` updates rather than replaces.

## Verification that actually proves something

Rendering and eyeballing is necessary but weak: it cannot show you that a cell's shading survived.
A raw XML diff is the opposite problem - `merge_runs` legitimately rewrites run structure, so
everything looks changed.

Use `scripts/docx-verify.py`. It compares text, `<w:tcPr>`, and per-run formatting fingerprints,
and reports text changes separately from formatting changes. A surgical edit is **N text changes,
0 formatting changes**.

It collapses CONSECUTIVE identical run fingerprints before comparing, because merging adjacent
same-formatted runs changes the count without changing a pixel. Without that collapse the gate
fires on its own prerequisite step - a false positive that trains you to ignore it.

Probe it both ways before trusting it. Verified: it passes the real edit, fails a wrong
`--expect-cols`, fails an undeclared paragraph count, fails a wrong change count, and fails a
fixture where the TEXT is identical but one cell was bolded and another shaded red.

## Tracked changes and comments

- Redline by wrapping runs in `<w:ins>`/`<w:del>` with `w:id`/`w:author`/`w:date`. Inside
  `<w:del>` the element is `<w:delText>`, not `<w:t>`. Validate with
  `--author "<name>" --original in.docx` to catch text you changed WITHOUT tracking, which is
  invisible in the accepted view.
- `comment.py` writes all six cross-linked parts, then prints the
  `<w:commentRangeStart>`/`<w:commentRangeEnd>`/`<w:commentReference>` markers you must place
  yourself. Until you place them the comment exists but anchors to nothing and is not visible.
- `accept_changes.py` needs LibreOffice. To produce a clean accepted copy without it, strip `<w:del>` elements and unwrap `<w:ins>` manually, and remember
  a deleted paragraph mark means "join to the next paragraph" - dropping that step leaves a stray
  empty bullet.

## Things worth reporting to the user, not silently fixing

- `docProps/core.xml` `creator` / `lastModifiedBy` frequently name other people. Inherited author
  metadata is invisible unless someone opens File > Properties. Flag it, and ask before changing it.
- Formatting inconsistencies in the source (a stray `Aug.` with a period among bare `Sept 13`s).
  Ask whether to normalize or preserve. Preserving quirks is a legitimate choice.
- **Accessibility gaps** (WCAG 2.1 AA): run `a11y-check.py` on
  the source and the output. Non-visual fixes go in and get reported (a missing title or language,
  alt text, a table's header-row flag). Anything the reader would see change is the author's call, and that
  includes turning a bold line into a Heading style, which changes its look. A surgical edit's `docx-verify.py` counts these
  as formatting changes: declare them.

## Generating tracked changes (rather than editing them in)

When the deliverable is a revised document with every change tracked, do not edit the source .docx run by run. Parse the original
into a block model, apply the edits to a copy of the model, and render BOTH from one writer: the clean file from the updated model,
the tracked file by diffing original vs updated block by block. Word-level diff inside a changed paragraph, whole-block `w:ins` /
`w:del` for added or removed paragraphs, `w:trPr` marks for table rows. Treat `[n]` citations as their own diff tokens. Write multi-citations in first-appearance order, because a renumbering step otherwise renders `[33],[25]`, and
keep every wording change in the build script and rebuild, never in the .docx by hand.
