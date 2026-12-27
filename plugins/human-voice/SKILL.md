---
name: human-voice
description: >
  Audit or rewrite any text people will read so it sounds like a plain-spoken person and carries none of the AI
  tells. Merges humanizer, stop-slop and avoid-ai-writing (all MIT) into one catalogue with one set of house rules on
  top, plus a checker script that reads drafts, Office files, web pages and source code. Use when the user asks to
  "humanize this", "make it sound human", "remove the AI tells", "de-AI this", "this sounds like ChatGPT", "check the
  voice", "clean up this copy", "tighten this", "audit this for AI writing", or to write or edit a page, app text, a
  button, an email, a reply, a README, a guide, a post or a caption.
when_to_use: >
  Any text people will read is being written, edited or reviewed: site copy, app UI, emails, replies, docs, READMEs,
  notifications, posts, or a legal page.
---

<references_contract>
## Read the references before you act

Read the matching file before you audit or rewrite, never after. If you haven't opened `patterns.md` this session, you
aren't ready to audit anything.

- `references/patterns.md`: the merged catalogue of tells (words, phrases, structures, punctuation, tone, formatting), each with a before, an after and its sources
- `references/overrides.md`: every source rule changed or dropped because the house rules win, or because the sources disagreed, with the reason

`LICENSES.md` holds each source's MIT notice, byte for byte.
</references_contract>

