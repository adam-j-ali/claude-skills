#!/usr/bin/env python3
"""terrain build: site.json + src/home.tpl + the PAGES table below -> every page, in the project root.

    python3 build.py

Then publish only a built dist/, never this folder:

    python3 ~/.claude/skills/site-forge/scripts/make-dist.py .
    python3 ~/.claude/skills/site-forge/scripts/prune-dist.py dist
    ~/.claude/skills/site-forge/scripts/deploy-netlify.sh dist <site-name>   # owner's go, every time

Mirrors the reference site's information architecture: service HUB pages with NESTED
sub-service pages, plus about / gallery / areas / contact / legal. src/home.tpl is the only
source of the utility bar, nav, footer and phone action bar, and this file writes the one
<head> every page gets, so no two pages can drift.

A build, in order (the order is load-bearing):
  1. refuse: any {{placeholder}} left in site.json, a missing image, a seal line too long to fit
  2. write 19 pages + 404.html, every <img> sized from its own file, JSON-LD from the same data
     as the visible copy (FAQ answers included), the sixteen social tags, absolute chrome links
  3. sitemap.xml (lastmod from each page's own <main> hash), robots.txt, site.webmanifest
  4. fix-glued-text.py, then fix-critical-css.py --write: from build/ when vendored there,
     else from the skill (SKILL.md: copy both into build/ so a rebuild can never drop them)
  5. _headers LAST: the eight security headers, with a CSP that hashes every inline <style>
     and <script> exactly as written, so a content edit re-hashes itself. No 'unsafe-inline'.
"""
from __future__ import annotations

import base64
import datetime
import hashlib
import html
import json
import pathlib
import re
import struct
import subprocess
import sys
from urllib.parse import quote_plus

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "src"
SKILL_SCRIPTS = pathlib.Path.home() / ".claude/skills/site-forge/scripts"
WAVE_DEFAULT = "M0,54 C220,110 420,6 720,44 C1010,80 1220,18 1440,52 L1440,110 L0,110 Z"
IMAGES = ["hero.jpg", "mowing.jpg", "tree-trimming.jpg", "mulch.jpg", "edging.jpg",
          "pressure-washing.jpg", "junk-removal.jpg"]
BRAND = ["icon-192.png", "icon-512.png", "apple-touch-icon.png", "og.jpg", "favicon.svg"]
SEAL_MAX = {"top": 16, "bottom": 19, "center": 6}   # what the arcs hold at 16 units, measured


def esc(s: str) -> str:
    return html.escape(str(s), quote=False)


def attr(s: str) -> str:
    return html.escape(str(s), quote=True)


def sha(s: str) -> str:
    return "'sha256-" + base64.b64encode(hashlib.sha256(s.encode()).digest()).decode() + "'"


def h8(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()[:10]


# ------------------------------------------------------------------ facts
def load_site() -> dict:
    raw = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    left: list[str] = []

    def walk(v, path):
        if isinstance(v, dict):
            for k, x in v.items():
                if not k.startswith("_"):
                    walk(x, f"{path}.{k}" if path else k)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, f"{path}[{i}]")
        elif isinstance(v, str) and "{{" in v:
            left.append(f"{path}: {v}")
    walk(raw, "")
    if left:
        sys.exit(f"site.json still holds {len(left)} placeholder(s). Fill each from the client's own "
                 "materials, or empty it to drop that element:\n  " + "\n  ".join(left))
    s = {k: v for k, v in raw.items() if not k.startswith("_")}
    bad = []
    if not re.fullmatch(r"https://[a-z0-9.-]+", s["site"]):
        bad.append(f"site must be https://host with no path or trailing slash, got {s['site']!r}")
    if not re.fullmatch(r"\+\d{10,15}", s["phone_e164"]):
        bad.append(f"phone_e164 must look like +12025550100, got {s['phone_e164']!r}")
    if s["schema_type"] in ("", "LocalBusiness"):
        bad.append("schema_type must be the narrowest LocalBusiness SUBTYPE that fits the work")
    if not s["areas"]:
        bad.append("areas is empty: name at least the home town")
    for k, n in SEAL_MAX.items():
        if len(s["seal"][k]) > n:
            bad.append(f"seal.{k} is {len(s['seal'][k])} characters; the arc holds {n} at the 14px floor")
    for r in s.get("reviews", []):
        if not 1 <= int(r.get("stars") or 0) <= 5 and r.get("stars") is not None:
            bad.append(f"review stars must be 1 to 5 as the profile shows them: {r.get('name')}")
    if bad:
        sys.exit("site.json:\n  " + "\n  ".join(bad))
    s["year"] = str(datetime.date.today().year)
    s["city"] = f"{s['locality']}, {s['region']}"
    return s


def lookup(ctx: dict, key: str):
    v = ctx
    for part in key.split("."):
        if not isinstance(v, dict) or part not in v:
            return None
        v = v[part]
    return v


