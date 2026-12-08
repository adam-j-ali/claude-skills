# Monetization: pricing and positioning

## THE CURRENT PRICE SHEET LIVES IN `~/money/pricing.json`

Read it (it loads with this skill); never quote a price from this file. How to change a price and what
rebuilds from it: `~/.claude/reference/pricing.md`. The table below is the sheet as Adam set it on
Oct 4 2026 (published on agency.example Oct 5), kept for what each plan includes and why it was priced so.

| Plan | Price | What it is |
|---|---|---|
| **Website** | **$87 a month**, no setup fee | Custom site, hosting, domain, security, quote form, local SEO + AI search setup, changes on request, Google profile optimization |
| **Own the website** | **$497 once** | The finished site's files and the domain move to them; no ongoing work |
| **Reviews** | **$67 a month** | Requests after every job (text + email), past customers in weekly batches, replies to every review, alerts, monthly report, review images, Google profile optimization |
| **Both** | **$127 a month** | Website + Reviews ($27 less than apart) |

Terms around it: no contract, cancel by email, **first month refunded on request within 30 days**,
the site built on a private link and **seen before the first payment**, never a results guarantee.
Adam floated "$125 + $25 site, $67 reviews" first; the advice that set the sheet: $87 matches what the junk-removal client
already pays (the metro pays $67, under the public price, which is fine), the bundle shares the Google
profile work so a discount is real, and a $370 buyout was ~4 months of $87 against a ~10-12 month
average life at 8-10%/month churn, so $497 (his the seafood build quote). **The only current price is `~/money/pricing.json`.
Every older number lives in "History" at the bottom of this file.** Stripe links at
these prices don't exist yet (the live links are the old ones on the persona account; see
"Billing" below).

**Two plans on the sheet aren't deliverable in full yet.** The reviews plan's automation (the sender,
the follow-ups, alerts, reply drafts, images, the monthly report) isn't built (`reviews-engine.md`,
"THE BUILD WE CHOSE"), so don't sign a reviews client until it exists. The website plan and the Google
profile work are real today.

