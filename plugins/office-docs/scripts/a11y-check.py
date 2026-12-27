"""WCAG 2.1 AA gate for the files you hand people: .pptx, .docx, .pdf, video. Also the extra checks of YuJa
Panorama, which some colleges score course files by.

This checks what a machine can check. A clean run isn't conformance: reading order, colour used alone, images of
text, whether alt text says the right thing and whether captions are accurate still need a look.

  python3 a11y-check.py <file> [...]                 FAIL / WARN per item, exit 1 on any FAIL
  python3 a11y-check.py deck.pptx --pdf deck.pdf     also measure text contrast and size on
                                                     PowerPoint's own PDF (what it really drew)
  python3 a11y-check.py deck.pptx --panorama         Panorama's extra checks (YuJa checklist,
                                                     updated Sep 24 2026) count as FAIL too:
                                                     use it where Panorama scores the file
  python3 a11y-check.py deck.pptx --captions-burned-in   the build burned captions into every
                                                     video; declare it, the checker can't see
                                                     pixels in a video

Exit 0 = no FAIL, 1 = at least one FAIL, 2 = the checker itself broke.
"""
import argparse
import collections
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import zipfile

from lxml import etree

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
DC = "{http://purl.org/dc/elements/1.1/}"
ADEC = "{http://schemas.microsoft.com/office/drawing/2017/decorative}"
P14 = "{http://schemas.microsoft.com/office/powerpoint/2010/main}"
WPS = "{http://schemas.microsoft.com/office/word/2010/wordprocessingShape}"
OLE_MAGIC = b"\xd0\xcf\x11\xe0"            # an encrypted Office file, or the old binary format
PANORAMA_MB = 50                            # "files up to 50 MB in size" (YuJa's Panorama FAQ)

# alt text that only names the file or the object type says nothing (PowerPoint and
# python-pptx both write these by default; some publishers' are asset numbers)
JUNK_ALT = re.compile(r"(?i)^\s*(?:picture|image|img|graphic|photo|screenshot|figure|video|"
                      r"content placeholder|chart|diagram)?\s*\d*\s*$|\.(?:png|jpe?g|gif|bmp|tiff?|"
                      r"emf|wmf|svg|mp4|mov|m4v)\s*$")
ENUM = re.compile(r"^\s*(?:\d+\s*[.)]|[A-Ea-e]\s*[.)]|\(\w\))")      # "1.b)", "a)", "(c)"
TYPED_LIST = re.compile(r"^\s*(?:\d+\s*[.)]|[A-Ea-e]\s*[.)]|\(\w\)|[•▪●–*-])\s")
RAW_URL = re.compile(r"^\s*(?:https?://|www\.)\S+\s*$")
VAGUE_LINK = re.compile(r"(?i)^\s*(?:click here|here|link|this link|more|read more|this)\s*$")


class Report:
    def __init__(self, name, panorama_strict):
        self.name, self.items, self.strict = name, [], panorama_strict

    def fail(self, sc, where, msg):
        self.items.append(("FAIL", sc, where, msg))

    def warn(self, sc, where, msg):
        self.items.append(("WARN", sc, where, msg))

    def pano(self, severity, where, msg):
        """A check YuJa Panorama scores that WCAG itself doesn't require."""
        self.items.append(("FAIL" if self.strict else "WARN", f"Panorama {severity}", where, msg))

    def show(self, limit=12):
        fails = [i for i in self.items if i[0] == "FAIL"]
        warns = [i for i in self.items if i[0] == "WARN"]
        print(f"{self.name}: {len(fails)} FAIL, {len(warns)} WARN")
        groups = collections.OrderedDict()
        for kind, sc, where, msg in fails + warns:
            groups.setdefault((kind, sc, msg), []).append(where)
        for (kind, sc, msg), wheres in groups.items():
            shown = ", ".join(str(w) for w in wheres[:limit]) + (" ..." if len(wheres) > limit else "")
            print(f"  {kind} {sc} {msg} ({len(wheres)}): {shown}")
        return bool(fails)


def is_bold(run):
    b = run.find(f"{W}rPr/{W}b")
    return b is not None and b.get(f"{W}val") not in ("0", "false")


