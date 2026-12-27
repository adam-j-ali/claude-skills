#!/usr/bin/env python3
"""Scan drafts and source files for AI tells and for breaks of the house rules in SKILL.md.

Two strengths of finding: "hard" is a house rule (contractions, no em dash, the filler list, no "it isn't X,
it's Y", no comma chains, no exclamation marks, no emoji); "soft" is the merged catalogue's word, phrase,
structure, punctuation and format lists (references/patterns.md). Change the lists below to match your own rules.

Usage:
  voice-check.py <file> [<file or folder>...] [--json] [--hard-only] [--legal]

  .pptx .docx               slide or paragraph text (as before)
  .txt .md .markdown .eml   paragraph by paragraph, with line numbers
  .mdx                      as Markdown, minus code fences, imports, JSX tags and blockquotes
                            (quoted material); frontmatter title and description are checked
  .tsx .ts .jsx .js         the prose people see: JSX text, prose attributes, prose strings
                            (voice-extract.cjs, through the project's own TypeScript parser)
  .html .htm .json .py      visible text, string values, string literals (docstrings skipped)

  A folder is walked for those types, skipping node_modules, build output and tests.
  --hard-only   only the house rules (the "hard" ones)
  --legal       a legal document: formal register, so uncontracted words aren't findings
  --json        one JSON list of findings on stdout

Exit 1 when anything is found, 0 on a clean pass, 2 on a usage error.
"""
from __future__ import annotations

import argparse
import ast
import html as html_lib
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- the house rules (hard)

CONTRACT = {
    r"\bit is\b": "it's", r"\bthat is\b": "that's", r"\bthere is\b": "there's",
    r"\byou are\b": "you're", r"\bwe are\b": "we're", r"\bthey are\b": "they're",
    r"\bdo not\b": "don't", r"\bdoes not\b": "doesn't", r"\bdid not\b": "didn't",
    r"\bcan not\b": "can't", r"\bcannot\b": "can't", r"\bwill not\b": "won't",
    r"\bis not\b": "isn't", r"\bare not\b": "aren't", r"\bwas not\b": "wasn't",
    r"\bhas not\b": "hasn't", r"\bhave not\b": "haven't", r"\bwould not\b": "wouldn't",
    r"\bshould not\b": "shouldn't", r"\bcould not\b": "couldn't", r"\byou will\b": "you'll",
    r"\bi am\b": "I'm", r"\bi will\b": "I'll", r"\bwe will\b": "we'll", r"\bthey will\b": "they'll",
    r"\bit will\b": "it'll", r"\bthat will\b": "that'll",
    # "here is" contracts where it opens a clause ("Here is the link"), never in "Nothing here is legal advice"
    r"(?:^|[.?!:;(\"]\s*)here is\b": "here's",
    r"\blet us\b": "let's",
    r"\bhad not\b": "hadn't", r"\bwere not\b": "weren't", r"\bmust not\b": "mustn't",
    r"\b(?:i|you|we|they) have (?:been|seen|made|done|had|got|gotten|read|sent|found|[a-z]+ed)\b": "I've / you've / we've / they've",
    r"\b(?:i|you|we|they) would\b": "I'd / you'd / we'd / they'd",
}
# "What is PERM?" is often the very phrase people search, so these two are soft
CONTRACT_SOFT = {r"\bwhat is\b": "what's", r"\bwho is\b": "who's"}
# English can't contract a verb that ends its clause: "what it is.", "as they are,", "that is, ..."
CLAUSE_END = re.compile(r"\s*(?:[.,;:!?)\]”\"]|$)")

# the house filler list, word-bounded ("test harness" isn't filler)
FILLER = {
    "it's worth noting": r"\bit's worth noting\b", "worth noting": r"\bworth noting\b",
    "in today's": r"\bin today's\b", "dive into": r"\bdiv(?:e|es|ed|ing) into\b",
    "delve": r"\bdelv(?:e|es|ed|ing)\b", "tapestry": r"\btapestr(?:y|ies)\b",
    "testament to": r"\btestament to\b", "navigating the complexities": r"\bnavigating the complexities\b",
    "robust": r"\brobust(?:ly|ness)?\b", "seamless": r"\bseamless(?:ly)?\b",
    "elevate": r"\belevat(?:e|es|ed|ing)\b", "unlock": r"\bunlock(?:s|ed|ing)?\b",
    "leverage": r"\bleverag(?:e|es|ed|ing)\b", "game-changer": r"\bgame-chang\w*",
    "cutting-edge": r"\bcutting-edge\b", "state-of-the-art": r"\bstate-of-the-art\b",
    "revolutionary": r"\brevolutionar(?:y|ize|izes|ized|izing)\b", "harness": r"\bharness(?:es|ed|ing)?\b",
    "empower": r"\bempower(?:s|ed|ing|ment)?\b", "journey": r"\bjourneys?\b",
    "at the end of the day": r"\bat the end of the day\b", "when it comes to": r"\bwhen it comes to\b",
    "plays a crucial role": r"\bplays? a crucial role\b", "plays a vital role": r"\bplays? a vital role\b",
    "a wide range of": r"\ba wide range of\b", "ensure that you": r"\bensure that you\b",
}
# technical terms that contain a filler or listed word; removed before the word lists run
TECH_TERMS = [r"\btest harness(?:es)?\b", r"\brobust (?:standard errors|estimators?|regressions?)\b"]

