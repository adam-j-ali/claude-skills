#!/usr/bin/env python3
"""Measure WCAG 2.x contrast for colour tokens: a site's CSS, a token table, or one pair.

Adapted from the diagram-design skill's verify-contrast.py (Cathryn Lavery, MIT,
github.com/cathrynlavery/diagram-design at 1a0b37ad), copied into site-forge on
Oct 13 2026 when that skill was uninstalled (its diagram rules now live in the
`diagrams` skill). The maths is theirs; the CSS and pair
modes are ours, so it checks a real site's tokens instead of only that skill's table.

Bars (WCAG 2.x):
    text        4.5:1   body text, labels
    large-text  3:1     24px+, or 18.66px+ bold
    non-text    3:1     lines, arrows, borders, data marks, focus rings
    decorative  none    hairlines and tints nobody has to read

A translucent colour (rgba, #rrggbbaa, hsla) is flattened over what it sits on before
it is measured. A token whose value can't be read (oklch, color-mix, a missing var())
is a finding, never a pass.

Modes:
    # CSS custom properties, light skin from :root and dark from .dark (dark inherits
    # every token it doesn't override). FG and BG are token names or literal colours.
    token-contrast.py --css src/app/globals.css \\
        --check primary-text:background:text --check primary:background:non-text

    # one pair
    token-contrast.py --pair '#1d8229' '#fafafa' --use text

    # a markdown token table with a "### Semantic roles" heading: columns
    # | `role` | ... | light | dark |, plus an optional Uses column
    # ("text, non-text"); without one, diagram-skin defaults apply
    token-contrast.py --tokens style-guide.md

Exit: 0 every check clears its bar, 1 a finding or nothing measured.
"""

from __future__ import annotations

import argparse
import colorsys
import re
import sys
from pathlib import Path

THRESHOLDS = {"text": 4.5, "large-text": 3.0, "non-text": 3.0}
USES = set(THRESHOLDS) | {"decorative", "background"}

# Diagram-skin roles, used for a --tokens table with no Uses column.
DEFAULT_ROLE_USES = {
    "paper": ("background",),
    "paper-2": ("decorative",),
    "ink": ("text", "non-text"),
    "ink-strong": ("text",),
    "muted": ("text", "non-text"),
    "soft": ("text",),
    "rule": ("decorative",),
    "rule-solid": ("decorative",),
    "accent": ("text", "non-text"),
    "accent-tint": ("decorative",),
    "link": ("text", "non-text"),
}
# A role read against something other than plain paper, as (role, alpha):
# ink-strong labels the densest accent fill a diagram ships under text.
DEFAULT_BACKGROUNDS = {"ink-strong": ("accent", 0.85)}

HEX_RE = re.compile(r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})\b")
FUNC_RE = re.compile(r"\b(rgba?|hsla?)\(\s*([^)]*)\)", re.IGNORECASE)
VAR_RE = re.compile(r"^var\(\s*--([\w-]+)\s*(?:,\s*(.+))?\)$")
ROW_RE = re.compile(r"^\|\s*`([a-z0-9-]+)`\s*\|")
DECL_RE = re.compile(r"--([\w-]+)\s*:\s*([^;{}]+);")

RGB = tuple[float, float, float]


class ColorError(ValueError):
    """A value holds no colour this script can measure."""


def _number(part: str, scale: float) -> float:
    part = part.strip()
    if part.endswith("%"):
        return float(part[:-1]) / 100 * scale
    return float(part)


