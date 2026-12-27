"""Slide transitions, shape builds, Morph pairs, kiosk loop and narration audio for a .pptx.

python-pptx writes none of these. This edits the package directly and reads every
change back before saving.

  pptx-motion.py show       deck.pptx
  pptx-motion.py transition deck.pptx -o out.pptx --effect fade [--duration 0.4]
                            [--slides 2-5] [--dir l] [--advance-after 6] [--no-click]
  pptx-motion.py transition deck.pptx -o out.pptx --remove [--slides all]
  pptx-motion.py build      deck.pptx -o out.pptx --slide 3 --shapes "Title 1,Chart 4"
                            [--effect fade|appear|wipe-left|wipe-right|wipe-up|wipe-down]
                            [--start on-click|after-previous|with-previous] [--duration 0.5]
  pptx-motion.py build      deck.pptx -o out.pptx --slide 3 --clear
  pptx-motion.py morph      deck.pptx -o out.pptx --pair "2:Circle A=3:Circle B" [--key hero]
  pptx-motion.py kiosk      deck.pptx -o out.pptx           (loop, ignore clicks)
  pptx-motion.py audio      deck.pptx -o out.pptx --audio-dir audio/
                            [--start-floor 0.8] [--padding 0.5] [--no-advance] [--no-click]

Adapted from ppt-master (https://github.com/hugohe3/ppt-master, MIT License,
Copyright (c) 2025-2026 Hugo He; full text in LICENSE-ppt-master.txt): the
transition registry and its p14/p15/p159 + Fallback form, the slide child order,
the PowerPoint-authored entrance rows (fade, appear, wipe), the off-canvas
narration picture with its slide-entry audio node, and the advance arithmetic
(lead-in = max(0, start floor - transition), advance = lead-in + audio + padding).
"""
from __future__ import annotations

import argparse
import io
import json
import os
import re
import shutil
import subprocess
import sys

from lxml import etree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pptx_pkg import (NS, RT_AUDIO, RT_IMAGE, RT_MEDIA, RT_PRESPROPS, CT_PRESPROPS,  # noqa: E402
                      Package, find_top_shape, local, parse_slide_list, q, shape_ids)

# ---------------------------------------------------------------- transitions
# key: (namespace prefix, element, default attrs). Prefix "p" effects are the
# ECMA-376 set; p14/p15/p159 are newer PowerPoint effects written inside
# mc:AlternateContent with a fade Fallback for older readers.
TRANSITIONS = {
    "fade": ("p", "fade", {}), "push": ("p", "push", {"dir": "r"}),
    "wipe": ("p", "wipe", {"dir": "r"}), "split": ("p", "split", {"orient": "horz", "dir": "out"}),
    "cover": ("p", "cover", {"dir": "r"}), "uncover": ("p", "pull", {"dir": "r"}),
    "cut": ("p", "cut", {"thruBlk": "0"}), "dissolve": ("p", "dissolve", {}),
    "random_bars": ("p", "randomBar", {"dir": "vert"}), "blinds": ("p", "blinds", {"dir": "vert"}),
    "checkerboard": ("p", "checker", {"dir": "horz"}), "comb": ("p", "comb", {"dir": "horz"}),
    "shape": ("p", "circle", {}), "clock": ("p", "wheel", {"spokes": "1"}),
    "box": ("p", "zoom", {}), "random": ("p", "random", {}),
    "zoom": ("p14", "warp", {"dir": "in"}), "reveal": ("p14", "reveal", {"dir": "r"}),
    "flash": ("p14", "flash", {}), "ripple": ("p14", "ripple", {}),
    "honeycomb": ("p14", "honeycomb", {}), "glitter": ("p14", "glitter", {}),
    "vortex": ("p14", "vortex", {"dir": "r"}), "shred": ("p14", "shred", {"dir": "out"}),
    "switch": ("p14", "switch", {"dir": "r"}), "flip": ("p14", "flip", {"dir": "r"}),
    "gallery": ("p14", "gallery", {"dir": "r"}), "cube": ("p14", "prism", {"dir": "r"}),
    "doors": ("p14", "doors", {"dir": "vert"}), "pan": ("p14", "pan", {"dir": "r"}),
    "ferris_wheel": ("p14", "ferris", {"dir": "r"}), "conveyor": ("p14", "conveyor", {"dir": "r"}),
    "rotate": ("p14", "prism", {"dir": "r", "isContent": "1"}), "window": ("p14", "window", {}),
    "orbit": ("p14", "prism", {"dir": "r", "isContent": "1", "isInverted": "1"}),
    "fly_through": ("p14", "flythrough", {}),
    "fall_over": ("p15", "prstTrans", {"prst": "fallOver", "invX": "1"}),
    "drape": ("p15", "prstTrans", {"prst": "drape", "invX": "1"}),
    "curtains": ("p15", "prstTrans", {"prst": "curtains"}),
    "wind": ("p15", "prstTrans", {"prst": "wind"}),
    "prestige": ("p15", "prstTrans", {"prst": "prestige"}),
    "fracture": ("p15", "prstTrans", {"prst": "fracture"}),
    "crush": ("p15", "prstTrans", {"prst": "crush"}),
    "peel_off": ("p15", "prstTrans", {"prst": "peelOff", "invX": "1"}),
    "page_curl": ("p15", "prstTrans", {"prst": "pageCurlSingle", "invX": "1"}),
    "airplane": ("p15", "prstTrans", {"prst": "airplane"}),
    "origami": ("p15", "prstTrans", {"prst": "origami"}),
    "morph": ("p159", "morph", {"option": "byObject"}),
}
ELEMENT_TO_KEY = {}
for _k, (_p, _e, _a) in TRANSITIONS.items():
    ELEMENT_TO_KEY.setdefault((_p, _e, _a.get("prst"), _a.get("isContent")), _k)


