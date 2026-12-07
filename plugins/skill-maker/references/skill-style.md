# Canonical Skill Style — The Definitive Guide

> **Related references**: `compaction-patterns.md`, `frontmatter-fields.md`, `intake-questions.md`, `examples/`

This is the house style guide. Every skill this generator produces should match it. `/skill-maker` enforces it; the bundled `scripts/validate-skill.sh` checks it.

---

## 1. Frontmatter (terse, structured)

```yaml
---
name: skill-name              # kebab-case, must match dirname
description: >                # multi-line pushy trigger-phrase block (>= 200 chars, <= 1,536 chars combined with when_to_use)
  What this skill does in 1 sentence. Use when the user asks to "X", "Y", or "Z" — or any phrasing
  that implies <related concepts>. <Specific scope statement.>
when_to_use: >                # OPTIONAL — splits trigger-budget from prose; cleaner separation
  Condition under which this skill is the right tool. E.g., "user wants to create a Claude Code skill"
argument-hint: "[optional]"   # ONLY if $ARGUMENTS used in body
allowed-tools: [Tool1, Tool2] # pre-approves tools for the invoking turn; doesn't restrict (rare)
paths:                         # OPTIONAL — auto-load only when CWD or open file matches glob
  - "~/.claude/skills/**"
  - "~/path/specific/to/this/skill/**"
# no model: or effort: lines: skills inherit the session's model and effort
disable-model-invocation: true # ONLY if manual-only (no auto-discovery from description)
---
```

