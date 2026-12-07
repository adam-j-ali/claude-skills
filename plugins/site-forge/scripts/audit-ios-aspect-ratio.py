#!/usr/bin/env python3
"""Find grid/flex children carrying `aspect-ratio` with no explicit width.

WHY THIS EXISTS
---------------
`justify-items: normal` resolves to `stretch` EXCEPT for an item with an
intrinsic aspect ratio, where the spec says `start`. WebKit implements that
sentence. Blink does not; it stretches anyway. Every browser on iOS is WebKit,
Chrome for iOS included, so the box is sized from its COLUMN on every desktop
browser and from its CONTENT on every iPhone.

Found 2026-08-13 when Adam photographed the Northeast <State> Junk hero at
259px wide on a 440px viewport while every Chrome emulator rendered it at 440.
`.hero-media` had aspect-ratio:16/11 and min-height:180px, so iOS sized it
180 x 16/11 = 262px. Measured 259 on the device.

Worse with no min-height: the concrete-scanning client's `.embed` (a Maps wrapper whose only child
is absolutely positioned, so zero content width) measured **3x2 px** and
`.m-wide` measured **0x0**. Invisible, not small.

THIS SCRIPT IS A CANDIDATE FINDER, NOT A VERDICT. Static CSS cannot know which
selectors land on a grid or flex child. Its first fleet run listed 10 sites and
~80 selectors; measured, only ONE site had real defects. Block-level boxes are
unaffected, because a block box with width:auto already fills its container.

    python3 audit-ios-aspect-ratio.py <site-dir> [--probe]

--probe prints the browser snippet that gives the actual answer. Run that
against every page. It is the only thing that decides.

FIX: add `width:100%` (and `justify-self:stretch` for grid) to the rule.
Both are no-ops in block layout, so the fix is safe everywhere.
"""
import pathlib
import re
import sys

PROBE = r"""
// Paste into the console (or evaluate_script) on EACH page, at a mobile width.
// Reports elements that shrink under the WebKit resolution. Prints what it
// SAW as well as what it found, so a 0 is never a blind 0.
// A CONFIRMED here is Chrome emulating the rule, not Safari: the truck client's gallery
// tiles (an img at width:100% inside) went 350->0 here and render fine on an
// iPhone (2026-09-23). Report a hit as "check on the phone", never as broken.
(() => {
  const out = []; let ar = 0, kids = 0, skipped = 0;
  document.querySelectorAll('*').forEach(el => {
    const cs = getComputedStyle(el);
    if (!cs.aspectRatio || cs.aspectRatio === 'auto') return;
    ar++;
    const p = el.parentElement; if (!p) return;
    if (!/grid|flex/.test(getComputedStyle(p).display)) return;
    kids++;
    // WebKit honours an EXPLICIT justify-self, so only `normal`/`auto` can bite.
    // Without this filter the probe cries wolf on correctly-written rules.
    const js = cs.justifySelf;
    if (js && js !== 'normal' && js !== 'auto') { skipped++; return; }
    const b0 = el.getBoundingClientRect(); if (b0.width < 2) return;
    const prev = el.style.justifySelf;
    el.style.justifySelf = 'start';          // <- the iOS resolution
    const b1 = el.getBoundingClientRect();
    el.style.justifySelf = prev;
    if (Math.abs(b1.width - b0.width) > 4) out.push({
      sel: el.tagName.toLowerCase() + '.' +
           (el.className || '').toString().split(' ').filter(Boolean).join('.'),
      blink: Math.round(b0.width) + 'x' + Math.round(b0.height),
      webkit: Math.round(b1.width) + 'x' + Math.round(b1.height)});
  });
  return {url: location.pathname, viewport: innerWidth, aspectRatioElements: ar,
          gridOrFlexChildren: kids, explicitlyStretched: skipped,
          CONFIRMED: out.length, findings: out};
})()
"""