def speed_word(seconds: float) -> str:
    return "fast" if seconds <= 0.6 else "med" if seconds <= 0.9 else "slow"


def transition_carriers(sld):
    """Root children holding a transition: p:transition, or mc:AlternateContent around one."""
    out = []
    for child in sld:
        if child.tag == q("p:transition"):
            out.append(child)
        elif child.tag == q("mc:AlternateContent") and child.find(f".//{q('p:transition')}") is not None:
            out.append(child)
    return out


def read_transition(sld) -> dict:
    carriers = transition_carriers(sld)
    if not carriers:
        return {"effect": None}
    c = carriers[0]
    if c.tag == q("p:transition"):
        tr = c
    else:
        choice = c.find(q("mc:Choice"))
        tr = (choice if choice is not None else c).find(f".//{q('p:transition')}")
    eff = None
    for child in tr:
        if local(child.tag) in {"sndAc", "extLst"}:
            continue
        prefix = {v: k for k, v in NS.items()}.get(etree.QName(child).namespace, "?")
        eff = ELEMENT_TO_KEY.get((prefix, local(child.tag), child.get("prst"), child.get("isContent")),
                                 f"{prefix}:{local(child.tag)}")
        break
    dur = tr.get(q("p14:dur"))
    return {"effect": eff,
            "duration": int(dur) / 1000 if dur else {"fast": 0.5, "med": 0.75, "slow": 1.0}.get(tr.get("spd", ""), None),
            "advance_on_click": tr.get("advClick", "1") != "0",
            "advance_after": int(tr.get("advTm")) / 1000 if tr.get("advTm") else None,
            "carriers": len(carriers)}


def _transition_el(effect, seconds, adv_click, adv_after, extra, *, with_dur: bool):
    nsmap = {"p": NS["p"]}
    if with_dur:
        nsmap["p14"] = NS["p14"]
    tr = etree.Element(q("p:transition"), nsmap=nsmap)
    if effect:
        tr.set("spd", speed_word(seconds))
        if with_dur:
            tr.set(q("p14:dur"), str(max(1, round(seconds * 1000))))
    if adv_click is False:
        tr.set("advClick", "0")
    if adv_after is not None:
        tr.set("advTm", str(round(adv_after * 1000)))
    if effect:
        prefix, element, attrs = TRANSITIONS[effect]
        child = etree.SubElement(tr, f"{{{NS[prefix]}}}{element}")
        for k, v in {**attrs, **(extra or {})}.items():
            child.set(k, v)
    return tr


