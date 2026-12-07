---
name: github-audit
description: Audit GitHub repo health, auto-fix safe issues, run quality gates, deploy, and record decisions across runs. Use when asked to audit a repo, check repo/CI/dependency health, run pre-deploy quality checks, or ship after an audit.
argument-hint: "[audit-only | fix | deploy]"
disable-model-invocation: true
allowed-tools: >
  Read Edit Write Glob Grep WebSearch WebFetch Task AskUserQuestion
  TaskCreate TaskUpdate TaskList
  Bash(gh:*)
  Bash(git status:*) Bash(git add:*) Bash(git commit:*) Bash(git diff:*)
  Bash(git log:*) Bash(git branch:*) Bash(git remote:*) Bash(git fetch:*)
  Bash(git stash:*) Bash(git checkout:*) Bash(git pull:*)
  Bash(npm:*) Bash(pnpm:*) Bash(yarn:*) Bash(npx:*) Bash(node:*)
---

<references_contract>
## References are mandatory, not optional

This skill ships **1 reference file(s)** (2KB). They exist because
the details in them were expensive to learn and are wrong to guess at.

**The rule: read the matching reference BEFORE you act, never after.** Reading it
afterwards to check your work is too late, the mistake is already in the output.
If a task touches an area below and you have not opened that file this session,
you are not ready to do the task. Opening one is cheap; redoing shipped work is not.

Every reference is auto-loaded below, so they are already in context: use them.

@reference/history-format.md

</references_contract>

# GitHub Audit

Comprehensive GitHub repo audit → auto-fix → quality gate → (confirmed) deploy → record.
Tracks decisions in `.planning/github-audit-history.md` for cross-run consistency.

> `allowed-tools` above PRE-APPROVES safe/common tools (it does NOT restrict — every
> tool stays callable). `git push`, `gh pr merge`, and any deploy command are
> deliberately NOT pre-approved, and Phase 4 is gated by an explicit confirmation.

## Run mode (from `$ARGUMENTS`)

`$0` selects scope (default = full):
- **`audit-only`** → Phases 0, 1, 5 only. Report findings; make NO changes, NO deploy.
- **`fix`** → Phases 0–3 + 5. Fix + quality gate; STOP before deploy.
- **`deploy`** or empty → all phases (Phase 4 still requires the confirmation gate).

## Execution rules
- Auto-fix only safe/small items that match a Saved Policy; otherwise STOP and discuss via `AskUserQuestion`.
- Quality gate: zero tolerance — fix ALL errors/warnings/failures (a known flaky test must pass in isolation to count as green).
- Deploy: sequential gates; each step must succeed before the next; **never** without the Phase 4 confirmation.
- Prefer a platform MCP/API over scraping CLI output when one is available (e.g. a hosting or backend MCP for deployment/env status). The repo's Saved Policies name its deploy path: never assume a host the repo has since left.

---

## Phase 0 — Initialize
1. Read `.planning/github-audit-history.md` (Saved Policies + last audits). If it has an `IN_PROGRESS` block, ask the user to **resume** or **start fresh**.
2. `git remote -v`, `git branch --show-current`. Derive `owner/repo`.
3. Detect the project's toolchain (package manager + scripts) from `package.json`, lockfiles, `Makefile`, or the CI config — don't assume one. Note the run mode. Record an `IN_PROGRESS` entry (timestamp + phase) in the history file.