# ------------------------------------------------------------------ files
def img_size(path: pathlib.Path) -> tuple[int, int]:
    """Pixel size read from the file's own header: never a constant (audit-fontload)."""
    b = path.read_bytes()
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24])
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        c = b[12:16]
        if c == b"VP8 ":
            w, h = struct.unpack("<HH", b[26:30])
            return w & 0x3FFF, h & 0x3FFF
        if c == b"VP8L":
            bits = int.from_bytes(b[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        if c == b"VP8X":
            return int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1
    if b[:2] == b"\xff\xd8":
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF:
                i += 1
                continue
            m = b[i + 1]
            if m in (0xD8, 0x01, 0xFF) or 0xD0 <= m <= 0xD7:
                i += 2 if m != 0xFF else 1
                continue
            ln = struct.unpack(">H", b[i + 2:i + 4])[0]
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            i += 2 + ln
    sys.exit(f"can't read the pixel size of {path.relative_to(ROOT)}")


def require_files() -> None:
    missing = [f"assets/img/{n}" for n in IMAGES if not (ROOT / "assets/img" / n).exists()]
    missing += [f"assets/{n}" for n in BRAND if not (ROOT / "assets" / n).exists()]
    missing += [p for p in ("assets/fonts/fonts.css", "assets/css/site.css", "assets/js/site.js")
                if not (ROOT / p).exists()]
    if missing:
        sys.exit("missing files (assets/img/README.md says what each one is):\n  " + "\n  ".join(missing))
    og = (ROOT / "assets/og.jpg").read_bytes()[:3]
    if og[:2] != b"\xff\xd8":
        sys.exit("assets/og.jpg must be a real JPEG: several scrapers ignore WebP and PNG-named-jpg")


def icon(spec: str) -> str:
    """A Phosphor icon straight from src/icons (@phosphor-icons/core, MIT). Never hand-drawn."""
    name, _, cls = spec.partition("|")
    for weight in ("regular", "fill"):
        f = SRC / "icons" / weight / f"{name}.svg"
        if f.exists():
            break
    else:
        sys.exit(f"no Phosphor icon '{name}' in src/icons/: copy it from @phosphor-icons/core assets/")
    inner = re.search(r"<svg[^>]*>(.*)</svg>", f.read_text(), re.S).group(1)
    return (f'<svg class="i{" " + cls if cls else ""}" viewBox="0 0 256 256" fill="currentColor" '
            f'aria-hidden="true" focusable="false">{inner}</svg>')


# ------------------------------------------------------------------ template parts
TPL = (SRC / "home.tpl").read_text(encoding="utf-8")
MARK = re.compile(r"[ \t]*<!--@/?\w+-->\n?")


def part(name: str) -> str:
    m = re.search(rf"<!--@{name}-->(.*?)<!--@/{name}-->", TPL, re.S)
    if not m:
        sys.exit(f"src/home.tpl has no <!--@{name}--> ... <!--@/{name}--> part")
    return MARK.sub("", m.group(1)).strip()


PARTS = {n: part(n) for n in ("util", "nav", "main", "estimate", "foot", "actbar")}
NEEDS = re.compile(r'<(\w+)\b[^>]*?\sdata-needs="([\w.]+)"[^>]*>')
TOKEN = re.compile(r"\{\{([^{}]+)\}\}")


def close_of(text: str, tag: str, start: int) -> int:
    depth = 1
    for m in re.finditer(rf"<(/?){tag}\b[^>]*>", text[start:], re.I):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return start + m.end()
    sys.exit(f"unclosed <{tag} data-needs> in the template")


def needs(text: str, ctx: dict) -> str:
    """Drop an element whose site.json value is empty; otherwise just drop the attribute."""
    while True:
        m = NEEDS.search(text)
        if not m:
            return text
        tag, key = m.group(1), m.group(2)
        if lookup(ctx, key) in (None, "", [], {}):
            text = text[:m.start()] + text[close_of(text, tag, m.end()):]
        else:
            text = text[:m.start()] + m.group(0).replace(f' data-needs="{key}"', "") + text[m.end():]


def resolve(text: str, ctx: dict, raw: dict) -> str:
    def sub(m: re.Match) -> str:
        k = m.group(1).strip()
        if k.startswith("i:"):
            return icon(k[2:])
        if k in raw:
            return raw[k]
        v = lookup(ctx, k)
        if v is None or isinstance(v, (dict, list)):
            sys.exit(f"src/home.tpl uses {{{{{k}}}}}, which site.json doesn't define as text")
        return attr(v)
    return TOKEN.sub(sub, text)


def size_images(text: str) -> str:
    def sub(m: re.Match) -> str:
        tag = m.group(0)
        if " width=" in tag:
            return tag
        src = re.search(r'\ssrc="(/assets/[^"?#]+)', tag)
        if not src:
            return tag
        f = ROOT / src.group(1).lstrip("/")
        if not f.exists():
            sys.exit(f"<img> points at {src.group(1)}, which isn't there")
        w, h = img_size(f)
        return tag[:-1].rstrip("/ ") + f' width="{w}" height="{h}">'
    return re.sub(r"<img\b[^>]*>", sub, text)


# ------------------------------------------------------------------ drawn pieces
def seal_svg(s: dict) -> str:
    top, bottom, mid = s["seal"]["top"].upper(), s["seal"]["bottom"].upper(), s["seal"]["center"]
    size = 52 if len(mid) <= 2 else 38 if len(mid) <= 4 else 28
    label = attr(", ".join(x for x in (top.title(), bottom.title(), mid) if x))
    # top arc: letters stand OUTWARD from r=72; bottom arc: letters stand INWARD from r=86;
    # both sit inside the white ring between the core (r=58) and the edge (r=96)
    return (f'<div class="seal"><svg viewBox="0 0 200 200" role="img" aria-label="{label}">'
            '<defs><path id="seal-t" d="M100,100 m-72,0 a72,72 0 1,1 144,0"/>'
            '<path id="seal-b" d="M100,100 m-86,0 a86,86 0 1,0 172,0"/></defs>'
            '<circle class="seal-ring" cx="100" cy="100" r="96"/><circle class="seal-core" cx="100" cy="100" r="58"/>'
            f'<text class="seal-arc"><textPath href="#seal-t" startOffset="50%" text-anchor="middle">{esc(top)}</textPath></text>'
            f'<text class="seal-arc"><textPath href="#seal-b" startOffset="50%" text-anchor="middle">{esc(bottom)}</textPath></text>'
            '<circle class="seal-dot" cx="21" cy="100" r="3.4"/><circle class="seal-dot" cx="179" cy="100" r="3.4"/>'
            f'<text class="seal-mid" x="100" y="{100 + round(size * .36)}" text-anchor="middle" font-size="{size}">{esc(mid)}</text>'
            '</svg></div>')


def wave_svg(path: str) -> str:
    return ('<div class="wave"><svg viewBox="0 0 1440 110" preserveAspectRatio="none" aria-hidden="true" '
            f'focusable="false"><path d="{path}"/></svg></div>')


def reviews_html(reviews: list) -> str:
    out = []
    for r in reviews:
        n = int(r.get("stars") or 0)
        stars = (f'<p class="stars"><span class="sr">{n} out of 5 stars</span>{icon("star-fill") * n}</p>'
                 if n else "")
        meta = ", ".join(x for x in (r.get("place"), r.get("date")) if x)
        small = f" <small>{esc(meta)}</small>" if meta else ""
        out.append(f'<figure class="quote rv">{stars}<blockquote><p>{esc(r["text"])}</p></blockquote> '
                   f'<figcaption>{esc(r["name"])}{small}</figcaption></figure>')
    return "\n".join(out)


def areas_list(areas: list, chips: bool) -> str:
    pin = icon("map-pin") if chips else ""
    return "\n".join(f"<li>{pin}{esc(a)}</li>" for a in areas)


def joined(items: list) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


# ------------------------------------------------------------------ content
# Worked example copy for a lawn crew. Rewrite it from the client's own words; keep the
# structure. {city}, {area}, {locality} are filled from site.json.
PAGES = [
    dict(slug="lawn-care", parent=None, nav="Lawn Care", noun="lawn care",
         title="Lawn Care in {city}", h1="Lawn Care", img="mowing.jpg",
         desc="Weekly and every-other-week lawn care across {area}: mowing, edging, blow-down and shrub trimming, priced from a photo.",
         lede="A cut, a clean edge and every hard surface blown down before we leave. Weekly, every other week, or a one-time reset on a yard that got away from you.",
         body_h="Cutting Height Matters More Than Cutting Often",
         body=("Most thinning lawns were cut too short. Every grass type has a height it holds best, and cutting "
               "below it opens gaps that weeds fill within a couple of weeks. We set the deck to the grass you "
               "have, and we raise it through the hottest stretch of summer so the blades shade their own roots."),
         checks=[("Set the Deck to the Grass:", "The blade height changes before the first pass to suit the grass on your lot."),
                 ("Cut, Then Edge, Then Blow:", "Edging after the cut keeps the line crisp, and blowing last leaves the driveway clean when we pull off."),
                 ("Vary the Direction:", "Mowing the same line every visit trains ruts into soft ground.")],
         children=["mowing-edging", "shrub-trimming"]),
    dict(slug="mowing-edging", parent="lawn-care", nav="Mowing and Edging", noun="mowing and edging",
         title="Lawn Mowing and Edging in {city}", h1="Mowing and Edging", img="mowing.jpg",
         desc="Lawn mowing and edging across {area}: front and back, every bed line edged, clippings blown off the hard surfaces.",
         lede="Mowed, edged and blown down front and back, on a schedule that suits the lawn.",
         body_h="What a Visit Covers",
         body=("A standard residential lot, mowed front and back and edged along every driveway, walkway and bed "
               "line, with the clippings blown off the hard surfaces so they don’t wash into the storm drain. Larger "
               "lots, steep ground and a first cut on badly overgrown grass take longer, which is why a photo gets "
               "you a real number."),
         checks=[("Bag or Mulch:", "Mulching returns nitrogen to the soil and is better for the lawn. Bagging looks tidier and is the right call on a first cut."),
                 ("The One-Third Rule:", "We never take more than a third of the blade height in one pass. Taking more is what browns a lawn after a cut."),
                 ("Recurring Rates Stay Put:", "Weekly and every-other-week visits keep the agreed rate.")]),
    dict(slug="shrub-trimming", parent="lawn-care", nav="Shrub Trimming", noun="shrub trimming",
         title="Shrub and Hedge Trimming in {city}", h1="Shrub and Hedge Trimming", img="edging.jpg",
         desc="Hedge and shrub trimming across {area}: cut back off walls, windows and walkways, with the clippings hauled away.",
         lede="Hedges and shrubs cut back off the walls, windows and walkways, with the clippings hauled away.",
         body_h="Why Growth Against a Wall Is a Moisture Problem",
         body=("Anything pressed against a wall traps humidity where it can’t dry, which means mildew on the siding "
               "and a bridge for insects into the house. A hand’s width of clearance solves it. The other half of "
               "the job is shape: a hedge cut slightly wider at the base than the top lets light reach the bottom, "
               "and that’s what stops it going bare at knee height."),
         checks=[("Structure First:", "Anything dead or crossing comes out before we shape the outside."),
                 ("Wider at the Base:", "Light reaches the lower growth and the hedge stays full instead of going leggy."),
                 ("Clippings Leave With Us:", "Hedge clippings are bulky, so they go on the trailer instead of sitting at the curb.")]),

    dict(slug="tree-care", parent=None, nav="Tree Care", noun="tree work",
         title="Tree Care in {city}", h1="Tree Care", img="tree-trimming.jpg",
         desc="Tree trimming, palm work and storm cleanup across {area}, with the debris hauled away the same visit.",
         lede="Limbs off the roofline, palms tidied, storm damage cleared. The debris leaves with us instead of sitting at the curb for a week.",
         body_h="The Haul-Off Is the Part Quotes Leave Vague",
         body=("Trimming a tree takes an hour. Getting the pile off the property is what eats the day, and it’s the "
               "line most quotes leave vague. An afternoon storm can drop more limb weight in twenty minutes than a "
               "scheduled trim produces, and palm fronds are bulky out of all proportion to what they weigh. "
               "Everything we quote includes taking it away."),
         checks=[("Access Before Height:", "Whether the trailer can get close moves the price more than the size of the tree."),
                 ("Cut to the Collar:", "Flush cuts and stubs both invite rot. The cut goes just outside the branch collar so it seals."),
                 ("Cleared as We Go:", "We load the pile through the job instead of leaving it to the end.")],
         children=["tree-trimming", "palm-trimming", "storm-cleanup"]),
    dict(slug="tree-trimming", parent="tree-care", nav="Tree Trimming", noun="tree trimming",
         title="Tree Trimming in {city}", h1="Tree Trimming", img="tree-trimming.jpg",
         desc="Tree trimming and limb removal across {area}: limbs cut back off roofs, driveways and fences, debris hauled away.",
         lede="Limbs cut back off roofs, driveways and fences, with everything loaded and gone before we leave.",
         body_h="What Moves the Price on a Tree",
         body=("Three things, in order: how close the trailer can park, what’s sitting underneath the limbs, and how "
               "much material comes down. Height matters far less than people expect. A modest tree over a pool cage "
               "costs more than a taller one over open lawn, because every cut has to be roped and lowered instead of dropped."),
         checks=[("Send the Whole Tree:", "A photo showing the tree and its surroundings prices far better than a close-up of the branch."),
                 ("Roof Clearance:", "Limbs touching a roof scrape the shingles every time the wind blows, so they’re worth cutting back before they cost you a repair."),
                 ("Haul-Off Included:", "It’s in the quoted price, never billed separately afterward.")]),
    dict(slug="palm-trimming", parent="tree-care", nav="Palm Trimming", noun="palm trimming",
         title="Palm Trimming in {city}", h1="Palm Trimming", img="tree-trimming.jpg",
         desc="Palm frond and seed pod removal across {area}, timed so the palm isn’t weakened going into storm season.",
         lede="Browned fronds and seed pods down and hauled off, timed so the palm isn’t weakened going into storm season.",
         body_h="A Good Palm Trim Takes Less Than You’d Think",
         body=("The instinct is to strip a palm back to a narrow tuft, and it’s the wrong instinct. Green fronds still "
               "above horizontal are feeding the tree, and taking them off weakens it exactly when it needs its reserves "
               "to hold up in a storm. What comes off is the browned and hanging material and the seed pods, which are "
               "the parts that actually fall and make a mess."),
         checks=[("Timing:", "Once the fronds brown off, and before storm season is properly underway."),
                 ("Seed Pods:", "They’re the messiest part of a palm, and the part that drops onto paving and pool decks."),
                 ("Everything Leaves:", "Fronds are bulky and awkward, so they go on the trailer.")]),
    dict(slug="storm-cleanup", parent="tree-care", nav="Storm Cleanup", noun="storm cleanup",
         title="Storm Debris Cleanup in {city}", h1="Storm Cleanup", img="junk-removal.jpg",
         desc="Storm debris clearing across {area}: downed limbs and split trees loaded by hand and hauled away.",
         lede="Downed limbs, split trees and the debris field a storm leaves behind, cleared and taken away.",
         body_h="Why Dumpsters Run Out Exactly When You Need One",
         body=("After a storm, every rental yard books out at once and curbside collection backs up for weeks. A crew "
               "that turns up, loads by hand and leaves with the pile the same visit isn’t waiting in that line. It "
               "also gets the hazard off your property before the next round of weather arrives."),
         checks=[("Hazards First:", "Anything leaning on a structure or a line gets assessed before anything moves."),
                 ("Loaded by Hand:", "Nothing needs dragging to the curb first, including from the backyard."),
                 ("Swept Before We Go:", "We clear the area down instead of leaving a debris outline.")]),

    dict(slug="cleanups", parent=None, nav="Cleanups", noun="a cleanup",
         title="Cleanups and Junk Removal in {city}", h1="Cleanups and Haul-Off", img="junk-removal.jpg",
         desc="Yard waste, junk removal and pressure washing across {area}, loaded by hand and gone the same visit.",
         lede="Yard waste, old furniture and the pile in the side yard that’s been there since you moved in. Loaded by hand and gone the same visit.",
         body_h="Easier Than a Dumpster for Almost Everything",
         body=("A dumpster means a permit conversation if it goes on the street, a week of it taking up the driveway, "
               "and you doing all the loading. For anything short of a full renovation, a crew that arrives, loads and "
               "leaves with the pile the same day is quicker and simpler. You point at what goes and we lift it."),
         checks=[("Priced by Volume:", "How much space it takes on the trailer, never by weight or by the hour."),
                 ("No Curbside Staging:", "We carry it out from wherever it sits, garage or backyard included."),
                 ("Swept After:", "There’s no outline left where the pile was.")],
         children=["junk-removal", "pressure-washing"]),
    dict(slug="junk-removal", parent="cleanups", nav="Junk Removal", noun="junk removal",
         title="Junk Removal in {city}", h1="Junk Removal", img="junk-removal.jpg",
         desc="Furniture, appliance and yard waste removal across {area}, carried out and hauled off in one visit.",
         lede="Furniture, appliances, garage clear-outs and yard waste, carried out and hauled off in one visit.",
         body_h="What We Take and What We Leave",
         body=("Household items, furniture, appliances, yard waste, storm debris, fence and deck material and general "
               "clear-out contents all go on the trailer. Paint, chemicals and other hazardous material need a proper "
               "disposal facility, so we leave those. If you’re unsure, send a photo and you’ll get a straight answer."),
         checks=[("Garage and Shed Clear-Outs:", "The most common call, and usually a single visit."),
                 ("Appliances Included:", "Fridges, washers and the like are normal jobs."),
                 ("Same Visit as the Yard:", "Pairing it with a cut is the simplest way to do it, since it’s one trip.")]),
    dict(slug="pressure-washing", parent="cleanups", nav="Pressure Washing", noun="pressure washing",
         title="Pressure Washing in {city}", h1="Pressure Washing", img="pressure-washing.jpg",
         desc="Driveway, walkway, patio and pool deck pressure washing across {area}, with the pressure matched to the surface.",
         lede="Driveways, walkways, patios and pool decks brought back to the color they really are underneath.",
         body_h="Concrete Goes Green Before It Goes Gray",
         body=("That dark film on a shaded driveway is usually living growth. Algae and mildew thrive on shade, "
               "humidity and regular rain, and they root into the pores of the concrete. That’s why sweeping and "
               "hosing does nothing, and why it comes back fastest on the side of the house where the surface never fully dries."),
         checks=[("Pressure Matched to Surface:", "Concrete takes real pressure. Pavers, paint and older stucco don’t, and forcing it causes damage that can’t be undone."),
                 ("Overlapping Passes:", "They avoid the striped look that gives away a rushed job."),
                 ("Run-Off Rinsed:", "We rinse the surrounding areas so dirty water doesn’t dry back onto clean surfaces.")]),

    dict(slug="mulch-and-beds", parent=None, nav="Mulch and Beds", noun="mulch and bed work",
         title="Mulch and Flower Bed Care in {city}", h1="Mulch and Flower Beds", img="mulch.jpg",
         desc="Bed edging, weeding and fresh mulch across {area}: the cheapest change that makes a front yard look maintained.",
         lede="Beds cut back to a clean edge, weeded and topped with fresh mulch. For the money, the biggest visual change you can make to a front yard.",
         body_h="Mulch Depth Is the Whole Job",
         body=("Laid too thin it does nothing, and piled too thick it does harm. Two to three inches holds weeds back "
               "and keeps moisture in the soil. Past four inches it starts shedding water instead of absorbing it, "
               "and piled against trunks it holds damp on the bark and invites rot."),
         checks=[("Cut the Edge First:", "A defined edge is what reads as maintained from the curb."),
                 ("Weed, Then Mulch:", "Mulching over live weeds buys a few weeks before they push through."),
                 ("Off the Trunks:", "Pulled back from trunks and stems instead of piled into a volcano.")]),
]
BY_SLUG = {p["slug"]: p for p in PAGES}
GALLERY = [("mowing.jpg", "A lawn mowed and edged"), ("tree-trimming.jpg", "Limbs trimmed back from a roof"),
           ("mulch.jpg", "A bed edged and mulched"), ("edging.jpg", "A clean bed edge along a walkway"),
           ("pressure-washing.jpg", "A driveway washed back to bare concrete"),
           ("junk-removal.jpg", "Yard waste loaded onto the trailer")]


def url_of(p: dict) -> str:
    return f"/{p['parent']}/{p['slug']}/" if p["parent"] else f"/{p['slug']}/"


# ------------------------------------------------------------------ assembly
class Site:
    def __init__(self) -> None:
        require_files()
        self.s = s = load_site()
        self.SITE = s["site"]
        skin = json.loads((ROOT / "skin.json").read_text()) if (ROOT / "skin.json").exists() else {}
        css = (ROOT / "assets/css/site.css").read_bytes()
        js = (ROOT / "assets/js/site.js").read_bytes()
        fonts = (ROOT / "assets/fonts/fonts.css").read_bytes()
        self.v = {"css": h8(css), "js": h8(js), "fonts": h8(fonts)}
        prim = re.search(r"--primary:(#[0-9A-Fa-f]{6})", css.decode())
        self.theme = prim.group(1) if prim else "#000000"
        self.preload = self.font_preloads(css.decode(), fonts.decode())
        og = ROOT / "assets/og.jpg"
        self.og_w, self.og_h = img_size(og)
        self.og_v = h8(og.read_bytes())
        self.biz_id = f"{self.SITE}/#business"
        self.raw = {"wave": wave_svg(skin.get("wave_path", WAVE_DEFAULT)), "seal": seal_svg(s),
                    "reviews_html": reviews_html(s.get("reviews", [])),
                    "areas_html": areas_list(s["areas"], True), "areas_foot": areas_list(s["areas"], False)}
        self.fmt = {"city": s["city"], "area": s["area_name"], "locality": s["locality"]}
        self.written: list[pathlib.Path] = []
        self.sitemap: list[tuple[str, pathlib.Path]] = []

    @staticmethod
    def font_preloads(css: str, fonts: str) -> list[str]:
        """The latin file the first screen renders in: the display face nearest the h1's 800
        (a static family ships one file per weight; a variable one, one file for all) and the
        body face at 400. Preloading any other weight downloads a file the hero never uses."""
        out = []
        for key, want in (("display", 800), ("body", 400)):
            fam = re.search(rf"--{key}:'([^']+)'", css).group(1)
            best = None
            for block in re.findall(r"/\*\s*latin\s*\*/\s*@font-face\{([^}]*)\}", fonts):
                if f"font-family:'{fam}'" not in block or "font-style:normal" not in block:
                    continue
                w = [int(x) for x in re.search(r"font-weight:([\d ]+);", block).group(1).split()]
                gap = 0 if len(w) == 2 and w[0] <= want <= w[1] else min(abs(x - want) for x in w)
                url = re.search(r"url\(([^)]+)\)", block).group(1)
                if best is None or gap < best[0] or (gap == best[0] and max(w) > best[1]):
                    best = (gap, max(w), url)
            if best and best[2] not in out:
                out.append(best[2])
        return [f"/assets/fonts/{f}" for f in out]

    # -------------------------------------------------- head
    def head(self, *, path: str, title: str, desc: str, kind: str = "article", noindex: bool = False,
             ld: list | None = None, home: bool = False) -> str:
        s, url = self.s, self.SITE + path
        full = title if home else f"{title} | {s['short_name']}"
        card = f"{self.SITE}/assets/og.jpg?v={self.og_v}"
        robots = "noindex, follow" if noindex else "index, follow, max-image-preview:large"
        canon = "" if path == "/404.html" else f'<link rel="canonical" href="{attr(url)}">\n'
        pre = "".join(f'<link rel="preload" href="{f}" as="font" type="font/woff2" crossorigin>\n' for f in self.preload)
        cur = ""
        if home:
            cur = ("<script>(function(d){try{if(sessionStorage.getItem('terrain-cur')||"
                   "matchMedia('(prefers-reduced-motion: reduce)').matches)d.classList.add('no-cur')}"
                   "catch(e){d.classList.add('no-cur')}})(document.documentElement)</script>\n")
        jsonld = ""
        if ld:
            data = json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False,
                              separators=(",", ":")).replace("</", "<\\/")
            jsonld = f'<script type="application/ld+json">{data}</script>\n'
        if len(full) > 62:
            print(f"  note: title {len(full)} chars, truncates in search results: {full}")
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(full)}</title>
<meta name="description" content="{attr(desc)}">
{canon}<meta name="robots" content="{robots}">
<meta name="theme-color" content="{self.theme}">
<meta name="format-detection" content="telephone=no">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="{attr(s['name'])}">
<meta property="og:locale" content="en_US">
<meta property="og:url" content="{attr(url)}">
<meta property="og:title" content="{attr(full)}">
<meta property="og:description" content="{attr(desc)}">
<meta property="og:image" content="{card}">
<meta property="og:image:width" content="{self.og_w}">
<meta property="og:image:height" content="{self.og_h}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:alt" content="{attr(s['og_alt'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{attr(full)}">
<meta name="twitter:description" content="{attr(desc)}">
<meta name="twitter:image" content="{card}">
<meta name="twitter:image:alt" content="{attr(s['og_alt'])}">
{pre}<link rel="stylesheet" href="/assets/fonts/fonts.css?v={self.v['fonts']}">
<link rel="stylesheet" href="/assets/css/site.css?v={self.v['css']}">
{cur}{jsonld}</head>"""

    # -------------------------------------------------- structured data
    def business(self, full: bool) -> dict:
        s = self.s
        node = {"@type": s["schema_type"], "@id": self.biz_id, "name": s["name"], "url": self.SITE + "/",
                "telephone": s["phone_e164"]}
        if not full:
            return node
        node.update({
            "image": f"{self.SITE}/assets/og.jpg",
            "logo": {"@type": "ImageObject", "url": f"{self.SITE}/assets/icon-512.png", "width": 512, "height": 512},
            "address": {"@type": "PostalAddress", "addressLocality": s["locality"], "addressRegion": s["region"],
                        "addressCountry": s["country"]},
            "areaServed": [{"@type": "City", "name": a} for a in s["areas"]],
        })
        if s.get("hours"):
            node["openingHoursSpecification"] = [
                {"@type": "OpeningHoursSpecification", "dayOfWeek": h["days"], "opens": h["opens"], "closes": h["closes"]}
                for h in s["hours"]]
        if s.get("email"):
            node["email"] = s["email"]
        if s.get("same_as"):
            node["sameAs"] = s["same_as"]
        return node

    def crumbs_ld(self, trail: list[tuple[str, str]]) -> dict:
        return {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": html.unescape(n), "item": self.SITE + u}
            for i, (n, u) in enumerate(trail)]}

    # -------------------------------------------------- shell
    def chrome(self, part_name: str, path: str) -> str:
        t = PARTS[part_name]
        if part_name == "nav":
            t = t.replace(f'<a href="{path}">', f'<a href="{path}" aria-current="page">')
        return t

    def write(self, rel: str, head: str, body: str, *, path: str, home: bool = False,
              in_sitemap: bool = True) -> None:
        curtain = ""
        if home:
            curtain = ('<div class="curtain" aria-hidden="true"><div class="cur-in">'
                       '<img src="/assets/icon-192.png" alt="">'
                       f'<span class="cur-word">{{{{name}}}}</span><span class="cur-bar"><span></span></span></div></div>\n'
                       '<noscript><style>.curtain{display:none}</style></noscript>\n')
        doc = (head + "\n<body>\n" + curtain + '<a class="skip" href="#main">Skip to content</a>\n'
               + self.chrome("util", path) + "\n" + self.chrome("nav", path) + '\n<main id="main">\n'
               + body.strip() + "\n</main>\n" + PARTS["foot"] + "\n" + PARTS["actbar"] + "\n"
               + f'<script src="/assets/js/site.js?v={self.v["js"]}" defer></script>\n</body>\n</html>\n')
        doc = resolve(needs(doc, self.s), self.s, self.raw)
        doc = size_images(MARK.sub("", doc))
        left = TOKEN.findall(doc) + re.findall(r"<!--@", doc)
        if left:
            sys.exit(f"{rel}: unresolved template text {left[:3]}")
        out = ROOT / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(doc, encoding="utf-8")
        self.written.append(out)
        if in_sitemap:
            self.sitemap.append((path, out))

    # -------------------------------------------------- inner-page pieces
    def phero(self, trail: list[tuple[str, str]], h1: str, lede: str, img: str, buttons: bool) -> str:
        items = []
        for i, (name, u) in enumerate(trail):
            last = i == len(trail) - 1
            items.append(f'<li aria-current="page">{esc(name)}</li>' if last else f'<li><a href="{u}">{esc(name)}</a></li>')
        btns = ""
        if buttons:
            btns = ('\n    <div class="hero-btns">\n      <a class="btn btn-accent" href="/contact/">Get a Free Estimate</a>\n'
                    '      <a class="btn btn-ghost" href="tel:{{phone_e164}}">{{i:phone}} {{phone}}</a>\n    </div>')
        return f"""<header class="phero">
  <div class="hero-bg"><img src="/assets/img/{img}" alt="" fetchpriority="high"></div>
  <div class="wrap">
    <nav class="crumb" aria-label="Breadcrumb"><ol>
      {chr(10).join("      " + x for x in items).strip()}
    </ol></nav>
    <h1>{esc(h1)}</h1>
    <p class="lede">{esc(lede)}</p>{btns}
  </div>
  {{{{wave}}}}