Honest framing first (Adam's standard): this model works, but it's a *volume*
game with low cold-conversion. It isn't passive and it isn't "minimal marketing."
What makes it pay is the reusable template (the next demo is ~45 min); the
calling grind stays.

**Since Oct 6 2026, lead with reviews ({reviews}).** For a business Google already feeds, the
website is the add-on (or the "both" plan at {both}); `operation-rules.md` #11 has the evidence.

## The model (the principles, still current)
- **Recurring beats one-time.** A one-time build is quick cash but you're always
  hunting the next sale. The real game is the **monthly plan** on the sheet above
  (hosting, the quote form, changes on request): it compounds, and a static site
  needs almost no upkeep, so it's near-passive once live. Hosting cost ≈ $0
  (Netlify free tier), so it's almost pure margin. The `{own}` buyout (`~/money/pricing.json`) exists for the
  owner who won't pay monthly.
- **Low upfront friction.** No setup fee, the site seen before the first payment,
  and the first month refundable: a skeptical solo tradesperson balks at a $2k
  check, not at a monthly plan he can cancel by email.

## The math (toward the $1–5K/mo goal)
At the Oct 4 2026 prices (recompute from `~/money/pricing.json` when they change). At **$87/mo** (website): **$1K/mo ≈ 12 clients · $3K ≈ 35 · $5K ≈ 58.** At $67 (reviews) it's about
15 / 45 / 75; at $127 (both) about 8 / 24 / 40. Measured on our own calls: 2.9% of conversations
booked a meeting (183 dials, 68 humans, Aug 13), so 12 to 58 *sticking* clients means **hundreds** of
conversations. That's months of grind. State this plainly; don't manufacture confidence about
"easy passive income."

## Retainer principles that outlived the July ladder

The July ladder (Basics / Response / Systems / Ads) is history now (see History below), but four
things its research found still hold:

**Recurring revenue requires recurring usage.** Juan's $199/mo offer was killed on a call by *"why
would I pay you every month for a website you build once?"* The price didn't fail; the
justification did. Every plan needs at least one thing the client personally touches monthly. On
the current sheet that's the reviews plan (requests, replies, the monthly report) and, for a
website-only client, changes on request. Text-back carries real cost (Twilio, per-message fees, A2P
registration taking days to weeks per client), which is why it isn't on the sheet.

**Two numbers to plan against, ahead of the headline ones:**
- **Churn runs 8-10%/month at low ticket** (Kai's own figure; the higher-ticket agency he
  was talking to runs 3%). You replace the whole base yearly, so retention work outranks
  acquisition sooner than feels natural.
- **Target 1:1 on acquisition:** spend up to one month's fee to win a client, since month
  two is margin. A beginner with no staff can genuinely hit this; at scale it gets hard.

**Commercial / B2B is a separate engagement, off the sheet.** Everything above sells
inbound B2C. Commercial work (HOA and property management, GCs, facility managers) is outbound and
relationship-driven, so it prices on its own: a setup project plus a **monthly outbound retainer**.
Sell it as "in front of the 60 people who control the contracts in your county," never as lead
flow. Qualify hard first: net-30-to-60 terms and a $1M COI requirement disqualify most one-truck
operators. Full method: `references/commercial-b2b.md`.

## Tactics
- **Productize the template.** One tight, modern site with the quote form, built
  fast from the reusable template, aimed at local trades with no working site
  (there are thousands). Volume + a tight pitch beats bespoke artistry per prospect.
- **First client = a test.** Land them or not; if they ghost (common for
  marketing-skeptical trades), move on fast. Don't over-invest in low-odds
  prospects — that's what the prospector pipeline is for.

## Paid ads aren't on the sheet, and the reason is volume

Home: `paid-ads-and-attribution.md` (read it before answering anyone on paid acquisition). The short
form: ad platforms need roughly **50 conversions per week** to optimize at all, and a trade doing 30
jobs a month is an order of magnitude below that, so GBP + reviews is the correct answer at that
volume, and a budget version of ads isn't. Asked about closed-won feedback via CAPI, the honest answer is
**"neither, I don't run paid acquisition."**

## Competitor price benchmark: BadgerLayer (verified 2026-07-30)

A real, published, citable competitor price point for a small-business website. Full teardown:
`~/.claude/explanations/20260730_badgerlayer/`.

**a competitor agency** (Whitewater WI, ~2 people, brand <8 months old, domain created 2025-12-04):

| Tier | Price | Timeline |
|---|---|---|
| Starter — 5-7 pages | **$3,500** | 3-4 wks |
| Growth — ≤15 pages + headless CMS ("most common") | **$7,500** | 6-10 wks |
| Custom | **$15,000+** | 8-16 wks |
| Hosting + maintenance retainer (incl. **2 hrs/mo content changes**) | **$150/mo** | ongoing |

**Why this matters to our pricing:**
1. **It is a published number we can cite in a comparison table.** Most agencies hide behind
   "contact us"; BadgerLayer prints it. That makes the agency column of our own comparison table
   factual rather than a guess.
2. **A ~2-person shop under a year old, with no web portfolio and no web-relevant reviews, asks
   $3,500-$15,000 and reads credible** — because one well-built page does the work. The gap between
   them and us is packaging, not capability.
3. **They sell the CMS AND still do the edits** ($150/mo includes 2 hrs of content changes). That
   validates "content changes included in the monthly" as a retainer feature rather than a
   shortcoming. See site-forge `references/cms-options.md`.
4. **Different model, different failure mode.** Project + small retainer means cash upfront but the
   year restarts near zero; our subscription means no cash upfront but month 24 opens already
   booked. Do NOT read their pricing as a target for our tiers — read it as the number to put in
   the *agency* column.

**A CMS is a legitimate tier differentiator.** They gate it behind the $7,500 tier. If we ever add
a higher tier, an editor login is a defensible thing to gate — but only per the cms-options.md bar
(client publishes regularly, has staff who will use it, or explicitly asks and pays).

## The market rate is now confirmed by two independent operators (2026-07-30)

| Operator | Location | Setup | 5-8 page small-business site |
|---|---|---|---|
| **BadgerLayer** | Whitewater, WI | 2 people, web is a side line | **$3,500 – $7,500** |
| **Liquid Agency** | Milano, IT | **1 person, gmail contact address** | **€3,500 – €7,000** |

Two solo-ish operators, two continents, no contact with each other, **the same number**. That is no
longer a data point — treat **~$3,500–7,500 as the market rate for a custom small-business site**,
and use it as the figure in the *agency* column of our comparison table.

**Liquid also proves the ceiling is not gated on apparatus.** One person, no team, no office, and
a **gmail address** as the published business contact, charging €3,500–7,000 with a ~60% demo
conversion rate. The credibility is carried entirely by surface area (51 pages) and writing
quality. Nothing structural is stopping us from the same band.

**Their pricing is published in a GUIDE, not on a pricing page** — `/risorse/quanto-costa-sito-web-2026`,
opening with *"90% of articles about website cost are written to get you to call the agency. This
one isn't."* Then a budget breakdown (strategy+copy 25-35%, design 20-30%, dev 25-35%, technical SEO
5-10%, PM 10-15%) and — the strongest trust move on either competitor's site — **a "what should NOT
cost extra" list**: SSL, sitemap/robots.txt, base schema, automatic backups, mobile responsive.
**Naming what the industry overcharges for buys more credibility than a testimonial**, and we can be
more specific than he is because we actually ship all five.