## Phase 1 — Audit (read-only; run checks in parallel)
- **Security:** `gh api repos/{o}/{r}/dependabot/alerts` (open, by severity + package), `.../code-scanning/alerts`, `.../secret-scanning/alerts`, **and the package manager's own audit** (`npm audit` / `pnpm audit` / `yarn npm audit`). They disagree: one audit found 0 open Dependabot alerts beside 2 high and 3 moderate `pnpm audit` advisories. Score and fix from both.
- **CI/CD:** `gh api .../actions/workflows` + recent `gh run list`; read each workflow YAML for stale matrices, missing perms, unpinned actions, broken auth secrets. **Flag every step that hides a failure** (`|| true`, `continue-on-error`, an `|| record_failure` fallback that writes to the same resource that just failed): a step built to carry on must leave a marker (append to `$RUNNER_TEMP/<file>`) that a last `if: always()` step turns into a red run. On one repo, four such steps kept a run green while the disk was full and ten summary docs went unwritten.
- **Branch protection:** `gh api .../branches/{default}/protection` — required checks, strict, enforce_admins, force-push/deletions, reviews.
- **PRs:** `gh pr list --state open` — categorize Dependabot (dev/patch = low, prod/major = high) vs human/bot.
- **Community:** `gh api .../community/profile` + presence of SECURITY.md, CONTRIBUTING.md, CODE_OF_CONDUCT.md, templates, README, LICENSE.
- **Traffic/activity:** views/clones (flag anomalies), stars/forks, open issues.
- **Config hygiene:** `dependabot.yml` ignore rules vs actual deps; linter ignore files; stale CI references.

Compute **health score** (rubric below) and a severity-tagged findings list (auto-fix / discuss / info).

### Health rubric (start at 100, floor 0)
- secret-scanning alert: −20 each · critical dep alert: −15 · high: −8 · moderate: −3 · low: −1
- failing required CI on default branch: −15 · no branch protection: −10 · no required checks: −5 · missing SECURITY.md: −5
- community profile <100%: −(100−profile)/5 · open Dependabot PR >30d old: −2 each
Record `health_before`; recompute `health_after` post-fix.

## Phase 2 — Fix  *(skip if mode = audit-only)*
- **Auto-fix** items matching a Saved Policy (community files, stale workflow config, stale ignore rules). Log each.
- **Dependabot (Saved Policy seed):** prefer a **bulk dependency update** via the project's package manager (`npm update` / `pnpm update` / `yarn upgrade` — caret-safe) plus overrides for stubborn transitive CVEs, then run the audit (`npm audit` / `pnpm audit` / `yarn npm audit`) until clean; **close the grouped Dependabot PRs as superseded** rather than rebase-merging each. Confirm new policies with the user and save them.
- **An override floor carries its major's ceiling** (`brace-expansion >=5.0.12 <6`, never a bare `>=`), or the floor can pull in the next major on the next install.
- **A release-age floor picks the version, not the PR.** With pnpm's `minimumReleaseAge` (7 days on one repo), `pnpm add motion@^13` installs the newest version at least that old (13.4.1 while the PR named a newer one). Read the changelog up to the version that actually installed, and note that the floor silently blocks a security patch younger than it unless the package is excluded by name.
- **`gh pr close --comment` SILENTLY DROPS THE COMMENT when the PR is already closed, and still exits 0.** Dependabot auto-closes its PRs the moment the superseding change lands on the default branch, so this is the NORMAL case, not an edge one. Post with `gh pr comment <n> --body ...` and then **re-read the thread** to confirm it landed. Verify the artifact, never the exit code. (Hit on all 8 PRs in one audit.)
- **Give each closed PR its own reason, not a blanket "superseded".** A grouped PR often contains one package you deliberately did NOT take, and that exception is the single most valuable thing to record where the next person will look for it.
- **Discuss** (via `AskUserQuestion`) anything medium/breaking: production major bumps, permission/branch-protection changes, anything that could break the build. Offer to save each decision as a policy.
- **A dependency can be green in the BUILD and destroy the test suite** (differing module resolution), so never accept a build as evidence a bump is safe. Conversely a bump can break only `next build` (route type generation) while typecheck and dev pass. Run the project's full gate, not a subset.

