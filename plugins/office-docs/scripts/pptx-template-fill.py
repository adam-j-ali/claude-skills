"""Fill a PowerPoint template from a page plan: pick, reorder, repeat and drop slides,
then replace text, table cells, pictures and notes. Slides the plan does not edit
are written back byte-for-byte.

  pptx-template-fill.py template.pptx plan.json -o out.pptx [--allow-leftovers]
                        [--drop-empty-placeholders] [--dry-run]
  pptx-template-fill.py template.pptx --inventory      (every slide's shapes and text)

plan.json:
  {"slides": [
     {"from": 1, "text": {"ph:title": "Q3 review", "ph:subTitle": "Board meeting, Oct 2026"}},
     {"from": 4, "text": {"Title 1": "What changed",
                          "Content Placeholder 2": ["Revenue up 12%", {"text": "Mostly renewals", "level": 1}]},
      "notes": "Revenue rose twelve percent, mostly from renewals."},
     {"from": 4, "text": {"Title 1": "What is next", "Content Placeholder 2": ["Hire two engineers"]}},
     {"from": 6, "table": {"Table 3": [["Region", "Q3"], ["East", "41"]]},
      "image": {"Picture 5": "photos/team.jpg"}, "drop": ["Logo strip"]},
     {"from": 9}
  ]}

Shape keys: an exact shape name (see --inventory), "id:N", or a placeholder
("ph:title", "ph:body", "ph:subTitle", "ph:idx=2"). Each key must match exactly one
shape on that slide. A text value is a string (lines become paragraphs) or a list of
strings / {"text", "level"}; each new paragraph copies the formatting of the slot's
own paragraph at that level, so the template's look is kept.

Treat the template as a slide library, not an outline: choose for each message the
slide whose layout already has its shape. The receipt says which slides passed
through untouched, which were edited, and which were copies.

Adapted from ppt-master's Edit Native PPTX route (https://github.com/hugohe3/ppt-master,
MIT License, Copyright (c) 2025-2026 Hugo He; full text in LICENSE-ppt-master.txt):
the page-plan model (select / reorder / repeat / omit), byte-identical passthrough,
refusing a plan that drops a slide another slide links to, dropping sections and
custom shows when the order changes, and the slot-capacity warning.
"""
from __future__ import annotations

import argparse
import copy
import io
import json
import os
import re
import sys

from lxml import etree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pptx_pkg import NS, RT_IMAGE, RT_NOTES, RT_SLIDE, Package, local, q  # noqa: E402

OWNED = ("/notesSlide", "/chart", "/package", "/chartStyle", "/chartColorStyle", "/chartUserShapes",
         "/diagramData", "/diagramLayout", "/diagramQuickStyle", "/diagramColors", "/diagramDrawing",
         "/comments", "/tags", "/oleObject")
CT_NOTES = "application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"
RT_NOTES_MASTER = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster"
SECTIONS_URI = "{521415D9-36F7-43E2-AB2F-B90AF26B5E84}"
LEFTOVER = re.compile(r"lorem ipsum|click to (add|edit)|\bx{3,}\b|\[insert|\bTODO\b|placeholder text|"
                      r"your (text|title|name) here|sample text|enter (text|title) here", re.I)


# ---------------------------------------------------------------- reading
def para_text(p) -> str:
    return "".join((t.text or "") for t in p.iter(q("a:t")))


def body_text(tx) -> str:
    return "\n".join(para_text(p) for p in tx.findall(q("a:p")))


def all_shapes(sld):
    """Every shape-like element on the slide, groups included, with its cNvPr."""
    tree = sld.find(f'{q("p:cSld")}/{q("p:spTree")}')
    for el in tree.iter(q("p:sp"), q("p:pic"), q("p:grpSp"), q("p:graphicFrame"), q("p:cxnSp")):
        nv = next(el.iter(q("p:cNvPr")), None)
        if nv is not None:
            yield el, nv


def ph_of(el):
    return el.find(f".//{q('p:nvPr')}/{q('p:ph')}")


