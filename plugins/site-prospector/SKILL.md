---
name: site-prospector
description: >-
  Run Adam's local-business pipeline in my state, call first: scout businesses worth calling
  (reviews leads for shops Google already feeds, website leads for owners with no site, a dead
  domain or a checkable problem with their own name), present them honestly one at a time,
  verify the facts, prepare the call from the phone script and its recon line, and log every
  outcome to a bounded ledger and the live lead tracker. After a yes on the phone, route the
  lead: build the demo with site-forge (never before the call, never deployed without Adam's go)
  or take it down the reviews offer. Use whenever the user wants leads, prospects or candidates
  to call, "give me one to call", a sweep of a town or a trade, call prep for a business, what
  to say when a prospect asks the price or how many leads they'll get, the reviews offer, a
  follow-up text after a call, or which tracker leads were given up on too early, even without
  saying "site-prospector". For law-firm outreach use cold-outreach-perm; for editing an existing
  client's site use site-forge.
argument-hint: "<trade + area, e.g. 'tree service in a nearby town ST'> [how many]"
---

<references_contract>
## References are mandatory, not optional

This skill ships **14 reference file(s)** (268KB). They exist because
the details in them were expensive to learn and are wrong to guess at.

**The rule: read the matching reference BEFORE you act, never after.** Reading it
afterwards to check your work is too late, the mistake is already in the output.
If a task touches an area below and you have not opened that file this session,
you are not ready to do the task. Opening one is cheap; redoing shipped work is not.

The map, with the trigger for each file, is the table right after this manifest. Treat it
as the index of what you must know before touching each area.

Manifest:

- `references/operation-context.md` (41KB, auto-loaded): The operation as it stands: the money play, the demo fleet list, the head steps and media policy site-forge reads from here, truth discipline, the Lead & Call Tracker, the Jul 28 call evidence, client milestones (the junk-removal client, the truck client, the seafood build) and agency.example
- `references/commercial-b2b.md` (7KB): Commercial / B2B work for local trades: why it's a list problem where B2C is a search problem, the qualifying gate, what we can and can't deliver (no ads)
- `references/docs-ledger.md` (4KB): The bounded ledger: files, statuses, the rollover rule (closed entries move to `ledger/archive/`), the entry template
- `references/fact-verification.md` (6KB): Truth discipline before building or pitching: what to verify where, the same-name trap, verified vs aspirational, the demo disclaimer, aggregators are stale, recon sources that lie or are underused
- `references/geogrid-rank-audit.md` (6KB): The geo-grid map-pack scan: our best free pre-call artifact, which tools are free, and why we must never build one
- `references/monetization.md` (19KB): The current price sheet (Oct 4 2026), the retainer principles, competitor benchmarks, domain costs and ownership, Stripe billing, and the history of older prices
- `references/operation-rules.md` (14KB, auto-loaded): Operation rules: who to scout, what to say, what never to claim (12 sections, most of them pointers to their full home)
- `references/outreach.md` (6KB): After the call: the follow-up text, the email, the demo reminder, which mailbox, copy rules, owner-action texts for clients
- `references/paid-ads-and-attribution.md` (8KB): Paid ads, conversion tracking and closed-won attribution, and the objective reason not to sell ads to trades
- `references/phone-script.md` (49KB): THE SCRIPT, the one home for the call: before you dial, gatekeeper, opener, capacity gate, the ask and the price, objections, hard rules, the one-page card, the reviews script, the tracker playbook and the recon fields
- `references/reviews-engine.md` (22KB): The reviews offer: what isn't built yet (STATUS), velocity, the platform rules that get reviews deleted, who to call for reviews, competitor teardowns, the build chosen Oct 6
- `references/scouting-doctrine.md` (70KB): The scouting doctrine: precedence, tiers, the vertical catalog, the 0-100 rubric with gates G1-G4, the converting-lead profile (§2d), the bad-site bar (§2g), the 133-lead outcome data (§2j), sources and sweeps
- `references/social-harvest.md` (14KB): Getting everything off a prospect's Facebook, Instagram and Nextdoor, including full-resolution photos
- `references/twilio-a2p-10dlc.md` (8KB): Twilio A2P 10DLC for missed-call text-back, as a reseller: what to register, fees, vetting time, and the reseller rule (moved from site-forge Oct 13 2026)

| Task | Read first |
|---|---|
| Any scout or sweep | `scouting-doctrine.md` (precedence line, then §2d, §2g, §2j, §3); `operation-rules.md` #11 |
| A reviews lead, or anything about the reviews offer | `reviews-engine.md` (STATUS first), `phone-script.md` §E |
| A prospect whose presence is all social | `social-harvest.md`, before touching the browser |
| A prospect who has, or had, a website | `scouting-doctrine.md` §2g-§2h, then `scripts/audit-incumbent.py` and `scripts/audit-legacy-urls.py` |
| Verifying facts, owner identity, licences | `fact-verification.md` |
| Preparing or reviewing a call | `phone-script.md` (§0, the one-page card, §F), `geogrid-rank-audit.md` |
| Any price, plan or "how much" question | `monetization.md` (the sheet at the top) |
| A follow-up text or email after a call | `outreach.md` |
| Commercial, HOA, property-manager work | `commercial-b2b.md` |
| Ads, CAPI, pixels, cost per lead | `paid-ads-and-attribution.md` |
| Writing to the ledger | `docs-ledger.md` |
| Domains, billing, a converting client | `monetization.md` (domain section, Billing), `operation-rules.md` #10 |
| Anything about the build itself | `/site-forge`, which owns it; the head steps and media policy it reads are in `operation-context.md` |
</references_contract>

# Site Prospector

<objective>
The front of Adam's local-business work: find my state businesses worth a call, tell him
about them honestly, one at a time, prepare the call, and log what happened. **Call first,
build only after a yes.** A yes then goes down one of two paths: a website (built with
`site-forge`, shown on a call, then a reminder text) or the reviews offer, which has been the
lead offer since Oct 6 2026 and whose automation isn't built yet. Nothing goes out without
Adam: he makes the calls, he sends every message, and every deploy waits for his go in the
moment. Truth discipline is core (claims verified or labelled, a not-affiliated disclaimer on
every demo, no lead-count numbers, no paid-media bluffing), and the ledger stays bounded so
the pipeline never loses state and never grows forever.
</objective>

<context>
@ledger/index.md
@~/money/pricing.json
@references/operation-context.md
@references/operation-rules.md
</context>

<execution_context>
Hands-on research and preparation; Adam owns every outward act.
- 🟢 Auto: search and scout, evaluate and score, verify facts, fill the call recon fields,
  add a fresh lead to the tracker with `tracker.py add`/`patch` the minute it's found, write
  the call prep, draft follow-up texts and emails, update the ledger and lessons.
- 🟡 Ask: which leads to pursue when several are queued; **start a demo build only after Adam
  reports a yes on the call**; **every deploy, immediately before it** (default is local
  preview; a deploy needs a paying client or a scheduled demo, and one approval never covers
  the next); `scripts/tracker-hygiene.py --revive` (it writes to the live tracker); custom
  domains; repointing a client's form leads; any signup that takes Adam's identity (the Resend
  account for reviews is his).
- 🔴 Never: send, post or publish outreach (drafts only; "let him know X" means draft and
  show); build a demo for someone Adam hasn't spoken to; text a demo cold; quote a price that
  isn't on the Oct 4 2026 sheet; give a lead-count number; bluff paid media; publish a
  flagged-unverified claim without the demo disclaimer; sign a reviews client before the
  sender exists; pay for anything.
Quality note: each demo is built as well as `site-forge auto` reaches, then a per-site
"upgrade to full" flag is surfaced so a winner can be re-run with `site-forge full`.
</execution_context>

<process>

<phase name="0_start">
## Phase 0: Start the run
- The index is loaded above. Before scouting, check the tracker for what Adam has already
  seen (`python3 ~/money/lead-tracker-cloud/tracker.py get <search>`): he wants fresh leads
  only (*"no i already looked at them, i want fresh"*, Oct 5 2026).
- Surface the saved rules that touch this run from `ledger/lessons.md` (its header says how
  to read it; topics `verify`, `scout`, `targeting`, `call`).
- Say what's due: overdue `nextDate`s and demos with no follow-up date are the cheapest wins
  in the pipeline (doctrine §2j). `scripts/tracker-hygiene.py` (report mode, read-only) lists
  them; run it when Adam asks or once a week.
</phase>

<phase name="1_scout">
## Phase 1: Scout (two lanes)
Read `references/scouting-doctrine.md` first: its precedence line says which section wins
(§2j, our own outcome data, outranks everything). Scope: my state-wide except a nearby town and
a nearby town, rural weighted up, every local vertical in the catalog; stop pressure washing and
mobile detailing (§2j), ease off lawn as the default sweep.

**Reviews lane (the lead offer since Oct 6 2026).** A claimed Google profile (replies or
posts), 4.5 or better, recurring customers (pool routes, pest control, house cleaning, lawn
routes), a crew or spare capacity, and a review count far behind the top of their own town's
Maps list. Website status doesn't matter. Detail: `references/reviews-engine.md`, "WHO TO CALL
FOR REVIEWS"; why: `references/operation-rules.md` #11.

**Website lane.** No working site is the default (§2g), and a maintained-but-thin real site is
an equally valid lane (the Aug 10 amendment, §2j). Strong-review shops get a website call only
on a checkable problem with their own name: the .com goes somewhere wrong, a "Launching Soon"
page they paid for, a dead domain they still own (§2k). The converting-lead profile (§2d): an
established trade hustling on Nextdoor and Facebook groups with 0-1 reviews and no Google
profile; you find them where they post, because they're absent from the map pack. A site counts as "really bad" only on a
mechanical failure you've rendered at 390x844 and looked at; if they have a site, run
`scripts/audit-incumbent.py <domain>` before forming any opinion, and never let a Class-B
finding become a Class-A verdict (§2h).

**Where and how.** The Maps sweep (doctrine §3, "Google Maps sweep, the fast way"), the
verified state feeds (the state corporate registry daily filings and DBAs, the state licensing board downloads, the state wildlife/marine licence registry licences), Nextdoor
and local Facebook groups for §2d, jina search and read (`r.jina.ai` works keyless; the key
lives with the `jina-image-search` skill). For a social-only prospect read
`references/social-harvest.md` before touching the browser.

**Gates before anything is scored** (doctrine §2): G1 no real site for the website lane, by the
permutation plus fetch-and-read method, never from a search result or an HTTP status; G2 a real
business with customers in the last ~6 months; G3 at least one working channel (a reviews lead
is judged on its claimed Google profile, a Facebook page isn't required); G4 a clean record.
Apply the recency bar first; it kills the most. Then the capacity question: a one-man route is
allowed, but turning work away means not a lead today (§2i). Score with the 0-100 rubric and
its bands.

**Deliver one at a time** (Adam, Oct 5 2026: *"give me one first to call while you work on the
rest and keep doing one by one like that you know so i always got someone to call and arent waiting"*).
**Fresh only**: never re-serve a lead he's already seen or called (*"no i already looked at them, i want
fresh plz"*, when I offered four uncalled leads from the previous sweep). Each lead: name, phone, owner,
the one checkable hook, the weak spot, today's closing time (call-before-X when it's soon), any
never-publish warnings, and it goes into the tracker the same minute with its recon fields. When
several are queued, give a call-order table sorted by who closes first. Between leads, read the
tracker for his results and steer by them; ask for a one-line reason on each Lost.
</phase>

<phase name="2_present">
## Phase 2: Present honestly, Adam picks
Lead with the truth (Adam's standard: objective, lean-skeptical, no manufactured
confidence). For each lead give the hook (why them), the reputation reality,
warts included, the fit, and the catch. Surface weak leads *as weak*; never inflate a thin one
to pad the list. Adam picks who to call; the job is an honest board.
</phase>

<phase name="3_verify">
## Phase 3: Verify the facts and fill the recon line
Per `references/fact-verification.md`: entity (the state corporate registry), licence (the state licensing board), BBB, manufacturer
locators, review platforms read live. **Confirm identity on three axes at once** (legal name,
area code, street address) and only accept a phone tied to that entity's own page; the
same-name company is the default search result and it's the one with a website. Mark every
claim **verified** or **aspirational**.

**Run `scripts/audit-legacy-urls.py <their-domain>` on anyone who has, or ever had, a site.**
It reads the Wayback index and checks every URL the domain served against the live site. Exit
0 is clean, 1 found dead URLs (free, verifiable pitch material about THEIR loss), and **2 is
BLIND: Wayback didn't answer or holds nothing, so nothing was checked. Never record a 2 as a
pass.**

**Fill the CALL RECON fields from a primary source** (`references/phone-script.md` §F):
`gReviews` `gRating` `gLast` `gRivals` `offGoogle` `gbp` `listSize` `crm` `reconDate`.
**Accurate or blank, never a guess**; over 30 days old is "re-check".
</phase>

<phase name="4_prepare_call">
## Phase 4: Prepare the call
`references/phone-script.md` is the method; give Adam what its §0 checklist needs:
- **Website lead:** three specific defects he can make them see on their own phone
  (`scripts/audit-incumbent.py` plus site-forge `scripts/audit-rendered.js`), the free audit with
  a geo-grid scan at the top (`references/geogrid-rank-audit.md`: free tools only, never build
  one, describe and never predict), and their best hidden product.
- **Reviews lead:** their count against the top three in the same search, when the last review
  landed (`gLast`), and the qualifier that makes them say a number (customers with mobiles on
  file, in which software).
- **Both:** the owner's real name, their slow season, the capacity question first, the price
  if asked, from the loaded `~/money/pricing.json` (website, own it outright, reviews, both;
  slots and how to change them: `~/.claude/reference/pricing.md`), and the free tip that proves you know the subject (the GBP
  name keyword, given with its suspension risk named; never done for them).
- Never a lead-count number: arithmetic on a number THEY give you is fine, a forecast isn't.
  Paid ads: *"I don't run paid acquisition"* (`references/paid-ads-and-attribution.md`).
- Commercial or HOA work is a list problem with its own method: read
  `references/commercial-b2b.md` before answering.
</phase>

<phase name="5_call_and_log">
## Phase 5: Adam calls; log it before the next dial
Adam makes every call. Log each one the moment it ends:
```bash
python3 ~/money/lead-tracker-cloud/tracker.py log "<business>" "<outcome>" "<note>" [HH:MM]
python3 ~/money/lead-tracker-cloud/tracker.py patch "<business>" status=... nextAction=... nextDate=... nextTime=...
```
- **Three dials at different times of day before anything is Lost**; Lost is a spoken no.
- **A soft no gets a `nextDate` on the call**, and a Lost gets a one-line reason ("website does
  nothing", "full", "price"): a Lost with no reason teaches the next sweep nothing.
- A yes routes to Phase 6a (website) or 6b (reviews), or both on the {both} plan.
- `scripts/tracker-hygiene.py` lists overdue dates, Lost after fewer than 3 dials, soft nos with
  no date and leads never dialled (read-only; `--revive` writes and needs Adam's yes).
</phase>

<phase name="6a_website_path">
## Phase 6a: After a yes: the website path
1. **Write the brief** at `~/money/<slug>/research/BRIEF.md` (never published) and the ledger
   entry `ledger/active/<slug>.md` with the verified facts. Re-check and re-stamp the recon
   fields: a review count from weeks ago is the stale number hard rule 9 exists to stop.
2. **Re-verify "no website" at build time** (the that surname and Better Batchh traps).
3. **Invoke `site-forge` in `auto` mode** pointing at the brief. site-forge owns the build (the
   design stack, the gates, the head steps, the media policy); don't re-implement its recipes
   here. If it isn't installed, say so.
4. **QA on a LAN preview of `dist/` on Adam's phone before any deploy**, never the project root.
5. **Show the demo on a call.** Book the look before sending the link (*"Are you around Thursday
   morning for ten minutes so I can walk you through it?"*); the text is the reminder afterwards
   (`references/outreach.md`). **Every delivered demo gets a `nextDate`. No exceptions.**
6. **Deploying is never automatic.** Ask Adam immediately before every deploy; only for a
   paying client or a scheduled demo that needs a live URL; one deploy per review round; publish
   `dist/` only. Confirm the live URL and that the demo carries the not-affiliated disclaimer.
7. **When a demo becomes a client,** strip the demo scaffolding before the first invoice
   (`references/operation-rules.md` #10), tell them the domain is in our account and moves to
   their name whenever they want, and turn auto-renew on (`references/monetization.md`).
</phase>

<phase name="6b_reviews_path">
## Phase 6b: After a yes: the reviews path
- **The offer:** {reviews} a month, or {both} with the website (`~/money/pricing.json`). The call is
  `references/phone-script.md` §E (the customers-on-file qualifier is the best line in it).
- **What isn't built yet, from the files (checked 2026-10-13):** none of the sending automation.
  The Oct 6 plan (Resend email on `reviews.agency.example`, our own click redirect, a day 1 / 3 / 7
  track, the two-box job form, alerts, reply drafts, review images, the monthly report) is still
  all open; Adam hasn't signed up for Resend; the tracker's BUILT / NOT BUILT card has every box
  unticked; no reviews code exists under `~/money`. agency.example advertises all of it
  (`references/reviews-engine.md`, STATUS).
- **So: pitch it, book the conversation, and don't sign a reviews client until the sender, the
  follow-ups and the report exist.** Until then, what's real: the owner texting his own review
  link, a printed QR card, replying to reviews by hand, and the Google profile work.
- **Platform rules before anything is promised:** no incentive of any kind, never ask for five
  stars, no gating, no blasting the whole list, never write the review, never ask on Yelp, and
  read their recent reviews before selling a push (`references/reviews-engine.md`).
- **Texting is registered per client**, takes weeks and needs the client's own details: start it
  the day a client signs, and start on email.
</phase>

<phase name="7_ledger">
## Phase 7: Update the ledger and the lessons
Per `references/docs-ledger.md`: the entry file holds the detail, the index row stays under
~300 characters (`slug · status · URL · last-touched`), a sweep gets its own
`ledger/sweeps/<date>-<name>.md`, and lead status itself lives in the tracker. Apply the
rollover bound: past ~30 rows, move closed and oldest entries to `ledger/archive/<slug>.md`
(move, never delete) with a one-liner in `ledger/archive.md`. Capture anything learned the
hard way in `ledger/lessons.md`.
</phase>

</process>

<saved_rules_format>
Accumulate learnings in `ledger/lessons.md` (durable). Format:
`- {topic}: {rule}, set {YYYY-MM-DD ET}` (older entries use ` — set`; both are valid).
e.g. "verify: the same-name company is the default search result", "call: book the look
before sending the link". A lesson whose full text belongs in a reference file or in site-forge becomes a
one-line pointer naming that file; a superseded lesson keeps its text after a SUPERSEDED note.
Surface the relevant rules at the start of a run.
</saved_rules_format>

## Bounded ledger (never grows forever)
- `ledger/index.md` (@-loaded): the working set, ~30 rows, one short line each.
- `ledger/active/<slug>.md`: the full entry while a business is in flight; slug matches the row.
- `ledger/sweeps/<date>-<name>.md`: one file per sweep (method, leads, drops).
- `ledger/archive.md`: one-liners for closed, cold or rolled-out businesses.
- `ledger/archive/<slug>.md`: their full entries, moved, never deleted.
- `ledger/lessons.md`: saved rules.
Format and rollover rule: `references/docs-ledger.md`. A paying client's ops log lives in the
client's own folder (`~/money/junkremoval-demo/ops-log.md` is the model), with a short entry here.

<recovery_protocol>
Interrupted mid-scout → resume from the tracker and the newest sweep file. Mid-call-prep → the
recon fields on the tracker lead show what's done. Mid-build → check `~/money/<slug>/` and the
entry; a build is never deployed as part of recovery. Mid-follow-up → drafts are idempotent;
regenerate, and never re-send (nothing here sends).
</recovery_protocol>

<error_handling>
- `site-forge` not installed → surface it; never inline its build logic.
- Fact sources blocked or empty → a researcher agent; an unverifiable claim stays aspirational.
- Same-name entity ambiguity → stop and confirm identity before calling or building.
- `audit-legacy-urls.py` exits 2 (BLIND) → re-run later; record nothing.
- The tracker refuses a write (409, the database moved) → `tracker.py` retries; never write the
  store with raw curl.
- Ledger index past ~30 rows, or a row past ~300 characters → apply the rollover rule.
</error_handling>

<success_criteria>
- [ ] Leads delivered one at a time, fresh, each with a checkable hook, its weak spot and today's
      closing time, weak leads presented as weak.
- [ ] Facts verified or labelled aspirational; recon fields captured and dated from a primary source.
- [ ] Each call prepared from `phone-script.md`; any price quoted came from the Oct 4 2026 sheet;
      no lead-count number, no paid-media claim.
- [ ] Every call outcome logged in the tracker; every soft no and every delivered demo has a `nextDate`.
- [ ] A demo was built only after a yes on the call, through `site-forge`, and nothing was deployed
      without Adam's go in that moment; every demo carries the not-affiliated disclaimer.
- [ ] A reviews lead was promised nothing that isn't built, and no reviews client was signed
      before the sender exists.
- [ ] Every message is a draft Adam sends himself.
- [ ] Ledger updated: index near 30 rows and each row short, closed entries moved to
      `ledger/archive/`, lessons captured.
</success_criteria>