def alt_state(cnvpr):
    """'decorative', 'ok', or the reason the alt text fails."""
    if cnvpr is None:
        return "no properties"
    dec = cnvpr.find(f".//{ADEC}decorative")
    if dec is not None and dec.get("val") in ("1", "true"):
        return "decorative"
    d = (cnvpr.get("descr") or "").strip()
    if not d:
        return "missing"
    if JUNK_ALT.search(d):
        return f"says nothing ({d!r})"
    return "ok"


def open_package(path, rep):
    """The zip, or None after reporting why it can't be read (Panorama: Severe)."""
    head = path.read_bytes()[:4]
    if head == OLE_MAGIC:
        rep.fail("Panorama Severe", "file", "encrypted (password) or the old binary format: nothing can read it")
        return None
    return zipfile.ZipFile(path)


def size_check(path, rep):
    mb = path.stat().st_size / 1048576
    if mb > PANORAMA_MB:
        rep.pano("limit", "file", f"{mb:.0f} MB: Panorama only reports on files up to {PANORAMA_MB} MB")


# ---------------------------------------------------------------- PowerPoint

def check_pptx(path, rep, burned_in, measured_sizes):
    z = open_package(path, rep)
    if z is None:
        return
    size_check(path, rep)
    names = set(z.namelist())
    core = etree.fromstring(z.read("docProps/core.xml")) if "docProps/core.xml" in names else None
    title = (core.findtext(f"{DC}title") or "").strip() if core is not None else ""
    if not title:
        rep.fail("2.4.2", "file", "no document title (File > Properties > Title)")
    pres = z.read("ppt/presentation.xml").decode("utf8", "ignore")
    langs = set(re.findall(r'\blang="([^"]+)"', pres))
    rels = etree.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
    rid_target = {r.get("Id"): r.get("Target") for r in rels}
    slide_xml = {}
    for n, rid in enumerate(re.findall(r'<p:sldId [^>]*r:id="(rId\d+)"', pres), 1):
        part = "ppt/" + rid_target[rid].lstrip("/").replace("ppt/", "")
        slide_xml[n] = (part, etree.fromstring(z.read(part)))
    titles = {}
    caption_parts = [x for x in names if re.search(r"\.(vtt|srt|ttml|dfxp)$", x, re.I)]
    for n, (part, root) in slide_xml.items():
        if root.get("show") == "0":
            continue                                   # hidden slide: not presented
        langs |= set(re.findall(r'\blang="([^"]+)"', etree.tostring(root).decode("utf8", "ignore")))
        spt = root.find(f"{P}cSld/{P}spTree")
        # 2.4.6 / 1.3.1: every slide needs a real title placeholder with words in it
        ttl = None
        for sp in spt.iter(f"{P}sp"):
            ph = sp.find(f"{P}nvSpPr/{P}nvPr/{P}ph")
            txt = "".join(t.text or "" for t in sp.iter(f"{A}t")).strip()
            if ph is not None and ph.get("type") in ("title", "ctrTitle") and txt:
                ttl = (sp, re.sub(r"\s+", " ", txt))
                break
        if ttl is None:
            rep.fail("2.4.6", f"slide {n}", "no slide title (use the title placeholder; it can sit off the slide if it must be hidden)")
        else:
            titles.setdefault(ttl[1].lower(), []).append(n)
            # 1.3.2: a screen reader reads shapes in spTree order; the title should come first
            first = next((sp for sp in spt.iter(f"{P}sp", f"{P}pic", f"{P}graphicFrame", f"{P}grpSp")
                          if sp.getparent() is spt), None)
            if first is not None and first is not ttl[0] and ttl[0].getparent() is spt:
                rep.warn("1.3.2", f"slide {n}", "title is not first in reading order (Arrange > Selection Pane, bottom = read first)")
        # 1.1.1: pictures, charts, SmartArt, embedded objects need alt text or a decorative mark
        for el in spt.iter(f"{P}pic", f"{P}graphicFrame"):
            nv = el.find(f".//{P}cNvPr")
            is_media = el.find(f".//{A}videoFile") is not None or el.find(f".//{A}audioFile") is not None
            if el.tag == f"{P}graphicFrame" and el.find(f".//{A}tbl") is not None:
                tp = el.find(f".//{A}tbl/{A}tblPr")
                if tp is None or tp.get("firstRow") not in ("1", "true"):
                    rep.fail("1.3.1", f"slide {n}", "table has no header row marked (Table Design > Header Row)")
                continue
            st = alt_state(nv)
            if st not in ("ok", "decorative"):
                kind = "video/audio" if is_media else ("chart/SmartArt/object" if el.tag == f"{P}graphicFrame" else "picture")
                rep.fail("1.1.1", f"slide {n}", f"{kind} alt text {st}")
            if el.find(f".//{A}videoFile") is not None:
                if not (caption_parts or media_has_subtitles(z, part, el) or burned_in):
                    rep.fail("1.2.2", f"slide {n}", "video has no captions found (no caption track; not declared burned in)")
                rep.warn("1.2.5", f"slide {n}", "video: audio description, or narration that says what is shown, needs a human check")
        # 2.4.4: link text
        for r in spt.iter(f"{A}r"):
            rpr = r.find(f"{A}rPr")
            if rpr is not None and rpr.find(f"{A}hlinkClick") is not None:
                t = (r.findtext(f"{A}t") or "").strip()
                if RAW_URL.match(t):
                    rep.warn("2.4.4", f"slide {n}", "link text is a bare URL (say where it goes)")
                elif VAGUE_LINK.match(t):
                    rep.fail("2.4.4", f"slide {n}", f"link text {t!r} doesn't say where it goes")
        # Panorama: text under 9 pt (explicit sizes; --pdf measures what was really drawn)
        if not measured_sizes:
            small = [r for r in spt.iter(f"{A}rPr") if r.get("sz") and int(r.get("sz")) < 900
                     and (r.getparent().findtext(f"{A}t") or "").strip()]     # a template's 1 pt spacer runs hold a space
            if small:
                rep.pano("Minor", f"slide {n}", "text set under 9 pt")
        # 2.2.1 and Panorama: transitions
        tr = root.find(f".//{P}transition")
        if tr is not None:
            if tr.get("advTm") and tr.get("advClick") == "0":
                rep.warn("2.2.1", f"slide {n}", "advances on a timer with clicks off (kiosk); fine only if it's not for reading")
            if len(tr) or tr.get("advTm"):
                rep.pano("Major", f"slide {n}", "slide has a transition (Panorama flags 'inaccessible' ones and doesn't say which)")
    for t, ns in titles.items():
        if len(ns) > 1:
            rep.warn("2.4.6", "slides " + ",".join(map(str, ns)),
                     "slides share a title (give every slide its own)")
    if not langs:
        rep.fail("3.1.1", "file", "no language set on any text (Review > Language)")