def rules(css, cond=None, out=None):
    """Flatten a stylesheet to (media-condition, selector, body) triples."""
    if out is None:
        out = []
    i = 0
    while i < len(css):
        if css.startswith("@media", i):
            j = css.find("{", i)
            if j < 0:
                break
            head = css[i:j].strip()
            depth, k = 1, j + 1
            while k < len(css) and depth:
                depth += (css[k] == "{") - (css[k] == "}")
                k += 1
            rules(css[j + 1:k - 1], head, out)
            i = k
        elif css[i] == "@":
            # @import / @charset end at a SEMICOLON, not a brace. Left in the
            # stream they glue to the next chunk and silently eat a whole rule.
            j, sc = css.find("{", i), css.find(";", i)
            if sc != -1 and (j == -1 or sc < j):
                i = sc + 1
                continue
            if j < 0:
                break
            depth, k = 1, j + 1
            while k < len(css) and depth:
                depth += (css[k] == "{") - (css[k] == "}")
                k += 1
            i = k
        else:
            j = css.find("{", i)
            if j < 0:
                break
            sel = css[i:j].strip()
            depth, k = 1, j + 1
            while k < len(css) and depth:
                depth += (css[k] == "{") - (css[k] == "}")
                k += 1
            out.append((cond, sel, css[j + 1:k - 1]))
            i = k
    return out


def main() -> int:
    if "--probe" in sys.argv:
        print(PROBE)
        return 0
    if len(sys.argv) < 2:
        print(__doc__)
        return 2

    root = pathlib.Path(sys.argv[1])
    sheets = sorted(root.glob("assets/css/*.css")) or sorted(root.rglob("*.css"))
    if not sheets:
        print(f"no stylesheet found under {root}: nothing to inspect, so this "
              f"is a FAILURE, not a pass")
        return 1

    # merge every declaration set per selector: a width set in one rule and the
    # aspect-ratio in another still counts as covered.
    decls: dict[str, list[str]] = {}
    for sheet in sheets:
        # comments out first: a comment holding a brace (the truck client's header says
        # "grep -n '^\\.name{'") threw the brace matcher off and the whole sheet
        # parsed as ONE rule, reporting "selectors: 0" as if that were a result
        css = re.sub(r"/\*.*?\*/", "", sheet.read_text(errors="ignore"), flags=re.S)
        for _cond, sel, body in rules(css):
            for one in sel.split(","):
                one = one.strip()
                # an at-rule head is not a selector: a nested @media leaking
                # into this dict listed "@media (max-width:900px)" as a
                # candidate, which is noise that teaches you to skim the output
                if one and not one.startswith("/*") and not one.startswith("@"):
                    decls.setdefault(one, []).append(body)

    if not decls:
        print(f"{len(sheets)} stylesheet(s) under {root} yielded 0 selectors: the parser "
              f"went blind, so this is a FAILURE, not a pass")
        return 1

    ar_re = re.compile(r"(?<![-\w])aspect-ratio\s*:")
    w_re = re.compile(r"(?<![-\w])(width|flex-basis|flex\s*:|justify-self|inline-size)\s*:")
    candidates = [sel for sel, bodies in decls.items()
                  if ar_re.search(" ".join(bodies)) and not w_re.search(" ".join(bodies))]

    total_ar = sum(1 for sel, b in decls.items() if ar_re.search(" ".join(b)))
    print(f"target:            {root}")
    print(f"stylesheets:       {len(sheets)}")
    print(f"selectors:         {len(decls)}")
    print(f"with aspect-ratio: {total_ar}")
    print(f"CANDIDATES (aspect-ratio, no explicit width): {len(candidates)}")
    for sel in sorted(candidates):
        print(f"    {sel}")
    print()
    print("These are CANDIDATES. Most will be block-level boxes and perfectly")
    print("fine. Run the browser probe on every page to get the real answer:")
    print(f"    python3 {pathlib.Path(__file__).name} --probe")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