def resolve_key(sld, key: str):
    hits = []
    for el, nv in all_shapes(sld):
        ph = ph_of(el)
        if key.startswith("ph:"):
            want = key[3:]
            if ph is None:
                continue
            ptype = ph.get("type", "obj")          # the schema default: a content placeholder
            if want.startswith("idx="):
                ok = ph.get("idx", "0") == want[4:]
            elif want == "title":
                ok = ptype in ("title", "ctrTitle")
            elif want == "body":
                ok = ptype in ("body", "obj")
            else:
                ok = ptype == want
            if ok:
                hits.append((el, nv))
        elif key.startswith("id:"):
            if nv.get("id") == key[3:]:
                hits.append((el, nv))
        elif nv.get("name") == key:
            hits.append((el, nv))
    if len(hits) != 1:
        names = [f"{nv.get('name')} (id {nv.get('id')})" for _, nv in all_shapes(sld)]
        raise SystemExit(f"  key {key!r} matched {len(hits)} shapes; shapes here: {names}")
    return hits[0]


# ---------------------------------------------------------------- writing text
def norm_paras(value):
    if isinstance(value, str):
        return [{"text": line, "level": 0} for line in value.split("\n")]
    out = []
    for item in value:
        out.append({"text": item, "level": 0} if isinstance(item, str)
                   else {"text": item["text"], "level": int(item.get("level", 0))})
    return out


def set_paragraphs(tx, paras) -> None:
    old = tx.findall(q("a:p"))
    if not old:
        old = [etree.SubElement(tx, q("a:p"))]

    def level(p):
        ppr = p.find(q("a:pPr"))
        return int(ppr.get("lvl", "0")) if ppr is not None else 0

    anchor = old[0]
    new = []
    for i, para in enumerate(paras):
        same = [p for p in old if level(p) == para["level"]]
        base = old[i] if i < len(old) and level(old[i]) == para["level"] else (same[0] if same else old[min(i, len(old) - 1)])
        p = etree.Element(q("a:p"))
        ppr = base.find(q("a:pPr"))
        if ppr is not None:
            ppr = copy.deepcopy(ppr)
            p.append(ppr)
        if para["level"]:
            if ppr is None:
                ppr = etree.SubElement(p, q("a:pPr"))
            ppr.set("lvl", str(para["level"]))
        elif ppr is not None:
            ppr.attrib.pop("lvl", None)
        run_props = base.find(f'{q("a:r")}/{q("a:rPr")}')
        if run_props is None:
            run_props = base.find(f'{q("a:fld")}/{q("a:rPr")}')
        end = base.find(q("a:endParaRPr"))
        if para["text"]:
            r = etree.SubElement(p, q("a:r"))
            if run_props is not None:
                r.append(copy.deepcopy(run_props))
            elif end is not None:
                rp = copy.deepcopy(end)
                rp.tag = q("a:rPr")
                r.append(rp)
            t = etree.SubElement(r, q("a:t"))
            t.text = para["text"]
        if end is not None:
            p.append(copy.deepcopy(end))
        new.append(p)
    for p in new:
        anchor.addprevious(p)
    for p in old:
        tx.remove(p)


# ---------------------------------------------------------------- pictures
def replace_picture(pkg, part, el, path):
    from PIL import Image
    blip = el.find(f".//{q('a:blip')}")
    xfrm = el.find(f"{q('p:spPr')}/{q('a:xfrm')}")
    if blip is None or xfrm is None or xfrm.find(q("a:ext")) is None:
        raise SystemExit("  picture has no own size (it inherits from the layout); give it one in PowerPoint first")
    ext = xfrm.find(q("a:ext"))
    want = int(ext.get("cx")) / int(ext.get("cy"))
    im = Image.open(path)
    w, h = im.size
    if w / h > want:                       # too wide: trim the sides
        nw = round(h * want)
        im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:                                  # too tall: trim top and bottom
        nh = round(w / want)
        im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    buf = io.BytesIO()
    if im.mode in ("RGBA", "LA", "P") and "transparency" in im.info or im.mode in ("RGBA", "LA"):
        fmt, ext_name, ctype = "PNG", "png", "image/png"
        im.convert("RGBA").save(buf, "PNG")
    else:
        fmt, ext_name, ctype = "JPEG", "jpeg", "image/jpeg"
        im.convert("RGB").save(buf, "JPEG", quality=95)
    media = pkg.unused_name("ppt/media/image{}." + ext_name)
    pkg.put(media, buf.getvalue())
    pkg.ensure_default(ext_name, ctype)
    old_rid = blip.get(q("r:embed"))
    blip.set(q("r:embed"), pkg.add_rel(part, RT_IMAGE, media))
    fill = blip.getparent()
    src = fill.find(q("a:srcRect"))
    if src is not None:
        fill.remove(src)               # cropped in pixels instead; PDF overlap checks read the true box
    sld = el.getroottree().getroot()
    still = [b for b in sld.iter(q("a:blip")) if b.get(q("r:embed")) == old_rid]
    if not still:
        pkg.remove_rel(part, old_rid)
    return f"{os.path.basename(path)} cropped to the frame ({fmt})"


