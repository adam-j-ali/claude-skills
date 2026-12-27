# Scanned PDFs: reading them, and adding a text layer without touching the scan

Every number here was measured on one 816-page scan of a printed manual (314 MB).

## Recognise a scan before promising anything

```python
d = fitz.open(p)
d.metadata["creator"]            # 'VersaLink B7025' = a Xerox MFP. It is a scan.
sum(len(pg.get_text().strip()) for pg in d)   # 0 across 816 pages
```

Every page was one 1700x2200 JPEG (letter at 200 dpi), zero characters. **The bookmarks
were still real text** (136 of them, added after scanning), so navigation worked without
OCR. Check `get_toc()` separately from `get_text()`; they fail independently.

"Can you read it?" has two answers and both must be given: **visually, yes** (render a
page and look: this scan was clean); **programmatically, no** until a text layer exists.

## What it needs

`tesseract` with its **`pdf` config**, which is what makes text layers possible, and `PyMuPDF`. `ocrmypdf` does the
same job in one command where it's installed; this is the way without it.

## Text layer that leaves the scan byte-identical

What ocrmypdf does, by hand. Per page:

```bash
tesseract page.jpg out --dpi 200 --psm 3 -c textonly_pdf=1 pdf   # out.pdf: text, NO image
```

then draw that transparent page over the original with PyMuPDF:

```python
lay = fitz.open("out.pdf")
doc[i].show_pdf_page(doc[i].rect, lay, 0)
```

Proven on the artifact: the page's image xref and bytes are unchanged (hash-compared to
the source), `get_text()` goes from 0 to ~3,400 characters, `search_for("basal lamina")`
hits. Reference implementation: `scripts/pdf-ocr-layer.py`.

## Feed tesseract the native image, not a render

The scan has no detail above 200 dpi, so rendering pages at 300 dpi only interpolates.
Measured on one page:

| input | time | chars |
|---|---|---|
| 300 dpi render, `--psm 1` | 17.6 s | 3467 |
| 300 dpi render, `--psm 3` | 12.9 s | 3467 |
| **native JPEG, 200 dpi, `--psm 3`** | **4.1 s** | 3440 |

Pull the JPEG with `doc.extract_image(xref)["image"]` and pass `--dpi 200` so the text-only
PDF comes out letter-sized (612x792) and overlays without scaling. `--psm 1` runs
orientation detection on every page; upright scans do not need it.

## Printed page vs PDF page

This book runs **20 pages ahead** (printed 117 = PDF 137). Verify an offset by reading
the printed folio AND the section heading off the scan, on the first and last page of
every range you intend to use, and then LOOK at a contact sheet of them. Folio OCR on a
decorated footer band is flaky (empty or misread on 4 of 11 pages here); the heading
plus a visual check is what actually confirmed each range.

## Running it over a whole book

Time a few worker counts on a sample first: two workers was the limit on a 4-core laptop with 8 GB. Use `nice -n 10`, a
lock directory, a log file, and cached per-page layers so a killed run resumes. On that laptop the native-JPEG path took
~4 s/page/worker, so ~28 min for 816 pages.

If a second process builds a subset of the same pages at the same time, order the big
run **back to front** so the two never write the same cache file.

**After editing a script with `sed`, `ast.parse` it before launching.** A comment
dropped mid-statement produced a `SyntaxError`, the background job died on its first
line, and only its exit code said so.

## A text layer isn't accessibility

An OCR layer makes a scan searchable and selectable, but the PDF is still untagged: no headings,
reading order, language or alt text, so it fails WCAG 2.1 AA. For readers who need it, the accessible version is a real document (Word, with
headings and alt text, saved to a tagged PDF). `a11y-check.py` reports both problems.

## Extracting pages for distribution

Copy pages with `out.insert_pdf(src, from_page=, to_page=)` (verbatim, no re-encode),
overlay the text layers, put the citation in the PDF metadata rather than stamped on the
page, and verify by hashing each output page's image against the source
page it claims to be.