SELF_NARRATION = ["this slide", "this deck", "as you can see", "the reason this",
                  "in this section", "below you", "above you", "we chose", "art direction",
                  "palette", "typeface", "this is not a stock"]
# "this page" narrates a deck or a document; on a web page it points at what the reader sees
SELF_NARRATION_DOCS = ["this page"]
# confident generalisations about the audience: pure AI-slop signature
CROWD = [r"\beveryone (remembers|forgets|knows|thinks)\b", r"\bpeople (forget|often|tend to)\b",
         r"\bmost (people|students)\b", r"\bstudents (often|always|usually)\b",
         r"\bis the one people\b", r"\bwe all know\b"]
# "the video shows" where the reader can see it: point with the demonstrative, "this video shows"
POINT_THE = re.compile(r"\bthe\s+(?:short\s+|quick\s+|attached\s+|new\s+|full\s+)?(video|clip|film|picture|photo|image|"
                       r"chart|graph|screenshot|banner|map|table|thumbnail|diagram|figure)\s+"
                       r"(below|above|here|shows?|explains?|walks|covers?|takes)\b")
# "X, not Y", "it isn't X, it's Y", and its other forms
NOT_Y = [
    r",\s*not\s+(a|an|the|one|two|just|only|the individual)\b",
    r"\bis(n't| not)\s+(just\s+)?(a|an|the)\b[^.]{0,40}\bit'?s\b",
    r"\bit's not (?:just |only |merely )?[^.]{1,60}, it's\b",
    r"\bisn't (?:just |only )?[^.]{1,40}, it's\b",
    r"\bnot (?:just|only|merely) [^.]{1,60}\bbut (?:also )?",
    r"\b(?:doesn't|does not) mean [^.]{1,80}\. it means\b",
    r"\bnot because [^.]{1,60}\. because\b",
    r"\bstops being [^.]{1,40} and starts being\b",
]
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⬀-⯿\U0001F000-\U0001F2FF️]")
ALLOWED_BANG = [r"\bcongrats!", r"\bmean a lot!"]

# ---------------------------------------------------------------- the human-voice skill's lists (soft)
# From references/patterns.md, each one tested in test_voice_check.py. T12 is narrowed to the
# "What X is Y." form (the bare rule caught every sentence opening on "When"), and the placeholder rule made
# lowercase and link-free ("[Add a case](...)" is link text).