</header>"""

    def related(self, p: dict) -> str:
        if p.get("children"):
            items, head = [BY_SLUG[c] for c in p["children"]], "Explore " + p["nav"]
        else:
            items = [q for q in PAGES if q["slug"] != p["slug"] and not q["parent"]][:3]
            head = "Other Services"
        cards = "\n".join(
            f'<a class="card rv" href="{url_of(q)}"><img src="/assets/img/{q["img"]}" alt="{attr(q["h1"])}" loading="lazy">'
            f'<div class="card-t"><h3>{q["nav"]}</h3> <span class="arrow">{{{{i:arrow-right}}}}</span></div></a>'
            for q in items)
        return (f'<section class="band tint">\n  <div class="wrap">\n    <div class="center rv"><p class="eyebrow c">Keep Looking</p> '
                f'<h2>{head}</h2></div>\n    <div class="cards">\n{cards}\n    </div>\n  </div>\n</section>')

    CTA = """<section class="band formband">
  <div class="wrap center rv">
    <p class="eyebrow c">Free Estimate</p>
    <h2>Send a Photo, Get a Number Back</h2>
    <p class="lead">A picture and a street name is enough, and the price usually comes back the same day.</p>
    <div class="cta-row">
      <a class="btn btn-light" href="/contact/">Get a Free Estimate</a>
      <a class="btn btn-ghost" href="sms:{{phone_e164}}" data-needs="texts_ok">Text a Photo</a>
      <a class="btn btn-ghost" href="tel:{{phone_e164}}">{{i:phone}} {{phone}}</a>
    </div>
  </div>