**Rules**:
- `name` MUST match the directory name (kebab-case)
- `description` MUST start with what the skill does (1 sentence) THEN list trigger phrases ("Use when…")
- Trigger-phrase list MUST include both happy-path phrases AND adjacent ones (combats Claude's tendency to undertrigger skills)
- Don't use `model:` unless you specifically need a smaller/cheaper model — most skills inherit fine
- Don't use `disable-model-invocation: true` unless the skill is dangerous and should be `/explicit` only

**Description writing tips** (from Anthropic's own skill-creator):
> "Currently Claude has a tendency to 'undertrigger' skills. To combat this, please make the skill descriptions a little bit 'pushy'. Instead of 'How to build a simple fast dashboard', write 'How to build a simple fast dashboard. Make sure to use this skill whenever the user mentions dashboards, data visualization, internal metrics, or wants to display any kind of company data, even if they don't explicitly ask for a "dashboard."'"

## 2. Body — XML-tagged sections

> **NOTE**: XML tags are a community-evolved convention, NOT Anthropic-blessed. Anthropic's own skills use plain markdown. Both work. XML gives explicit structural cues; if you ever want to switch to plain markdown later, no syntactic change is needed (skills just read the body).

### Required tags (every skill)

| Tag | Purpose |
|---|---|
| `<objective>` | 2-5 sentences. WHAT this skill does + WHY it matters. Front-load load-bearing constraints in plain language. |
| `<process>` | The phases/steps. Wraps `<phase name="N_named">` or `<step name="N_named">` blocks. |
| `<success_criteria>` | Checklist (`- [ ]`) of measurable outcomes that must hold true at end of run. |

### Conditional tags (use when applicable)

| Tag | When |
|---|---|
| `<context>` | Use to inject state file via `@./state.md` syntax. Required for stateful skills. |
| `<execution_context>` | Use to define autonomy matrix (auto-do vs ask vs never). Required for skills that take destructive action. |
| `<error_handling>` | Use for skills that touch external systems (APIs, git, network). Maps specific failures → recovery. |
| `<recovery_protocol>` | Use for stateful checkpointed skills. Maps `IN_PROGRESS` checkpoint → next phase (checkpoint names such as `INITIALIZED`, `FETCHED`, `ANALYZED`, `REVIEWING_FILES`, `PLAN_CONFIRMED`). |
| `<saved_rules_format>` | Use for skills that accumulate rules across runs. Defines format + when to surface. |
| `<verification>` | Use for skills that need validation steps before final commit. |
| `<testing>` | Use for skills with explicit test cases. |
| `<output>` | Use for skills with structured output requirements. |
| `<intake_gate>` | Nested pattern. Use for skills that need adaptive Q&A before execution. Wraps `<no_context_handler>` + `<context_analysis>` + `<initial_questions>` + `<decision_gate>`. |

### Numbered phases / steps

```xml
<process>

<phase name="0_initialize">
## Phase 0 — Initialize
... (or just list bullets, both fine)
</phase>

<phase name="1_action">
## Phase 1 — Specific Action
...
</phase>

<phase name="N_finalize">
## Phase N — Finalize + Commit
...
</phase>

</process>
```

**Naming convention**: `<phase name="0_initialize">` — number prefix + underscored snake_case. The `## Phase N` markdown heading inside is OPTIONAL (most skills include it for human-readability; it's slight redundancy with the XML attribute but improves grep-ability).

**For pure linear flows without phases, use `<step>` instead:** `<step name="1_validate_environment">` etc.

**For one-shot skills with no recovery needs, just use plain markdown bullets** — no XML required.

## 3. Dynamic context injection

```xml
<context>
@./state.md                              # current dir, for skill-relative state
@./references/compaction-patterns.md     # bundled reference
!`ls -1 ~/.claude/skills/`               # shell command output
@~/some-repo/history.md                  # absolute path for cross-repo state
</context>
```

`@file` injects file contents. `! \`command\`` injects shell stdout. Both load BEFORE the skill body executes — use this for state files, recent activity logs, configuration the LLM needs as context.

## 4. State files (the load-bearing pattern)

For any skill that accumulates information across runs:

- **Plain markdown file** in skill dir, repo, or `.planning/` (see `compaction-patterns.md` for which file lives where)
- **Saved Rules section** at top — durable, never auto-pruned, surfaced as "Previous rule found: X. Apply? Y/N/Delete"
- **Active section** — current run with `IN_PROGRESS` marker + checkpoint state
- **Last N full entries** — rolling window of recent runs (typically 3-5)
- **Compacted older entries** — one-line summaries (or distilled into separate file)
- **Archive at bottom** — older than retention window, dropped or compressed

See `compaction-patterns.md` for the 14 distinct flavors.

## 5. Gates and confirmations (autonomy matrix)

Every skill that takes action MUST define what's auto-do vs ask vs never:

```xml
<execution_context>
- Auto-fix safe items without asking (e.g., __pycache__ deletion, empty dirs)
- STOP and ask on medium-risk (e.g., file deletes outside skill dir)
- NEVER touch (e.g., starred items, protected data, global CLAUDE.md without explicit ask)
- Quality bar: zero 🔴 findings before completion
</execution_context>
```

Pattern: 🟢 (auto) / 🟡 (ask) / 🔴 (never).

For asks: use `AskUserQuestion` with 3-4 labeled options. Max 4 questions per call. Batch related questions.

Common 3-option gate:
```yaml
options:
  - label: "Approve"   description: "Execute as proposed"
  - label: "Modify"    description: "Tell me how instead"
  - label: "Skip"      description: "Defer to next run"
```

## 6. Self-preview before destructive action

For ANY skill that sends/posts/publishes/deletes:

- **First action MUST be preview-to-self** (e.g., send a test/preview before the real send)
- **Show before/after diff** for any file modification
- **Literal user confirmation required**: "yes send it" / "yes commit it" / "yes apply it"
- **Never proceed on inferred consent** — explicit phrase only

## 7. Progressive disclosure

- SKILL.md under ~500 lines (a convention; no hard cap)
- Long docs → `references/<topic>.md`
- Shell scripts → `scripts/<name>.sh`
- Templates → `templates/<name>.md`
- Examples → `references/examples/<flavor>.md`

`<context>` block uses `@references/X.md` to inject specific references. Don't load all references; pull on demand.

## 8. Voice and style

- **Imperative** ("Run X", "Read Y", "Apply Z") — not declarative
- **Reserve ALL-CAPS MUST/NEVER** for genuinely load-bearing invariants only (test-before-send, never-touch-starred, etc.)
- **Explain the WHY** — agent should understand intent, not just follow commands
- **State the behavior you want, not only the one you ban.** A bare "don't X" puts X in front of the agent
  and can make it more likely. Write the target ("write one-line comments"); keep a "never" only as a hard
  guardrail, and pair it with what to do instead. (From Matt Pocock's `writing-for-agents`, MIT, Oct 13 2026;
  his claim, not measured here.)
- **No emoji** in skill body — except 🟢🟡🔴 for autonomy matrix and ⭐ for starred-protected
- **Use tables** for routing / config / autonomy matrices
- **A skill that makes anything people read, watch or use carries WCAG 2.1 AA** (a standing rule:
  everything people use meets it unless stated otherwise): one
  `<success_criteria>` line naming what that kind of output needs, and its gate
  (an accessibility checker for files and video, axe-core plus a keyboard pass for pages).
  Point to one shared accessibility reference instead of copying the criteria in.

## 9. Attribution conventions

For multi-actor skills (≥2 actors touching state — e.g., a scheduled routine + an interactive session + the user):

- Every memory-file line ends `— [actor <timestamp>]`
- Commits prefixed `[actor]` (e.g., `[routine]`, `[session]`, `[user]`)
- Co-authored trailers when humans + AI both contributed:
  ```
  Co-Authored-By: Claude <current model> <noreply@anthropic.com>
  ```

For single-actor skills (most): no attribution suffix needed.

## 10. Reference examples

The bundled `references/examples/` illustrate each pattern — read the matching one when in doubt:

- **State + checkpoints + saved rules**: `examples/03-stateful-checkpointed.md`
- **Phases + history pruning (one rolling file)**: `examples/02-stateful-simple.md`
- **One-shot, no state**: `examples/01-stateless.md`
- **Multi-actor attribution**: `examples/04-stateful-multi-actor.md`
- **Slash-command router (one-line delegate)**: `examples/05-slash-command-router.md`
- **Zero-context information display**: `examples/06-information-display.md`
- **Multi-phase / per-feature dirs**: `examples/07-multi-phase-feature.md`

Read these when in doubt about a specific pattern.

## 11. Token budget awareness

- SKILL.md auto-re-attaches after `/compact` at **~5K tokens per skill** / **25K combined budget** filled most-recent-first
- Convention: under ~500 lines (no hard cap, but tight)
- If you're approaching 500 lines, offload depth to `references/` and use `@` injection for the relevant parts only

## 12. Migration notes

- **Slash commands and skills are unified** as of 2026 (Anthropic's docs: "Custom commands have been merged into skills"). Existing `~/.claude/commands/*.md` still work; new things go to `~/.claude/skills/<name>/SKILL.md`.
- For commands that need state + references + scripts → migrate to skill form. Pure-prompt commands can stay as `.md` files.
- Plugin namespace form: `plugin-name:skill-name` (e.g., `vercel:nextjs`).


<!-- The checker below lives in a BASH HEREDOC (`python3 - <<'EOF'`), not a python fence.
Run it by extracting that block. A fresh 15-line stand-in flagged 3 false drifts on
2026-09-14 (a root-layout skill, a state.md a contract names on purpose, a nested count):
the fourth time the checker was the drift. Never write a new one.
Extract it with:  awk '/^python3 - <<.EOF.$/{f=1;next} f&&/^EOF$/{exit} f' skill-style.md > drift.py
(anchor on the line that STARTS with python3: this comment also contains the heredoc text, and a
looser match grabbed the comment on 2026-10-02 and died on a SyntaxError). It prints nothing when
clean; probe it with an unlisted file in some skill's references/ before believing that. -->
<!-- migrated from ~/.claude/CLAUDE.md lines 46-74 on 2026-09-02 -->
## Migrated from CLAUDE.md (2026-09-02) — lines 46-74

```bash
python3 - <<'EOF'
import re, pathlib
for sk in sorted((pathlib.Path.home()/".claude/skills").iterdir()):
    md = sk/"SKILL.md"
    # `reference/` SINGULAR is a third layout (github-audit). Missing it made
    # that skill read as "claims 1, disk 0" on 2026-09-10 -- a false DRIFT.
    refs = next((sk/d for d in ("references", "reference") if (sk/d).is_dir()),
                sk/"references")
    if not md.exists(): continue
    # A skill installed from someone else's repo and pinned (PINNED.md names its
    # source and commit) keeps its author's layout; a contract bolted on would be
    # lost on the next re-pin (anatomy, Oct 13 2026, any layout).
    if (sk/"PINNED.md").exists(): continue
    txt = md.read_text()
    # TWO LAYOUTS, AND THE ROOT ONE WAS INVISIBLE UNTIL 2026-09-04. Most skills
    # keep references in `references/`; a few (perm-email, resend) keep them as
    # plain .md files beside SKILL.md. `continue` on a missing references/ dir
    # skipped those entirely, so a manifest claiming 9 files against 2 on disk
    # passed silently. Probed: breaking a references/ skill printed DRIFT while
    # breaking a root-layout skill printed nothing.
    root_layout = not refs.is_dir()
    # A file counts as "listed" whether it appears as a manifest line
    # (- `references/x.md`) or as a canonical auto-load line (@references/x.md,
    # with or without the ./ prefix). The first version only saw manifest lines
    # and reported 4 correctly-written auto-load skills as drifted (2026-08-24)
    # -- the checker was the thing that had drifted.
    if root_layout:
        listed = set(re.findall(r'- `([\w.-]+\.md)`', txt))
        listed |= set(re.findall(r'^@(?:\./)?([\w.-]+\.md)', txt, re.M))
        listed.discard("SKILL.md")
        # README.md is package metadata, not a reference, and a VENDORED skill
        # (third-party `source:` in its frontmatter) does not follow this house
        # style at all - bolting a contract onto one would be overwritten by the
        # vendor's next update. Both were false positives on the first run of
        # this branch, which is the usual shape.
        if "source: https://github.com/" in txt and "author: " in txt: continue
        actual = {p.name for p in sk.glob("*.md")} - {"SKILL.md", "README.md"}
        if not actual: continue          # nothing to ship, nothing to drift
    else:
        # `[\w.-]` cannot match a slash, so a nested `references/examples/x.md`
        # never counted as listed either. Allow the separator on both patterns,
        # and accept `reference/` singular.
        listed = set(re.findall(r'- `references?/([\w./-]+\.md)`', txt))
        listed |= set(re.findall(r'^@(?:\./)?references?/([\w./-]+\.md)', txt, re.M))
        # rglob, NOT glob. THIS WAS THE BLIND SPOT THAT LET TWO COUNTS SIT
        # STALE (found 2026-09-10). disk-cleanup and skill-maker both keep
        # `references/examples/*.md`; a non-recursive glob counted only the
        # top-level files, which happened to equal their stale claim, so the
        # checker AGREED with the wrong number and reported clean. Real:
        # disk-cleanup 4 -> 5, skill-maker 4 -> 11. Match `listed`, which
        # already accepts nested paths, by keying on the path below references/.
        actual = {str(p.relative_to(refs)) for p in refs.rglob("*.md")}
    m = re.search(r'ships \*\*(\d+) reference', txt)
    claim = int(m.group(1)) if m else None
    # Skills whose contract points at an in-body reference map (site-forge
    # style) satisfy "listed" through that map's own `- \`references/...\``
    # lines, so no special case is needed for them. Symmetric difference on
    # purpose: an UNLISTED disk file is invisible to the model, and a LISTED
    # file missing from disk is a 404 the model will walk into.
    if claim is None:
        # No contract block at all, which is its own defect class: the model is
        # never told the files exist. `resend` was in this state and the old
        # checker could not see it, being root-layout as well.
        print(f"NO CONTRACT {sk.name}: {len(actual)} reference file(s) on disk, none declared")
    elif (actual ^ listed) or claim != len(actual):
        print(f"DRIFT {sk.name}: claims {claim}, lists {len(listed)}, disk {len(actual)}",
              sorted(actual ^ listed))
EOF
```
Run it after adding any reference file. An undocumented reference is a file you wrote and
the model will never open.


### The drift checker's three blind spots (measured 2026-09-04, 27 "findings", 0 real)

A naive `references/([\w.-]+\.md)` sweep over every `SKILL.md` reported **27 drifted skills**.
Every one was the checker. Same failure mode as the 2026-08-24 sweep, third time now.

| False positive | Why | Fix |
|---|---|---|
| a skill "listed, missing" a file it points at in a shared folder (GSD's 22 skills did, before GSD left Nov 9 2026) | the path is relative to the shared folder, not the skill's own dir | resolve a reference path relative to the path it is written with; only bare `references/x.md` is a claim about this skill |
| `site-forge` "missing adam-operation-context.md" | a deliberate cross-skill pointer to `site-prospector/references/` | same |
| `github-audit` (`reference/`), `perm-email` (`history.md` at root) | the directory is not named `references/` | check the manifest's own count against whatever dir it actually documents |
| a `du -sk` size claim | reports allocated blocks, not bytes; site-forge measured 1028KB by `du` and **966KB** by byte sum | always sum `stat().st_size` |

**Real drift found: one.** `field-lessons.md` said `## Index (289 lessons)` while its body ran to
**311** - 22 lessons present in the file and invisible to anyone reading the index. An index is a
manifest too, and it rots the same way.

**And do not "fix" an index by regenerating it from headings.** I rebuilt it from `^## \d+\.`
matches and it collapsed 289 entries to 95, deleting 15KB, because most early lessons are bullet
entries rather than headings. `git checkout HEAD --` then **append only the missing entries**,
leaving every existing line byte-identical.

## Every skill's output meets the build standard (Nov 3 2026)

Whatever a skill makes (a page, a doc, a report, an email, a reply) meets one shared build standard: visual first, plain words, a layout made for the subject, clean reused code, every edge case tested, wired in everywhere it belongs. A skill names its own stricter rules on top; it never loosens these.