WORDS = [
    r"\badditionally\b", r"\balign(?:s|ed|ing)? with\b", r"\bbolster(?:s|ed|ing)?\b",
    r"\bcrucial\b", r"\bdeep dive\b", r"\benduring\b", r"\benhanc(?:e|es|ed|ing)\b",
    r"\bgarner(?:s|ed|ing)?\b", r"\binterplay\b", r"\bintricac(?:y|ies)\b", r"\bintricate\b",
    r"\bmeticulous(?:ly)?\b", r"\bpivotal\b", r"\bshowcas(?:e|es|ed|ing)\b",
    r"\bunderscor(?:e|es|ed|ing)\b", r"\bvibrant\b", r"\brealm\b", r"\bparadigm\b",
    r"\bembark(?:s|ed|ing)?\b", r"\bbeacon\b", r"\bcomprehensive\b", r"\bnestled\b",
    r"\bthriving\b", r"\bbustling\b", r"\bever-evolving\b", r"\bdaunting\b",
    r"\bholistic(?:ally)?\b", r"\bactionable\b", r"\bimpactful\b", r"\blearnings\b",
    r"\bthought leader(?:s|ship)?\b", r"\bbest practices\b", r"\bsynerg(?:y|ies)\b",
    r"\bwatershed moment\b", r"\bunpack(?:s|ed|ing)?\b", r"\bhits? different(?:ly)?\b",
    r"\butiliz(?:e|es|ed|ing|ation)\b", r"\bin order to\b", r"\bdue to the fact that\b",
    r"\bcommenc(?:e|es|ed|ing)\b", r"\bascertain\b", r"\bendeavou?r(?:s)?\b",
    r"\bserves as\b", r"\bstands as\b", r"\bboasts?\b",
    r"\bgenuinely\b", r"\btruly\b", r"\bliterally\b", r"\bquite frankly\b",
    r"\bgonna\b", r"\bwanna\b", r"\bgotta\b", r"\blowkey\b",
]
CLUSTER = [
    r"\bnavigat(?:e|es|ed|ing)\b", r"\bfoster(?:s|ed|ing)?\b", r"\bunleash(?:es|ed|ing)?\b",
    r"\bstreamlin(?:e|es|ed|ing)\b", r"\bspearhead(?:s|ed|ing)?\b", r"\bresonat(?:e|es|ed|ing)\b",
    r"\bfacilitat(?:e|es|ed|ing)\b", r"\bunderpin(?:s|ned|ning|nings)?\b", r"\bnuanced\b",
    r"\bmultifaceted\b", r"\becosystem\b", r"\bmyriad\b", r"\bplethora\b",
    r"\bencompass(?:es|ed|ing)?\b", r"\bcatalyz(?:e|es|ed|ing)\b", r"\breimagin(?:e|es|ed|ing)\b",
    r"\bgalvaniz(?:e|es|ed|ing)\b", r"\baugment(?:s|ed|ing)?\b", r"\bcultivat(?:e|es|ed|ing)\b",
    r"\billuminat(?:e|es|ed|ing)\b", r"\belucidat(?:e|es|ed|ing)\b", r"\bcornerstone\b",
    r"\bparamount\b", r"\bpoised\b", r"\bburgeoning\b", r"\bnascent\b", r"\bquintessential\b",
    r"\boverarching\b", r"\bdeeply (?:rooted|committed|integrated|embedded)\b",
]
PHRASES = [
    # chatbot residue and disclaimers
    r"\bgreat question\b", r"\bi hope this helps\b", r"\bfeel free to reach out\b",
    r"\blet me know if you (?:need|have) anything\b", r"\byou're absolutely right\b",
    r"\bwould you like me to\b", r"\bas of my last (?:update|training)\b",
    r"\bbased on (?:the )?available information\b", r"\bwhile specific details are limited\b",
    # throat-clearing and crutches
    r"\bhere's the thing\b", r"\bhere's what you need to know\b",
    r"\blet's (?:dive|explore|take a look|break (?:this|it) down|unpack)\b",
    r"\bthe truth is\b", r"\bit turns out\b", r"\blet me be clear\b", r"\bwithout further ado\b",
    r"\breal talk\b", r"^honestly\?", r"^look,", r"\blet that sink in\b", r"\bread that again\b",
    r"\bfull stop\.", r"\bmake no mistake\b", r"\bthat's the real win\b", r"\bthat distinction matters\b",
    # filler and signposting
    r"\bit's important to note\b", r"\bin terms of\b", r"\bthe reality is\b",
    r"\bin this article\b", r"\blet me walk you through\b", r"\bas we'll see\b",
    r"\bthe rest of this (?:essay|post|article)\b", r"\bthe table below\b",
    # sayings, significance, sales
    r"\bat its core\b", r"\bthe real question is\b", r"\bwhat really matters\b",
    r"\bthe heart of the matter\b", r"\bis the (?:language|currency|architecture) of\b",
    r"\bpivotal moment\b", r"\bthe future looks bright\b", r"\bonly time will tell\b",
    r"\bexciting times ahead\b", r"\bsets? the stage for\b", r"\bcontinues to thrive\b",
    r"\breflects a broader\b", r"\bindelible mark\b", r"\bbreathtaking\b", r"\bmust-visit\b",
    r"\bin the heart of\b", r"\bworld-class\b", r"\bbest-in-class\b", r"\bgroundbreaking\b",
    # borrowed authority and hedge stacks
    r"\bexperts (?:believe|say|agree|argue)\b", r"\bstudies (?:show|suggest)\b",
    r"\bresearch (?:shows|suggests)\b", r"\bindustry (?:leaders|reports)\b",
    r"\bindependent testing\b", r"\bcould (?:potentially|possibly)\b", r"\bmay eventually\b",
    r"\bmight (?:arguably|potentially)\b",
    # templates, share frames, staged moves
    r"\bwhether you're an? .{1,40} or an? \b", r"\bi recently had the pleasure\b",
    r"^meet [a-z]\w+, your new\b", r"^think [a-z]\w+ meets\b", r"\bworth your time:",
    r"\bdon't sleep on\b", r"\bthank me later\b", r"\bkeep coming back to\b",
    r"\bcan't stop thinking about\b", r"\bwhat surprised me most\b",
    r"\b(?:hot take|pro tip|fun fact|unpopular opinion)\b", r"\((?:yes|no), (?:really|seriously)\)",
    r"\*(?:checks notes|chef's kiss|mic drop)\*", r"\bi want to be upfront\b",
    r"\bto be fully transparent\b", r"\bi'm not saying\b", r"\bdon't get me wrong\b",
    r"\ba tempting approach would be\b", r"\bsome might say\b",
    r"(?:^|[.?]\s)(?:the catch|the kicker|the result|the best part|plot twist)[?:]",
    r"\bimagine a world where\b", r"\bpicture a future\b", r"\bin a world where\b",
    r"\bnobody talks about\b", r"\beveryone's missing\b", r"\bwhile everyone else\b",
    # reply lines that read false (P13)
    r"\bmade my day\b", r"\bgreat move\b",
]
STRUCTURES = {
    r", no (?:guessing|fuss|hassle|surprises)\.": "staged \"no fuss\" ending (T1)",
    r"\bno \w+(?: \w+)?, no \w+(?: \w+)?, (?:and )?no \w+": "negation chain (T2)",
    r"\bit (?:didn't|wasn't) [^.]{1,30}\. it (?:didn't|wasn't)\b": "negation chain (T2)",
    r"\?\s+(?:yes|no|also yes)\.": "self-answered question (T4)",
    r"\w; \w": "semicolon in prose (U5)",
}
# T12, a statement opening on a Wh- clause, narrowed to the pseudo-cleft "What matters is the date."
WH_OPENER = re.compile(r"^(?:what|why|how) [^?,]{1,60} (?:is|was|are|were) [^?]*\.$")
PUNCT_HARD = {
    r"\s--\s": "double hyphen used as a dash",
    r"[A-Za-z]\s*–\s*[A-Za-z]": "en dash joining words",
    r"\d\s*–\s*\d": "en dash range (write \"to\")",
}
PUNCT_PLAIN = {  # Markdown and plain text only
    r"[“”‘]": "curly quote in plain text",
}
ARROWS = re.compile(r"[←-⇿]")
FORMAT_LINE = {  # raw Markdown lines
    r"^\s*[-*] \*\*[^*]{1,30}\.\*\* ": "period after a bold list label (U6)",
    r"^\s*[-*] \*\*[^*]+:\*\*": "bold label on a list item (F1)",
    r"^#+ .*[←-⇿]": "arrow in a heading (F2)",
    r"(?i)^#+ (?:overview|key points|summary|conclusion|introduction)\s*$": "generic heading (F4)",
}
FORMAT_ANY = {
    r"\bciteturn\d|\bcontentReference\[oaicite|\[attached_file:\d+\]|\boai_citation\b|\bgrok_card\b": "leaked chat markup (F9)",
    r"utm_source=(?:chatgpt\.com|copilot\.com|openai|claude\.ai|perplexity\.ai)|\breferrer=grok\.com": "chatbot link tag (F9)",
    r"\[(?:your|insert|enter|describe|specify|choose) [^\]]+\](?!\()": "placeholder left in (F10)",
    r"\b\d{4}-xx-xx\b": "placeholder date (F10)",
}

