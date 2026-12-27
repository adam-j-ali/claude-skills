# Source rules changed or dropped

The three sources disagree with the house rules in places, and with each other. This file records every rule that changed, so nobody restores one by accident. Quoted source rules use the same bracket convention as `patterns.md`.

## Part 1. Changed because the house rules win

### 1. "Vary sentence length" (kept)
Sources: H "How to work" step 4 ("Vary sentence length; real writing alternates short and long"). S rule 6 and its quick check ("Three consecutive sentences match length? Break one."). S rhythm ("Don't stack short punchy sentences"). A rhythm and uniformity, A "keep purposeful rhythm", A never-inject "staccato conversion".
Now: kept. Mix short and longer sentences; three sentences of the same length in a row is a tell. Each sentence still holds one idea, and a longer one never strings unrelated parts on commas.
Why: a page of short sentences reads as clipped as a page of long ones reads heavy. The comma rule still holds: a comma never strings unrelated thoughts together.

### 2. "Merge fragments into one sentence" (changed)
Sources: H§2 ("Merge a row of fragments into a sentence"), H§6 and H§7 examples (merged with commas), A manufactured punchlines ("fold the rest into ordinary sentences").
Now: rewrite fragments as whole sentences, each with a subject and a verb. Two related fragments may become one longer sentence; unrelated ones never fold into a comma chain.
Why: the source fixes, as written, produce the comma chains the house rules ban.

### 3. "Turn a labelled list into prose" (changed)
Sources: H§19 (its example becomes one long comma sentence), A excessive bullet lists, A bare noun-phrase lists.
Now: drop the decorative bold and keep short bullets, one line each. Make vague lines concrete.
Why: a README wants one line per feature, and an email's choices read best as short bullets.