def parse_color(text: str) -> tuple[RGB, float]:
    """((r, g, b) in 0-255, alpha) for the first hex, rgb(a) or hsl(a) colour in *text*."""
    text = text.strip()
    if text.lower() == "transparent":
        return (0.0, 0.0, 0.0), 0.0
    hex_match, func_match = HEX_RE.search(text), FUNC_RE.search(text)
    if hex_match and (not func_match or hex_match.start() < func_match.start()):
        value = hex_match.group(1)
        if len(value) in (3, 4):
            value = "".join(c * 2 for c in value)
        rgb = tuple(float(int(value[i:i + 2], 16)) for i in (0, 2, 4))
        alpha = int(value[6:8], 16) / 255 if len(value) == 8 else 1.0
        return rgb, alpha
    if func_match:
        name = func_match.group(1).lower()
        parts = [p for p in re.split(r"[\s,/]+", func_match.group(2).strip()) if p]
        if len(parts) not in (3, 4):
            raise ColorError(f"cannot read {func_match.group(0)!r}")
        alpha = _number(parts[3], 1.0) if len(parts) == 4 else 1.0
        if name.startswith("rgb"):
            rgb = tuple(_number(p, 255.0) for p in parts[:3])
        else:
            hue = float(parts[0].rstrip("deg")) / 360 % 1.0
            sat, light = _number(parts[1], 1.0), _number(parts[2], 1.0)
            red, green, blue = colorsys.hls_to_rgb(hue, light, sat)
            rgb = (red * 255, green * 255, blue * 255)
        if any(not 0 <= c <= 255 for c in rgb) or not 0.0 <= alpha <= 1.0:
            raise ColorError(f"out-of-range colour {func_match.group(0)!r}")
        return rgb, alpha
    raise ColorError(f"no hex, rgb() or hsl() colour in {text!r}")