# ---------------------------------------------------------------- compiled

def _c(p: str, flags: int = re.I) -> re.Pattern:
    return re.compile(p, flags)

CONTRACT_RE = [(_c(p), fix) for p, fix in CONTRACT.items()]
CONTRACT_SOFT_RE = [(_c(p), fix) for p, fix in CONTRACT_SOFT.items()]
FILLER_RE = [(name, _c(p)) for name, p in FILLER.items()]
TECH_RE = [_c(p) for p in TECH_TERMS]
CROWD_RE = [_c(p) for p in CROWD]
NOT_Y_RE = [_c(p) for p in NOT_Y]
BANG_OK_RE = [_c(p) for p in ALLOWED_BANG]
WORDS_RE = [_c(p) for p in WORDS]
CLUSTER_RE = [_c(p) for p in CLUSTER]
PHRASES_RE = [(p, _c(p, re.I | re.M)) for p in PHRASES]
STRUCT_RE = [(_c(p), why) for p, why in STRUCTURES.items()]
PUNCT_HARD_RE = [(_c(p, 0), why) for p, why in PUNCT_HARD.items()]
PUNCT_PLAIN_RE = [(_c(p, 0), why) for p, why in PUNCT_PLAIN.items()]
FORMAT_LINE_RE = [(_c(p, 0), why) for p, why in FORMAT_LINE.items()]
FORMAT_ANY_RE = [(_c(p), why) for p, why in FORMAT_ANY.items()]
HASHTAG = re.compile(r"(?<!\S)#[a-z]\w+", re.I)

# ---------------------------------------------------------------- sentences

_ABBR = re.compile(r"\b(e\.g|i\.e|etc|vs|U\.S|Dr|Mr|Mrs|Ms|No|Inc|Ltd|Co|St|Ste|Jr|Sr|Jan|Feb|Mar|Apr|Jun|Jul|Aug|"
                   r"Sep|Sept|Oct|Nov|Dec|a\.m|p\.m|approx|fig|Fig|v)\.", re.I)
_DOT = "․"

def sentences(text: str) -> list[str]:
    protected = _ABBR.sub(lambda m: m.group(1).replace(".", _DOT) + _DOT, text)
    parts = re.split(r"(?<=[.?!])\s+(?=[\"“(\[]?[A-Z0-9])", protected)
    return [p.replace(_DOT, ".").strip() for p in parts if p.strip()]

