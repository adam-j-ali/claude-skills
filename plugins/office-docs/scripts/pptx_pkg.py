"""Read and write a .pptx at the package (zip + XML) level.

Shared by pptx-motion.py, pptx-template-fill.py and pptx-restyle.py. python-pptx
cannot write transitions, timings, narration audio or slide clones, so these work on
the parts directly. Parts nobody edits are written back byte-for-byte; only parts
handed to set_xml() are re-serialised.

The relationship-walking prune and the clone rules follow the same idea as
ppt-master's round-trip exporter (https://github.com/hugohe3/ppt-master, MIT,
Copyright (c) 2025-2026 Hugo He; see LICENSE-ppt-master.txt).
"""
from __future__ import annotations

import posixpath
import re
import zipfile
from collections import OrderedDict

from lxml import etree

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "p14": "http://schemas.microsoft.com/office/powerpoint/2010/main",
    "p15": "http://schemas.microsoft.com/office/powerpoint/2012/main",
    "p159": "http://schemas.microsoft.com/office/powerpoint/2015/09/main",
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
    "ct": "http://schemas.openxmlformats.org/package/2006/content-types",
}
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
RT_SLIDE = R + "slide"
RT_NOTES = R + "notesSlide"
RT_PRESPROPS = R + "presProps"
RT_IMAGE = R + "image"
RT_AUDIO = R + "audio"
RT_MEDIA = "http://schemas.microsoft.com/office/2007/relationships/media"
CT_SLIDE = "application/vnd.openxmlformats-officedocument.presentationml.slide+xml"
CT_PRESPROPS = "application/vnd.openxmlformats-officedocument.presentationml.presProps+xml"

PARSER = etree.XMLParser(remove_blank_text=False, resolve_entities=False, no_network=True)


def q(tag: str) -> str:
    """'p:sld' -> '{uri}sld'."""
    prefix, local = tag.split(":")
    return f"{{{NS[prefix]}}}{local}"


def local(tag) -> str:
    return etree.QName(tag).localname if isinstance(tag, str) else ""


def rels_name(part: str) -> str:
    d, f = posixpath.split(part)
    return posixpath.join(d, "_rels", f + ".rels")