def media_has_subtitles(z, slide_part, el):
    """Does the embedded video file carry a subtitle stream (mov_text, tx3g)?"""
    emb = el.find(f".//{P14}media")
    rid = emb.get(f"{R}embed") if emb is not None else None
    if not rid:
        return False
    rels_part = re.sub(r"slides/(slide\d+\.xml)$", r"slides/_rels/\1.rels", slide_part)
    rels = etree.fromstring(z.read(rels_part))
    tgt = next((r.get("Target") for r in rels if r.get("Id") == rid), None)
    if not tgt:
        return False
    media = str(pathlib.PurePosixPath(slide_part).parent.joinpath(tgt))
    media = re.sub(r"[^/]+/\.\./", "", media)
    with tempfile.NamedTemporaryFile(suffix=pathlib.Path(media).suffix) as f:
        f.write(z.read(media))
        f.flush()
        return bool(subtitle_streams(f.name))


# ---------------------------------------------------------------- Word

def check_docx(path, rep):
    z = open_package(path, rep)
    if z is None:
        return
    size_check(path, rep)
    names = set(z.namelist())
    core = etree.fromstring(z.read("docProps/core.xml")) if "docProps/core.xml" in names else None
    if core is None or not (core.findtext(f"{DC}title") or "").strip():
        rep.fail("2.4.2", "file", "no document title (File > Properties > Title)")
    doc = etree.fromstring(z.read("word/document.xml"))
    styles = etree.fromstring(z.read("word/styles.xml")) if "word/styles.xml" in names else None
    langs = set()
    for root in (doc, styles):
        if root is not None:
            langs |= {e.get(f"{W}val") for e in root.iter(f"{W}lang") if e.get(f"{W}val")}
    if not langs:
        rep.fail("3.1.1", "file", "no language set (Review > Language)")
    # heading levels from style names (Heading 1..9) and outline levels; a style's own size and
    # justification, so a paragraph that only inherits them is still seen
    heading_of, style_sz, style_jc = {}, {}, {}
    caption_ids = {s.get(f"{W}styleId") for s in (styles.iter(f"{W}style") if styles is not None else [])
                   if (s.find(f"{W}name") is not None and s.find(f"{W}name").get(f"{W}val", "").lower() == "caption")}
    if styles is not None:
        for s in styles.iter(f"{W}style"):
            sid = s.get(f"{W}styleId")
            ol = s.find(f"{W}pPr/{W}outlineLvl")
            nm = s.find(f"{W}name")
            name = (nm.get(f"{W}val") if nm is not None else "").lower()
            m = re.fullmatch(r"heading (\d)", name)
            if m:
                heading_of[sid] = int(m.group(1))
            elif ol is not None and int(ol.get(f"{W}val")) < 9:
                heading_of[sid] = int(ol.get(f"{W}val")) + 1
            sz = s.find(f"{W}rPr/{W}sz")
            if sz is not None:
                style_sz[sid] = int(sz.get(f"{W}val")) / 2
            jc = s.find(f"{W}pPr/{W}jc")
            if jc is not None:
                style_jc[sid] = jc.get(f"{W}val")
    levels, paras = [], 0
    for p in doc.iter(f"{W}p"):
        # a paragraph's own text: not the text of shapes drawn inside it (a figure's numbered circles would read as a
        # bold "1234" line); the shapes' own paragraphs come round in this loop by themselves
        txt = "".join(t.text or "" for t in p.iter(f"{W}t")
                      if next(t.iterancestors(f"{W}p"), None) is p).strip()
        if not txt or next(p.iterancestors(f"{W}txbxContent"), None) is not None:
            continue
        paras += 1
        ps = p.find(f"{W}pPr/{W}pStyle")
        sid = ps.get(f"{W}val") if ps is not None else None
        lvl = heading_of.get(sid)
        jc = p.find(f"{W}pPr/{W}jc")
        if (jc.get(f"{W}val") if jc is not None else style_jc.get(sid)) in ("both", "distribute"):
            rep.pano("Minor", f"{txt[:28]!r}", "text is justified")
        if lvl:
            if not levels and lvl != 1:
                rep.pano("Major", f"{txt[:28]!r}", f"heading structure doesn't start at 1 (first heading is H{lvl})")
            if levels and lvl > levels[-1] + 1:
                rep.fail("1.3.1", f"{txt[:28]!r}", f"heading skips a level (H{levels[-1]} to H{lvl})")
            if lvl > 6:
                rep.pano("Minor", f"{txt[:28]!r}", "heading deeper than six levels")
            levels.append(lvl)
            continue
        numbered = p.find(f"{W}pPr/{W}numPr") is not None
        runs = [r for r in p.iter(f"{W}r") if (r.findtext(f"{W}t") or "").strip()]
        # a cell in a table row marked as the header row is a column header, never a fake heading
        in_header_row = any(tr.find(f"{W}trPr/{W}tblHeader") is not None for tr in p.iterancestors(f"{W}tr"))
        # a whole short bold paragraph standing in for a heading (not a numbered item or answer)
        if (runs and len(txt) < 80 and not ENUM.match(txt) and not numbered and not in_header_row
                and all(is_bold(r) for r in runs)):
            rep.warn("1.3.1", f"{txt[:28]!r}", "bold line looks like a heading but isn't a Heading style")
        if TYPED_LIST.match(txt) and not numbered:
            rep.pano("Minor", f"{txt[:28]!r}", "typed-out list item: use Word's list formatting")
    if not levels:
        rep.pano("Major", "file", "no headings at all (use Heading 1, 2, ...)")
        if paras > 25:
            rep.warn("2.4.6", "file", "long document with no headings")
    for d in doc.iter(f"{WP}docPr"):
        st = alt_state(d)
        if st not in ("ok", "decorative"):
            rep.fail("1.1.1", f"picture {d.get('name')!r}", f"alt text {st}")
    for a in doc.iter(f"{WP}anchor"):
        dp = a.find(f"{WP}docPr")
        rep.pano("Minor", f"picture {dp.get('name') if dp is not None else '?'!r}", "picture isn't in line with the text (floats)")
    for t, tbl in enumerate(doc.iter(f"{W}tbl"), 1):
        rows = tbl.findall(f"{W}tr")
        tp = tbl.find(f"{W}tblPr")
        # Panorama wants both the repeated header row and Table Design > Header Row (tblLook firstRow): with the
        # first alone it still says "Table does not have a header"
        look = tp.find(f"{W}tblLook") if tp is not None else None
        look_on = look is not None and (look.get(f"{W}firstRow") in ("1", "true")
                                        or (look.get(f"{W}val") and int(look.get(f"{W}val"), 16) & 0x0020 != 0))
        header = bool(rows) and rows[0].find(f"{W}trPr/{W}tblHeader") is not None and look_on
        desc = tp.find(f"{W}tblDescription") if tp is not None else None
        layout = desc is not None and (desc.get(f"{W}val") or "").lower().startswith("layout table")
        if not header:
            if layout:
                rep.warn("1.3.1", f"table {t}", "declared a layout table (no header row): check it holds no data")
            elif len(rows) > 1:
                rep.fail("1.3.1", f"table {t}", "no header row (Table Properties > Row > Repeat as header row)")
            else:
                # Panorama flags a missing header row only on multi-row tables
                rep.warn("1.3.1", f"table {t}", "one-row table with no header row: fine as layout, mark a header if it holds data")
        # Panorama wants Word's own caption: a "caption"-style paragraph next to the table (References > Insert
        # Caption). The alt-text title (w:tblCaption) doesn't count for it.
        near = [x for x in (tbl.getprevious(), tbl.getnext()) if x is not None and x.tag == f"{W}p"]
        if not any((x.find(f"{W}pPr/{W}pStyle") is not None
                    and x.find(f"{W}pPr/{W}pStyle").get(f"{W}val") in caption_ids) for x in near):
            rep.pano("Major", f"table {t}", "no table caption (References > Insert Caption, right above or below it)")
    # a text box in a floating shape (wp:anchor) is read out of order; one inside an inline group (a picture with its
    # numbered circles) sits in the text flow and isn't
    if any(next(tb.iterancestors(f"{WP}anchor"), None) is not None for tb in doc.iter(f"{WPS}txbx")):
        rep.warn("1.3.2", "file", "floating text box: screen readers may read it out of order")
    for h in doc.iter(f"{W}hyperlink"):
        t = "".join(x.text or "" for x in h.iter(f"{W}t")).strip()
        if RAW_URL.match(t):
            rep.warn("2.4.4", "link", f"link text is a bare URL ({t[:40]})")
        elif VAGUE_LINK.match(t):
            rep.fail("2.4.4", "link", f"link text {t!r} doesn't say where it goes")
    default_sz = 11
    if styles is not None:
        dsz = styles.find(f"{W}docDefaults/{W}rPrDefault/{W}rPr/{W}sz")
        if dsz is not None:
            default_sz = int(dsz.get(f"{W}val")) / 2
    # 1.4.3 on explicit text colours against white or the paragraph/cell shading; Panorama's 9 pt
    for r in doc.iter(f"{W}r"):
        t = (r.findtext(f"{W}t") or "").strip()
        if not t:
            continue
        sz = r.find(f"{W}rPr/{W}sz")
        p = next(r.iterancestors(f"{W}p"), None)
        ps = p.find(f"{W}pPr/{W}pStyle") if p is not None else None
        pt = int(sz.get(f"{W}val")) / 2 if sz is not None else style_sz.get(ps.get(f"{W}val") if ps is not None else None, default_sz)
        if pt < 9:
            rep.pano("Minor", f"{t[:28]!r}", f"text at {pt:g} pt, under 9")
        c = r.find(f"{W}rPr/{W}color")
        if c is None or c.get(f"{W}val") in (None, "auto"):
            continue
        bg = "FFFFFF"
        for anc in r.iterancestors(f"{W}p", f"{W}tc"):
            shd = anc.find(f"{W}pPr/{W}shd") if anc.tag == f"{W}p" else anc.find(f"{W}tcPr/{W}shd")
            if shd is not None and shd.get(f"{W}fill") not in (None, "auto"):
                bg = shd.get(f"{W}fill")
                break
        need = 3.0 if pt >= 18 or (is_bold(r) and pt >= 14) else 4.5
        cr = contrast(hex_rgb(c.get(f"{W}val")), hex_rgb(bg))
        if cr < need:
            rep.fail("1.4.3", f"{t[:30]!r}", f"text contrast {cr:.2f}:1 below {need}:1")