def words(sentence: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’-]*", sentence)

_SUBJECTS = {"i", "you", "we", "they", "it", "he", "she", "this", "that", "there"}

def _list_item(part: str) -> bool:
    """A short noun item ("H-2A", "404 and error screens"), never a clause with its own subject ("we fix the bug")."""
    w = words(part)
    return len(w) <= 3 or (len(w) == 4 and w[0].lower() not in _SUBJECTS)

def comma_chain(sentence: str) -> bool:
    """Three or more commas joining separate thoughts; a list of short items is left alone (T7)."""
    s = re.sub(r"(?<=\d),(?=\d{3})", "", sentence)
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"\"[^\"]*\"|“[^”]*”", "Q", s)
    if re.search(r"\b(?:Ste|Suite|FL|CFR|U\.S\.C)\b|§", s):
        return False
    # a colon or semicolon starts a new clause: count the commas inside each one
    for clause in re.split(r"[;:]", s):
        parts = [p.strip() for p in clause.split(",")]
        if len(parts) < 4:
            continue
        inner = parts[1:-1]
        if sum(_list_item(p) for p in inner) >= 0.5 * len(inner):
            continue  # a list of short items
        return True
    return False

# ---------------------------------------------------------------- the scan

def scan_text(text: str, *, plain: bool = False, docs: bool = False, legal: bool = False,
              hard_only: bool = False) -> list[tuple[str, str]]:
    """Findings for one block of prose, as (level, why). `plain` is Markdown or plain text, `docs` a deck or document."""
    out: list[tuple[str, str]] = []
    hard = lambda why: out.append(("hard", why))
    soft = lambda why: (None if hard_only else out.append(("soft", why)))

    low = text.lower()
    for tech in TECH_RE:
        low = tech.sub(" ", low)

    if "—" in text:
        hard("em-dash")
    if EMOJI.search(text):
        hard("emoji")
    bang = re.sub(r"!=|!\[|<!--|!important", "", text)
    for ok in BANG_OK_RE:
        bang = ok.sub("", bang)
    if "!" in bang:
        hard("exclamation mark")
    for rx, why in PUNCT_HARD_RE:
        if rx.search(text):
            hard(why)
    if not legal:
        for rx, fix in CONTRACT_RE:
            for m in rx.finditer(low):
                if CLAUSE_END.match(low, m.end()):
                    continue
                hard(f"uncontracted (use \"{fix}\")")
                break
    for name, rx in FILLER_RE:
        if rx.search(low):
            hard(f"filler: \"{name}\"")
    for f in SELF_NARRATION + (SELF_NARRATION_DOCS if docs else []):
        if f in low:
            hard(f"narrates its own content: \"{f}\"")
    for rx in CROWD_RE:
        if rx.search(low):
            hard("unfounded claim about the audience")
    m = POINT_THE.search(low)
    if m:
        hard(f"point with \"this\": \"this {m.group(1)}\", not \"the {m.group(1)}\"")
    for rx in NOT_Y_RE:
        if rx.search(low):
            hard("banned \"X, not Y\" construction")
            break

    sents = sentences(text)
    for s in sents:
        if comma_chain(s):
            hard("comma chain: 3+ commas joining separate thoughts")
            break

    if hard_only:
        return out

    if not legal:
        for rx, fix in CONTRACT_SOFT_RE:
            if any(not CLAUSE_END.match(low, m.end()) for m in rx.finditer(low)):
                soft(f"uncontracted (use \"{fix}\")")
    for rx in WORDS_RE:
        m = rx.search(low)
        if m:
            soft(f"AI word: \"{m.group(0)}\"")
    found = {m.group(0) for rx in CLUSTER_RE for m in [rx.search(low)] if m}
    if len(found) >= 2:
        soft(f"AI words clustered: {', '.join(sorted(found))}")
    for p, rx in PHRASES_RE:
        if p.startswith("^"):
            if any(rx.search(s.lower()) for s in sents):
                soft(f"AI phrase: /{p}/")
        else:
            m = rx.search(low)
            if m:
                soft(f"AI phrase: \"{m.group(0)}\"")
    for rx, why in STRUCT_RE:
        if rx.search(low):
            soft(why)
    if any(WH_OPENER.search(s.lower()) for s in sents):
        soft("statement opening on a Wh- clause (T12)")
    if plain:
        for rx, why in PUNCT_PLAIN_RE:
            if rx.search(text):
                soft(why)
    else:
        if ARROWS.search(text):
            soft("typed arrow glyph (use an icon)")
    for rx, why in FORMAT_ANY_RE:
        if rx.search(text):
            soft(why)

    # counted rules over runs of sentences
    lens = [len(words(s)) for s in sents]
    for i in range(len(sents) - 2):
        trio = lens[i:i + 3]
        if min(trio) >= 6 and max(trio) - min(trio) <= 2:
            soft("three sentences in a row of nearly the same length (T7b)")
            break
    for i in range(len(sents) - 2):
        if max(lens[i:i + 3]) <= 3 and min(lens[i:i + 3]) >= 1:
            soft("three very short sentences in a row (T3)")
            break
    firsts = [(words(s)[:1] or [""])[0].lower() for s in sents]
    for i in range(len(firsts) - 2):
        if firsts[i] and firsts[i] == firsts[i + 1] == firsts[i + 2]:
            soft(f"three sentences in a row start with \"{firsts[i]}\" (T9)")
            break
    return out

