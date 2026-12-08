# Outreach after the call: the follow-up text, the email, the reminder

**The call comes first. Everything in this file happens after a conversation.** The script
for the call itself lives in one place, `phone-script.md`. This file covers what you send
once someone has spoken to you: the reminder text, the follow-up email, the demo link, and
the texts a paying client needs from Adam. Rewritten 2026-10-13 to the call-first rules; the
June "mockup-first" cold pitch it used to teach is at the bottom as history.

## Contents
- [The order, and why](#the-order-and-why)
- [What the follow-up says](#what-the-follow-up-says)
- [Which mailbox and which identity](#which-mailbox-and-which-identity)
- [Copy rules](#copy)
- [Owner-action texts for clients](#client)
- [Timing](#timing)
- [History: the retired cold pitch](#history)

<a id="order"></a>
## The order, and why
1. **Call** (`phone-script.md`). A demo is never built for someone you haven't spoken to: 18
   of 24 demos built before a conversation went Lost the same way ("built, texted, no
   answer, gave up", doctrine §2j).
2. **Book the look before you send the link:** *"I'll send it over now. Are you around
   Thursday morning for ten minutes so I can walk you through it?"* A time on the calendar
   beats a permission to text.
3. **Show the demo on a call** (FaceTime with a shared screen works for a trade who isn't at a
   computer). **The call is the delivery and the text is the reminder.**
4. **Every delivered demo gets a `nextDate` in the tracker. No exceptions.**
5. **A lead you haven't reached gets dials:** three minimum, at different
   times of day, before anything is Lost (phone-script addendum B). A cold text reads as spam
   and a cold demo link is the pattern that lost 18 of 24.

<a id="say"></a>
## What the follow-up says
- What you agreed on the call, in one line, in their words.
- The link (demo, audit, or agency.example/pricing/ when they asked about price; the prices are
  the Oct 4 2026 sheet in `monetization.md`).
- The time you booked, and how you'll do it (call, FaceTime).
- One honest exit: *"if it's not for you, just say so."*

Proof link after a call: agency.example (live client work and written prices). Its reviews
automation isn't built yet, so the follow-up for a reviews lead promises a conversation and
no start date (`reviews-engine.md`, STATUS).

<a id="from"></a>
## Which mailbox and which identity
Outreach goes out under the persona **Adam J Ali**. **Never reply to a lead from the persona
Gmail** (it stays private); answer from a domain mailbox (Zoho free), per
`~/.claude/reference/demo-site-business.md`. hello@agency.example forwards to the persona inbox,
which receives only.

<a id="copy"></a>
## Copy rules (folded in from cold-outreach-perm)
- **Personalize the body, never the subject** for some verticals: for lawyers, a
  personalized subject cut open rates ~31%. Keep subjects plain and honest.
- **Don't announce the personalization creepily.** Never write "I used your photo"
  or "a photo of you and [their spouse]": from a stranger that reads as
  surveillance. Reference their *story, work, and own words* (tagline, years,
  family-owned), and let them *discover* the personal touches (their photo, their
  quote) when they open the site. The site proves you did the homework; the
  message shouldn't sound like you've been collecting their pictures.
- Plain near-black text, system font, one CTA link; no heavy formatting (clients
  strip it; it also reads as marketing).
- **Value-first**: the thing you promised on the call, before any ask.
- Writing voice: `~/.claude/CLAUDE.md`, "Writing voice". Run
  `python3 ~/.claude/skills/office-docs/scripts/voice-check.py <file>` on any draft.
- **Preview before send.** Always show Adam the exact draft. **This skill drafts only; Adam
  sends**, and "let her know X" means draft it and show it, never send.

<a id="client"></a>
## Owner-action texts for clients (2026-09-23)
When a client must act (repoint a Google listing, fix Facebook hours), the text is a draft in
the client's repo: `research/TEXT-<WHO>-<TOPIC>-<date>.md`, with an evidence header (what was
read, where, when) above the paste-ready text. Re-read the listing right before it goes out:
the metro's Facebook hours changed between 8 PM and 11:45 PM the same night. Resurface the text
paste-ready at the end of the round; Adam sends.

<a id="timing"></a>
## Timing
- Trades are reachable before ~7:30am and after ~4:30pm; texts land best early morning
  (~7–8am) or evening (~6–7pm), Tue–Thu, not mid-day when they're on a job.
- After a soft no, the follow-up is a dated call: *"When should I check back, a month?"*, written into `nextDate` while they're on the phone.

<a id="history"></a>
## History: the retired cold pitch (June 22 to Oct 13 2026)
The original method was **mockup-first**: build the demo, then "I already built it, here's
the link", sequenced **Facebook DM first → email (referencing the DM) → text 2-3 days later
only if no reply**, one gentle follow-up, generated by `scripts/outreach-page.sh` into a
copy-paste HTML page. Three things retired it: Adam's own notes ("hung up when heard the
deadly word website"; the generated drafts opened "I build websites"), the 133-lead read (18
of 24 cold-delivered demos Lost), and the call-first rule set on Aug 10. A Facebook Messenger
test of the demo link was proposed on Jul 28 and never recorded as run. The script was moved
to `~/.Trash/site-prospector-removed-2026-10-13/scripts/outreach-page.sh`; its old drafts are
in `~/money/_archive/outreach-drafts/`.