# ---------------------------------------------------------------- PDF

def check_pdf(path, rep, measure=True):
    import fitz
    size_check(path, rep)
    d = fitz.open(path)
    if d.is_encrypted or d.needs_pass:
        rep.fail("Panorama Severe", "file", "encrypted")
        return
    cat = d.pdf_catalog()
    if d.xref_get_key(cat, "StructTreeRoot")[0] == "null":
        rep.fail("1.3.1", "file", "PDF is untagged (no structure: screen readers get no headings, order or alt text)")
    else:
        objs = [d.xref_object(x) for x in range(1, d.xref_length())]
        figs = [o for o in objs if re.search(r"/S\s*/Figure\b", o)]
        bare = [o for o in figs if not re.search(r"/(?:Alt|ActualText)\s*[(<]", o)]
        if bare:
            rep.fail("1.1.1", "file", f"{len(bare)} of {len(figs)} tagged figures have no alt text")
        heads = [int(m) if m else 1 for o in objs for m in re.findall(r"/S\s*/H([1-6])?\b", o)]
        if not heads:
            rep.pano("Major", "file", "no heading tags")
        tables = [o for o in objs if re.search(r"/S\s*/Table\b", o)]
        if tables and not any(re.search(r"/S\s*/TH\b", o) for o in objs):
            rep.fail("1.3.1", "file", "tagged tables have no header cells (TH)")
    if d.xref_get_key(cat, "Lang")[0] == "null":
        rep.fail("3.1.1", "file", "no document language (/Lang)")
    if not (d.metadata or {}).get("title", "").strip():
        rep.fail("2.4.2", "file", "no document title")
    chars = sum(len(pg.get_text().strip()) for pg in d)
    if chars < 20 * d.page_count:
        rep.fail("1.1.1", "file", "little or no real text: a scan (Panorama: Severe) or text drawn as pictures")
    if measure:
        pdf_measure(d, rep)