<objective>
Make text read like a sharp, plain-spoken person wrote it, without changing what it says. The catalogue comes from
three public skills: humanizer (Wikipedia's "Signs of AI writing"), stop-slop and avoid-ai-writing. The house rules sit
on top and win every conflict. Two things never move: quoted material, and any fact or figure.
</objective>

<execution_context>
| | What |
|---|---|
| Auto | Audit any text. Rewrite text the user asked to fix. Write a rewrite of a file to a new file beside the original. Run voice-check.py. |
| Ask | Editing a file in place. Any change in a legal document that touches what it grants, limits, disclaims or defines. A fix that needs a fact the source doesn't hold: flag the gap and ask. |
| Never | Change quoted material. Add or change a fact, figure, name, date or link. Send or publish anything. |
</execution_context>

<house_rules>
## The house rules (they win every conflict)

These are one writer's rules. Change them to yours: this list, and the lists at the top of `scripts/voice-check.py`.

1. Use contractions: it's, we'll, don't, that's. "Have" and "had" contract only as helping verbs.
2. No em dashes at all. Use a comma, colon, period or parentheses.
3. No exclamation marks. The two exceptions, in replies only, are in `patterns.md` U2.
4. Leave out emoji, slang and filler. The banned words are W1 and P4 in the catalogue.
5. No "X, not Y" construction, "it isn't X, it's Y" included, in any form (catalogue T1).
6. Vary sentence length. Mix short and longer sentences the way a person talks, with one idea in each and no comma chains. A list of names keeps its commas.
7. Sentences connect. Whole, warm sentences that lead into each other, never clipped notes or a run of fragments.
8. Public copy explains for someone who knows nothing. Put the name and why first, define each term where it first appears, and keep the numbers and sources lower down.
9. A README is for the person using it: one line on what the thing does, one short line per feature, install, run.
10. An email reads like a person talking: a few warm, whole sentences, choices as short bullets.
11. Never touch quoted material: regulations, agency text, reviews, quoted emails.
12. Never add or change a fact or figure. A missing detail is a gap to flag, never to fill.
13. Legal documents lose their AI tells and nothing else (see "Legal documents" below).
</house_rules>

<kinds_of_text>
## What changes by kind of text

| Kind | What it needs |
|---|---|
| Pages, articles, guides | Answer the reader's question near the top. Explain for someone who knows nothing (N10). Describe things as they stand now (F11). |
| App UI: buttons, labels, toasts, notifications | Sentence case. A short fragment is fine on a label or button. An error says what happened and what to do: "Couldn't save the file. Try again." |
| Emails and replies | A person talking (T8). The subject is the news. Choices as short bullets. A real reaction to their own news (N6, P13). |
| READMEs and setup docs | One line on what the thing does, one line per feature, install, run, what to do when it breaks. No internals or reasons. Most fit on one screen (F5). |
| Posts and captions | Same rules as a page, kept shorter. No hashtag blocks (F7). |
| Terms, privacy policies, API terms | Tells only. Formal register stays. See "Legal documents". |
</kinds_of_text>

<process>

<phase name="0_scope">
## Phase 0: Scope

1. Read `references/patterns.md` in full. Read `references/overrides.md` before you apply a rule from any of the three sources directly.
2. Pick the mode. Audit is the default when the user asks what's wrong. Rewrite is the default when they ask to fix it.
3. Name the kind of text, from "What changes by kind of text".
4. Mark what's off limits before reading for tells: quotes, code, URLs, names, every fact and figure, and in a legal document every sentence that grants, limits, disclaims or defines.
</phase>

<phase name="1_audit">
## Phase 1: Audit

1. Read the whole text once and mark every tell. Start with the strongest: T1 (X, not Y), P3 (closers), P8 (sayings), P2 (openers), T5 (arguing with no one). Then the rest.
2. Look at paragraph shape too. A contrast split across two sentences, three parallel examples, or the same closer after every section is the same tell at a larger scale.
3. A judgment tell alone is weak. Several together are the signal.
4. In audit mode, stop here and report. List each tell with its location (paragraph, line or UI string), the quoted text, the catalogue code and the rule it breaks. Put tells inside protected text in their own list, marked "left as is".
</phase>

<phase name="2_rewrite">
## Phase 2: Rewrite

Fix in this order, so a later fix doesn't undo an earlier one:
1. Structure: the wrong reader (T16, N10), treadmill paragraphs (T17), too much structure (F4).
2. Sentences: comma chains (T7), X, not Y (T1), fragments (T3), then the other structures.
3. Words and phrases: W1 to W10, P1 to P13, and tone N1 to N12.
4. Punctuation and contractions: U1 to U6.
5. Formatting: F1 to F12.

State each point plainly instead of patching one flagged phrase at a time. If a sentence stays awkward, rewrite the
paragraph around its point.
</phase>

<phase name="3_recheck">
## Phase 3: Re-check

1. Facts: every fact, figure, name, date, quote and link in the original is in the rewrite, unchanged. Nothing new was added. A lost or added claim is an error to fix now.
2. Search again for the tells that most often survive a rewrite: T1, P3, T6, U1, F1, T7 and U3.
3. Read it aloud. Split any sentence that needs a second breath.
</phase>

<phase name="4_gate">
## Phase 4: voice-check

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/voice-check.py" <file or folder>
```

Save a draft or an email as `.txt` or `.md` first. Fix every finding and run it again after every fix: one fix can
leave a second tell four words later, and only the next run catches it. `--hard-only` keeps to the house rules, and
`--legal` allows uncontracted words. Word and PowerPoint files need `python-docx` and `python-pptx`. TypeScript and JSX
need Node and the project's own `typescript` package.

A finding is expected, and left in place, only when it's in quoted material, in legal wording, or in a fixed technical
term. Name each one in the report.
</phase>

<phase name="5_report">
## Phase 5: Report

Audit mode reports the list from Phase 1. Rewrite mode reports four things, kept short:

- the final text, once
- a short list of what changed (catalogue codes are enough)
- any gap you flagged instead of filling
- voice-check's last output
</phase>

</process>

<legal_documents>
## Legal documents

Terms, privacy policies and API terms get the AI tells removed and nothing else.

- Keep the legal wording, structure and meaning exactly: every defined term, obligation, condition, exception, date, number, and the order of sections.
- Keep the formal register. Add no contractions and split no sentences.
- Remove tells that carry no legal meaning: filler, chatbot residue, self-narration, decorative bold and emoji, and em dashes used as punctuation (a comma or parentheses, wording unchanged).
- A tell inside a sentence that grants, limits, disclaims or defines is listed for the user and left in place.
</legal_documents>

<quoted_material>
## Quoted material

Regulations, agency text, people's reviews and testimonials, quoted emails and anything in quotation marks stay byte
for byte. Report a tell inside a quote and leave it. Before a rewrite of a file that holds quotes, split the quotes out
and check afterwards that they're byte-identical.

A blanket find-and-replace is never safe here. It rewrites every word that contains the target and every quote it
touches. Use a word boundary, and count what has to stay the same before and after.
</quoted_material>

<success_criteria>
- [ ] `references/patterns.md` was read before the audit began
- [ ] Every tell is listed with its location and catalogue code, or fixed
- [ ] Every fact, figure, name, date, quote and link survived unchanged, and nothing new was added
- [ ] Quoted material is byte-identical to the original
- [ ] Legal documents changed only where a tell carried no legal meaning
- [ ] voice-check.py was run after the last fix, and every finding left is named as expected
- [ ] A rewrite of a file went to a new file beside the original, unless the user asked for an edit in place
</success_criteria>