## Missed-call text-back: real economics and the prerequisite angle (2026-07-30)

**Not on the Oct 4 sheet and not built.** This is the research, kept for when it's built. Full detail:
`references/twilio-a2p-10dlc.md`.

**Per client: ~$19 one-time (brand $4 + campaign vetting $15), then ~$3-12/mo** (campaign $1.50-10,
number $1.15, ~$0.011 per text all-in). Against the plans ({website} to {both} a month; $87 to $127 on Oct 4 2026) that's about **2-14% of
revenue**. Twilio bills our account; it would be marked up into their monthly. **Cost is not the
constraint.**

**The constraint is time:** brands approve in minutes, **campaigns take SEVERAL WEEKS of manual
vetting**. Never promise text-back live in the first month. Start registration the day they sign.

**🔑 THE PREREQUISITE ANGLE — use this on every text-back pitch.** Two A2P registration fields are
things our prospects do not have: **a live website matching the business name**, and **a business
email on a real domain** (free/personal domains get rejected, and our entire pipeline is gmail).

> "You can't legally text your customers back without a website and a business email on your own
> domain. I do both, and then I turn the texting on."

It is true, not a sales device, and it converts the website from optional to mandatory. **It also
sequences the work for us**: website first (because it must come first), text-back second.

**Scaling trap to design around now:** brand registrations must carry **the client's** email and
address. Use ours and the whole business caps at **10 clients**, ecosystem-wide, with no warning.

## What a client domain actually costs us, and who owns it (2026-08-19)

First real run: `junkremoval-demo.example` for the NE ST Junk client, on a **$87/mo**
agreement. Full technical runbook is `site-forge/references/domains-and-email.md`; only the
money and honesty parts belong here.

### The cost of "domain included" is about 1% of the fee

