"""Add an invisible, searchable text layer to a scanned PDF without re-encoding a page.

Per page: hand tesseract the scan's own embedded JPEG (or a render, if a page is not the
usual single-JPEG scan), get a TEXT-ONLY PDF back, and draw it over the original with
show_pdf_page. Image bytes stay identical; get_text() and Find start working. This is
what ocrmypdf does, for a machine without it.

  python3 pdf-ocr-layer.py in.pdf out.pdf [--pages 49-54,83-86] [--workers 2]

Measured on an 816-page 200-dpi scan: ~4 s/page/worker on the native JPEG,
3x faster than a 300-dpi render for the same text. Layers are cached beside the output so
a killed run resumes. Doctrine: ../references/pdf-ocr.md
"""
import argparse
import multiprocessing as mp
import pathlib
import subprocess
import sys
import tempfile

import fitz

TESS = "/usr/local/bin/tesseract"


def parse_pages(spec, n):
    if not spec:
        return list(range(1, n + 1))
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return [p for p in out if 1 <= p <= n]


def make_layer(args):
    src, cache, pageno = args
    out = cache / f"p{pageno:04d}.pdf"
    if out.exists() and out.stat().st_size > 0:
        return pageno, None
    try:
        doc = fitz.open(src)
        pg = doc[pageno - 1]
        imgs = pg.get_images(full=True)
        info = doc.extract_image(imgs[0][0]) if len(imgs) == 1 else None
        if info and info["ext"] == "jpeg" and info["width"] > 800:
            img = cache / f"p{pageno:04d}.jpg"
            img.write_bytes(info["image"])
            dpi = round(info["width"] / pg.rect.width * 72)      # true dpi of the scan
        else:
            pix = pg.get_pixmap(dpi=300)
            pix.set_dpi(300, 300)
            img = cache / f"p{pageno:04d}.png"
            pix.save(img)
            dpi = 300
        doc.close()
        r = subprocess.run([TESS, str(img), str(out.with_suffix("")), "--dpi", str(dpi),
                            "--psm", "3", "-c", "textonly_pdf=1", "pdf"],
                           capture_output=True, text=True, timeout=300)
        img.unlink(missing_ok=True)
        if r.returncode != 0 or not out.exists():
            return pageno, r.stderr[-200:]
        return pageno, None
    except Exception as e:                      # one bad page must not kill the run
        return pageno, str(e)[-200:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=pathlib.Path)
    ap.add_argument("out", type=pathlib.Path)
    ap.add_argument("--pages", default="", help="1-based, e.g. 49-54,83-86 (default: all)")
    ap.add_argument("--workers", type=int, default=2, help="2 is right for 4 cores / 8 GB")
    ap.add_argument("--cache", type=pathlib.Path, default=None)
    a = ap.parse_args()
    if a.src.resolve() == a.out.resolve():
        sys.exit("refusing to overwrite the source")
    doc = fitz.open(a.src)
    n = doc.page_count
    doc.close()
    pages = parse_pages(a.pages, n)
    cache = a.cache or a.out.with_suffix("").with_name(a.out.stem + ".ocr-cache")
    cache.mkdir(parents=True, exist_ok=True)

    failed = []
    with mp.Pool(a.workers) as pool:
        for i, (pageno, err) in enumerate(pool.imap_unordered(
                make_layer, [(a.src, cache, p) for p in pages], chunksize=4), 1):
            if err:
                failed.append(pageno)
            if i % 50 == 0 or i == len(pages):
                print(f"  {i}/{len(pages)} layers", flush=True)

    doc = fitz.open(a.src)
    for p in pages:
        lay = cache / f"p{p:04d}.pdf"
        if lay.exists():
            L = fitz.open(lay)
            doc[p - 1].show_pdf_page(doc[p - 1].rect, L, 0)
            L.close()
    doc.set_metadata({**doc.metadata, "keywords": "OCR text layer added; page images unchanged"})
    doc.save(a.out, garbage=3, deflate=True)
    doc.close()

    chk = fitz.open(a.out)
    chars = [len(chk[p - 1].get_text().strip()) for p in pages]
    print(f"wrote {a.out.name}: {len(pages)} page(s) layered, "
          f"{sum(1 for c in chars if c)}/{len(pages)} now carry text, "
          f"{len(failed)} failed{(' ' + str(failed[:10])) if failed else ''}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
