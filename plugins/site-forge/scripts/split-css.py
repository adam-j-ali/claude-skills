#!/usr/bin/env python3
"""Split an inlined stylesheet into critical (inline) and deferred (cached).

WHY
---
Our builds inline the whole stylesheet into every page. Measured on one site:
48.9KB of a 100.8KB homepage and 56.4KB of a 67KB inner page, re-downloaded on
every navigation because inline CSS cannot be cached. A four-page visit pulls
~210KB of identical bytes.

Inlining is right for a genuinely single-page site: it saves a round trip on
first paint. Every build we ship is multipage, so it is wrong here.

HOW THE SPLIT IS DECIDED
------------------------
Not by guessing at pixel positions. Rules are classified by selector against an
allowlist of things that are structurally always above the fold: custom
properties, base element styles, the layout container, buttons, the nav, and
the hero. Everything else defers.

Getting this wrong shows up as a flash of unstyled content, which reads as a
broken site, so the allowlist is deliberately generous. Over-including costs a
few KB; under-including costs the visitor a visible flash.

At-rules are handled explicitly rather than dropped:
  @font-face / @import / @charset  always critical (fonts block text render)
  @media                           critical only if its body is entirely critical
  @keyframes                       deferred, animation is never above-fold-blocking

  ./split-css.py <file.html|file.css> [--write]

Without --write it reports the split and changes nothing.
"""
import re
import sys
from pathlib import Path

# Selectors that are above the fold on essentially every build we make.
CRITICAL = re.compile(r"""
    ^\s*(?:
        :root | html | body | \* |
        (?:h[1-6]|p|a|img|svg|iframe|video|li|ul|ol|summary|input|select|textarea|button)\b |
        \.wrap | \.center | \.muted | \.sr | \.lede | \.eyebrow |
        \.btn | \.nav | \.brand | \.menu | \.burger | \.skip |
        \.hero | \.phero | \.prog | \.navload | \.dark | \.tint | \.crumb
    )
""", re.X | re.I)


def blocks(css: str):
    """Yield top-level (kind, selector, text) triples. Brace-matched, because a
    regex cannot survive nested at-rules and will silently truncate them."""
    i, n = 0, len(css)
    while i < n:
        while i < n and css[i] in ' \t\r\n;':
            i += 1
        if i >= n:
            break
        if css.startswith('/*', i):
            j = css.find('*/', i)
            i = n if j == -1 else j + 2
            continue
        start = i
        # Scan to the opening brace. A ';' before one means a statement at-rule
        # (@charset, @import) which has no block.
        hit_semi = False
        while i < n and css[i] != '{':
            if css[i] == ';' and css[start:i].lstrip().startswith('@'):
                yield ('at-simple', css[start:i].strip(), css[start:i + 1])
                i += 1
                hit_semi = True
                break
            i += 1
        if hit_semi:
            continue
        if i >= n:          # ran off the end without finding a block
            break
        sel = css[start:i].strip()
        depth, j = 0, i
        while j < n:
            if css[j] == '{':
                depth += 1
            elif css[j] == '}':
                depth -= 1
                if depth == 0:
                    j += 1
                    break
            j += 1
        text = css[start:j]
        kind = 'at' if sel.startswith('@') else 'rule'
        yield (kind, sel, text)
        i = j


def is_critical(kind: str, sel: str, text: str) -> bool:
    if kind == 'at-simple':
        return True                                   # @charset, @import
    if sel.startswith('@font-face'):
        return True
    if sel.startswith('@keyframes') or sel.startswith('@-webkit-keyframes'):
        return False
    if sel.startswith('@media') or sel.startswith('@supports'):
        inner = text[text.index('{') + 1:text.rindex('}')]
        subs = [(k, s, t) for k, s, t in blocks(inner)]
        return bool(subs) and all(is_critical(k, s, t) for k, s, t in subs)
    if sel.startswith('@'):
        return True                                   # unknown at-rule: keep it early
    # A comma list is critical only if EVERY selector in it is. A shared rule
    # that also styles a below-fold component still has to be present early.
    return all(CRITICAL.match(p) for p in sel.split(',') if p.strip())


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    src = Path(sys.argv[1])
    write = '--write' in sys.argv
    raw = src.read_text(encoding='utf-8')

    if src.suffix == '.html':
        # LARGEST block, not the first. A page can open with a tiny override
        # (a 34-byte .preloader{display:none} was the real case) before the
        # actual stylesheet, and taking the first match silently splits the
        # wrong thing and reports a confident 34-byte result.
        cands = re.findall(r'<style>(.*?)</style>', raw, re.S)
        if not cands:
            print('no <style> block found')
            return 2
        css = max(cands, key=len)
        if len(cands) > 1:
            print(f"  note: {len(cands)} <style> blocks; using the largest "
                  f"({len(css):,} of {sum(len(c) for c in cands):,} bytes)")
    else:
        css = raw

    crit, defer = [], []
    for kind, sel, text in blocks(css):
        (crit if is_critical(kind, sel, text) else defer).append(text)

    c, d = '\n'.join(crit), '\n'.join(defer)
    tot = len(css) or 1
    print(f"  source     {len(css):>7,} bytes")
    print(f"  critical   {len(c):>7,} bytes  ({len(c)/tot*100:4.1f}%)  inline")
    print(f"  deferred   {len(d):>7,} bytes  ({len(d)/tot*100:4.1f}%)  cached file")
    print(f"  saving     {len(d):>7,} bytes per page after the first")
    if len(c) > 14000:
        print("  NOTE: critical is over 14KB. Tighten the allowlist or the"
              " first-paint benefit erodes.")

    if write:
        out = src.parent / 'assets'
        out.mkdir(exist_ok=True)
        (out / 'site.css').write_text(d, encoding='utf-8')
        (out / 'critical.css').write_text(c, encoding='utf-8')
        print(f"\n  wrote {out/'critical.css'}")
        print(f"  wrote {out/'site.css'}")
        print("  build.py still has to be pointed at them; this script only splits.")
    return 0


if __name__ == '__main__':
    sys.exit(main())
