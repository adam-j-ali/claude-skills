#!/usr/bin/env python3
"""Voice, small-type and stylesheet-asset gate. Site-agnostic; run on any build.

    python3 audit-voice-and-type.py <site-dir-or-dist> [--fleet ~/money]

Three checks, each from a defect that shipped (the truck client, 2026-08-18):

  VOICE  the site must speak AS the business, to a customer. Not about the page,
         not about what reviewers wrote, not naming a customer. All three rules
         were already written down and shipped broken anyway, which is why this
         exists as a gate rather than a note.

  TYPE   small tracked uppercase is the hardest thing on a page to read, and
         tracking is a bigger tax than size. Also flags text colours that sit
         outside the declared palette -- near-identical one-off greys are what
         makes a design read as arbitrary.

  CSS    every url() in a shipped stylesheet must resolve RELATIVE TO THAT
         STYLESHEET. The fleet pruner resolved them against the site root and
         deleted 7 of 10 font files from a dist.

Exit 1 on any HIGH finding. Prints what it inspected BEFORE its verdict, because
a gate that cannot see its subject reads exactly like a gate that passed.
"""
from __future__ import annotations
import argparse, os, re, sys

# --- voice ------------------------------------------------------------------
# Customer quotes are verbatim and are stripped before any of this runs.
VOICE = {
    "\"it isn't X, it's Y\"":
        r"\b(?:isn&rsquo;t|isn't|is not|are not|was not|aren&rsquo;t|wasn&rsquo;t)\b"
        r"[^.<]{0,70}?,\s*(?:it|that|they|this)\b",
    "points at the page itself":
        r"\b(?:quotes?|reviews?|list|routes?|photos?|cards?|options?|sections?)\s+(?:below|above)\b"
        r"|\bshown (?:above|below)\b|\bread the rest\b|\bscroll (?:down|up)\b"
        r"|\b(?:click|tap|hover)\s+(?:any|one|them|each)\b"
        # "the" only before an on-screen noun: "Tap the shell until it cracks" is a stone crab
        # instruction, and flagging it was the first finding on a seafood market (2026-09-23)
        r"|\b(?:click|tap|hover)\s+the\s+(?:\w+\s+)?(?:card|button|link|photo|picture|image|tab|pin|dot"
        r"|map|tile|arrow|icon|row|chip|bubble|box|menu|thumbnail)s?\b"
        r"|\bany of them\b|\bcollected here\b|\bwhat is (?:collected|shown|listed) here\b",
    "talks about a customer or reviewer":
        r"\b(?:one|a|another)\s+(?:customer|reviewer|client)\s+(?:\w+\s+){0,2}"
        r"(?:review|rating|left|gave|sent|posted)\b"
        r"|\b(?:his|her|their)\s+review\b|\bsaid so in\b|\bwrote (?:this|it) up\b"
        r"|\bcustomers write\b"
        # an auxiliary between the noun and the participle: "a customer HAS WRITTEN about"
        r"|\b(?:a|one|another|our|some|several|many)\s+(?:customer|client|reviewer)s?\s+"
        r"(?:\w+\s+){0,2}(?:wrote|writ\w+|said|says?|tell|tells|told|mention\w*|describ\w*"
        r"|call\w*|put|puts)\b",
    # NEW 2026-08-22 (the junk-removal client). Every "the reviews say X" shape got past the rule above,
    # because none of them contain the word "customer". Four shipped on one site.
    "narrates the reviews":
        r"\b(?:the\s+|our\s+|\d+\s+of\s+(?:our|the)\s+|one\s+of\s+(?:our|the)\s+)?reviews?\s+"
        r"(?:keep|keeps|often|always|mention\w*|name[sd]?|say|says|call\w*|describ\w*|talk\w*"
        r"|tell\w*|put|puts|sum\w*)\b"
        r"|\breviewers?\b"
        r"|\bpeople\s+(?:write|wrote|keep\s+saying)\b"
        r"|\baccording to (?:our|the) reviews?\b",
    # The hardest one, and the one that fooled ME: strip the attribution off a
    # review and retell its detail in the first person and it is STILL that review.
    # "A customer wrote we honored the price on a two ton safe" became "you still
    # pay what we quoted" -- one customer's outcome restated as a company guarantee.
    # Adam, 2026-08-22: "talking about a specific case or person or review is super
    # unprofessional and should almost never be done."
    "a single job used as a claim":
        # the superlative only counts when a SPECIFIC job follows it -- "the heaviest
        # single item we've carried: a safe". "charged like the worst thing in it" is
        # a pricing explanation and was a false positive on the first fleet run.
        r"\bthe (?:heaviest|biggest|largest|toughest|hardest|strangest|oddest|weirdest)\s+"
        r"(?:single\s+)?(?:item|job|load|one)\b[^.<]{0,60}?[:\u2014]"
        r"|\bwe (?:once|recently) \w+"
        r"|\bfor the price (?:originally|first) quoted\b"
        r"|\byou still pay what we quoted\b",
    "uncontracted auxiliary":
        # ...and not after a question word either: the word has moved out of the verb's slot,
        # so "how far we are from you" and "what it is and what it costs" cannot contract
        # ("how far we're from you" is not English). Both were false positives on the junk-removal client.
        r"(?<!\bwhat )(?<!\bwhere )(?<!\bhow far )(?<!\bhow much )(?<!\bhow many )(?<!\bwho )(?<!\bwhich )"
        r"\b(?:do not|does not|did not|will not|would not|is not|are not|was not|were not"
        r"|cannot|it is|that is|we are|you are|they are|we will|you will|there is)\b"
        # ...unless it ends its clause, where English will not contract it: "Ready when you
        # are", "How far you are from us" is fine uncontracted only mid-clause (¶ = block end)
        r"(?!\s*(?:[.!?,;:¶]|$))",
}
# a NEGATED contraction is fine clause-final ("no, it isn't."); a copula one is not
# literal ’ too: a site that writes its apostrophes as characters never matched the entity-only
# form, so this check was silently off there. ’s only after a pronoun, or a possessive fires.
COPULA_FINAL = re.compile(
    r"\b(?:(?:it|that|there|here|what|who|where|he|she)(?:&rsquo;|’)s|\w+(?<!n)(?:&rsquo;|’)(?:re|ll|ve|d|m))\b"
    r"\s*(?:[.!?,;:¶]|</)", re.I)