</section>"""

    def faqs(self, p: dict) -> list[tuple[str, str]]:
        s = self.s
        return [
            (f"How is {p['noun']} priced?",
             f"From a photo. Text one to {s['phone']} and a real number comes back, usually the same day."),
            ("Do I need to be home?",
             "No. Send a photo, agree on the price in the same thread and leave the side gate unlatched."),
            ("Which areas do you cover?",
             f"{joined(s['areas'])}. If you’re near the edge of that list, it’s still worth asking."),
            ("How do I pay?", s["payment"]),
        ]

    # -------------------------------------------------- pages
    def service_page(self, p: dict) -> None:
        path = url_of(p)
        trail = [("Home", "/")]
        if p["parent"]:
            par = BY_SLUG[p["parent"]]
            trail.append((par["nav"], url_of(par)))
        trail.append((p["nav"], path))
        checks = "\n".join(f'        <li>{{{{i:check-circle}}}}<span><b>{esc(t)}</b> {esc(d)}</span></li>'
                           for t, d in p["checks"])
        qa = self.faqs(p)
        faq_html = "\n".join(f'      <details{" open" if i == 0 else ""}><summary>{esc(q)}</summary> <p>{esc(a)}</p></details>'
                             for i, (q, a) in enumerate(qa))
        desc = p["desc"].format(**self.fmt)
        body = f"""{self.phero(trail, p['h1'], p['lede'], p['img'], True)}

