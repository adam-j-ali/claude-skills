#!/usr/bin/env python3
"""Add AVIF <source> elements to hand-authored HTML that already ships WebP.

For sites with no generator, where the markup IS the source. Two shapes occur
and both are handled:

  A. <picture><source type="image/webp" srcset="..."><img ...></picture>
     -> insert an AVIF <source> BEFORE the webp one (browsers take the first
        source they can decode, so best format must lead)

  B. a bare <img src="x.webp" ...>
     -> wrap in <picture> with an AVIF source and the original <img> as
        fallback

Only rewrites when the .avif file actually exists on disk, so a missing
encoder degrades to WebP rather than pointing at 404s.

Idempotent: a <picture> that already contains an AVIF source is skipped, so it
is safe to run repeatedly. Verify that, because a non-idempotent image rewrite
double-wraps and pages grow silently every build.

This is the only tool in the skill that MAKES .avif files. --generate encodes an
.avif beside every .webp that has none (Pillow, quality 58, the setting the
Aug 2026 retrofit measured at 8 to 27% under WebP), skipping dist/, research/,
node_modules/ and .git/. It needs a Pillow that can write AVIF: Pillow 11.2+,
or an older Pillow with pillow-avif-plugin (miniconda here has 10.4 plus the
plugin; /usr/bin/python3 has 11.3). It asks before nothing, so it never
installs one: it says which is missing and exits 1.

  ./add-avif.py <site-dir> [--generate] [--apply]

  --generate  also encode the missing .avif files (before patching markup)
  --apply     write files; without it, report what WOULD change and touch nothing

Exit 1 when any encode failed or AVIF can't be written, so a build step that
calls it goes red instead of shipping WebP-only pages that look finished.
"""
import importlib
import re
import sys
from pathlib import Path

SKIP_DIRS = ("dist", "research", "node_modules", ".git")
AVIF_QUALITY = 58

# .avif files a dry run of --generate WOULD make, so the markup report counts
# the sources those files would earn instead of reporting nothing to do.
PENDING: set[Path] = set()


def avif_exists(site: Path, url: str) -> bool:
    """url is a site-absolute or relative path from the HTML."""
    p = url.split("?")[0]
    cand = (site / p.lstrip("/")).with_suffix(".avif")
    return cand.exists() or cand in PENDING


def avif_writer():
    """Return PIL.Image if it can write AVIF, else None."""
    try:
        from PIL import Image
    except ImportError:
        return None
    try:
        importlib.import_module("pillow_avif")    # registers AVIF on Pillow < 11.2
    except ImportError:
        pass
    Image.init()
    return Image if "AVIF" in Image.SAVE else None


def generate(site: Path, apply: bool) -> tuple[int, int, list[str]]:
    """Encode an .avif beside every .webp that lacks one.

    Returns (made, webp count, failures). A dry run counts what it would make
    and records it in PENDING."""
    webps = [w for w in sorted(site.rglob("*.webp"))
             if not any(x in w.relative_to(site).parts for x in SKIP_DIRS)]
    todo = [w for w in webps if not w.with_suffix(".avif").exists()]
    if not apply:
        PENDING.update(w.with_suffix(".avif") for w in todo)
        return len(todo), len(webps), []
    Image = avif_writer()
    if todo and Image is None:
        return 0, len(webps), ["this Python's Pillow can't write AVIF (needs Pillow 11.2+, "
                               "or pillow-avif-plugin on an older Pillow); nothing encoded"]
    made, failed = 0, []
    for w in todo:
        out = w.with_suffix(".avif")
        try:
            with Image.open(w) as im:
                im.save(out, "AVIF", quality=AVIF_QUALITY)
            made += 1
        except Exception as e:  # one bad file must not hide the rest
            out.unlink(missing_ok=True)
            failed.append(f"{w.relative_to(site)}: {e}")
    return made, len(webps), failed


def to_avif(srcset: str) -> str:
    return re.sub(r"\.webp(?=[\s,\"']|$)", ".avif", srcset)