## Phase 3 — Quality gate  *(skip if mode = audit-only)*
Run the project's quality scripts (detect them from `package.json` scripts / `Makefile` / CI), then fix and loop until clean. Typical order:
1. typecheck  2. test  3. build  *(e.g. `npm run typecheck && npm test && npm run build`, adapting to the detected commands)*
- A failing test that's a known parallel-flake: re-run it in isolation; an isolated pass counts as green.
- Never suppress warnings — fix them. Stuck after 3 attempts → stop and ask.
- **Use the project's real pre-push gate, not a subset.** Check its docs: a `test:fast` that runs 2 of 4 vitest projects will pass over the file that breaks CI.
- **Run the build ALONE, in the FOREGROUND, and redirect rather than pipe.** Three separate traps, all hit: `build | tail` makes `$?` tail's exit code so a FAILED build prints exit 0; `run_in_background` builds get killed on some machines while foreground ones complete; and the Bash timeout is capped at **600000 ms**, silently clamping larger requests, so chaining `typecheck && build` in one call spends the budget before the build starts. If a build will not finish, free memory (a long-lived `tsserver` had grown to 1.6 GB) rather than retrying.
- **A dependency can be green in the BUILD and destroy the SUITE**, and vice versa — a bad route export fails only `next build`, never typecheck or dev. Neither one substitutes for the other.

## Phase 4 — Deploy  *(only if mode = deploy/empty; otherwise STOP and report)*
**CONFIRMATION GATE (mandatory):** before any push/deploy, present an `AskUserQuestion` summarizing exactly: files to commit, the commit message, whether it pushes to the default branch, and whether a deploy will run. Proceed only on explicit approval (honor any "always deploy"/"never auto-deploy" Saved Policy).

Then, sequentially (stop on any failure):
1. **Commit** — stage only audit-changed files: `git add <files>` → `git commit`. Skip if nothing changed.
2. **Push** — `git push origin <branch>`; verify with `git status`.
3. **Backend/migration deploy — CONDITIONAL:** only if the change touches backend/infra that needs a separate deploy step (a backend service, DB migrations, etc.), **or a dependency the backend bundles changed**: a `package.json`/lockfile bump of a package any backend file imports. One audit changed no backend file and still needed the deploy; check with `grep -rl "from ['\"]<pkg>" <backend-dir>/`. Otherwise skip (frontend-only changes usually don't need it). Run the project's documented deploy command.
4. **Verify the deploy by its own record, for THIS commit.** Where the site deploys through a GitHub workflow, wait on the runs whose `headSha` is the pushed commit: `gh run list --limit 20 --json headSha,name,status,conclusion` filtered on the SHA, polled in the background rather than with a foreground `sleep`. `gh run list --commit <sha>` returned nothing in one audit. A failed build ships nothing and the old release keeps serving, so read the conclusion, then check the live site. Paths the workflow's `paths-ignore` skips deploy nothing, which is correct. **A green run isn't always a deploy:** a workflow can build and hold the release for a deploy window (its deploy step shows `skipped`), so read what's live from the host itself. Where the host auto-deploys on push, confirm the deployment reached a ready/healthy state via the platform's MCP, CLI, or dashboard (some CLIs print their tables to stderr: capture `2>&1`). Report the final URL + status.

## Phase 5 — Record & prune
Append an `Audit N` entry and prune to the **last 3 full audits** (preserve Saved Policies; compress older to one-line summaries). Full template + rules: see [reference/history-format.md](reference/history-format.md).

Then report: health before→after, what was fixed, deploy status, deferred items.

---

## Error handling
| Situation | Action |
|---|---|
| GitHub API fails | `gh auth status`; retry once; then report |
| Quality gate loops >3× | Stop; show what's failing; ask |
| Deploy step fails | Stop immediately; do NOT proceed; report |
| Resumed run (IN_PROGRESS) | Re-read checkpoint sub-steps; **guard against double commit/push/deploy** (verify the commit isn't already pushed) before re-running Phase 4 |
| History file missing/corrupted | Back up; create fresh structure; warn |
| No remote | Help add one or skip remote-dependent checks |