### 4. Em dash allowances (dropped)
Sources: H§8 (match a writer's sample that uses dashes; one dash is weak alone). A (up to one per 1,000 words; a list-item separator carve-out; relaxed for LinkedIn and docs; skipped for casual text; a named style guide like CMOS keeps them).
Now: none, anywhere, from any source or sample. A range takes "to".
Why: house rule 2, no em dashes.

### 5. Emoji allowances (dropped)
Source: A (one or two emoji on social posts; relaxed for LinkedIn).
Now: none.
Why: house rule 4, no emoji.

### 6. "X, n[o]t Y" allowances (dropped)
Sources: A ("Max one per piece"; its detector passes one real correction). H§1 (keep a contrast that corrects a belief the reader holds). A real/actual carve-out ("Real on-chain settlement, n[o]t bridged IOUs"). A ec-meaningful-actually (suggests "it was a miss, n[o]t a hit"). A narrated candor carve-out ("this is a mitigation, n[o]t a fix"). S example 5's after ("The best teams optimize for learning, not productivity").
Now: zero. A real correction gets its own plain sentence. "It mitigates the problem. It doesn't fix it." keeps the fact.
Why: house rule 5 bans the construction, "it isn't X, it's Y" included.

### 7. Contractions (changed)
Sources: A rewrite mode ("D[o] not merge sentences, introduce contractions, or polish wording merely because it could read more smoothly"). A voice profiles (keep the source's register when none is named). H§11's after ("You d[o] not need a configuration file").
Now: uncontracted prose is always a finding, outside legal documents and quotes. "Have" and "had" contract only as helping verbs.
Why: house rule 1, contractions everywhere.

### 8. Comma splices for effect (dropped)
Source: A "Suspiciously clean grammar" (keep "comma splices for effect").
Now: a comma splice is a comma chain. Split it.
Why: house rule 6, one idea in each sentence.

### 9. Casual allowances (dropped)
Sources: A fake-casual register (a writer whose voice runs on these props keeps them). A casual profile (catch only the worst offenders; skip em dashes).
Now: no slang anywhere. Chat follows the same rules as a deliverable.
Why: house rule 4, no slang.

### 10. A voice sample overrides the rules (changed)
Sources: H "Voice" ("The sample overrides the patterns below, including the dash rule"). A "Calibrate to a sample".
Now: a sample sets word choice and tone. It never brings back em dashes, exclamation marks, emoji, slang, uncontracted prose or "X, n[o]t Y".
Why: the house rules beat every other style input.

### 11. Adding a reaction or opinion (dropped)
Source: H "Voice" ("you may add a reaction where the writer would").
Now: never add a fact, figure, reaction, opinion or experience.
Why: house rule 12, never add or change a fact. A's "Never inject these" agrees.

### 12. Editing the file in place (changed)
Sources: H file mode (writes the final text to the file). A edit mode (edits in place).
Now: write a new file beside the original, unless the user asked for an edit in place.
Why: overwriting someone's file is their decision.

### 13. Output and verification (changed)
Sources: H (return the draft, the remaining tells and the final). A (a Verification block with an editing-pass budget, and `normalize-quotes.js`, `validate.js`, `check-style.js` and its detector).
Now: return the final text once with a short list of changes. The gate is `voice-check.py`, run after every fix. A's scripts aren't installed, and this skill installs nothing.
Why: the final text once is easier to use, and voice-check is the gate. A's idea of accounting for every changed span stays.

### 14. The stop-slop score (dropped)
Source: S "Scoring" (rate five dimensions 1 to 10, revise below 35 of 50).
Now: the audit list and voice-check decide.
Why: a self-given score is a claim with no checker.

### 15. Authorship (changed)
Sources: H "When not to act" (text before Nov 30 2022 isn't AI-written). A "signals, not proof" framing and its detectors.
Now: who wrote a text doesn't matter. The house voice applies to anything you make or change.
Why: the question is quality, whoever drafted it.

### 16. One sighting for the house list (changed)
Source: A Tier 2 (ha[r]ness, em[p]ower, ele[v]ate count only in clusters). A technical-blog exceptions (rob[u]st, seam[l]ess, lev[e]rage pass in technical writing).
Now: the house list counts on one sighting. A fixed technical term stays ("test har[n]ess", "rob[u]st standard errors"), because swapping it changes the meaning. Note it as an expected voice-check finding.
Why: the house filler list, and the rule against changing a fact.

### 17. "Let me know" as chatbot residue (narrowed)
Source: H§22 lists "let me know".
Now: a real ask stays ("Let me know which you'd prefer"). A generic offer of more help goes.
Why: an email that needs an answer has to ask for it.

### 18. "Trust readers, skip hand-holding" (narrowed)
Source: S rule 7.
Now: in public copy, every term gets a plain definition where it first appears. What goes is softening and reassurance ("And that's okay").
Why: house rule 8, public copy explains for someone who knows nothing, and still keeps the details.

### 19. Cutting scope words and claims (dropped)
Sources: S example 2 (cuts "most" as hedging, so "most teams" becomes "Teams"). S example 3 (cuts a sentence down to "Move faster. Your competition is.").
Now: scope words and every claim stay.
Why: dropping "most" changes a claim.

### 20. "Kill all adverbs" (narrowed)
Source: S phrases ("Kill all adverbs. No -ly words.").
Now: cut empty intensifiers only. Keep only, nearly, about, usually, typically, still and already.
Why: "nearly 5,000" and "5,000" are different figures.

### 21. Legal text (made stricter)
Sources: H and A (legal text stays neutral and plain).
Now: in Terms, a Privacy Policy and API terms, remove AI tells only. Keep the wording, structure and meaning exactly. Add no contractions. Anything that grants, limits, disclaims or defines is flagged, never edited.
Why: house rule 13. A reworded legal sentence can mean something else.

### 22. Replacement words that break a rule (dropped)
Source: A's replacement tables suggest "un[l]ock" (for unleash), "key" and "critical" (for pivotal), "highlights" (for underscores) and "space" (for landscape).
Now: never replace one listed word with another. Use the plainest word.
Why: "un[l]ock" is on the house list. "Key" and "highlight" are on humanizer's.

### 23. Exclamation marks: two exceptions (added)
Sources: none. Every source treats "Great question[bang]" style marks as residue.
Now: no exclamation marks, with two exceptions in replies to people: "Congrats[bang]" and an ask ending "would mean a lot[bang]". voice-check lets both through.
Why: a person's good news deserves one, and a flat ask reads cold.

## Part 2. Changed because the sources disagreed

### 24. Groups of three
S says "Two items beat three" and "Use two items or one". H§6 and A keep three real items.
Now: use the number of items the meaning has.

### 25. Passive voice
S bans it ("Every sentence needs a human subject"). H calls it weak alone. A skips it in docs.
Now: name the actor when the source names one and it matters. Keep passive voice otherwise, and in legal text and UI or README fragments.

### 26. Wh- openers
S restructures any sentence that starts with What, When, Where, Which, Who, Why or How.
Now: only statements that open on a Wh- clause. Questions and FAQ headings stay.

### 27. Who the actor is
S says to use "you" when no person fits. A says never invent an actor.
Now: "you" only when the reader really is the actor.

### 28. Curly quotes
H converts them to straight quotes. A matches the destination.
Now: match the destination.

### 29. The last line of a paragraph
S: "Paragraph ends with punchy one-liner? Vary it." H§2: cut a closer that repeats.
Now: H's rule. A short last sentence that adds a fact stays.

### 30. "Actually"
S cuts it every time. A keeps it when it marks a real correction.
Now: A's rule.

### 31. Stop-slop's own examples
Example 4's after ("Speed, quality, cost[em dash]pick two.") uses an em dash. Example 5's after uses "X, n[o]t Y". Both break stop-slop's own rules, so neither was carried over.

## Part 3. Left out as outside this skill's work

- A's context profiles (LinkedIn, blog, technical blog, investor email, docs, casual) and its voice profiles. SKILL.md's table by kind of text replaces them.
- A's Tier 3 crypto and web3 phrase table, and its cryptography note.
- A's detector, validator, Vale rules, decision-card IDs and pass budgets.
- A's `--style` config files. The house rules play that role here: a house style whose mechanics win over any named guide.
- H's fiction exemption.