# ---------------------------------------------------------------- reading files

SOURCE_EXT = (".tsx", ".ts", ".jsx", ".js", ".mjs", ".cjs")
PLAIN_EXT = (".txt", ".md", ".markdown", ".eml", ".text")
ALL_EXT = (".pptx", ".docx", ".mdx", ".html", ".htm", ".json", ".py") + SOURCE_EXT + PLAIN_EXT
SKIP_DIRS = {"node_modules", ".next", "_generated", ".git", "dist", "build", "coverage", "__pycache__",
             "test-results", "playwright-report", "__tests__", ".turbo", "out"}
SKIP_ATTRS = {"className", "class", "href", "src", "id", "key", "type", "name", "rel", "target", "variant",
              "size", "style", "as", "role", "method", "action", "htmlFor", "d", "viewBox", "fill", "stroke",
              "xmlns", "srcSet", "sizes", "inputMode", "autoComplete", "pattern", "lang", "dir", "weight",
              "align", "color", "mode", "side", "sizes", "loading", "decoding", "fetchPriority", "path",
              "strategy", "media", "itemProp", "itemType", "property", "charSet", "httpEquiv", "accept",
              "form", "enterKeyHint", "spellCheck", "draggable", "tabIndex", "scope", "headers", "colSpan"}
SKIP_CALLS = re.compile(r"^(console\.\w+|require|import|logger\.\w+|log\.\w+|debug|path\.\w+|"
                        r"querySelector(All)?|document\.\w+|.*\.querySelector(All)?|cn|clsx|cva|twMerge|"
                        r"tag:(sql|css|gql|graphql|html)|.*\.prepare|.*\.execute|db\.\w+|.*\.run|new RegExp|RegExp)$")