# ---------------------------------------------------------------- notes
def set_notes(pkg, slide_part, text):
    notes = pkg.notes_of(slide_part)
    if notes is None:
        pres = pkg.presentation()
        master = next((pkg.resolve(pres, r["target"]) for r in pkg.rels(pres) if r["type"] == RT_NOTES_MASTER), None)
        if master is None:
            raise SystemExit("  the template has no notes master; add one note in PowerPoint first")
        notes = pkg.unused_name("ppt/notesSlides/notesSlide{}.xml")
        root = etree.fromstring(f'''<p:notes xmlns:a="{NS['a']}" xmlns:p="{NS['p']}" xmlns:r="{NS['r']}"><p:cSld><p:spTree>
<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>
<p:sp><p:nvSpPr><p:cNvPr id="2" name="Slide Image Placeholder 1"/><p:cNvSpPr><a:spLocks noGrp="1" noRot="1" noChangeAspect="1"/></p:cNvSpPr><p:nvPr><p:ph type="sldImg"/></p:nvPr></p:nvSpPr><p:spPr/></p:sp>
<p:sp><p:nvSpPr><p:cNvPr id="3" name="Notes Placeholder 2"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr/>
<p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody></p:sp></p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>'''.encode())
        pkg.set_xml(notes, root)
        pkg.ensure_override(notes, CT_NOTES)
        pkg.add_rel(notes, RT_NOTES_MASTER, master)
        pkg.add_rel(notes, RT_SLIDE, slide_part)
        pkg.add_rel(slide_part, RT_NOTES, notes)
    root = pkg.xml(notes)
    body = None
    for sp in root.iter(q("p:sp")):
        ph = ph_of(sp)
        if ph is not None and ph.get("type") == "body":
            body = sp.find(q("p:txBody"))
    if body is None:
        raise SystemExit("  this notes page has no notes text box")
    set_paragraphs(body, norm_paras(text))
    pkg.set_xml(notes)


# ---------------------------------------------------------------- cloning
def number_pattern(name: str) -> str:
    return re.sub(r"\d*(\.[^./]+)$", r"{}\1", name.replace("{", "").replace("}", ""))


def clone_part(pkg, src, remap) -> str:
    new = pkg.unused_name(number_pattern(src))
    remap[src] = new
    pkg.put(new, pkg.parts[src])
    ct = pkg.content_type(src)
    if ct:
        pkg.ensure_override(new, ct)
    rels = pkg.rels(src)
    if rels:
        rn_src = re.sub(r"([^/]+)$", r"_rels/\1.rels", src)
        rn_new = re.sub(r"([^/]+)$", r"_rels/\1.rels", new)
        pkg.put(rn_new, pkg.parts[rn_src])
        root = pkg.xml(rn_new)
        for el in root:
            if el.get("TargetMode") == "External":
                continue
            target = pkg.resolve(src, el.get("Target"))
            if target in remap:
                dest = remap[target]
            elif el.get("Type", "").endswith(OWNED) and target in pkg.parts:
                dest = clone_part(pkg, target, remap)
            else:
                continue
            el.set("Target", os.path.relpath(dest, os.path.dirname(new)))
        pkg.set_xml(rn_new)
    return new