def _channel(value: float) -> float:
    fraction = value / 255
    if fraction <= 0.04045:
        return fraction / 12.92
    return ((fraction + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb: RGB) -> float:
    red, green, blue = (_channel(c) for c in rgb)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(first: RGB, second: RGB) -> float:
    one, two = relative_luminance(first), relative_luminance(second)
    return (max(one, two) + 0.05) / (min(one, two) + 0.05)


def composite(rgb: RGB, alpha: float, background: RGB) -> RGB:
    """Flatten a translucent colour onto an opaque background."""
    return tuple(rgb[i] * alpha + background[i] * (1 - alpha) for i in range(3))


def ratio_of(fg: tuple[RGB, float], bg: tuple[RGB, float], base: RGB) -> float:
    """Contrast of fg over bg, with a translucent bg first flattened onto base."""
    bg_rgb = composite(bg[0], bg[1], base)
    return contrast(composite(fg[0], fg[1], bg_rgb), bg_rgb)


# ---------- CSS mode ----------

def css_block(css: str, selector: str) -> dict[str, str]:
    """Custom properties declared directly in every top-level `selector { ... }` block."""
    tokens: dict[str, str] = {}
    pattern = re.compile(r"(?:^|[}\s;])" + re.escape(selector) + r"\s*\{")
    for match in pattern.finditer(css):
        depth, i = 1, match.end()
        while i < len(css) and depth:
            depth += {"{": 1, "}": -1}.get(css[i], 0)
            i += 1
        body = css[match.end():i - 1]
        # declarations at depth 1 only: drop nested blocks
        flat, depth = [], 0
        for ch in body:
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
            elif depth == 0:
                flat.append(ch)
        for name, value in DECL_RE.findall("".join(flat)):
            tokens[name] = value.strip()
    return tokens


def resolve(value: str, tokens: dict[str, str], depth: int = 0) -> str:
    match = VAR_RE.match(value.strip())
    if not match:
        return value
    if depth > 12:
        raise ColorError(f"var() chain too deep at {value!r}")
    name, fallback = match.group(1), match.group(2)
    if name in tokens:
        return resolve(tokens[name], tokens, depth + 1)
    if fallback:
        return resolve(fallback, tokens, depth + 1)
    raise ColorError(f"--{name} is not defined")


def color_of(ref: str, tokens: dict[str, str]) -> tuple[RGB, float]:
    ref = ref.strip()
    if ref.startswith("#") or "(" in ref or ref.lower() == "transparent":
        return parse_color(ref)
    name = ref[2:] if ref.startswith("--") else ref
    if name not in tokens:
        raise ColorError(f"--{name} is not defined")
    return parse_color(resolve(tokens[name], tokens))


def run_css(args: argparse.Namespace) -> tuple[list[tuple], list[str]]:
    try:
        css = Path(args.css).read_text(encoding="utf-8")
    except OSError as error:
        return [], [f"cannot read {args.css}: {error}"]
    light = css_block(css, args.light)
    skins = {"light": light}
    if args.dark:
        dark_only = css_block(css, args.dark)
        if dark_only:
            skins["dark"] = {**light, **dark_only}
    if not light:
        return [], [f"no custom properties found in `{args.light}` blocks"]
    if not args.check:
        return [], ["--css needs at least one --check FG:BG[:use]"]

    rows, findings = [], []
    for skin, tokens in skins.items():
        try:
            base = composite(*color_of(args.base, tokens), (255.0, 255.0, 255.0))
        except ColorError as error:
            findings.append(f"{skin}: base `{args.base}`: {error}")
            continue
        for spec in args.check:
            parts = spec.split(":")
            if len(parts) not in (2, 3) or (len(parts) == 3 and parts[2] not in THRESHOLDS):
                findings.append(f"bad --check {spec!r}: want FG:BG or FG:BG:{'|'.join(THRESHOLDS)}")
                continue
            fg_ref, bg_ref = parts[0], parts[1]
            use = parts[2] if len(parts) == 3 else "text"
            try:
                ratio = ratio_of(color_of(fg_ref, tokens), color_of(bg_ref, tokens), base)
            except ColorError as error:
                findings.append(f"{skin}: {fg_ref} on {bg_ref}: {error}")
                continue
            ok = ratio >= THRESHOLDS[use]
            rows.append((skin, f"{fg_ref} on {bg_ref}", use, ratio, THRESHOLDS[use], ok))
            if not ok:
                findings.append(
                    f"{skin}: `{fg_ref}` on `{bg_ref}` as {use} is {ratio:.2f}:1, "
                    f"below {THRESHOLDS[use]:g}:1"
                )
    return rows, findings


# ---------- table mode ----------

def parse_table(markdown: str) -> tuple[dict, dict, list[str]]:
    """({skin: {role: cell}}, {role: uses}, findings) from a '### Semantic roles' table."""
    tokens: dict[str, dict[str, str]] = {"light": {}, "dark": {}}
    uses: dict[str, tuple[str, ...]] = {}
    start = markdown.find("### Semantic roles")
    if start < 0:
        return tokens, uses, ["no '### Semantic roles' table"]
    uses_col = None
    started = False
    for line in markdown[start:].splitlines()[1:]:
        if not line.startswith("|"):
            if started:
                break
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not started:
            started = True
            lowered = [c.lower() for c in cells]
            uses_col = lowered.index("uses") if "uses" in lowered else None
            continue
        match = ROW_RE.match(line)
        if not match:
            continue
        role = match.group(1)
        light_dark = [c for i, c in enumerate(cells) if i != uses_col]
        if len(light_dark) < 3:
            continue
        tokens["light"][role], tokens["dark"][role] = light_dark[-2], light_dark[-1]
        if uses_col is not None:
            uses[role] = tuple(u.strip().strip("`") for u in cells[uses_col].split(",") if u.strip())
    if not started:
        return tokens, uses, ["'### Semantic roles' has no table"]
    return tokens, uses, []


def run_table(args: argparse.Namespace) -> tuple[list[tuple], list[str]]:
    try:
        markdown = Path(args.tokens).read_text(encoding="utf-8")
    except OSError as error:
        return [], [f"cannot read {args.tokens}: {error}"]
    tokens, uses, findings = parse_table(markdown)
    defaults = not uses
    role_uses = DEFAULT_ROLE_USES if defaults else uses
    backgrounds = DEFAULT_BACKGROUNDS if defaults else {}
    rows = []
    for role, role_set in role_uses.items():
        for use in role_set:
            if use not in USES:
                findings.append(f"`{role}`: unknown use {use!r} (want {', '.join(sorted(USES))})")
    for skin, table in tokens.items():
        if defaults:
            findings += [f"{skin}: `{r}` has no contrast classification" for r in table if r not in role_uses]
            findings += [f"{skin}: `{r}` is missing from the table" for r in role_uses if r not in table]
        parsed = {}
        for role, cell in table.items():
            try:
                parsed[role] = parse_color(cell)
            except ColorError as error:
                findings.append(f"{skin}: `{role}` {error}")
        if "paper" not in parsed or parsed["paper"][1] < 1.0:
            findings.append(f"{skin}: needs an opaque `paper` role to measure against")
            continue
        paper = parsed["paper"][0]
        for role, role_set in role_uses.items():
            measured = [u for u in role_set if u in THRESHOLDS]
            if role not in parsed or "background" in role_set or not measured:
                continue
            background = (paper, 1.0)
            if role in backgrounds:
                base_role, alpha = backgrounds[role]
                if base_role not in parsed:
                    continue
                rgb, a = parsed[base_role]
                background = (composite(rgb, a * alpha, paper), 1.0)
            ratio = ratio_of(parsed[role], background, paper)
            for use in measured:
                ok = ratio >= THRESHOLDS[use]
                rows.append((skin, role, use, ratio, THRESHOLDS[use], ok))
                if not ok:
                    findings.append(f"{skin}: `{role}` as {use} is {ratio:.2f}:1, below {THRESHOLDS[use]:g}:1")
    return rows, findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--css", help="a stylesheet whose custom properties hold the colours")
    mode.add_argument("--tokens", help="a markdown file with a '### Semantic roles' table")
    mode.add_argument("--pair", nargs=2, metavar=("FG", "BG"), help="two literal colours")
    parser.add_argument("--check", action="append", default=[], metavar="FG:BG[:use]",
                        help="with --css: a token pair to measure (use defaults to text)")
    parser.add_argument("--use", default="text", choices=sorted(THRESHOLDS), help="with --pair")
    parser.add_argument("--light", default=":root", help="selector of the light skin (default :root)")
    parser.add_argument("--dark", default=".dark", help="selector of the dark skin, '' for none")
    parser.add_argument("--base", default="background",
                        help="token a translucent background is flattened onto (default background)")
    parser.add_argument("--quiet", action="store_true", help="print only findings and the summary")
    args = parser.parse_args(argv)

    if args.pair:
        try:
            ratio = ratio_of(parse_color(args.pair[0]), parse_color(args.pair[1]), (255.0, 255.0, 255.0))
        except ColorError as error:
            print(f"FAIL: {error}")
            return 1
        ok = ratio >= THRESHOLDS[args.use]
        print(f"{'ok  ' if ok else 'FAIL'} {args.pair[0]} on {args.pair[1]} as {args.use}: "
              f"{ratio:.2f}:1 (min {THRESHOLDS[args.use]:g}:1)")
        return 0 if ok else 1

    rows, findings = run_css(args) if args.css else run_table(args)
    if not args.quiet:
        for skin, what, use, ratio, threshold, ok in rows:
            print(f"{'ok  ' if ok else 'FAIL'} {skin:5} {what:34} {use:10} {ratio:5.2f}:1 (min {threshold:g}:1)")
    for finding in findings:
        print(f"FAIL: {finding}")
    if findings or not rows:
        if not rows:
            print("FAIL: nothing was measured")
        print(f"\n{len(findings)} contrast finding(s).")
        return 1
    print(f"\nOK: {len(rows)} check(s) clear their bars")
    return 0


if __name__ == "__main__":
    sys.exit(main())