def is_prose(s: str) -> bool:
    t = " ".join(s.split())
    if len(t) < 8 or len(words(t)) < 3:
        return False
    if re.match(r"^(?:https?:|mailto:|tel:|/|\./|\.\./|@/|#|data:)", t):
        return False
    if re.match(r"^(?:select|insert|update|delete|with|create|alter|drop|pragma)\b", t, re.I) \
            and re.search(r"\b(?:from|into|set|table|where|values|as)\b", t, re.I):
        return False
    tokens = t.split()
    cssish = [bool(re.fullmatch(r"[a-z0-9!@:\-\[\]/.%#()&>_,=*+~'\"]+", tok)) for tok in tokens]
    if all(cssish) and sum(("-" in tok or ":" in tok) for tok in tokens) >= max(1, len(tokens) // 2):
        return False
    if re.search(r"=>|&&|\|\||===|!==|\bconst \w+ =|\breturn\b|;\s*$|\)\s*\{|\$\{", t):
        return False
    ident = sum(bool(re.fullmatch(r"[A-Za-z_$][\w$]*(?:\.[\w$]+)+|[a-z]+[A-Z]\w*|\w*_\w+|[A-Z0-9_]{3,}", tok))
                for tok in tokens)
    if ident > len(tokens) / 2:
        return False
    if not re.search(r"\b[a-z]{2,}\b", t):
        return False
    return True

def find_node() -> str | None:
    for cand in (os.environ.get("VOICE_CHECK_NODE"),
                 shutil.which("node")):
        if cand and os.path.exists(cand):
            return cand
    return None

def source_units(paths: list[str]) -> dict[str, list[tuple[str, str]]]:
    """Prose units of many .ts/.tsx files, from one run of voice-extract.cjs."""
    node = find_node()
    if not node:
        raise SystemExit("voice-check: no node found for source files (set VOICE_CHECK_NODE)")
    out: dict[str, list[tuple[str, str]]] = {}
    for i in range(0, len(paths), 200):
        batch = paths[i:i + 200]
        res = subprocess.run([node, os.path.join(HERE, "voice-extract.cjs"), *batch],
                             capture_output=True, text=True)
        if res.returncode != 0:
            raise SystemExit(f"voice-check: voice-extract.cjs failed: {res.stderr.strip()[:400]}")
        data = json.loads(res.stdout)
        for path in batch:
            units = []
            for u in data.get(path, []):
                if u["kind"] == "attr" and u.get("attr") in SKIP_ATTRS:
                    continue
                if u.get("attr", "").startswith(("data-", "aria-controls", "aria-describedby", "aria-labelledby")):
                    continue
                if u.get("call") and SKIP_CALLS.match(u["call"]):
                    continue
                text = " ".join(u["text"].split())
                if not is_prose(text):
                    continue
                units.append((f"line {u['line']}", text))
            out[path] = units
    return out

def markdown_units(text: str, *, mdx: bool) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """Paragraphs with their first line number, and raw lines for the format rules."""
    lines = text.split("\n")
    keep: list[tuple[int, str]] = []
    raw: list[tuple[str, str]] = []
    i = 0
    if lines and lines[0].strip() == "---":
        j = 1
        while j < len(lines) and lines[j].strip() != "---":
            m = re.match(r"^(title|description|excerpt|summary|subtitle):\s*(.+)$", lines[j])
            if m:
                keep.append((j + 1, m.group(2).strip().strip("\"'")))
                keep.append((j + 1, ""))
            j += 1
        i = j + 1
    fence = False
    while i < len(lines):
        line = lines[i]
        n = i + 1
        i += 1
        if re.match(r"^\s*(```|~~~)", line):
            fence = not fence
            keep.append((n, ""))
            continue
        if fence:
            continue
        if mdx and re.match(r"^\s*(import|export)\s", line):
            continue
        if re.match(r"^\s*>", line):  # quoted material
            keep.append((n, ""))
            continue
        raw.append((f"line {n}", line))
        if mdx:
            for m in re.finditer(r"\b(?:title|description|caption|alt|label|summary)=\"([^\"]{8,})\"", line):
                keep.append((n, m.group(1)))
                keep.append((n, ""))
            line = re.sub(r"</?[A-Z][\w.]*(?:\s[^<>]*)?/?>", " ", line)
            line = re.sub(r"\{[^{}]*\}", "X", line)
        # a list item or a heading starts a block of its own
        starts_block = bool(re.match(r"^\s*(?:[-*+]|\d+[.)])\s+|^\s*#+\s", line))
        if starts_block:
            keep.append((n, ""))
        line = re.sub(r"`[^`]*`", "X", line)
        line = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", line)
        line = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", line)
        line = re.sub(r"<[^>]+>", " ", line)
        line = re.sub(r"^\s*#+\s*", "", line)
        line = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", line)
        line = re.sub(r"\*\*|__", "", line)
        if line.strip().startswith("|"):
            keep.append((n, ""))
            keep.append((n, " ".join(c.strip() for c in line.strip().strip("|").split("|") if c.strip())))
            keep.append((n, ""))
            continue
        keep.append((n, line))
        if re.match(r"^\s*#+\s", lines[n - 1]):
            keep.append((n, ""))
    units: list[tuple[str, str]] = []
    start, buf = None, []
    for n, line in keep + [(0, "")]:
        if line.strip():
            if start is None:
                start = n
            buf.append(line.strip())
        elif buf:
            units.append((f"line {start}", " ".join(" ".join(buf).split())))
            start, buf = None, []
    return units, raw

def html_units(text: str) -> list[tuple[str, str]]:
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", lambda m: "\n" * m.group(0).count("\n"), text)
    out = []
    for m in re.finditer(r">([^<]+)<", text):
        chunk = html_lib.unescape(" ".join(m.group(1).split()))
        if len(words(chunk)) >= 2:
            out.append((f"line {text.count(chr(10), 0, m.start()) + 1}", chunk))
    for m in re.finditer(r"\b(?:alt|title|content|aria-label|placeholder)=\"([^\"]{8,})\"", text):
        chunk = html_lib.unescape(m.group(1))
        if is_prose(chunk):
            out.append((f"line {text.count(chr(10), 0, m.start()) + 1}", chunk))
    return out

def json_units(text: str) -> list[tuple[str, str]]:
    data = json.loads(text)
    out = []
    def walk(v, where):
        if isinstance(v, str):
            if is_prose(v):
                pos = text.find(json.dumps(v)[1:-1][:40])
                out.append((f"line {text.count(chr(10), 0, max(pos, 0)) + 1} {where}", " ".join(v.split())))
        elif isinstance(v, dict):
            for k, x in v.items():
                walk(x, f"{where}.{k}")
        elif isinstance(v, list):
            for k, x in enumerate(v):
                walk(x, f"{where}[{k}]")
    walk(data, "$")
    return out

def python_units(text: str) -> list[tuple[str, str]]:
    tree = ast.parse(text)
    docstrings = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                docstrings.add(id(first.value))
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.JoinedStr):
            s = "".join(v.value if isinstance(v, ast.Constant) else "X" for v in node.values)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docstrings:
            s = node.value
        else:
            continue
        s = " ".join(s.split())
        if is_prose(s):
            out.append((f"line {node.lineno}", s))
    return out