<section class="band">
  <div class="wrap split">
    <div class="media rv"><div class="m-arch"><img src="/assets/img/{p['img']}" alt="{attr(p['h1'])}" loading="lazy"></div></div>
    <div class="rv">
      <h2>{esc(p['body_h'])}</h2>
      <p class="muted">{esc(p['body'])}</p>
      <ul class="checks">
{checks}
      </ul>
      <a class="btn btn-accent" href="/contact/">Book a Free Site Visit</a>
    </div>
  </div>
</section>

<section class="band tint">
  <div class="wrap">
    <div class="center rv"><p class="eyebrow c">Questions</p> <h2>Straight Answers</h2></div>
    <div class="faqs">
{faq_html}
    </div>
  </div>
</section>

{self.related(p)}

{self.CTA}"""
        ld = [
            {"@type": "Service", "name": p["nav"], "serviceType": p["nav"], "url": self.SITE + path,
             "description": desc, "provider": self.business(False),
             "areaServed": [{"@type": "City", "name": a} for a in self.s["areas"]]},
            self.crumbs_ld(trail),
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]},
        ]
        title = p["title"].format(**self.fmt)
        self.write(path.strip("/") + "/index.html", self.head(path=path, title=title, desc=desc, ld=ld), body, path=path)

    def simple_page(self, slug: str, title: str, desc: str, h1: str, lede: str, img: str, inner: str, *,
                    noindex: bool = False) -> None:
        path = f"/{slug}/"
        trail = [("Home", "/"), (h1, path)]
        ld = None if noindex else [
            {"@type": "WebPage", "name": html.unescape(title), "url": self.SITE + path, "description": desc,
             "isPartOf": {"@id": f"{self.SITE}/#website"}},
            self.crumbs_ld(trail)]
        body = self.phero(trail, h1, lede, img, False) + "\n" + inner
        self.write(f"{slug}/index.html", self.head(path=path, title=title, desc=desc, noindex=noindex, ld=ld),
                   body, path=path, in_sitemap=not noindex)

    def home(self) -> None:
        s = self.s
        title = f"{s['name']}: {s['tagline']} in {s['city']}"
        desc = (f"Lawn care, tree trimming, mulch and cleanups across {s['area_name']}. "
                "Text a photo of the yard and get the price back before anyone shows up.")
        ld = [self.business(True),
              {"@type": "WebSite", "@id": f"{self.SITE}/#website", "name": s["name"], "url": self.SITE + "/",
               "publisher": {"@id": self.biz_id}}]
        self.write("index.html", self.head(path="/", title=title, desc=desc, kind="website", ld=ld, home=True),
                   PARTS["main"], path="/", home=True)

    def about(self) -> None:
        s = self.s
        inner = f"""<section class="band"><div class="wrap split">
  <div class="media rv"><div class="m-circle"><img src="/assets/img/edging.jpg" alt="A bed edge cut clean along a walkway" loading="lazy"></div></div>
  <div class="rv">
    <h2>A Small Crew That Handles the Whole Property</h2>
    <p class="muted">{esc(s['name'])} is a local crew based in {esc(s['locality'])} and working across {esc(s['area_name'])}. Lawn care comes first, with tree trimming, mulch, pressure washing and haul-off on the same visit, so one crew handles a property instead of four trades.</p>
    <p class="muted">We price from a photo, so you know the number before anyone visits.</p>
    <a class="btn btn-accent" href="/contact/">Get a Free Estimate</a>
  </div>