def patch(site: Path, html: str) -> tuple[str, int, int]:
    added_src = added_wrap = 0

    # ---- shape A: existing <picture> with a webp <source> -------------------
    def a_repl(m):
        nonlocal added_src
        whole, srcset = m.group(0), m.group("srcset")
        first = srcset.split(",")[0].strip().split(" ")[0]
        if not avif_exists(site, first):
            return whole
        added_src += 1
        av = whole.replace('type="image/webp"', 'type="image/avif"')
        av = av.replace(srcset, to_avif(srcset))
        return av + whole

    out = re.sub(
        r'<source(?![^>]*image/avif)[^>]*type="image/webp"[^>]*srcset="(?P<srcset>[^"]+)"[^>]*>',
        a_repl, html)

    # An AVIF source must not be inserted into a <picture> that already has one.
    # Cheap guard: collapse any accidental duplicate pair.
    out = re.sub(r'(<source type="image/avif"[^>]*>)\s*\1', r'\1', out)

    # ---- shape B: bare <img src="x.webp"> not already inside a <picture> ----
    def b_repl(m):
        nonlocal added_wrap
        tag, url = m.group(0), m.group("url")
        if not avif_exists(site, url):
            return tag
        added_wrap += 1
        return (f'<picture><source type="image/avif" srcset="{to_avif(url)}">'
                f'{tag}</picture>')

    # ---- shape C: bare <img src srcset> not inside a <picture> -------------
    # Excluded from shape B on purpose (an img with srcset is usually already
    # inside a picture), but one site ships them bare, so they need their own
    # case: the AVIF source carries the CONVERTED srcset, not just the src.
    def c_repl(m):
        nonlocal added_wrap
        tag = m.group(0)
        ss = re.search(r'srcset="([^"]+)"', tag)
        sizes = re.search(r'sizes="([^"]+)"', tag)
        first = ss.group(1).split(",")[0].strip().split(" ")[0]
        if not avif_exists(site, first):
            return tag
        added_wrap += 1
        sz = f' sizes="{sizes.group(1)}"' if sizes else ""
        return (f'<picture><source type="image/avif" '
                f'srcset="{to_avif(ss.group(1))}"{sz}>{tag}</picture>')

    # Only match <img> whose immediate context is not already a <picture>.
    parts, idx, res = [], 0, []
    for pm in re.finditer(r"<picture>.*?</picture>", out, re.S):
        res.append(out[idx:pm.start()])
        parts.append(pm.group(0))
        idx = pm.end()
    res.append(out[idx:])
    res = [re.sub(r'<img(?![^>]*srcset)[^>]*src="(?P<url>[^"]+\.webp)"[^>]*>', b_repl, seg)
           for seg in res]
    res = [re.sub(r'<img(?=[^>]*srcset="[^"]*\.webp)[^>]*>', c_repl, seg) for seg in res]
    # reassemble, untouched <picture> blocks preserved verbatim
    merged = ""
    for i, seg in enumerate(res):
        merged += seg
        if i < len(parts):
            merged += parts[i]
    return merged, added_src, added_wrap


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    site = Path(sys.argv[1]).resolve()
    apply = "--apply" in sys.argv
    failed: list[str] = []
    if not site.is_dir():
        print(f"not a folder: {site}")
        return 2
    if "--generate" in sys.argv:
        made, nwebp, failed = generate(site, apply)
        print(f"  {site.name}: {'encoded' if apply else 'WOULD encode'} {made} avif "
              f"(of {nwebp} webp, quality {AVIF_QUALITY})")
        for f in failed:
            print(f"  FAIL {f}")
    tot_s = tot_w = files = 0
    for f in sorted(site.rglob("*.html")):
        if any(x in f.relative_to(site).parts for x in SKIP_DIRS):
            continue
        if f.name in ("ogcard.html", "og.html"):
            continue
        html = f.read_text(encoding="utf-8", errors="replace")
        new, a, b = patch(site, html)
        if new != html:
            files += 1
            tot_s += a
            tot_w += b
            if apply:
                f.write_text(new, encoding="utf-8")
    print(f"  {site.name}: {'patched' if apply else 'WOULD patch'} {files} file(s); "
          f"{tot_s} avif source(s) added, {tot_w} bare <img> wrapped")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
