#!/usr/bin/env python3
"""Insert whitespace where two elements butt together and their text glues.

Google printed the defect verbatim in this site's search listing:

    Northeast <State>Junk Removal & Demolition Services...

The markup is `<b>Northeast <State></b><span>Junk Removal &amp; Demolition</span>`
with zero characters between the tags. A browser hides it, because CSS makes
those children flex items on separate lines. Every text extractor that walks the
DOM -- Google's snippet generator, a screen reader falling back to text content,
a copy-paste -- sees one run of characters and glues the words.

Only rewrite a join where a lowercase letter or digit meets an UPPERCASE letter.
That predicate is what makes this safe: `350</span><span class="suf">+</span>`
inside a `.stat b` is genuinely inline, and inserting a space there would render
"350 +". The `+` is not uppercase, so it is never touched.

Verified block-level or flex-item on both sides for every pair this rewrites:
  </h3><p>  </p><h2>  </h2><p>  </li><li>  </b><span>  </span><small>

    python3 fix-glued-text.py <site-dir> [--check]

Vendored into a site as build/fix-glued-text.py it defaults to the site root;
run from the skill it takes the directory as its first argument.
"""
import pathlib
import re
import sys

_args = [a for a in sys.argv[1:] if not a.startswith("--")]
ROOT = (pathlib.Path(_args[0]).resolve() if _args
        else pathlib.Path(__file__).resolve().parent.parent)
# NOTE: `option` is deliberately absent -- <select> option text is never read as
# prose and spacing it is meaningless. `cite`/`footer`/`button` were missing for
# months, which is why review attributions read "Darrell RGoogle" (2026-08-30).
TAGS = ("b|span|strong|em|small|i|a|p|h[1-6]|li|td|th|ul|ol|div|nav|section"
        "|figcaption|figure|cite|footer|header|button|blockquote|dt|dd|dl"
        "|label|time|abbr|article|aside|main|summary|details|caption|address"
        "|mark|sup|sub|q|code|tr|tbody|thead|legend|output|del|ins")
SKIP = re.compile(r"<(script|style|svg|template|noscript)\b.*?</\1>", re.S | re.I)
# a RUN of closing tags meeting a RUN of opening tags, with nothing between.
# One-close-one-open missed `Home</a></li><li><a href="/services">Services`,
# which glued to "HomeServices" in the breadcrumb of every page.
# LEFT side is lowercase/digit OR sentence-ending punctuation. The punctuation
# case was missed for months and is the DOMINANT one on nav mega-menus, where a
# service blurb ends in "." and the next item's name follows: Google read
# "taken away the same visit.Demolition" out of a client's top-of-page text --
# exactly the region it builds the SERP snippet from. 380 instances on one site,
# 30 sites across the fleet (2026-08-30).
# Safe because the RIGHT side must be UPPERCASE: `350</span><span>+</span>` and
# `class="x"><span>` cannot match, and `Mr.</b><span>Smith` genuinely wants a space.
LEFT = r"[a-z0-9.,;:!?\u201d\u2019)\]]"
JOIN = re.compile(rf"({LEFT})((?:</(?:{TAGS})>)+)((?:<(?:{TAGS})\b[^>]*>)+)([A-Z])")
# a text node running straight into an opening tag: `Junk Removal<small>Single…`.
# No closing tag, so JOIN never matched it. 90 of these on one 18-page site.
OPEN_ONLY = re.compile(rf"({LEFT})(<(?:{TAGS})\b[^>]*>)([A-Z])")
# A <br> yields NO whitespace character in textContent, so `We handle<br>it all`
# reads as "handleit" to every extractor -- including Google, which had it in the
# H1 of a paying client's homepage (2026-08-30). Unlike JOIN/OPEN_ONLY this is
# case-insensitive on BOTH sides and allows punctuation on the left: a <br> is
# unconditionally a line break, so text either side of it is never meant to run
# together, in any casing. That makes it the one safe place to widen the
# predicate -- widening JOIN to lowercase->lowercase would break a deliberately
# split wordmark like <span>North</span><span>east</span>.
BR = re.compile(r"([A-Za-z0-9.,;:!?])((?:<br\s*/?>)+)([A-Za-z0-9])", re.I)


def spans_to_skip(text):
    return [(m.start(), m.end()) for m in SKIP.finditer(text)]


def find_joins(text):
    """Every glued join in text, as sorted (start, end, replacement) tuples.

    The one glue rule in the skill: fix() applies these, and audit-serp-text.py
    imports this function to report them, so the gate and the fixer cannot drift
    (they did: the gate kept a 13-tag copy of this rule and found 1 join where
    this found 5 on the same page). Change the rule here and both follow."""
    skips = spans_to_skip(text)

    def inside(i):
        return any(a <= i < b for a, b in skips)

    hits = []
    for m in JOIN.finditer(text):
        if not inside(m.start()):
            hits.append((m.start(), m.end(),
                         f"{m.group(1)}{m.group(2)}\n{m.group(3)}{m.group(4)}"))
    for m in OPEN_ONLY.finditer(text):
        if inside(m.start()):
            continue
        if any(a <= m.start() < b for a, b, _ in hits):
            continue                      # already covered by the close-then-open pass
        hits.append((m.start(), m.end(), f"{m.group(1)}\n{m.group(2)}{m.group(3)}"))
    for m in BR.finditer(text):
        if inside(m.start()):
            continue
        if any(a <= m.start() < b for a, b, _ in hits):
            continue
        hits.append((m.start(), m.end(), f"{m.group(1)}{m.group(2)} {m.group(3)}"))
    hits.sort()
    return hits


def fix(text):
    hits = find_joins(text)
    out, last = [], 0
    for a, b, rep in hits:
        if a < last:
            continue
        out.append(text[last:a]); out.append(rep); last = b
    out.append(text[last:])
    return "".join(out), len(hits)


def main():
    check = "--check" in sys.argv
    # Every page at any depth. A root-only glob saw only the home page on clean-URL
    # sites (about/index.html), and the one-level walk that replaced it still missed
    # nested pages such as service-areas/<town>/index.html: 23 pages and 309 joins on
    # four built sites on Oct 13 2026, with the build reporting success. Folders that
    # never hold pages are skipped at every level so this can't wander into a build tree.
    SKIP = {"assets", "dist", "research", "node_modules", "build", "src", "qa"}
    pages = sorted(
        p for p in ROOT.rglob("*.html")
        if not any(c in SKIP or c.startswith((".", "_"))
                   for c in p.relative_to(ROOT).parts[:-1])
    )
    total, touched = 0, 0
    for p in pages:
        src = p.read_text()
        new, n = fix(src)
        if n:
            total += n
            touched += 1
            if not check:
                p.write_text(new)
        # a second pass must find nothing, or the rewrite created a new join
        _, again = fix(new)
        assert again == 0, f"{p.name}: {again} join(s) survived the rewrite"
    verb = "would fix" if check else "fixed"
    print(f"glued text: {verb} {total} join(s) across {touched}/{len(pages)} page(s)")
    return 1 if (check and total) else 0


if __name__ == "__main__":
    sys.exit(main())