def build_carrier(effect, seconds, adv_click, adv_after, extra=None):
    if effect is None:
        return _transition_el(None, seconds, adv_click, adv_after, None, with_dur=False)
    prefix = TRANSITIONS[effect][0]
    ac = etree.Element(q("mc:AlternateContent"), nsmap={"mc": NS["mc"]})
    need = "p14" if prefix == "p" else prefix
    choice = etree.SubElement(ac, q("mc:Choice"), nsmap={need: NS[need], "p14": NS["p14"]})
    choice.set("Requires", need)
    choice.append(_transition_el(effect, seconds, adv_click, adv_after, extra, with_dur=True))
    fb = etree.SubElement(ac, q("mc:Fallback"))
    fb_effect = effect if prefix == "p" else "fade"
    fb.append(_transition_el(fb_effect, seconds, adv_click, adv_after,
                             extra if prefix == "p" else None, with_dur=False))
    return ac


def place_carrier(sld, carrier):
    """CT_Slide order: cSld, clrMapOvr, transition, timing, extLst."""
    for c in transition_carriers(sld):
        sld.remove(c)
    for i, child in enumerate(sld):
        is_timing = child.tag == q("p:timing") or (
            child.tag == q("mc:AlternateContent") and child.find(f".//{q('p:timing')}") is not None)
        if is_timing or child.tag == q("p:extLst"):
            sld.insert(i, carrier)
            return
    sld.append(carrier)


def set_transition(sld, effect, seconds, adv_click=None, adv_after=None, extra=None, keep_effect=False):
    """Write one transition. keep_effect=True changes only the advance settings and
    leaves the existing effect XML (direction, sound, Choice and Fallback) untouched.
    Advance settings not given are inherited, so a new effect never drops a timer."""
    old = read_transition(sld)
    if adv_after is None:
        adv_after = old.get("advance_after")
    if adv_click is None and old.get("advance_on_click") is False:
        adv_click = False
    if keep_effect and transition_carriers(sld):
        for c in transition_carriers(sld):
            for tr in ([c] if c.tag == q("p:transition") else c.iter(q("p:transition"))):
                if adv_click is False:
                    tr.set("advClick", "0")
                if adv_after is not None:
                    tr.set("advTm", str(round(adv_after * 1000)))
        return
    if effect is None and adv_click is not False and adv_after is None:
        for c in transition_carriers(sld):
            sld.remove(c)
        return
    place_carrier(sld, build_carrier(effect, seconds, adv_click, adv_after, extra))


def remove_transition(sld):
    for c in transition_carriers(sld):
        sld.remove(c)


def set_presprops(pkg: Package, *, use_timings=None, kiosk=False):
    pres = pkg.presentation()
    target = next((pkg.resolve(pres, r["target"]) for r in pkg.rels(pres) if r["type"] == RT_PRESPROPS), None)
    if target is None:
        target = "ppt/presProps.xml"
        pkg.set_xml(target, etree.fromstring(f'<p:presentationPr xmlns:p="{NS["p"]}"/>'.encode()))
        pkg.add_rel(pres, RT_PRESPROPS, target)
        pkg.ensure_override(target, CT_PRESPROPS)
    root = pkg.xml(target)
    show = root.find(q("p:showPr"))
    if show is None:
        show = etree.Element(q("p:showPr"))
        for i, child in enumerate(root):
            if local(child.tag) in {"clrMru", "extLst"}:
                root.insert(i, show)
                break
        else:
            root.append(show)
    if use_timings is not None:
        show.set("useTimings", "1" if use_timings else "0")
    if kiosk:
        show.set("loop", "1")
        for child in list(show):
            if local(child.tag) in {"present", "browse", "kiosk"}:
                show.remove(child)
        show.insert(0, etree.Element(q("p:kiosk")))
    pkg.set_xml(target)

# ---------------------------------------------------------------- builds
# PowerPoint-authored entrance rows (PowerPoint 16), shape id and ids filled in later.
_SET = ('<p:set><p:cBhvr><p:cTn id="0" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
        '</p:cTn><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility'
        '</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>')
_ANIM = ('<p:animEffect transition="in" filter="{filter}"><p:cBhvr><p:cTn id="0" dur="{dur}"/>'
         '<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>')