</div></section>
<section class="band tint"><div class="wrap">
  <div class="center rv"><p class="eyebrow c">Straight Talk</p> <h2>What We Won’t Claim</h2></div>
  <div class="feats">
    <div class="feat rv"><h3>No Invented Credentials</h3> <p>Nothing here claims a license, a certification or an insurance status that hasn’t been confirmed in writing.</p></div>
    <div class="feat rv" data-needs="reviews"><h3>Reviews Word for Word</h3> <p>Every review we show is copied exactly as written on {esc(s['reviews_source'])}, good and bad alike.</p></div>
    <div class="feat rv"><h3>Prices Agreed in Writing</h3> <p>The number in the text thread is the number on the invoice.</p></div>
  </div>
</div></section>"""
        self.simple_page("about", f"About {s['name']}", f"{s['name']}: a local crew working across {s['area_name']}, "
                         "handling lawn care, trees, beds and haul-off on one visit.",
                         f"About {s['short_name']}", "One crew for the whole property, with the price agreed up front.",
                         "mowing.jpg", inner)

    def gallery(self) -> None:
        s = self.s
        cells = "\n".join(f'    <figure class="rv"><img src="/assets/img/{f}" alt="{attr(a)}" loading="lazy"></figure>'
                          for f, a in GALLERY)
        inner = f"""<section class="band"><div class="wrap">
  <div class="center rv"><p class="eyebrow c">Gallery</p> <h2>The Kind of Work We Do</h2>
  <p class="muted intro">Lawn care, tree work, beds and haul-off across {esc(s['area_name'])}.</p></div>
  <div class="gallery">
{cells}
  </div>