class Package:
    def __init__(self, path: str):
        self.path = path
        z = zipfile.ZipFile(path)
        self.parts: "OrderedDict[str, bytes]" = OrderedDict()
        for info in z.infolist():
            if info.filename.endswith("/"):
                continue
            self.parts[info.filename] = z.read(info.filename)
        self._xml: dict[str, etree._Element] = {}
        self.dirty: set[str] = set()

    # ---------- parts ----------
    def xml(self, name: str) -> etree._Element:
        if name not in self._xml:
            self._xml[name] = etree.fromstring(self.parts[name], PARSER)
        return self._xml[name]

    def set_xml(self, name: str, root: etree._Element | None = None) -> None:
        if root is not None:
            self._xml[name] = root
        if name not in self.parts:
            self.parts[name] = b""
        self.dirty.add(name)

    def put(self, name: str, data: bytes) -> None:
        self.parts[name] = data
        self._xml.pop(name, None)
        self.dirty.discard(name)

    def delete(self, name: str) -> None:
        self.parts.pop(name, None)
        self._xml.pop(name, None)
        self.dirty.discard(name)

    def save(self, out: str) -> None:
        for name in self.dirty:
            self.parts[name] = etree.tostring(
                self._xml[name], xml_declaration=True, encoding="UTF-8", standalone=True)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            # [Content_Types].xml first, as Office writes it
            order = sorted(self.parts, key=lambda n: (n != "[Content_Types].xml",))
            for name in order:
                z.writestr(name, self.parts[name])

    # ---------- relationships ----------
    def rels(self, part: str) -> list[dict]:
        rn = rels_name(part) if part else "_rels/.rels"
        if rn not in self.parts:
            return []
        out = []
        for el in self.xml(rn):
            out.append({"id": el.get("Id"), "type": el.get("Type"),
                        "target": el.get("Target"), "mode": el.get("TargetMode"), "el": el})
        return out

    def resolve(self, part: str, target: str) -> str:
        if target.startswith("/"):
            return target.lstrip("/")
        base = posixpath.dirname(part) if part else ""
        return posixpath.normpath(posixpath.join(base, target))

    def rel_target(self, part: str, rid: str) -> str | None:
        for r in self.rels(part):
            if r["id"] == rid and r["mode"] != "External":
                return self.resolve(part, r["target"])
        return None

    def add_rel(self, part: str, rtype: str, target_part: str) -> str:
        rn = rels_name(part)
        if rn not in self.parts:
            root = etree.fromstring(f'<Relationships xmlns="{NS["rel"]}"/>'.encode())
            self.set_xml(rn, root)
        root = self.xml(rn)
        nums = [int(m.group(1)) for el in root
                if (m := re.fullmatch(r"rId(\d+)", el.get("Id", "")))]
        rid = f"rId{max(nums, default=0) + 1}"
        rel = posixpath.relpath(target_part, posixpath.dirname(part))
        etree.SubElement(root, f'{{{NS["rel"]}}}Relationship',
                         Id=rid, Type=rtype, Target=rel)
        self.set_xml(rn)
        return rid

    def remove_rel(self, part: str, rid: str) -> None:
        rn = rels_name(part)
        if rn not in self.parts:
            return
        root = self.xml(rn)
        for el in list(root):
            if el.get("Id") == rid:
                root.remove(el)
        self.set_xml(rn)

    # ---------- content types ----------
    def content_type(self, part: str) -> str | None:
        ct = self.xml("[Content_Types].xml")
        for el in ct:
            if local(el.tag) == "Override" and el.get("PartName") == "/" + part:
                return el.get("ContentType")
        ext = part.rsplit(".", 1)[-1].lower()
        for el in ct:
            if local(el.tag) == "Default" and el.get("Extension", "").lower() == ext:
                return el.get("ContentType")
        return None

    def ensure_default(self, ext: str, ctype: str) -> None:
        ct = self.xml("[Content_Types].xml")
        if any(local(el.tag) == "Default" and el.get("Extension", "").lower() == ext
               for el in ct):
            return
        el = etree.Element(f'{{{NS["ct"]}}}Default', Extension=ext, ContentType=ctype)
        ct.insert(0, el)
        self.set_xml("[Content_Types].xml")

    def ensure_override(self, part: str, ctype: str) -> None:
        ct = self.xml("[Content_Types].xml")
        for el in ct:
            if local(el.tag) == "Override" and el.get("PartName") == "/" + part:
                el.set("ContentType", ctype)
                self.set_xml("[Content_Types].xml")
                return
        etree.SubElement(ct, f'{{{NS["ct"]}}}Override', PartName="/" + part, ContentType=ctype)
        self.set_xml("[Content_Types].xml")

    def unused_name(self, pattern: str) -> str:
        """pattern like 'ppt/slides/slide{}.xml' -> first free number."""
        n = 1
        lowered = {p.lower() for p in self.parts}
        while pattern.format(n).lower() in lowered:
            n += 1
        return pattern.format(n)

    # ---------- slides ----------
    def presentation(self) -> str:
        for r in self.rels(""):
            if r["type"].endswith("/officeDocument"):
                return self.resolve("", r["target"])
        raise ValueError("no presentation part")

    def slides(self) -> list[str]:
        pres = self.presentation()
        root = self.xml(pres)
        lst = root.find(q("p:sldIdLst"))
        out = []
        for sid in (lst if lst is not None else []):
            out.append(self.rel_target(pres, sid.get(q("r:id"))))
        return out

    def notes_of(self, slide: str) -> str | None:
        for r in self.rels(slide):
            if r["type"] == RT_NOTES:
                return self.resolve(slide, r["target"])
        return None

    # ---------- reachability ----------
    def prune(self) -> list[str]:
        """Delete every part no relationship chain from the root reaches."""
        seen, stack = set(), [""]
        while stack:
            part = stack.pop()
            for r in self.rels(part):
                if r["mode"] == "External":
                    continue
                t = self.resolve(part, r["target"])
                if t in self.parts and t not in seen:
                    seen.add(t)
                    stack.append(t)
        removed = []
        for name in list(self.parts):
            if name == "[Content_Types].xml" or name in seen:
                continue
            if "/_rels/" in name or name.startswith("_rels/"):
                owner = name.replace("_rels/", "").rsplit(".rels", 1)[0]
                if owner == "" or owner in seen or name == "_rels/.rels":
                    continue
            removed.append(name)
            self.delete(name)
        if removed:
            ct = self.xml("[Content_Types].xml")
            gone = {"/" + n for n in removed}
            for el in list(ct):
                if local(el.tag) == "Override" and el.get("PartName") in gone:
                    ct.remove(el)
            self.set_xml("[Content_Types].xml")
        return removed


def shape_ids(slide_root) -> set[int]:
    return {int(el.get("id")) for el in slide_root.iter(q("p:cNvPr"))
            if (el.get("id") or "").isdigit()}


def top_shapes(slide_root):
    """Direct children of the slide's spTree that PowerPoint can animate."""
    tree = slide_root.find(f'{q("p:cSld")}/{q("p:spTree")}')
    out = []
    for el in tree:
        if local(el.tag) in {"sp", "pic", "grpSp", "graphicFrame", "cxnSp"}:
            nv = next(el.iter(q("p:cNvPr")), None)
            if nv is not None:
                out.append((el, nv))
    return out


def find_top_shape(slide_root, key: str):
    """Find a top-level shape by its name, or 'id:N'."""
    hits = []
    for el, nv in top_shapes(slide_root):
        if key.startswith("id:") and nv.get("id") == key[3:]:
            hits.append((el, nv))
        elif nv.get("name") == key:
            hits.append((el, nv))
    if len(hits) != 1:
        names = [nv.get("name") for _, nv in top_shapes(slide_root)]
        raise SystemExit(f"shape {key!r}: {len(hits)} matches among top-level shapes {names}")
    return hits[0]


def parse_slide_list(spec: str | None, count: int) -> list[int]:
    """'all', '2', '2-5', '1,3,7-9' -> 1-based slide numbers."""
    if not spec or spec == "all":
        return list(range(1, count + 1))
    out = []
    for chunk in spec.split(","):
        if "-" in chunk:
            a, b = chunk.split("-")
            out.extend(range(int(a), int(b) + 1))
        else:
            out.append(int(chunk))
    bad = [n for n in out if not 1 <= n <= count]
    if bad:
        raise SystemExit(f"slide numbers out of range 1..{count}: {bad}")
    return out