# ---------------------------------------------------------------- main
def inventory(pkg):
    for i, part in enumerate(pkg.slides(), 1):
        sld = pkg.xml(part)
        layout = next((os.path.basename(pkg.resolve(part, r["target"])) for r in pkg.rels(part)
                       if r["type"].endswith("/slideLayout")), "?")
        print(f"slide {i} ({os.path.basename(part)}, layout {layout})")
        for el, nv in all_shapes(sld):
            ph = ph_of(el)
            tag = f" ph:{ph.get('type', 'obj')}" + (f" idx={ph.get('idx')}" if ph is not None and ph.get("idx") else "") if ph is not None else ""
            kind = local(el.tag)
            tx = el.find(q("p:txBody"))
            text = body_text(tx).replace("\n", " / ")[:70] if tx is not None else ""
            if el.find(f".//{q('a:tbl')}") is not None:
                kind, rows = "table", el.findall(f".//{q('a:tr')}")
                text = f"{len(rows)} rows x {len(rows[0].findall(q('a:tc'))) if rows else 0} cols"
            elif el.find(f".//{q('c:chart')}") is not None:
                kind = "chart"
            print(f"   {kind:<12} {nv.get('name')!r} id={nv.get('id')}{tag}  {text}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("template")
    ap.add_argument("plan", nargs="?")
    ap.add_argument("-o", "--out")
    ap.add_argument("--inventory", action="store_true")
    ap.add_argument("--allow-leftovers", action="store_true")
    ap.add_argument("--drop-empty-placeholders", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    pkg = Package(a.template)
    if a.inventory:
        inventory(pkg)
        return 0
    if not a.plan or not (a.out or a.dry_run):
        ap.error("plan.json and -o out.pptx are required")
    if a.out and os.path.abspath(a.out) == os.path.abspath(a.template):
        raise SystemExit("write to a new file, never over the template")
    plan = json.load(open(a.plan, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.plan))
    entries = plan["slides"]
    src_slides = pkg.slides()
    pres = pkg.presentation()
    proot = pkg.xml(pres)
    sld_lst = proot.find(q("p:sldIdLst"))
    by_part = {pkg.rel_target(pres, s.get(q("r:id"))): s for s in sld_lst}
    used, out_ids, receipt, warnings = set(), [], [], []
    next_id = max(int(s.get("id")) for s in sld_lst) + 1

    for n, entry in enumerate(entries, 1):
        src_no = int(entry["from"])
        if not 1 <= src_no <= len(src_slides):
            raise SystemExit(f"plan slide {n}: 'from' {src_no} is outside 1..{len(src_slides)}")
        src = src_slides[src_no - 1]
        if src not in used:
            used.add(src)
            part, sid, kind = src, by_part[src], "kept"
        else:
            # clone_part maps the original slide to the copy first, so the copy's own
            # notes page (cloned on the way) points back at the copy, not the original
            part = clone_part(pkg, src, {})
            rid = pkg.add_rel(pres, RT_SLIDE, part)
            sid = etree.Element(q("p:sldId"))
            sid.set("id", str(next_id)); next_id += 1
            sid.set(q("r:id"), rid)
            kind = "copy"
        out_ids.append(sid)
        edits = []
        if any(k in entry for k in ("text", "table", "image", "drop", "notes")):
            sld = pkg.xml(part)
            print(f"plan slide {n} (template slide {src_no}{', copy' if kind == 'copy' else ''}):")
            for key, value in (entry.get("text") or {}).items():
                el, nv = resolve_key(sld, key)
                tx = el.find(q("p:txBody"))
                if tx is None:
                    raise SystemExit(f"  {key!r} holds no text box")
                before = body_text(tx)
                paras = norm_paras(value)
                after = "\n".join(p["text"] for p in paras)
                set_paragraphs(tx, paras)
                edits.append(f"{nv.get('name')}: {before[:40]!r} -> {after[:40]!r}")
                if before.strip() and len(after) > len(before) * 1.15 + 5:
                    warnings.append(f"plan slide {n} {nv.get('name')!r}: new text is {len(after)} chars against "
                                    f"the slot's {len(before)}; check it fits (rewrite shorter, split, or pick a "
                                    f"bigger layout before shrinking type)")
            for key, rows in (entry.get("table") or {}).items():
                el, nv = resolve_key(sld, key)
                trs = el.findall(f".//{q('a:tr')}")
                if not trs:
                    raise SystemExit(f"  {key!r} is not a table")
                if len(rows) > len(trs):
                    raise SystemExit(f"  {key!r}: {len(rows)} rows given, the table has {len(trs)}; add rows in PowerPoint")
                for r, row in enumerate(rows):
                    tcs = trs[r].findall(q("a:tc"))
                    if len(row) > len(tcs):
                        raise SystemExit(f"  {key!r} row {r + 1}: {len(row)} cells given, the table has {len(tcs)}")
                    for c, value in enumerate(row):
                        if value is None:
                            continue
                        if tcs[c].get("hMerge") == "1" or tcs[c].get("vMerge") == "1":
                            warnings.append(f"plan slide {n} {key!r} cell {r + 1},{c + 1} is merged away; text there will not show")
                        set_paragraphs(tcs[c].find(q("a:txBody")), norm_paras(str(value)))
                edits.append(f"{nv.get('name')}: {len(rows)} row(s) written")
            for key, path in (entry.get("image") or {}).items():
                el, nv = resolve_key(sld, key)
                edits.append(f"{nv.get('name')}: " + replace_picture(pkg, part, el, os.path.join(base, path)))
            for key in entry.get("drop") or []:
                el, nv = resolve_key(sld, key)
                el.getparent().remove(el)
                edits.append(f"{nv.get('name')}: removed")
            pkg.set_xml(part)
            if "notes" in entry:
                set_notes(pkg, part, entry["notes"])
                edits.append("notes written")
            for e in edits:
                print("   " + e)
            kind = "copy, edited" if kind == "copy" else "edited"
        receipt.append((n, src_no, part, kind.startswith("copy")))

    # slide order, and what the new order makes stale
    identity = [int(e["from"]) for e in entries] == list(range(1, len(src_slides) + 1))
    dropped = [p for p in src_slides if p not in used]
    for p in [s for s in pkg.slides()] + [pkg.rel_target(pres, sid.get(q("r:id"))) for sid in out_ids]:
        if p is None or p in dropped:
            continue
        for r in pkg.rels(p):
            if r["type"] == RT_SLIDE and r["mode"] != "External" and pkg.resolve(p, r["target"]) in dropped:
                raise SystemExit(f"{os.path.basename(p)} links to {os.path.basename(pkg.resolve(p, r['target']))}, "
                                 f"which the plan drops; keep that slide or remove the link first")
    for sid in list(sld_lst):
        sld_lst.remove(sid)
    for sid in out_ids:
        sld_lst.append(sid)
    for p in dropped:
        pkg.remove_rel(pres, by_part[p].get(q("r:id")))
    if not identity:
        ext = proot.find(q("p:extLst"))
        if ext is not None:
            for e in list(ext):
                if e.get("uri") == SECTIONS_URI:
                    ext.remove(e)
                    warnings.append("the template's sections were removed (the plan changes the slide order)")
        shows = proot.find(q("p:custShowLst"))
        if shows is not None:
            proot.remove(shows)
            warnings.append("the template's custom shows were removed (they named slides by position)")
    pkg.set_xml(pres)

    # leftovers and empty slots
    final = pkg.slides()
    for n, entry in enumerate(entries, 1):
        notes = pkg.notes_of(final[n - 1])
        if notes and "notes" not in entry:
            kept = " ".join((t.text or "") for t in pkg.xml(notes).iter(q("a:t"))).strip()
            if kept:
                warnings.append(f"plan slide {n} keeps template slide {entry['from']}'s notes: {kept[:60]!r} "
                                f"(give it \"notes\" in the plan, or \"notes\": \"\" to clear them)")
    leftovers = []
    for i, part in enumerate(final, 1):
        sld = pkg.xml(part)
        changed = False
        for el, nv in list(all_shapes(sld)):
            tx = el.find(q("p:txBody"))
            if tx is not None and LEFTOVER.search(body_text(tx)):
                leftovers.append(f"slide {i} {nv.get('name')!r}: {body_text(tx)[:60]!r}")
            if ph_of(el) is not None and local(el.tag) == "sp" and (tx is None or not body_text(tx).strip()):
                if a.drop_empty_placeholders:
                    el.getparent().remove(el)
                    changed = True
                else:
                    warnings.append(f"slide {i} {nv.get('name')!r} is an empty placeholder "
                                    f"(shows 'Click to add text' while editing; --drop-empty-placeholders)")
        if changed:
            pkg.set_xml(part)
    removed = pkg.prune()

    for w in warnings:
        print("WARNING: " + w)
    if leftovers:
        print("\nLEFTOVER TEMPLATE TEXT:")
        for x in leftovers:
            print("   " + x)
        if not a.allow_leftovers:
            print("refusing to write; fill or drop those shapes (or --allow-leftovers)")
            return 1
    if a.dry_run:
        print(f"dry run: {len(entries)} slides planned, {len(dropped)} template slides dropped; nothing written")
        return 0
    pkg.save(a.out)

    # receipt from the written file: a slide is "untouched" only if its bytes equal the template's
    check, orig = Package(a.out), Package(a.template)
    written = check.slides()
    if len(written) != len(entries):
        raise SystemExit(f"READBACK FAILED: {len(written)} slides written, plan has {len(entries)}")
    print("\nreceipt (read back from the written file):")
    tally = {}
    for (n, src_no, part, is_copy), got in zip(receipt, written):
        same = check.parts[got] == orig.parts[src_slides[src_no - 1]]
        kind = ("copy, " if is_copy else "") + ("untouched" if same else "edited")
        tally[kind] = tally.get(kind, 0) + 1
        print(f"   output {n:>3} <- template {src_no:>3}  {kind}")
    print("   " + ", ".join(f"{v} {k}" for k, v in sorted(tally.items()))
          + f"; {len(dropped)} template slides dropped, {len(removed)} orphaned parts removed")
    print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