</div></section>"""
        self.simple_page("gallery", "Gallery", f"Photos of lawn care, tree work, beds and cleanups across {s['area_name']}.",
                         "Gallery", f"Lawn care, tree work, beds and haul-off across {s['area_name']}.",
                         "mulch.jpg", inner)

    def areas(self) -> None:
        s = self.s
        q = quote_plus(s["map_query"])
        inner = f"""<section class="band"><div class="wrap center rv">
  <p class="eyebrow c">Where We Work</p>
  <h2>Across {esc(s['area_name'])}</h2>
  <p class="muted intro">Based in {esc(s['locality'])} and out across {esc(s['area_name'])} every week. If you’re near the edge of this list, it’s still worth asking.</p>
  <ul class="chips">{{{{areas_html}}}}</ul>
  <div class="map"><iframe title="Map of {attr(s['map_query'])}" src="https://www.google.com/maps?q={q}&amp;output=embed&amp;z={int(s.get('map_zoom', 9))}" width="1180" height="664" loading="lazy" scrolling="no" referrerpolicy="no-referrer-when-downgrade"></iframe></div>
</div></section>"""
        self.simple_page("service-areas", f"Service Areas in {s['area_name']}",
                         f"Lawn care and yard work across {joined(s['areas'])}.", "Service Areas",
                         f"Covering {s['area_name']} from {s['locality']}.", "hero.jpg", inner)

    def contact(self) -> None:
        s = self.s
        self.simple_page("contact", "Contact Us", f"Get a free yard estimate in {s['area_name']}. Text a photo of the yard "
                         "or send the form, and a real number comes back.", "Contact Us",
                         "A photo and a street name is enough to get a real number back.", "hero.jpg", PARTS["estimate"])

    def thanks(self) -> None:
        inner = """<section class="band"><div class="wrap center narrow rv">
  <h2>Thanks, That Came Through</h2>
  <p class="muted">Your details are in, and you’ll normally get a number back the same day. If it’s urgent, calling or texting <a href="tel:{{phone_e164}}">{{phone}}</a> is the fastest route.</p>
  <a class="btn btn-accent" href="/">Back to the Homepage</a>
