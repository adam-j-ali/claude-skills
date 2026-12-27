---
name: office-docs
description: >
  Create, edit, check and render Word (.docx), PowerPoint (.pptx) and PDF files with Python, without wrecking the
  original. Use when the user asks to "edit this Word doc", "change the dates in this document", "read this PDF", "make a
  report, memo or letter", "extract the tables", "redline this", "OCR this scan", "make a presentation from this
  document", "fill this template", "rebrand or restyle these slides", "add transitions or animations", "narrate this
  deck", "is this deck accessible", or names a .docx, .pptx or .pdf file. Proves an edit changed only what was asked,
  catches the .pptx faults PowerPoint refuses, and checks files against WCAG 2.1 AA.
when_to_use: >
  Any task whose input or deliverable is a Word document, a PDF or a PowerPoint deck.
---

<references_contract>
## References

Read the matching reference before you act. The details in them are wrong to guess at.

- `references/docx-editing.md`: editing an existing .docx without wrecking it
- `references/general-decks.md`: planning a deck from a document, native editable building, template fill, restyle, transitions and builds, notes and narration
- `references/pdf-ocr.md`: scanned PDFs: recognising one, byte-identical text layers, page offsets
- `references/pptx-geometry.md`: where PowerPoint really wraps and draws, and the measuring bugs that hide it
- `references/pptx-validity.md`: when a .pptx is actually valid (python-pptx reading it isn't evidence)
</references_contract>

<objective>
Three rules carry most of the value:

1. **An edit to someone's document changes only what was asked.** Prove it with `scripts/docx-verify.py`, which compares
   text and formatting separately. A clean surgical edit reports N text changes and zero formatting changes.
2. **A library opening a file isn't proof it's valid.** `scripts/pptx-validate.py` checks what PowerPoint refuses.
3. **Every deliverable meets WCAG 2.1 AA.** `scripts/a11y-check.py` finds what a machine can find, and a person still looks.
</objective>

<requirements>
Python 3.10 or newer. Install only what the task needs, with the user's yes:

| For | Needs |
|---|---|
| Word | `python-docx`, `lxml` |
| PowerPoint | `python-pptx`, `lxml`, `Pillow` |
| PDF | `PyMuPDF`, `pdfplumber`, `reportlab` |
| Scanned PDFs | `tesseract` |
| Narration | `edge-tts`, or macOS `say` |
| Merging Word runs, schema checks | Anthropic's `document-skills` plugin (`merge_runs.py`, `validate.py`) |
| A true page render of a Word file | LibreOffice (`soffice --headless --convert-to pdf`) |
</requirements>

<execution_context>
| | Action |
|---|---|
| Auto | Read or extract from any document. Render a preview. Run the checks. Write a NEW file. |
| Ask | Overwriting an existing document. Changing metadata such as the author. Installing a package. Anything the user didn't name. |
| Never | Bind a preview server to anything but 127.0.0.1. |

Deliver to a new filename beside the original.
</execution_context>

<process>

<phase name="0_route">
## Phase 0: Route by task

| Task | Approach |
|---|---|
| Read a .docx | `python-docx`. Walk the body in order, because `d.paragraphs` skips tables. |
| Read a .pdf | `pdfplumber` for text and tables, `PyMuPDF` for pages and images. If `get_text()` is empty it's a scan. |
| OCR a scanned .pdf | `scripts/pdf-ocr-layer.py`. Read `references/pdf-ocr.md` first. |
| Create a .docx or .pdf | `python-docx`, `reportlab` |
| Edit an existing .docx | Phase 2 |
| Look at a file | `scripts/preview-doc.py` |
| Build a deck from a document or brief | `references/general-decks.md` sections 1 and 2 |
| Fill, restyle or re-lay-out a deck | `scripts/pptx-template-fill.py`, `scripts/pptx-restyle.py`, `scripts/pptx-text-ledger.py` |
| Transitions, builds, Morph, kiosk, narration (only when asked) | `scripts/pptx-motion.py`, `scripts/notes-to-audio.py` |
| Check text overflow in a deck | `scripts/pptx-render-check.py` |
| Check PowerPoint will open a .pptx | `scripts/pptx-validate.py` |
| Check accessibility | `scripts/a11y-check.py <file>`: .pptx (add `--pdf <PowerPoint's own PDF>` for contrast), .docx, .pdf, video |
| Check a video for flashing | `scripts/flash-check.py` |
</phase>

<phase name="1_understand_before_editing">
## Phase 1: Read the whole document before changing one character

Dump the real structure, tables included, in document order. Tell the user what it contains, what varies, and what the
change implies. Look at headers and footers, at `docProps/core.xml` (the author often names someone else), and at whether
the year is written in the file at all. State the plan and the open questions before editing.
</phase>

<phase name="2_edit_surgically">
## Phase 2: Edit

Unzip, merge the runs, edit `word/document.xml`, zip it again. The commands and every trap are in
`references/docx-editing.md`. Two rules matter most:

- **Edit by node, never by string replace.** "Nov 1" is part of "Nov 15". Walk to the cell, assert its current text, then
  set it.
- **Derive values, never type them.** Compute dates with `datetime` and assert the weekday.
</phase>

<phase name="3_verify">
## Phase 3: Verify, three ways

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/docx-verify.py" in.docx out.docx \
      --expect-cols 1,4 --expect-text-changes 27 --allow-new-paragraphs 4
```

1. **The structural check above.** Declare what you meant to change, and it fails on anything else.
   `--expect-text-changes` is an exact count. When an edit moves cells, their formatting moves too: declare those columns
   with `--allow-formatting-cols`.
2. **An independent read-back.** Reopen the finished file and print its content.
3. **Look at it.** `scripts/preview-doc.py out.docx` prints a local address to open.

Probe any new check with deliberately broken input, and read its own exit code: after `cmd | tail`, `$?` is tail's.
</phase>

<phase name="4_deliver">
## Phase 4: Deliver

Report what changed as a table, and flag what you found and left alone: old metadata, inherited author names, formatting
quirks you kept.
</phase>

</process>

<success_criteria>
- [ ] The source file is unmodified and the result has a new name
- [ ] Every edit asserted the value it replaced
- [ ] `docx-verify.py` exits 0 with the intended count and zero formatting changes
- [ ] The finished file was reopened, read back and looked at
- [ ] `a11y-check.py` exits 0, or each gap is named for the user to decide
- [ ] A .pptx passes `pptx-validate.py`
</success_criteria>