BUILDS = {  # key: (presetID, presetSubtype, filter or None)
    "appear": (1, 0, None), "fade": (10, 0, "fade"),
    "wipe-up": (22, 1, "wipe(up)"), "wipe-right": (22, 2, "wipe(right)"),
    "wipe-down": (22, 4, "wipe(down)"), "wipe-left": (22, 8, "wipe(left)"),
}
NODE_TYPE = {"on-click": "clickEffect", "after-previous": "afterEffect", "with-previous": "withEffect"}


def _row(effect, spid, dur_ms, node_type, delay_ms=0):
    pid, sub, flt = BUILDS[effect]
    body = _SET.format(spid=spid) + (_ANIM.format(filter=flt, dur=dur_ms, spid=spid) if flt else "")
    return (f'<p:cTn id="0" presetID="{pid}" presetClass="entr" presetSubtype="{sub}" fill="hold" '
            f'grpId="0" nodeType="{node_type}"><p:stCondLst><p:cond delay="{delay_ms}"/></p:stCondLst>'
            f'<p:childTnLst>{body}</p:childTnLst></p:cTn>')


def main_sequence_xml(spids, effect, start, dur_ms):
    nt = NODE_TYPE[start]
    if start == "on-click":
        steps = "".join(
            f'<p:par><p:cTn id="0" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>'
            f'<p:childTnLst><p:par><p:cTn id="0" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
            f'<p:childTnLst><p:par>{_row(effect, s, dur_ms, nt)}</p:par></p:childTnLst></p:cTn></p:par>'
            f'</p:childTnLst></p:cTn></p:par>' for s in spids)
    else:
        play = 1 if effect == "appear" else dur_ms
        if start == "with-previous":
            inner = "".join(f'<p:par>{_row(effect, s, dur_ms, nt)}</p:par>' for s in spids)
            inner = (f'<p:par><p:cTn id="0" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
                     f'<p:childTnLst>{inner}</p:childTnLst></p:cTn></p:par>')
        else:
            inner = "".join(
                f'<p:par><p:cTn id="0" fill="hold"><p:stCondLst><p:cond delay="{i * play}"/></p:stCondLst>'
                f'<p:childTnLst><p:par>{_row(effect, s, dur_ms, nt)}</p:par></p:childTnLst></p:cTn></p:par>'
                for i, s in enumerate(spids))
        steps = (f'<p:par><p:cTn id="0" fill="hold"><p:stCondLst><p:cond delay="indefinite"/>'
                 f'<p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond></p:stCondLst>'
                 f'<p:childTnLst>{inner}</p:childTnLst></p:cTn></p:par>')
    xml = (f'<p:seq xmlns:p="{NS["p"]}" concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" '
           f'nodeType="mainSeq"><p:childTnLst>{steps}</p:childTnLst></p:cTn>'
           '<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
           '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
           '</p:seq>')
    return etree.fromstring(xml)


def timing_root(sld, create=True):
    t = sld.find(q("p:timing"))
    if t is None:
        if any(c.tag == q("mc:AlternateContent") and c.find(f".//{q('p:timing')}") is not None for c in sld):
            raise SystemExit("this slide's timing is inside mc:AlternateContent; edit it in PowerPoint")
        if not create:
            return None
        t = etree.fromstring(
            f'<p:timing xmlns:p="{NS["p"]}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" '
            f'nodeType="tmRoot"><p:childTnLst/></p:cTn></p:par></p:tnLst></p:timing>')
        ext = sld.find(q("p:extLst"))
        if ext is not None:
            ext.addprevious(t)
        else:
            sld.append(t)
    roots = [c for c in t.iter(q("p:cTn")) if c.get("nodeType") == "tmRoot"]
    if len(roots) != 1:
        raise SystemExit("slide timing has no single tmRoot; leave it to PowerPoint")
    kids = roots[0].find(q("p:childTnLst"))
    if kids is None:
        kids = etree.SubElement(roots[0], q("p:childTnLst"))
    return t, kids


def renumber(timing):
    """tmRoot = 1, mainSeq = 2 (the onBegin conditions point at 2), the rest in order."""
    n = 1
    for ctn in timing.iter(q("p:cTn")):
        ctn.set("id", str(n))
        n += 1