def text_units(path: str) -> tuple[list[tuple[str, str]], list[tuple[str, str]], str]:
    """(units, raw markdown lines, kind) for one non-source file."""
    low = path.lower()
    if low.endswith(".pptx"):
        from pptx import Presentation
        units = []
        for i, s in enumerate(Presentation(path).slides, 1):
            for sh in s.shapes:
                if sh.has_text_frame:
                    for p in sh.text_frame.paragraphs:
                        t = "".join(r.text for r in p.runs).strip()
                        if t:
                            units.append((f"slide {i}", t))
        return units, [], "docs"
    if low.endswith(".docx"):
        import docx
        d = docx.Document(path)
        units = [(f"para {i}", p.text.strip()) for i, p in enumerate(d.paragraphs, 1) if p.text.strip()]
        for ti, tb in enumerate(d.tables, 1):
            for r in tb.rows:
                for c in r.cells:
                    if c.text.strip():
                        units.append((f"table {ti}", c.text.strip()))
        return units, [], "docs"
    text = open(path, encoding="utf-8", errors="replace").read()
    if low.endswith(PLAIN_EXT) or low.endswith(".mdx"):
        units, raw = markdown_units(text, mdx=low.endswith(".mdx"))
        return units, raw, "plain"
    if low.endswith((".html", ".htm")):
        return html_units(text), [], "web"
    if low.endswith(".json"):
        return json_units(text), [], "web"
    if low.endswith(".py"):
        return python_units(text), [], "web"
    raise SystemExit(f"voice-check: unsupported file type: {path}")

def expand(args: list[str]) -> list[str]:
    files = []
    for a in args:
        if os.path.isdir(a):
            for root, dirs, names in os.walk(a):
                dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
                for n in sorted(names):
                    if n.lower().endswith(ALL_EXT) and not re.search(r"\.(test|spec|stories)\.|\.d\.ts$", n):
                        files.append(os.path.join(root, n))
        else:
            files.append(a)
    return files

def scan_files(files: list[str], *, legal: bool, hard_only: bool) -> list[dict]:
    findings: list[dict] = []
    counts: dict[str, int] = {}
    src = [f for f in files if f.lower().endswith(SOURCE_EXT)]
    src_units = source_units(src) if src else {}
    for path in files:
        raw: list[tuple[str, str]] = []
        if path in src_units:
            units, kind = src_units[path], "web"
        else:
            units, raw, kind = text_units(path)
        counts[path] = len(units)
        for where, t in units:
            for level, why in scan_text(t, plain=kind == "plain", docs=kind == "docs", legal=legal, hard_only=hard_only):
                findings.append({"file": path, "where": where, "level": level, "rule": why, "text": t})
        if not hard_only:
            for where, line in raw:
                for rx, why in FORMAT_LINE_RE:
                    if rx.search(line):
                        findings.append({"file": path, "where": where, "level": "soft", "rule": why, "text": line.strip()})
            if kind == "plain":
                body = " ".join(t for _, t in units)
                if len(HASHTAG.findall(body)) >= 6 and len(words(body)) < 300:
                    findings.append({"file": path, "where": "file", "level": "soft",
                                     "rule": "6+ hashtags in a short post (F7)", "text": body[:110]})
    scan_files.counts = counts  # type: ignore[attr-defined]
    seen, unique = set(), []
    for f in findings:
        k = (f["file"], f["where"], f["rule"], f["text"])
        if k not in seen:
            seen.add(k)
            unique.append(f)
    return unique

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--hard-only", action="store_true")
    ap.add_argument("--legal", action="store_true")
    a = ap.parse_args(argv)
    files = expand(a.paths)
    if not files:
        print("voice-check: no files to scan", file=sys.stderr)
        return 2
    findings = scan_files(files, legal=a.legal, hard_only=a.hard_only)
    if a.json:
        print(json.dumps(findings, indent=1))
        return 1 if findings else 0
    by_file: dict[str, list[dict]] = {}
    for f in findings:
        by_file.setdefault(f["file"], []).append(f)
    for path in files:
        items = by_file.get(path, [])
        if len(files) > 1 and not items:
            continue
        print(f"{os.path.basename(path) if len(files) == 1 else path}: scanned {scan_files.counts.get(path, 0)} text blocks")  # type: ignore[attr-defined]
        if not items:
            print("\nPASS: no AI tells found")
            continue
        print(f"\n{len(items)} FINDING(S):\n")
        for f in items:
            tag = "" if f["level"] == "hard" else "(soft) "
            print(f"  [{f['where']}]  {tag}{f['rule']}")
            print(f"      {f['text'][:110]}")
        print()
    if len(files) > 1:
        hard = sum(f["level"] == "hard" for f in findings)
        print(f"TOTAL: {len(files)} files, {len(by_file)} with findings, {len(findings)} findings "
              f"({hard} hard, {len(findings) - hard} soft)" if findings else f"TOTAL: {len(files)} files, PASS")
    return 1 if findings else 0

if __name__ == "__main__":
    sys.exit(main())