</div></section>"""
        self.simple_page("thanks", "Thank You", "Your estimate request is in, and a real number usually comes back the same day by text or phone.", "Thank You",
                         "Your request is in and a number is on the way.", "mowing.jpg", inner, noindex=True)

    def legal(self) -> None:
        s = self.s
        privacy = f"""<section class="band"><div class="wrap prose rv">
  <h2>Privacy Policy</h2>
  <p>{esc(s['name'])} collects only what you send through the estimate form: your name, phone number, street or neighborhood, a description of the job and any photo you attach. It reaches our inbox through Netlify’s form service so we can reply to you, and we don’t sell or share it.</p>
  <p>This site loads no advertising trackers and sets no cookies of its own. The service-area map is embedded from Google Maps, which applies Google’s own privacy policy when you use it.</p>
  <p>To have your details deleted, call or text <a href="tel:{{{{phone_e164}}}}">{esc(s['phone'])}</a>.</p>
</div></section>"""
        terms = f"""<section class="band"><div class="wrap prose rv">
  <h2>Terms and Conditions</h2>
  <p>Prices and service details on this site are a starting point. The price we agree with you in writing is the one that applies to your job.</p>
  <p>Photos show the kind of work we do. To ask about anything here, call or text <a href="tel:{{{{phone_e164}}}}">{esc(s['phone'])}</a>.</p>
  <p data-needs="disclaimer">{{{{disclaimer}}}}</p>
</div></section>"""
        self.simple_page("privacy-policy", "Privacy Policy", f"What {s['name']} collects through this site, why, and how to have it deleted.",
                         "Privacy Policy", "The short version, in plain language.", "hero.jpg", privacy)
        self.simple_page("terms", "Terms and Conditions", f"The terms that apply to quotes and work from {s['name']}, in plain language.",
                         "Terms and Conditions", "The short version, in plain language.", "hero.jpg", terms)

    def not_found(self) -> None:
        links = "\n".join(f'<li><a class="btn btn-line" href="{u}">{n}</a></li>' for n, u in (
            ("Home", "/"), ("Lawn Care", "/lawn-care/"), ("Tree Care", "/tree-care/"), ("Contact", "/contact/")))
        body = (self.phero([("Home", "/"), ("Page Not Found", "/404.html")], "Page Not Found",
                           "That address doesn’t lead anywhere here.", "hero.jpg", False)
                + f'\n<section class="band"><div class="wrap center rv"><h2>Try One of These</h2>\n'
                  f'<ul class="links404">\n{links}\n</ul></div></section>')
        self.write("404.html", self.head(path="/404.html", title="Page Not Found",
                                         desc="That page doesn't exist. The main services and the estimate form are one click away.",
                                         noindex=True), body, path="/404.html", in_sitemap=False)

    # -------------------------------------------------- site files
    def sitemap_files(self) -> None:
        store = ROOT / "build/lastmod.json"
        known = json.loads(store.read_text()) if store.exists() else {}
        today = datetime.date.today().isoformat()
        lines = []
        for path, f in self.sitemap:
            main = re.search(r"<main\b.*?</main>", f.read_text(), re.S).group(0)
            digest = h8(main.encode())
            if known.get(path, {}).get("hash") != digest:
                known[path] = {"hash": digest, "date": today}
            lines.append(f"  <url><loc>{self.SITE}{path}</loc><lastmod>{known[path]['date']}</lastmod></url>")
        store.parent.mkdir(exist_ok=True)
        store.write_text(json.dumps(known, indent=1, sort_keys=True))
        (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                          + "\n".join(lines) + "\n</urlset>\n", encoding="utf-8")
        (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {self.SITE}/sitemap.xml\n")
        s = self.s
        (ROOT / "site.webmanifest").write_text(json.dumps({
            "name": s["name"], "short_name": s["short_name"], "start_url": "/", "display": "browser",
            "background_color": "#ffffff", "theme_color": self.theme,
            "icons": [{"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png"},
                      {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=1))

    def headers(self) -> None:
        styles, scripts = set(), set()
        for f in self.written:
            t = f.read_text()
            styles |= {sha(x) for x in re.findall(r"<style[^>]*>(.*?)</style>", t, re.S)}
            scripts |= {sha(x) for x in re.findall(r"<script>(.*?)</script>", t, re.S)}
        csp = ("default-src 'self'; script-src 'self' " + " ".join(sorted(scripts)) + "; style-src 'self' "
               + " ".join(sorted(styles)) + "; img-src 'self' data:; font-src 'self'; connect-src 'self'; "
               "frame-src https://www.google.com https://maps.google.com; form-action 'self'; frame-ancestors 'none'; "
               "base-uri 'self'; object-src 'none'; manifest-src 'self'; upgrade-insecure-requests")
        (ROOT / "_headers").write_text(f"""/*
  X-Frame-Options: DENY
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: geolocation=(), microphone=(), camera=(), payment=(), usb=(), interest-cohort=()
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  Cross-Origin-Opener-Policy: same-origin
  Cross-Origin-Resource-Policy: same-origin
  Content-Security-Policy: {csp}

/thanks/
  X-Robots-Tag: noindex, nofollow
/404.html
  X-Robots-Tag: noindex, nofollow
/site.webmanifest
  Content-Type: application/manifest+json
/assets/fonts/*
  Cache-Control: public, max-age=31536000, immutable
/assets/css/*
  Cache-Control: public, max-age=31536000, immutable
/assets/js/*
  Cache-Control: public, max-age=31536000, immutable
/assets/img/*
  Cache-Control: public, max-age=604800
""")

    @staticmethod
    def tool(name: str) -> pathlib.Path:
        for d in (ROOT / "build", SKILL_SCRIPTS):
            if (d / name).exists():
                return d / name
        sys.exit(f"{name} is in neither build/ nor {SKILL_SCRIPTS}")

    def run(self) -> None:
        self.home()
        for p in PAGES:
            self.service_page(p)
        self.about()
        self.gallery()
        self.areas()
        self.contact()
        self.thanks()
        self.legal()
        self.not_found()
        self.sitemap_files()
        for args in (["fix-glued-text.py", str(ROOT)], ["fix-critical-css.py", str(ROOT), "--write"]):
            r = subprocess.run([sys.executable, str(self.tool(args[0]))] + args[1:], capture_output=True, text=True)
            if r.returncode:
                sys.exit(f"{args[0]} failed:\n{r.stdout}{r.stderr}")
            print(f"  {args[0]}: {(r.stdout.strip().splitlines() or ['ok'])[-1]}")
        self.headers()
        print(f"built {len(self.written)} pages ({len(self.sitemap)} in sitemap.xml) for {self.SITE}")
        print("next: make-dist.py . && prune-dist.py dist, then the gates on dist/ (README.md)")


if __name__ == "__main__":
    Site().run()