def pdf_measure(d, rep, zoom=2):
    """Text colour from the PDF against the colour actually painted around it, and the size
    each piece of text was really drawn at (after PowerPoint's shrink-to-fit)."""
    import fitz
    import numpy as np
    for pno, pg in enumerate(d, 1):
        pix = pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3)
        for b in pg.get_text("dict")["blocks"]:
            for line in b.get("lines", []):
                for s in line["spans"]:
                    t = s["text"].strip()
                    if len(t) < 2:
                        continue
                    if s["size"] < 8.95:
                        rep.pano("Minor", f"page {pno} {t[:24]!r}", f"text drawn at {s['size']:.1f} pt, under 9")
                    fg = ((s["color"] >> 16) & 255, (s["color"] >> 8) & 255, s["color"] & 255)
                    x0, y0, x1, y1 = (round(v * zoom) for v in s["bbox"])
                    pad = 3
                    ring = np.concatenate([img[max(0, y0 - pad):y0, x0:x1].reshape(-1, 3),
                                           img[y1:y1 + pad, x0:x1].reshape(-1, 3),
                                           img[y0:y1, max(0, x0 - pad):x0].reshape(-1, 3),
                                           img[y0:y1, x1:x1 + pad].reshape(-1, 3)])
                    if len(ring) < 8:
                        continue
                    vals, counts = np.unique(ring, axis=0, return_counts=True)
                    if counts.max() < 0.5 * len(ring):
                        continue                         # busy background (a picture): look by eye
                    bg = tuple(int(v) for v in vals[counts.argmax()])
                    bold = "bold" in s["font"].lower() or bool(s["flags"] & 16)
                    need = 3.0 if s["size"] >= 18 or (bold and s["size"] >= 14) else 4.5
                    cr = contrast(fg, bg)
                    if cr < need:
                        rep.fail("1.4.3", f"page {pno} {t[:24]!r}", f"text contrast {cr:.2f}:1 below {need}:1")


