#!/usr/bin/env python3
"""Post-build output audit: the class of defect that is invisible in source review.

Every check here exists because something shipped. None of them are style
opinions; each one renders wrong for a real visitor.

  1. DOUBLE-ESCAPED ENTITIES. A title containing `&amp;` that gets escaped again
     ships `&amp;amp;` and renders literally as "Materials &amp; Colors" in the
     browser tab and in every social preview. 15 shipped across 5 pages once.
  2. EMPTY OR UNREPLACED CACHE BUSTERS. `?v=` with nothing after it never
     changes, so a returning visitor keeps a stale stylesheet or script forever.
     `__TOKEN__` left in the output is the same bug, louder.
  3. BRITISH SPELLING ON A US BUSINESS. 96 "colour" and 42 "aluminium" shipped
     for the metro company whose own site says COLORS and Aluminum. It also breaks
     search: an American typing /colors cannot match a page slugged /colours.
  4. COMPETITOR DIGS AND SELF-CONGRATULATION. Copy that slags the competition or
     congratulates itself for being honest.
  5. SPELLED-OUT NUMBERS in headings ("Nine hundred and eighty-six reviews"),
     which is one of the clearest AI tells there is.
  6. COUNT-UP STATS THAT RENDER 0 IN THE MARKUP, which a crawler indexes as
     "0 Google reviews" -- worse than missing, because it is wrong.

Usage:  audit-output.py [dir] [--uk]     (--uk to allow British spelling)
Exit 1 on any finding.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

UK = {
    "colour": "color", "colours": "colors", "aluminium": "aluminum",
    "centre": "center", "centred": "centered", "neighbour": "neighbor",
    "recognise": "recognize", "specialise": "specialize", "realise": "realize",
    "favourite": "favorite", "organise": "organize", "licence": "license (verb/US noun)",
    # added after a gutter build shipped 20x "storey" (mostly in ALT text,
    # which is exactly where it goes unread) and one "maths" in body copy.
    "storey": "story", "storeys": "stories", "maths": "math", "whilst": "while",
    "grey": "gray", "kerb": "curb", "tyre": "tire", "metre": "meter",
    "practise": "practice (verb)", "analyse": "analyze", "towards": "toward",
}
DIGS = [
    "most companies", "other companies", "unlike other", "anyone who tells you",
    "is guessing", "easiest to sell", "we would rather tell you no",
    "plenty of companies", "nobody else", "that other people subcontract",
    "cheap competitors", "the other guys",
]
SELF = [
    "being straight", "we have actually", "the truth about it", "and we do them ourselves",
    "this is not a stock photo", "that is the whole advantage", "genuinely annoying",
    "a striking number", "the whole product",
]
SPELLED = [
    "one hundred", "two hundred", "three hundred", "four hundred", "five hundred",
    "six hundred", "seven hundred", "eight hundred", "nine hundred", "thousand reviews",
]


def visible_text(s: str) -> str:
    s = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", s)
    return html.unescape(re.sub(r"<[^>]+>", " ", s))


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else ".")
    allow_uk = "--uk" in sys.argv
    _SKIP = {'dist','node_modules','.git','.netlify','build','_tools','tools',
         'generator','qa','screenshots','shots','tmp','originals','raw','source'}
    # rglob, not glob: every multipage build puts pages in directories, and a flat
    # glob read 2 of 21 on a real client site while printing a confident verdict.
    files = sorted(p for p in root.rglob("*.html")
                   if not (_SKIP & set(p.relative_to(root).parts[:-1])))
    print(f"auditing {len(files)} page(s) in {root.resolve()}")
    if not files:
        print("FAIL: no HTML found. Wrong directory?")
        return 2

    findings: list[str] = []
    for f in files:
        s = f.read_text()
        txt = visible_text(s).lower()

        # A clause-final "it is" must not contract. "how high it's and which size"
        # shipped on a homepage FAQ and reads as a typo; it is the inverse of the
        # uncontracted-prose problem and no other gate looks for it.
        for m in re.finditer(r"\b(it's|that's|there's|he's|she's)\s+(and|or|but|,|\.)", txt):
            findings.append(f"{f.name}: broken contraction \"{m.group(0).strip()}\" -- a "
                            f"clause-final 'is' cannot contract")
        # ...and the opposite: prose that never got contracted at all. Skips
        # quoted material, which is verbatim and must never be rewritten.
        _q = re.sub(r"(?is)<blockquote.*?</blockquote>", " ", s)
        # A customer review is verbatim and must NEVER be rewritten, and most of
        # this fleet marks quotes with typographic quote marks inside a <p>, not
        # with <blockquote>. Stripping only the tag flagged "We will definitely be
        # using..." from a real Google review on two pages -- acting on that would
        # have been fabrication. Strip entity and literal curly quotes too.
        _q = re.sub(r"(?s)&ldquo;.*?&rdquo;", " ", _q)
        _q = re.sub(r"(?s)\u201c.*?\u201d", " ", _q)
        # Mark BLOCK boundaries with a pilcrow before stripping tags, so the
        # clause-final guard below can see where a sentence actually ends.
        # Inline tags (<b>, <em>, <a>) must NOT become boundaries or "we are
        # <em>here</em>" reads as clause-final and gets wrongly flagged.
        _q = re.sub(r"(?is)</?(p|h[1-6]|li|td|th|div|section|article|figcaption|"
                    r"blockquote|dt|dd|tr|ul|ol|br)\b[^>]*>", " \u00b6 ", _q)
        _qt = visible_text(_q)
        # "have" only counts when it is a PERFECT AUXILIARY, i.e. immediately
        # before a past participle. Flagging it bare produced four wrong hits on
        # one page and each would have been a WRONG edit if acted on:
        #   "we have no reviews"     possession, cannot contract
        #   "we have to go"          obligation; "we've to go" is not English
        #   "every photo we have,"   clause-final, never contracts
        #   "We have. Storm calls"   clause-final again
        # A gate that tells you to break the copy is worse than no gate.
        _PART = (r"been|done|seen|had|got|gotten|made|worked|built|taken|run|kept|"
                 r"put|left|told|given|found|hauled|loaded|cleared|shown|gone|come")
        for pat in (r"\bwe have (?=(?:" + _PART + r")\b)", r"\bwe will\b", r"\bwe are\b", r"\bdo not\b",
                    r"\bdoes not\b", r"\bcannot\b", r"\bwill not\b", r"\bwe would\b",
                    r"\bthere is\b", r"\bit will\b", r"\bthat is\b", r"\byou will\b"):
            for m in re.finditer(pat, _qt, re.I):
                # A clause-final "is"/"are" CANNOT contract -- "there's" needs
                # something after it. Three real examples that were flagged and
                # would each have been a wrong edit:
                #   "<h3>Where we are</h3>"                  block boundary
                #   "how much material there is and where"   conjunction
                #   "the cheapest finish there is and on"    conjunction
                # Same discipline the "have" rule above already gets.
                _after = _qt[m.end():m.end() + 24].lstrip()
                if re.match(r"(?i)^(\u00b6|[.,;:!?)\]]|and\b|or\b|but\b|$)", _after):
                    continue
                # An EMBEDDED INTERROGATIVE does not contract either. "How far we
                # are from you" is correct English and "how far we're from you"
                # reads as a typo -- same family as the clause-final guard above,
                # but the giveaway is the wh-phrase BEFORE the subject, not the
                # punctuation after it. Real heading on a live client site.
                _before = _qt[max(0, m.start() - 34):m.start()]
                if re.search(r"(?i)\bhow\s+(far|much|long|many|big|old|soon|deep|"
                             r"wide|heavy|full|quickly)\s+$", _before):
                    continue
                findings.append(f"{f.name}: uncontracted \"{m.group(0)}\" -- reads as AI copy "
                                f"(...{_qt[max(0,m.start()-30):m.end()+20].strip()}...)")

        for m in re.finditer(r"&amp;(amp|lt|gt|quot|#\d+|[a-z]{2,8});", s):
            findings.append(f"{f.name}: double-escaped entity '{m.group(0)}' "
                            f"(renders literally in the tab and in social previews)")

        for m in re.finditer(r'(?:href|src)="[^"]*\?v=(["&])', s):
            findings.append(f"{f.name}: EMPTY cache buster '?v=' -- the key never "
                            f"changes, so returning visitors keep a stale asset forever")
        for m in re.finditer(r"__[A-Z][A-Z0-9_]{2,}__", s):
            findings.append(f"{f.name}: unreplaced build token {m.group(0)}")

        if not allow_uk:
            for uk, us in UK.items():
                n = len(re.findall(rf"(?<![a-z]){uk}(?![a-z])", txt))
                if n:
                    findings.append(f"{f.name}: {n}x British '{uk}' (US: {us})")

        for d in DIGS:
            if d in txt:
                findings.append(f"{f.name}: competitor dig -- \"{d}\"")
        for d in SELF:
            if d in txt:
                findings.append(f"{f.name}: self-congratulating copy -- \"{d}\"")
        for d in SPELLED:
            if d in txt:
                findings.append(f"{f.name}: spelled-out number -- \"{d}\" (use the numeral)")

        for m in re.finditer(r'data-count="([^"]*)"[^>]*>([^<]*)<', s):
            shown = m.group(2).strip().replace(",", "").rstrip("+%")
            if shown in ("0", ""):
                findings.append(f"{f.name}: count-up renders '{m.group(2).strip()}' in the "
                                f"MARKUP -- a crawler indexes that as the real number")

        # a year must not be thousands-grouped: 2007 -> "2,007" reads as a typo
        for m in re.finditer(r">([12]),(\d{3})<", s):
            findings.append(f"{f.name}: '{m.group(1)},{m.group(2)}' looks like a grouped YEAR")

    for x in findings:
        print("  -", x)
    print(f"\n{len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
