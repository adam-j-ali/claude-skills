# Docs Ledger: bounded, never grows forever

Durable pipeline state lives in files (they survive compaction and sessions),
and because the runtime won't trim *your* files, the ledger bounds itself: recent
entries stay full, old ones compact to one-liners. This mirrors how Claude Code
itself keeps only a rolling window of recent context.

## Contents
- [Files](#files)
- [Statuses](#statuses)
- [The rollover rule](#rollover)
- [Entry template](#template)

<a id="files"></a>
## Files (in `ledger/`)
- **`index.md`**: one line per business, the at-a-glance board. @-loaded by the
  skill, so keep it small: the most recent ~30 rows, each under ~300 characters.
  Detail belongs in the entry file, never in the row.
  Format: `- <slug> · <status> · <url-or-—> · <last-touched YYYY-MM-DD>`, plus at most
  one short clause of context.
- **`active/<slug>.md`**: the full entry while a business is in flight. One file
  per business, and its slug matches its index row exactly.
- **`archive.md`**: one-liners for closed, cold or dead businesses, rolled out of
  the index, newest first. Each line names where the full entry went.
- **`archive/<slug>.md`**: the full entry of a closed business, MOVED here from
  `active/`, never deleted. They're real business records, and later analysis
  (the converting-lead profile, the 133-lead read) was mined from closed entries.
- **`sweeps/<date>-<name>.md`**: one file per scouting sweep: method, every lead
  added to the tracker, what was seen and not worked, what was dropped and why.
  An index row may point at a sweep file.
- **`lessons.md`**: saved rules accumulated across runs.

**Lead status lives in the tracker, not here.** The Lead & Call Tracker
(`~/money/lead-tracker-cloud/tracker.py show "<biz>"`) is the source of truth for who
was called, reached, booked or lost. A row may carry the last call outcome as a dated
clause; the tracker wins whenever they disagree.

<a id="statuses"></a>
## Statuses
Build pipeline: `scouted → picked → verified → built → deployed → outreach-drafted → sent → won | lost | cold`.
Also used: `paying client`, `disqualified`, `do-not-re-scout` (for kill lists), `sweep`.
Pick one of these for a new row rather than inventing a phrase; put the nuance in the
entry file.

<a id="rollover"></a>
## The rollover rule (the "never grows forever" bound)
When `index.md` exceeds ~30 rows, roll the **oldest / coldest** rows out:
1. **Move** `active/<slug>.md` to `archive/<slug>.md` (`mv`, never `rm`).
2. Add a one-line row to `archive.md`: `- <slug> · <final status> · <reason closed> · <last-touched> · archive/<slug>.md`.
3. Delete the row from `index.md`.

Close a business by its own record: a spoken no (Lost), disqualified, "don't
re-suggest", out of scope, or a scouted lead nobody worked for weeks that the tracker
also shows untouched. A paying client never rolls out. The index is the working set;
the archive is the long tail, and the moved files keep the evidence. This keeps the
@-loaded file cheap forever, which is the whole point of a bounded store.

<a id="template"></a>
## Entry template (`active/<slug>.md`)
```markdown
# <Business Name>  (<slug>)
- **Status:** scouted
- **Owner:** <name>
- **Contacts:** phone · email · FB
- **Current web:** <none / parked domain / old site URL>
- **Lane:** <website lead / reviews lead / both>
- **Hook:** <the specific, honest reason to call them>
- **Verified facts:** <license #, rating, years; each tagged verified|aspirational>
- **Call recon:** gReviews / gRating / gLast / gRivals / gbp / reconDate (or "see tracker")
- **Live demo:** <URL once built AFTER a yes; "local only" until a deploy is approved>
- **Outreach:** <follow-up text or email drafted YYYY-MM-DD / sent by Adam? file path>
- **Pricing quoted:** <plan from the current sheet in monetization.md, as said on the call>
- **Decisions / notes:** <anything non-obvious>
- **$:** <none yet>
```
