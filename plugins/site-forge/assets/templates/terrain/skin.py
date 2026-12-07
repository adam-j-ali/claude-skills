#!/usr/bin/env python3
"""Re-skin terrain so it never ships twice looking the same.

The template locks the COMPOSITION (photo headers, wave dividers, rotating photo masks,
layered cards, utility bar + dropdown nav, no text-only bands). This varies the SKIN:
palette, type pairing and the divider curve.

    python3 skin.py --list
    python3 skin.py --slug a lawn-care client-lawn        # registry-backed: no two fleet sites share a skin
    python3 skin.py --skin slate-clay --font slab --wave 2
    python3 skin.py --slug a lawn-care client-lawn --no-fonts   # palette and wave only, no network

Then run build.py.

What it writes:
  assets/css/site.css   the skin tokens in the first :root block, nothing else
  skin.json             {skin, font, wave, wave_path}, which build.py reads for the divider
  assets/fonts/         ONLY when the pairing changes: the woff2 files and fonts.css, fetched
                        with the fleet's own ~/money/_tools/selfhost-fonts.py functions (latin and
                        latin-ext from Google Fonts, every family SIL OFL 1.1) plus metric-matched
                        '<Family> Fallback' faces measured from the files, so the swap can't re-wrap
                        the page. The template ships `condensed` already self-hosted.

The registry is FLEET-WIDE (~/money/_tools/terrain-skins.json, or $TERRAIN_SKIN_REGISTRY).
It used to live in the project folder, where every copied site got its own empty registry and
the "two sites can't share a skin" promise checked nothing.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
CSS = ROOT / "assets/css/site.css"
FONTS_DIR = ROOT / "assets/fonts"
SELFHOST = pathlib.Path(os.environ.get("SELFHOST_FONTS", "~/money/_tools/selfhost-fonts.py")).expanduser()
REGISTRY = pathlib.Path(os.environ.get("TERRAIN_SKIN_REGISTRY", "~/money/_tools/terrain-skins.json")).expanduser()

# ---------------------------------------------------------------- palettes
# Deliberately NOT the reference site's green and red. Measured 2026-10-13 (WCAG 2.x):
# white on primary >= 7.4:1 (utility bar, estimate band); white on accent >= 5.0:1 (buttons);
# accent on white >= 5.0:1 and on tint >= 4.6:1 (outline buttons, the logo word, the stat).
# The accents were darkened from the July set, which failed white-on-accent on 5 of 6 skins
# (3.5 to 4.46:1). Change a value here and re-measure with token-contrast.py.
SKINS = {
    "forest-ember": dict(primary="#25603C", primary_d="#1A492C", primary_l="#2F7A4B",
                         accent="#BB4B26", accent_d="#993D1F", tint="#F2F5F3",
                         note="deep forest + ember orange. Warm, grounded."),
    "slate-clay": dict(primary="#33484F", primary_d="#243539", primary_l="#415A63",
                       accent="#B1522B", accent_d="#914323", tint="#F3F4F4",
                       note="cool slate + terracotta. Reads premium, less 'lawn'."),
    "olive-brick": dict(primary="#4A5A2B", primary_d="#374420", primary_l="#5D7038",
                        accent="#A8362C", accent_d="#862B23", tint="#F4F5F2",
                        note="muted olive + brick. Agricultural, honest."),
    "pine-brass": dict(primary="#1F4739", primary_d="#15332A", primary_l="#2A5C4A",
                       accent="#8E6726", accent_d="#74541F", tint="#F2F4F3",
                       note="pine + brass. The most 'established' feeling."),
    "ink-lime": dict(primary="#1E2A24", primary_d="#141C18", primary_l="#2C3D34",
                     accent="#51781B", accent_d="#426216", tint="#F2F2F2",
                     note="near-black + field green. Modern, high contrast."),
    "harbor-rust": dict(primary="#22505E", primary_d="#173A45", primary_l="#2E6577",
                        accent="#B15225", accent_d="#91431E", tint="#F2F4F5",
                        note="harbor blue + rust. Good for coastal and marine trades."),
}

# ---------------------------------------------------------------- type
# The display face carries the personality; the body stays quiet. Roboto is absent on purpose:
# it trips the overused-font detector. `generic` picks the local face the fallback is measured
# against (a serif must be matched to a serif). No italics: the layout never sets one.
FONTS = {
    "editorial": dict(display="Playfair Display", display_w="600;700;800", body="Source Sans 3",
                      body_w="400;600;700", generic="serif",
                      note="high-contrast serif. Traditional, trustworthy, closest to the reference."),
    "grotesk": dict(display="Bricolage Grotesque", display_w="600;700;800", body="Instrument Sans",
                    body_w="400;600;700", generic="sans-serif",
                    note="chunky variable sans. Modern, confident, no serif at all."),
    "slab": dict(display="Zilla Slab", display_w="600;700", body="Public Sans",
                 body_w="400;600;700", generic="serif",
                 note="slab serif. Sturdy and industrial, good for trades and construction."),
    "humanist": dict(display="Fraunces", display_w="600;700;800", body="Figtree",
                     body_w="400;600;700", generic="serif",
                     note="soft optical serif. Warmer, good for residential and family-facing."),
    "condensed": dict(display="Archivo", display_w="600;700;800", body="Source Sans 3",
                      body_w="400;600;700", generic="sans-serif",
                      note="tight grotesque over a humanist sans. Utilitarian; ships self-hosted."),
}
DEFAULT = ("forest-ember", "condensed", 0)

# ---------------------------------------------------------------- dividers
WAVES = [
    "M0,54 C220,110 420,6 720,44 C1010,80 1220,18 1440,52 L1440,110 L0,110 Z",
    "M0,72 C180,18 380,96 700,58 C980,26 1200,92 1440,44 L1440,110 L0,110 Z",
    "M0,40 C260,96 480,20 760,66 C1040,110 1240,34 1440,74 L1440,110 L0,110 Z",
    "M0,88 C200,34 460,88 720,40 C990,-8 1230,70 1440,30 L1440,110 L0,110 Z",
]


def assign(slug: str) -> tuple[str, str, int]:
    """Pick a combo for `slug` that no other client in the fleet already has.

    Independent modulo on three hash bytes wastes the space and collides badly: across 15 real
    fleet slugs it produced a THREE-way identical assignment. The hash indexes the flattened
    combo space instead, then linear-probes past anything taken and records the result.
    """
    space = [(sk, fo, wv) for sk in SKINS for fo in FONTS for wv in range(len(WAVES))]
    if not REGISTRY.parent.is_dir():
        sys.exit(f"registry folder {REGISTRY.parent} doesn't exist. Set TERRAIN_SKIN_REGISTRY to the "
                 "fleet's shared registry file; a per-project registry checks nothing.")
    try:
        taken = json.loads(REGISTRY.read_text(encoding="utf-8"))
    except FileNotFoundError:
        taken = {}
    if slug in taken:
        sk, fo, wv = taken[slug]
        return sk, fo, wv
    used = {tuple(v) for v in taken.values()}
    start = int.from_bytes(hashlib.sha256(slug.encode()).digest()[:4], "big") % len(space)
    for i in range(len(space)):
        cand = space[(start + i) % len(space)]
        if cand not in used:
            taken[slug] = list(cand)
            REGISTRY.write_text(json.dumps(taken, indent=2, sort_keys=True), encoding="utf-8")
            return cand
    sys.exit(f"all {len(space)} skin combos are assigned; add palettes or pairings")


def stack(family: str, generic: str) -> str:
    tail = "Georgia,serif" if generic == "serif" else "system-ui,sans-serif"
    return f"'{family}','{family} Fallback',{tail}"


def rewrite_css(skin_key: str, font_key: str) -> None:
    s, f = SKINS[skin_key], FONTS[font_key]
    css = CSS.read_text(encoding="utf-8")
    pairs = {"--primary": s["primary"], "--primary-d": s["primary_d"], "--primary-l": s["primary_l"],
             "--accent": s["accent"], "--accent-d": s["accent_d"], "--tint": s["tint"]}
    for tok, val in pairs.items():
        css, n = re.subn(rf"{tok}:#[0-9A-Fa-f]{{6}}(?=;)", f"{tok}:{val}", css, count=1)
        if n != 1:
            sys.exit(f"site.css has no {tok}:#hex token to rewrite")
    for tok, fam, gen in (("--display", f["display"], f["generic"]), ("--body", f["body"], "sans-serif")):
        css, n = re.subn(rf"{tok}:[^;]+;", f"{tok}:{stack(fam, gen)};", css, count=1)
        if n != 1:
            sys.exit(f"site.css has no {tok} stack to rewrite")
    CSS.write_text(css, encoding="utf-8")


def load_selfhost():
    if not SELFHOST.exists():
        sys.exit(f"{SELFHOST} not found: it is the fleet's font tool. Set SELFHOST_FONTS, or re-run with "
                 "--no-fonts and self-host the pairing by hand (README.md, 'Fonts').")
    spec = importlib.util.spec_from_file_location("selfhost_fonts", SELFHOST)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod      # its dataclasses look themselves up here
    spec.loader.exec_module(mod)
    return mod


def fetch_fonts(font_key: str) -> None:
    """Self-host the pairing exactly as selfhost-fonts.py does for a fleet site."""
    from fontTools.ttLib import TTFont
    tool, f = load_selfhost(), FONTS[font_key]
    url = (f"https://fonts.googleapis.com/css2?family={f['display'].replace(' ', '+')}:wght@{f['display_w']}"
           f"&family={f['body'].replace(' ', '+')}:wght@{f['body_w']}&display=swap")
    faces = [x for x in tool.parse_css(tool.fetch(url)) if x.subset in tool.KEEP_SUBSETS]
    fams = {x.family for x in faces}
    if fams != {f["display"], f["body"]}:
        sys.exit(f"Google answered with {sorted(fams)} for {url}; nothing changed")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="terrain-fonts-"))
    for x in faces:
        x.filename = x.url.rsplit("/", 1)[-1]
        if not x.filename.endswith(".woff2"):
            x.filename += ".woff2"
        dest = tmp / x.filename
        if not dest.exists():
            req = urllib.request.Request(x.url, headers={"User-Agent": tool.UA})
            with urllib.request.urlopen(req, timeout=30) as r, open(dest, "wb") as out:
                shutil.copyfileobj(r, out)
    fallbacks = []
    for fam, weight, gen in ((f["display"], 700, f["generic"]), (f["body"], 400, "sans-serif")):
        latin = next(x for x in faces if x.family == fam and x.subset == "latin" and x.style == "normal")
        met = tool.read_metrics(TTFont(tmp / latin.filename), weight)
        css, _ = tool.build_fallback(fam, met, gen)
        fallbacks.append(css.rstrip())
    out = ["/* Self-hosted by terrain/skin.py with the functions of _tools/selfhost-fonts.py. Do not hand-edit.",
           f"   Source: {url}",
           "   Licence: SIL Open Font License 1.1 (every family in skin.py's FONTS).",
           "   Subsets: latin + latin-ext only. Each family has a '<Family> Fallback' face whose",
           "   overrides make the local stand-in occupy the same box, so the swap can't re-wrap the page.",
           "*/", ""]
    for x in faces:
        out.append(f"/* {x.subset} */\n@font-face{{\n  font-family:'{x.family}';\n  font-style:{x.style};\n"
                   f"  font-weight:{x.weight};\n  font-display:swap;\n  src:url({x.filename}) format('woff2');\n"
                   + (f"  unicode-range:{x.unicode_range};\n" if x.unicode_range else "") + "}")
    out.append("\n/* --- metric-matched fallbacks --- */")
    out.extend(fallbacks)
    (tmp / "fonts.css").write_text("\n".join(out) + "\n", encoding="utf-8")
    shutil.rmtree(FONTS_DIR)
    shutil.move(str(tmp), str(FONTS_DIR))
    kb = sum(p.stat().st_size for p in FONTS_DIR.glob("*.woff2")) / 1024
    print(f"  fonts: {len(list(FONTS_DIR.glob('*.woff2')))} woff2, {kb:.0f} KB, from Google Fonts (OFL)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--skin", choices=SKINS)
    ap.add_argument("--font", choices=FONTS)
    ap.add_argument("--wave", type=int, choices=range(len(WAVES)))
    ap.add_argument("--slug", help="registry-backed skin for a client slug")
    ap.add_argument("--no-fonts", action="store_true", help="leave assets/fonts alone (no network)")
    a = ap.parse_args()

    if a.list:
        print("PALETTES")
        for k, v in SKINS.items():
            print(f"  {k:14} {v['primary']} + {v['accent']}   {v['note']}")
        print("\nTYPE PAIRINGS")
        for k, v in FONTS.items():
            print(f"  {k:12} {v['display']} / {v['body']}   {v['note']}")
        print(f"\nWAVES: {len(WAVES)} curve variants (--wave 0..{len(WAVES) - 1})")
        print(f"COMBOS: {len(SKINS) * len(FONTS) * len(WAVES)}; registry {REGISTRY}")
        return

    if a.slug:
        skin, font, wave = assign(a.slug)
    else:
        skin, font, wave = a.skin or DEFAULT[0], a.font or DEFAULT[1], DEFAULT[2] if a.wave is None else a.wave

    current = json.loads((ROOT / "skin.json").read_text()) if (ROOT / "skin.json").exists() else {}
    have = current.get("font", DEFAULT[1])
    shipped = font
    if have != font or not (FONTS_DIR / "fonts.css").exists():
        if a.no_fonts:
            shipped = have
            print(f"  fonts: --no-fonts, so the stacks keep the {have} pairing that assets/fonts holds")
        else:
            fetch_fonts(font)          # before the CSS edit: a failed fetch changes nothing
    rewrite_css(skin, shipped)         # the stacks only ever name faces assets/fonts holds
    (ROOT / "skin.json").write_text(json.dumps({"skin": skin, "font": shipped, "wave": wave,
                                                "wave_path": WAVES[wave]}, indent=1))
    print(f"skin={skin}  font={shipped}  wave={wave}"
          + (f"   (assigned {font}; run again without --no-fonts to fetch it)" if shipped != font else ""))
    print(f"  {SKINS[skin]['note']}")
    print(f"  {FONTS[shipped]['note']}")
    print("  now run: python3 build.py")


if __name__ == "__main__":
    main()