| | per year |
|---|---|
| Domain (Porkbun, flat, no renewal cliff) | **$11.08** |
| WHOIS privacy | free |
| Email forwarding, 20 addresses | free |
| Hosting (Netlify, static site) | $0 |
| HTTPS (Let's Encrypt, auto-renewing) | $0 |
| **Total to deliver "site, domain, hosting, security"** | **~$11** |

Against a year of {website} (**$1,044/yr** at the Oct 4 2026 price) that is **1.1%**. So "domain, hosting, security certificate
included" is an honest line in the pitch and costs essentially nothing to keep.

If they later want a mailbox that SENDS as their domain, add **$0 (Zoho free)** or
**$9.44/yr (Spacemail Pro)**. **Do not sell them Porkbun Email at $36/yr or Google Workspace
at $84/yr** — same job, 4x and 9x the cost.

### ⚠️ TELL THEM WHO OWNS THE DOMAIN, BEFORE THEY ASK

The original plan for this client was that **he** buys the domain on **his** card in **his**
account, and grants us DNS access — he owns it outright, nothing to transfer later. We
deviated for speed and bought it on the persona account, which makes **us the registrant of
his business identity**.

That is a legitimate way to run it. It is not legitimate to leave him to find out.

- **Say it in the first conversation after launch.** One sentence: the domain is registered
  in our account, it renews automatically, and it can be moved into his name whenever he
  wants. Stated up front it is a non-issue. Discovered during a breakup it is a fight.
- **It is not real leverage anyway.** His **369 Google reviews and his Google Business
  Profile are the asset**, and those are already his. Holding a $11 domain hostage against a
  reputation we cannot touch is a bad trade that costs us the referral.
- **Porkbun subaccounts are the clean structure**: a subaccount per client, push the domain
  in, optionally give the client direct login while we retain transfer control. Pushing to
  their own account later is free and instant.
- **Turn auto-renew ON and confirm it.** A client domain lapsing is exactly how a squatter
  took the old `example-business.com` — the problem several of these clients hired us to fix.

### The squatter angle is a live selling point, and it is now provable

That client's lapsed domain was re-registered by a Hungarian shell registrar and, as of
2026-08-19, serves a **dumpster rental / portable toilet lead-gen page on <phone>** —
it had rotated off an appliance-repair offer since we first looked. **His Google Business
Profile still points at it**, so every one of those 369 reviewers who taps "Website" is
handed to a competitor.

**Re-read a squatted domain before describing it to anyone** — the content changes. And the
single highest-value action for that kind of client is not the website at all, it is
**repointing the GBP website field**. Lead with that; it costs them nothing and it proves
the diagnosis.


## Billing: Stripe payment links, and why auto-renewal laws don't bite (checked 2026-09-28)

Clients pay through **Stripe payment links** on the persona Stripe account "Adam J Ali" (a separate
"New business" login is only an empty test sandbox). Sep 28: two active monthly subscriptions ($67
and $87), both charged automatically. The hosted checkout shows the monthly price beside the button,
"no contract, cancel any time", and under it Stripe's own line: *"By subscribing, you authorize Adam
J Ali to charge you according to the terms until you cancel."* **Never click Subscribe on a link to
look at it: Link pre-fills Adam's own card.** California's automatic renewal law protects only
purchases "for personal, family, or household purposes" (Bus. & Prof. Code 17601); my state's
(Fla. Stat. 501.165) excludes anyone signing "as part of or ancillary to" their business and covers
only renewals longer than one month. Trades buying a website are businesses on monthly terms, so
neither applies. **Business-name collection is ON and required on all 11 active links (Sep 28,
Adam's yes).** The links were created through the API, so the dashboard greys out Edit ("this link
was created with the Payment Links API"); change them with the logged-in Stripe CLI instead:
`stripe payment_links update <plink_id> --live -d "name_collection[business][enabled]=true"`, then
`stripe payment_links retrieve <id> --live` to read it back. The CLI's live key expires in Oct 2026
(`stripe login` renews it). New links: create them with the same flag set.

**A client's renewal fails (first case: the truck client, Oct 4-6 2026).** Read the invoice in Stripe before saying
anything (`stripe invoices list --status open --live`: attempts, next retry, decline reason). Smart Retries keep
going for two weeks and the subscription stays past-due, so the site keeps running. Send one short, no-pressure
text with the open invoice's `hosted_invoice_url` (any card, pays this one invoice, stops the retries), and never
name "insufficient funds": they know. Stripe's own retries can land at 1 AM, before a paycheck clears.

---

## History: earlier pricing (NOT current; quote the sheet at the top)

Kept so old ledger entries, call notes and client agreements still make sense. None of these
numbers may be quoted to a prospect.

**Jun 22 to late Jul 2026, the first model:** recurring **~$79–99/mo** (hosting + the lead form +
small edits), setup $0–300, pitched as *"$0 setup, $79/mo, cancel anytime, first month free."* The
math at that price: $1K/mo ≈ 12 clients · $3K ≈ 35 · $5K ≈ 55, against a cold conversion of ~1–5%.
Tactic of the time: *"$99/mo, modern site + leads, live in 24h."*

**Jul 28 2026, the agency ladder** (validated against Kai Stone ~1,300 clients at $200-500/mo; Juan
71 clients; Noah Igler at the $1.5m-client tier; detail in
`~/.claude/explanations/20260724_valstratis-replication/PLAYBOOK.html`, ranking method in
`SEO-PLAYBOOK.md` beside it):

| Tier | Price | Contents |
|---|---|---|
| Basics | $99/mo + $300-500 setup | GBP, website + SEO/local SEO, NAP/listings, Apple + Bing, review system, hosting/edits, monthly report |
| Response | $249-299/mo | + missed-call text-back, form auto-reply, chat-widget-to-SMS, call tracking (Kai Stone's $297 offer) |
| Systems | $499/mo | + CRM, nurture, booking, photo-to-everywhere, automation |
| Ads | +$500-800/mo, client funds spend | Bolt-on, any tier, only once the basics convert |

At $99, the monthly-usage item was the review link. Commercial work sat "at Growth/Systems level or
standalone". **"Setup fee is not optional at $99"**: with a hand-built site and a ~10-12 month
average client life, no setup fee meant being underwater on the build for most of the
relationship. The Oct 4 sheet answers that differently: no setup fee, the site seen before paying,
and the $497 buyout for the owner who won't pay monthly.

**Aug 13 to Oct 3 2026, the call ask:** *"99 to launch and 25 a month, no contract, the domain and
the site are yours, in your name, first month back if it's up and doing nothing."* The "in your
name" part was also superseded: since Aug 19 domains go on the persona account with a disclosure
(see the domain section above).

**Client agreements made before the sheet, as recorded:** the junk-removal client was quoted $87/mo or a $300 buyout
in writing (Aug 2026; `ledger/active/junkremoval-demo.md`); the truck client pays $67/mo (a discount,
Adam's call, Sep 3); a junk-removal client meeting brief offered $99 + $25/mo (Jul 28); the seafood build heard "$500 flat
or $87/mo" on Sep 30.
