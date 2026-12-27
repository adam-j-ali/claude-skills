"""Does PowerPoint actually accept this file?

python-pptx opening a deck proves nothing: it read the very file PowerPoint
refused with "found a problem with content". That refusal came from 31 media
parts holding JPEG bytes while still named .png and declared image/png, which
every XML check passed.

  python3 validate.py <deck.pptx>
"""
import io
import pathlib
import re
import sys
import zipfile

from lxml import etree
from PIL import Image

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
EXT_OK = {"PNG": {"png"}, "JPEG": {"jpg", "jpeg"}, "GIF": {"gif"},
          "TIFF": {"tif", "tiff"}, "BMP": {"bmp"}, "WMF": {"wmf"}, "EMF": {"emf"}}


P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
# CT_Slide child order. A transition or timing may sit inside mc:AlternateContent.
SLIDE_ORDER = {"cSld": 0, "clrMapOvr": 1, "transition": 2, "timing": 3, "extLst": 4}


def slide_structure_problems(z, names):
    """Transitions, builds and narration written by hand (pptx-motion.py, a cloned
    slide) can break rules no XML parse sees and PowerPoint repairs on open. Real
    animated decks pass these, and each was tested with a planted defect."""
    bad = []
    for n in sorted(x for x in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", x)):
        try:
            root = etree.fromstring(z.read(n))
        except Exception:
            continue                                   # already reported as malformed
        short = n.rsplit("/", 1)[-1]
        last = -1
        for child in root:
            tag = etree.QName(child).localname
            if child.tag == MC + "AlternateContent":
                inner = {etree.QName(e).localname for e in child.iter() if e.tag.startswith(P)}
                tag = "transition" if "transition" in inner else "timing" if "timing" in inner else tag
            rank = SLIDE_ORDER.get(tag)
            if rank is None:
                continue
            if rank < last:
                bad.append(f"{short}: <{tag}> is out of order (slide children run cSld, clrMapOvr, "
                           f"transition, timing, extLst)")
            last = max(last, rank)
        ids = [e.get("id") for e in root.iter(P + "cNvPr")]
        dups = sorted({i for i in ids if ids.count(i) > 1})
        if dups:
            bad.append(f"{short}: duplicate shape id(s) {dups} (a cloned shape kept its id)")
        known = set(ids)
        for t in root.iter(P + "timing"):
            ctn = [e.get("id") for e in t.iter(P + "cTn")]
            if len(ctn) != len(set(ctn)):
                bad.append(f"{short}: timing node ids repeat")
            for tgt in t.iter(P + "spTgt"):
                if tgt.get("spid") not in known:
                    bad.append(f"{short}: an animation or audio cue targets shape id "
                               f"{tgt.get('spid')}, which is not on the slide")
            for ref in t.iter(P + "tn"):
                if ref.get("val") not in set(ctn):
                    bad.append(f"{short}: a timing condition points at node {ref.get('val')}, which does not exist")
            for b in t.iter(P + "bldP"):
                if b.get("spid") not in known:
                    bad.append(f"{short}: a build list entry names shape id {b.get('spid')}, not on the slide")
        for choice in root.iter(MC + "Choice"):
            for prefix in (choice.get("Requires") or "").split():
                if prefix not in choice.nsmap:
                    bad.append(f"{short}: mc:Choice requires prefix '{prefix}', which is never declared")
    return bad


def main():
    deck = pathlib.Path(sys.argv[1])
    z = zipfile.ZipFile(deck)
    names = set(z.namelist())
    bad = []

    if z.testzip() is not None:
        bad.append("zip archive is damaged")

    # The defect PowerPoint actually refused: removing a slide from _sldIdLst leaves
    # its part behind and a later save writes the orphan twice. python-pptx reads
    # such a file happily; PowerPoint offers to "repair" it.
    listed = z.namelist()
    for dup in sorted({x for x in listed if listed.count(x) > 1}):
        bad.append(f"duplicate zip entry: {dup} (orphaned part written twice; "
                   f"prune orphans after removing a slide)")

    for n in names:
        if n.endswith((".xml", ".rels")):
            try:
                etree.fromstring(z.read(n))
            except Exception as e:
                bad.append(f"malformed XML in {n}: {str(e)[:70]}")

    # image bytes must match the part extension and its declared content type
    ct = z.read("[Content_Types].xml").decode()
    defaults = dict(re.findall(r'<Default Extension="([^"]+)" ContentType="([^"]+)"', ct))
    for n in sorted(x for x in names if x.startswith("ppt/media/")):
        ext = n.rsplit(".", 1)[-1].lower()
        try:
            fmt = Image.open(io.BytesIO(z.read(n))).format
        except Exception:
            continue                                   # metafiles PIL cannot read
        if fmt in EXT_OK and ext not in EXT_OK[fmt]:
            bad.append(f"{n}: holds {fmt} bytes but is declared "
                       f"{defaults.get(ext, 'unknown')} by its .{ext} extension")
        if ext not in defaults:
            bad.append(f"{n}: extension .{ext} has no Default in [Content_Types].xml")

    # every relationship target must exist
    for n in sorted(x for x in names if x.endswith(".rels")):
        # "_rels/.rels" at the root has no leading directory
        base = n.rsplit("/_rels/", 1)[0] if "/_rels/" in n else ""
        for tgt in re.findall(r'Target="([^"]+)"', z.read(n).decode()):
            if tgt.startswith(("http", "mailto", "../slide", "NULL")) or ":" in tgt[:6]:
                continue
            resolved = str(pathlib.PurePosixPath(base) / tgt) if base else tgt
            resolved = resolved.replace("/./", "/").lstrip("./")
            while "/../" in resolved:
                resolved = re.sub(r"/[^/]+/\.\./", "/", resolved)
            if resolved not in names and resolved.lstrip("/") not in names:
                bad.append(f"{n}: dangling relationship -> {tgt}")

    bad += slide_structure_problems(z, names)

    print(f"{deck.name}: {len(names)} parts")
    for b in bad[:20]:
        print("  BAD  " + b)
    if len(bad) > 20:
        print(f"  ... and {len(bad)-20} more")
    print(f"\n{'VALID' if not bad else f'INVALID ({len(bad)} problems)'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