def summarize_timing(sld) -> dict:
    t = sld.find(q("p:timing"))
    if t is None:
        return {"builds": 0, "click_builds": 0, "audio": 0}
    rows = [c for c in t.iter(q("p:cTn")) if c.get("presetClass")]
    return {"builds": len(rows),
            "click_builds": sum(1 for c in rows if c.get("nodeType") == "clickEffect"),
            "audio": len(list(t.iter(q("p:audio"))))}

# ---------------------------------------------------------------- narration
NARRATION_PREFIX = "Narration: "
AUDIO_CT = {"mp3": "audio/mpeg", "m4a": "audio/mp4", "wav": "audio/wav"}


def audio_duration(path: str) -> float:
    if shutil.which("ffprobe"):
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", path],
                             capture_output=True, text=True)
        try:
            d = float(json.loads(out.stdout)["format"]["duration"])
            if d > 0:
                return d
        except Exception:
            pass
    if shutil.which("afinfo"):
        out = subprocess.run(["afinfo", path], capture_output=True, text=True).stdout
        m = re.search(r"estimated duration:\s*([\d.]+)", out)
        if m and float(m.group(1)) > 0:
            return float(m.group(1))
    raise SystemExit(f"cannot read the length of {path} (no ffprobe or afinfo answer)")


def poster_png() -> bytes:
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, 92, 92), 16, fill=(90, 90, 90, 255))
    d.polygon([(28, 38), (42, 38), (60, 22), (60, 74), (42, 58), (28, 58)], fill=(255, 255, 255, 255))
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def remove_narration(pkg: Package, slide: str, sld) -> None:
    tree = sld.find(f'{q("p:cSld")}/{q("p:spTree")}')
    gone_ids, gone_rids = set(), set()
    for pic in list(tree.iter(q("p:pic"))):
        nv = pic.find(f'{q("p:nvPicPr")}/{q("p:cNvPr")}')
        if nv is not None and (nv.get("name") or "").startswith(NARRATION_PREFIX):
            gone_ids.add(nv.get("id"))
            for el in pic.iter():
                for attr in (q("r:link"), q("r:embed")):
                    if el.get(attr):
                        gone_rids.add(el.get(attr))
            pic.getparent().remove(pic)
    t = sld.find(q("p:timing"))
    if t is not None:
        for audio in list(t.iter(q("p:audio"))):
            tgt = audio.find(f".//{q('p:spTgt')}")
            if tgt is not None and tgt.get("spid") in gone_ids:
                audio.getparent().remove(audio)
    for rid in gone_rids:
        pkg.remove_rel(slide, rid)