# text that is deliberately page-referential
# A heading that LABELS the reviews block beneath it is ordinary UX writing, the
# same carve-out a caption on a control gets. It was the single biggest false
# positive on the 2026-08-22 fleet run.
LABEL_IDIOMS = (
    "what our customers say", "what customers say", "what people say",
    "what our clients say", "what people wrote", "what customers wrote",
    "in their words", "what people say about us",
)
EXEMPT_LINES = ("Nothing on this page is a price quote.",)
# Legal / disclaimer text is deliberately formal and deliberately page-referential.
# On the first fleet run 82 of 649 findings were this one paragraph.
EXEMPT_BLOCK = re.compile(
    r"(?:This (?:site|page) is (?:an? )?(?:unofficial|independent|demonstration)"
    r"|is not affiliated with|not endorsed by|Nothing on this page)"
    r"[\s\S]{0,400}?(?:\.|$)", re.I)

# 14px since Oct 13 2026 (Adam), the craft floor; .85rem (13.6px) labels now fail.
MIN_LABEL_PX = 14
MAX_TRACKING_EM = 0.12


def strip(html: str) -> str:
    """Visible copy in OUR voice, with markup line-wrapping collapsed.

    Collapsing first is load-bearing: a sentence split across three source lines
    otherwise never matches and the page is reported clean.
    """
    h = re.sub(r"<(script|style|svg|noscript)[\s\S]*?</\1>", " ", html, flags=re.I)
    # <q> and <blockquote> are someone else's words, verbatim by definition: a review carousel
    # whose quote marks come from CSS put 13 customers' sentences into this report (2026-09-23)
    h = re.sub(r"<(q|blockquote)\b[^>]*>[\s\S]*?</\1>", " \u00b6 ", h, flags=re.I)
    # a block's end is a clause end: mark it, or "Ready when you are" runs into the next heading
    h = re.sub(r"</(?:p|h[1-6]|li|div|span|a|small|b|figcaption|td|th|button|label|dt|dd|summary)>", " \u00b6 ", h, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", h)
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"&ldquo;.*?&rdquo;", " ", t)      # their words
    t = re.sub(r"[“].*?[”]", " ", t)
    for e in EXEMPT_LINES:
        t = t.replace(e, " ")
    t = EXEMPT_BLOCK.sub(" ", t)
    return t


# folders that hold working files, or a second copy of the site, never the pages themselves
SKIP_DIRS = {"dist", "node_modules", "research", "build", "qa", "video", "src", "assets", "og", "media"}