# ---------------------------------------------------------------- video

def probe_streams(path):
    out = subprocess.run(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", str(path)],
                         capture_output=True, text=True).stdout
    return json.loads(out or "{}").get("streams", [])


def subtitle_streams(path):
    return [s for s in probe_streams(path) if s.get("codec_type") == "subtitle"]


def check_video(path, rep, burned_in):
    streams = probe_streams(path)
    if not streams:
        raise RuntimeError(f"ffprobe read no streams from {path}")
    has_audio = any(s["codec_type"] == "audio" for s in streams)
    side = [path.with_suffix(e) for e in (".vtt", ".srt") if path.with_suffix(e).exists()]
    has_subs = any(s["codec_type"] == "subtitle" for s in streams)
    if has_audio and not (has_subs or side or burned_in):
        rep.fail("1.2.2", path.name, "video with sound has no captions (no track, no .vtt/.srt beside it, not declared burned in)")
    if not has_audio:
        rep.warn("1.2.1", path.name, "silent video: needs a text description nearby unless purely decorative")
    rep.warn("1.2.5", path.name, "audio description, or narration that says what is shown, needs a human check")
    rep.warn("2.3.1", path.name, "nothing may flash more than three times a second: measure it with flash-check.py, in this folder")


# ---------------------------------------------------------------- colour maths (WCAG 2.1 definitions)