def embed_audio(pkg: Package, slide: str, sld, audio_path: str, slide_no: int, lead_in: float):
    remove_narration(pkg, slide, sld)
    ext = audio_path.rsplit(".", 1)[-1].lower()
    media = pkg.unused_name("ppt/media/narration{}." + ext)
    with open(audio_path, "rb") as f:
        pkg.put(media, f.read())
    pkg.ensure_default(ext, AUDIO_CT[ext])
    poster = "ppt/media/narration_poster.png"
    if poster not in pkg.parts:
        pkg.put(poster, poster_png())
        pkg.ensure_default("png", "image/png")
    media_rid = pkg.add_rel(slide, RT_MEDIA, media)
    audio_rid = pkg.add_rel(slide, RT_AUDIO, media)
    poster_rid = pkg.add_rel(slide, RT_IMAGE, poster)
    spid = max(shape_ids(sld), default=1) + 1
    pic = etree.fromstring(f'''<p:pic xmlns:p="{NS['p']}" xmlns:a="{NS['a']}" xmlns:r="{NS['r']}" xmlns:p14="{NS['p14']}">
<p:nvPicPr><p:cNvPr id="{spid}" name="{NARRATION_PREFIX}slide {slide_no}"><a:hlinkClick r:id="" action="ppaction://media"/></p:cNvPr>
<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr><a:audioFile r:link="{audio_rid}"/>
<p:extLst><p:ext uri="{{DAA4B4D4-6D71-4841-9C94-3DE7FCFB9230}}"><p14:media r:embed="{media_rid}"/></p:ext></p:extLst></p:nvPr></p:nvPicPr>
<p:blipFill><a:blip r:embed="{poster_rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>
<p:spPr><a:xfrm><a:off x="-457200" y="-457200"/><a:ext cx="457200" cy="457200"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>''')
    sld.find(f'{q("p:cSld")}/{q("p:spTree")}').append(pic)
    timing, kids = timing_root(sld)
    kids.append(etree.fromstring(
        f'<p:audio xmlns:p="{NS["p"]}"><p:cMediaNode vol="80000"><p:cTn id="0" fill="hold" display="0">'
        f'<p:stCondLst><p:cond delay="{round(lead_in * 1000)}"/></p:stCondLst></p:cTn>'
        f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cMediaNode></p:audio>'))
    renumber(timing)


def find_audio(audio_dir: str, count: int) -> dict[int, str]:
    found = {}
    for name in sorted(os.listdir(audio_dir)):
        m = re.match(r"^(?:slide[_ -]?)?0*(\d+)(?:[_ .-].*)?\.(mp3|m4a|wav)$", name, re.I)
        if m:
            n = int(m.group(1))
            if n in found:
                raise SystemExit(f"two audio files for slide {n}: {found[n]} and {name}")
            if 1 <= n <= count:
                found[n] = os.path.join(audio_dir, name)
    return found

# ---------------------------------------------------------------- commands


def cmd_show(pkg: Package, _a) -> int:
    slides = pkg.slides()
    for i, s in enumerate(slides, 1):
        sld = pkg.xml(s)
        t = read_transition(sld)
        tm = summarize_timing(sld)
        bits = []
        if t["effect"] or t.get("advance_after") is not None:
            bits.append(f"transition {t['effect'] or 'none'}"
                        + (f" {t['duration']:.2f}s" if t.get("duration") else ""))
            if t.get("advance_after") is not None:
                bits.append(f"advance after {t['advance_after']:.2f}s"
                            + ("" if t["advance_on_click"] else ", clicks ignored"))
        if tm["builds"]:
            bits.append(f"{tm['builds']} build(s), {tm['click_builds']} on click")
        if tm["audio"]:
            bits.append(f"{tm['audio']} audio clip(s)")
        morph = [nv.get("name") for nv in sld.iter(q("p:cNvPr")) if (nv.get("name") or "").startswith("!!")]
        if morph:
            bits.append("morph names " + ", ".join(morph))
        print(f"slide {i:>3}: " + ("; ".join(bits) if bits else "static"))
    pres = pkg.presentation()
    props = next((pkg.resolve(pres, r["target"]) for r in pkg.rels(pres) if r["type"] == RT_PRESPROPS), None)
    if props and props in pkg.parts:
        show = pkg.xml(props).find(q("p:showPr"))
        if show is not None:
            kiosk = show.find(q("p:kiosk")) is not None
            print(f"show: useTimings={show.get('useTimings', '1')} loop={show.get('loop', '0')} kiosk={kiosk}")
    return 0


def cmd_transition(pkg, a) -> int:
    slides = pkg.slides()
    extra = {"dir": a.dir} if a.dir else None
    if a.effect and a.effect != "none" and a.effect not in TRANSITIONS:
        raise SystemExit(f"unknown effect {a.effect!r}; choose from: {', '.join(sorted(TRANSITIONS))}")
    if extra and a.effect and "dir" not in TRANSITIONS[a.effect][2]:
        raise SystemExit(f"{a.effect} takes no direction")
    for n in parse_slide_list(a.slides, len(slides)):
        sld = pkg.xml(slides[n - 1])
        if a.remove:
            remove_transition(sld)
        else:
            eff = None if a.effect == "none" else a.effect
            keep = a.effect is None
            set_transition(sld, eff, a.duration, False if a.no_click else None, a.advance_after,
                           extra, keep_effect=keep)
        pkg.set_xml(slides[n - 1])
    if a.advance_after is not None:
        set_presprops(pkg, use_timings=True)
    return 0


def cmd_build(pkg, a) -> int:
    slides = pkg.slides()
    if not 1 <= a.slide <= len(slides):
        raise SystemExit(f"slide {a.slide} out of range 1..{len(slides)}")
    part = slides[a.slide - 1]
    sld = pkg.xml(part)
    got = timing_root(sld, create=not a.clear)
    if got is None:
        return 0
    timing, kids = got
    for child in list(kids):
        if child.tag == q("p:seq"):
            ctn = child.find(q("p:cTn"))
            if ctn is not None and ctn.get("nodeType") == "mainSeq":
                kids.remove(child)
            elif not a.replace:
                raise SystemExit("slide has interactive (trigger) animations; add --replace to drop them")
            else:
                kids.remove(child)
        elif child.tag != q("p:audio"):
            if not a.replace:
                raise SystemExit(f"slide timing holds <{local(child.tag)}>; add --replace to drop it")
            kids.remove(child)
    bld = timing.find(q("p:bldLst"))
    if bld is not None:
        timing.remove(bld)
    if not a.clear:
        spids = []
        for name in [s.strip() for s in a.shapes.split(",") if s.strip()]:
            el, nv = find_top_shape(sld, name)
            if (nv.get("name") or "").startswith(NARRATION_PREFIX):
                raise SystemExit("the narration picture cannot be a build target")
            spids.append(nv.get("id"))
        if len(set(spids)) != len(spids):
            raise SystemExit("a shape is listed twice")
        kids.insert(0, main_sequence_xml(spids, a.effect, a.start, round(a.duration * 1000)))
    if not len(kids):
        timing.getparent().remove(timing)
    else:
        renumber(timing)
    if not a.clear and a.start == "on-click" and read_transition(sld).get("advance_after") is not None:
        print("NOTE: this slide auto-advances; on-click builds will not play in a video or kiosk run")
    pkg.set_xml(part)
    return 0


def cmd_morph(pkg, a) -> int:
    slides = pkg.slides()
    for pair in a.pair:
        m = re.fullmatch(r"(\d+):(.+?)=(\d+):(.+)", pair)
        if not m:
            raise SystemExit(f"--pair wants 'SLIDE:NAME=SLIDE:NAME', got {pair!r}")
        s1, n1, s2, n2 = int(m.group(1)), m.group(2), int(m.group(3)), m.group(4)
        if s2 != s1 + 1:
            raise SystemExit("Morph pairs a shape with the SAME object on the next slide")
        key = a.key or re.sub(r"\W+", "-", n1).strip("-").lower()
        for s, name in ((s1, n1), (s2, n2)):
            sld = pkg.xml(slides[s - 1])
            _el, nv = find_top_shape(sld, name)
            clash = [x for x in sld.iter(q("p:cNvPr")) if x.get("name") == "!!" + key and x is not nv]
            if clash:
                raise SystemExit(f"slide {s} already has a shape named !!{key}")
            nv.set("name", "!!" + key)
            pkg.set_xml(slides[s - 1])
        sld2 = pkg.xml(slides[s2 - 1])
        set_transition(sld2, "morph", a.duration)
        print(f"paired slide {s1} '{n1}' -> slide {s2} '{n2}' as !!{key}; slide {s2} now uses Morph")
    return 0


def cmd_kiosk(pkg, _a) -> int:
    set_presprops(pkg, use_timings=True, kiosk=True)
    no_timer = [i for i, s in enumerate(pkg.slides(), 1) if read_transition(pkg.xml(s)).get("advance_after") is None]
    if no_timer:
        print(f"WARNING: slides {no_timer} have no advance timer; a kiosk show waits on them forever")
    return 0


def cmd_audio(pkg, a) -> int:
    slides = pkg.slides()
    found = find_audio(a.audio_dir, len(slides))
    if not found:
        raise SystemExit(f"no NN.mp3 / NN.m4a / NN.wav files in {a.audio_dir}")
    missing = [n for n in range(1, len(slides) + 1) if n not in found]
    if missing and not a.allow_missing:
        raise SystemExit(f"no audio for slides {missing}; add --allow-missing to embed the rest")
    clicky = [n for n in found if summarize_timing(pkg.xml(slides[n - 1]))["click_builds"]]
    if clicky and not a.no_advance:
        raise SystemExit(f"slides {clicky} have on-click builds; an auto-advancing narrated slide cannot play "
                         "them. Rebuild them with --start after-previous, or pass --no-advance")
    for n, path in sorted(found.items()):
        part = slides[n - 1]
        sld = pkg.xml(part)
        tr = read_transition(sld)
        lead_in = max(0.0, a.start_floor - (tr.get("duration") or 0.0 if tr["effect"] else 0.0))
        embed_audio(pkg, part, sld, path, n, lead_in)
        if not a.no_advance:
            length = audio_duration(path)
            advance = lead_in + length + a.padding
            set_transition(sld, None, 0, False if a.no_click else None, advance, keep_effect=True)
            print(f"slide {n:>3}: {os.path.basename(path)} {length:.2f}s, starts {lead_in:.2f}s in, "
                  f"advances at {advance:.2f}s")
        else:
            print(f"slide {n:>3}: {os.path.basename(path)} embedded, no auto-advance")
        pkg.set_xml(part)
    if not a.no_advance:
        set_presprops(pkg, use_timings=True)
    dropped = pkg.prune()
    if dropped:
        print(f"removed {len(dropped)} part(s) no longer referenced: {dropped}")
    return 0


def readback(out: str, expect: dict | None) -> None:
    """Reopen what was written and prove the package still parses and the change landed."""
    pkg = Package(out)
    for s in pkg.slides():
        pkg.xml(s)
    if expect:
        slides = pkg.slides()
        for n, want in expect.items():
            got = read_transition(pkg.xml(slides[n - 1]))
            if got.get("effect") != want:
                raise SystemExit(f"READBACK FAILED: slide {n} reads {got.get('effect')!r}, wanted {want!r}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show"); s.add_argument("deck")
    t = sub.add_parser("transition"); t.add_argument("deck"); t.add_argument("-o", "--out", required=True)
    t.add_argument("--effect"); t.add_argument("--duration", type=float, default=0.4)
    t.add_argument("--slides", default="all"); t.add_argument("--dir")
    t.add_argument("--advance-after", type=float); t.add_argument("--no-click", action="store_true")
    t.add_argument("--remove", action="store_true")
    b = sub.add_parser("build"); b.add_argument("deck"); b.add_argument("-o", "--out", required=True)
    b.add_argument("--slide", type=int, required=True); b.add_argument("--shapes", default="")
    b.add_argument("--effect", default="fade", choices=sorted(BUILDS))
    b.add_argument("--start", default="on-click", choices=sorted(NODE_TYPE))
    b.add_argument("--duration", type=float, default=0.5); b.add_argument("--clear", action="store_true")
    b.add_argument("--replace", action="store_true")
    m = sub.add_parser("morph"); m.add_argument("deck"); m.add_argument("-o", "--out", required=True)
    m.add_argument("--pair", action="append", required=True); m.add_argument("--key")
    m.add_argument("--duration", type=float, default=1.0)
    k = sub.add_parser("kiosk"); k.add_argument("deck"); k.add_argument("-o", "--out", required=True)
    u = sub.add_parser("audio"); u.add_argument("deck"); u.add_argument("-o", "--out", required=True)
    u.add_argument("--audio-dir", required=True); u.add_argument("--start-floor", type=float, default=0.8)
    u.add_argument("--padding", type=float, default=0.5); u.add_argument("--no-advance", action="store_true")
    u.add_argument("--no-click", action="store_true"); u.add_argument("--allow-missing", action="store_true")
    a = ap.parse_args()

    pkg = Package(a.deck)
    if a.cmd == "show":
        return cmd_show(pkg, a)
    if a.cmd == "build" and not a.clear and not a.shapes:
        raise SystemExit("--shapes is required unless --clear")
    if os.path.abspath(a.out) == os.path.abspath(a.deck):
        raise SystemExit("write to a new file (-o), not over the source deck")
    rc = {"transition": cmd_transition, "build": cmd_build, "morph": cmd_morph,
          "kiosk": cmd_kiosk, "audio": cmd_audio}[a.cmd](pkg, a)
    pkg.save(a.out)
    expect = None
    if a.cmd == "transition" and not a.remove and a.effect:
        expect = {n: (None if a.effect == "none" else a.effect)
                  for n in parse_slide_list(a.slides, len(pkg.slides()))}
    readback(a.out, expect)
    print(f"wrote {a.out}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