def audit(root: str):
    high, low, seen = [], [], {}
    # walk subfolders: a multi-page build keeps its pages at claws/index.html and the like, and a
    # top-level-only listing checked 2 of 7 pages on one (2026-09-23) while reporting clean
    pages = []
    if os.path.isdir(root):
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
            pages += [os.path.relpath(os.path.join(dirpath, f), root) for f in files if f.endswith(".html")]
        pages.sort()
    if not pages:
        print(f"  {root}: NO HTML FOUND -- wrong directory, not a clean site")
        return ["no html"], []

    for f in pages:
        body = strip(open(os.path.join(root, f), encoding="utf-8", errors="ignore").read())
        for label, pat in VOICE.items():
            bucket = low if label == "uncontracted auxiliary" else high
            for m in re.finditer(pat, body, re.I):
                # a heading that labels the reviews block beneath it is UX writing
                ctx = body[max(0, m.start() - 20):m.end() + 20].lower()
                if any(idiom in ctx for idiom in LABEL_IDIOMS):
                    continue
                bucket.append(f"{f}: {label} -> {body[max(0,m.start()-42):m.end()+30].strip()!r}")
        for m in COPULA_FINAL.finditer(body):
            high.append(f"{f}: contraction ends a clause -> {body[max(0,m.start()-42):m.end()+8].strip()!r}")

    # --- type + palette, from the stylesheets the site actually ships ---------
    sheets = []
    for dirpath, _d, files in os.walk(root):
        for fn in files:
            if fn.endswith(".css"):
                sheets.append(os.path.join(dirpath, fn))
    css = "\n".join(open(s, encoding="utf-8", errors="ignore").read() for s in sheets)
    inline = "\n".join(
        "\n".join(re.findall(r"<style[^>]*>([\s\S]*?)</style>",
                             open(os.path.join(root, f), encoding="utf-8", errors="ignore").read(), re.I))
        for f in pages)
    css_all = css + "\n" + inline

    loose = {}
    for m in re.finditer(r"letter-spacing:\s*\.(\d+)em", css_all):
        em = float("0." + m.group(1))
        if em > MAX_TRACKING_EM:
            loose[em] = loose.get(em, 0) + 1
    if loose:
        detail = ", ".join(f"{em}em x{n}" for em, n in sorted(loose.items(), reverse=True))
        low.append(f"{sum(loose.values())} rule(s) track looser than {MAX_TRACKING_EM}em: {detail}")
    for m in re.finditer(r"--t-xs:\s*([\d.]+)rem", css_all):
        px = float(m.group(1)) * 16
        if px < MIN_LABEL_PX:
            high.append(f"--t-xs is {px:.1f}px; label text under {MIN_LABEL_PX}px measured as unreadable")
    palette = {c.lower() for c in re.findall(r"--[a-z0-9-]+:\s*(#[0-9a-fA-F]{3,8})", css_all)}
    strays = {m.group(1).lower() for m in re.finditer(r"(?<![-a-z])color:\s*(#[0-9a-fA-F]{6})", css_all)}
    strays -= palette | {"#ffffff", "#000000"}
    if len(strays) > 2:
        low.append(f"{len(strays)} one-off text colours outside the palette: {sorted(strays)[:8]}")

    # --- every url() in a stylesheet resolves, relative to that stylesheet ----
    refs = miss = 0
    for sheet in sheets:
        d = os.path.dirname(sheet)
        for u in re.findall(r"url\(([^)]+)\)", open(sheet, encoding="utf-8", errors="ignore").read()):
            u = u.strip("\"' ").split("?")[0]
            # url(#id) is an in-document SVG reference (gradient, filter, clipPath),
            # not a file. Treating it as one flagged a correct site three times.
            if u.startswith(("data:", "http", "//", "#")):
                continue
            refs += 1
            target = os.path.join(root, u.lstrip("/")) if u.startswith("/") else os.path.join(d, u)
            if not os.path.exists(target):
                miss += 1
                high.append(f"{os.path.relpath(sheet, root)} asks for {u} which is not there")
    seen.update(pages=len(pages), sheets=len(sheets), cssrefs=refs, cssmiss=miss)
    print(f"  {root}: {len(pages)} page(s), {len(sheets)} stylesheet(s), {refs} css url() ref(s)")
    return high, low


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", nargs="?", default=".")
    ap.add_argument("--fleet", help="scan every */dist under this directory")
    a = ap.parse_args()

    targets = []
    if a.fleet:
        base = os.path.expanduser(a.fleet)
        for name in sorted(os.listdir(base)):
            d = os.path.join(base, name, "dist")
            if os.path.isdir(d):
                targets.append(d)
        print(f"fleet: {len(targets)} site(s) with a dist/ under {base}\n")
    else:
        t = os.path.expanduser(a.target)
        targets = [os.path.join(t, "dist") if os.path.isdir(os.path.join(t, "dist")) else t]

    tot_h = tot_l = 0
    for t in targets:
        high, low = audit(t)
        for h in high: print(f"    HIGH {h}")
        unc = [l for l in low if "uncontracted auxiliary" in l]
        for l in low:
            if l not in unc: print(f"    LOW  {l}")
        if unc:
            print(f"    LOW  {len(unc)} uncontracted auxiliary(ies) -- house style is contractions")
            for l in unc[:2]: print(f"           e.g. {l.split(' -> ',1)[-1][:110]}")
        tot_h += len(high); tot_l += len(low)
    print(f"\n{tot_h} high, {tot_l} low across {len(targets)} target(s)")
    sys.exit(1 if tot_h else 0)


main()