def hex_rgb(h):
    h = h.strip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lum(rgb):
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", type=pathlib.Path)
    ap.add_argument("--pdf", type=pathlib.Path, help="PowerPoint's own PDF of the deck, for contrast and real text size")
    ap.add_argument("--panorama", action="store_true", help="YuJa Panorama's extra checks count as FAIL")
    ap.add_argument("--captions-burned-in", action="store_true")
    ap.add_argument("--no-contrast", action="store_true", help="skip the rendered pass on PDFs")
    a = ap.parse_args()
    assert abs(contrast((118, 118, 118), (255, 255, 255)) - 4.54) < 0.01      # WCAG's own #767676 example
    failed = False
    for f in a.files:
        rep = Report(f.name, a.panorama)
        ext = f.suffix.lower()
        if ext == ".pptx":
            check_pptx(f, rep, a.captions_burned_in, measured_sizes=bool(a.pdf))
            if a.pdf:
                import fitz
                pdf_measure(fitz.open(a.pdf), rep)
            else:
                rep.warn("1.4.3", "file", "text contrast not measured (pass --pdf with PowerPoint's own PDF)")
        elif ext == ".docx":
            check_docx(f, rep)
        elif ext == ".pdf":
            check_pdf(f, rep, not a.no_contrast)
        elif ext in (".mp4", ".mov", ".m4v", ".webm"):
            check_video(f, rep, a.captions_burned_in)
        else:
            print(f"{f.name}: not a type this checks (.pptx .docx .pdf .mp4 .mov .m4v .webm)")
            sys.exit(2)
        failed |= rep.show()
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:                       # a crash must never read as a pass
        print(f"a11y-check broke: {type(e).__name__}: {e}", file=sys.stderr)
        sys.exit(2)
