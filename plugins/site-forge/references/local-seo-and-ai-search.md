# Local SEO and AI search: the six moves, and which of them we can honestly sell

Source: Noah Igler, *"I Studied Every $100M+ Home Service Brand. Here's Their Google
Strategy"* (`MpczyZLgJEM`, 31:13, posted 2026-07-27). He audits Roto-Rooter, A1 Garage
Door, Parker & Sons, One Hour Heating, and Peterman Brothers. His own funnel gates at
**$2M+/yr, one brand per metro**, so several moves assume staff and capital our clients
do not have. Extracted and fact-checked 2026-08-16.

**The two-line summary: moves 3, 4 and 6 are ours. Moves 1 and 2 are Google-policy
minefields we advise on but never execute. Move 5 is paid media and stays out of scope.**

---

## Contents
- [THE PRIMARY SOURCE BEATS THE VIDEO, AND ON TWO MOVES IT CONTRADICTS IT](#the-primary-source-beats-the-video-and-on-two-moves-it-contradicts-it)
- [MOVE 1 — The keyword in the Google Business Profile name](#move-1--the-keyword-in-the-google-business-profile-name)
- [MOVE 2 — Proximity is physics, so the giants buy more pins](#move-2--proximity-is-physics-so-the-giants-buy-more-pins)
- [MOVE 3 — Review velocity, not review count](#move-3--review-velocity-not-review-count)
- [MOVE 4 — The website as a machine](#move-4--the-website-as-a-machine)
- [MOVE 5 — Buy every slot (OUT OF SCOPE, but know the anatomy)](#move-5--buy-every-slot-out-of-scope-but-know-the-anatomy)
- [MOVE 6 — AI search. The widest-open one, and the one that fits the retainer](#move-6--ai-search-the-widest-open-one-and-the-one-that-fits-the-retainer)
- [THE SITEMAP SHIPS THE TWO FIELDS GOOGLE IGNORES AND OMITS THE ONE IT READS (fleet, 2026-09-05)](#the-sitemap-ships-the-two-fields-google-ignores-and-omits-the-one-it-reads-fleet-2026-09-05)
- [THE GATE](#the-gate)
- [FOUR DETECTOR BUGS FROM BUILDING THAT GATE, ALL OF WHICH READ AS REAL FINDINGS](#four-detector-bugs-from-building-that-gate-all-of-which-read-as-real-findings)
- [Getting a new client site INDEXED: what is free, what is capped, what is off-limits (2026-08-19)](#getting-a-new-client-site-indexed-what-is-free-what-is-capped-what-is-off-limits-2026-08-19)
- [IndexNow is a POST-deploy step, and an orphan script nobody runs (2026-08-26)](#indexnow-is-a-post-deploy-step-and-an-orphan-script-nobody-runs-2026-08-26)
- [A SERP complaint: read the last-crawl date first, and say what Google may ignore](#a-serp-complaint-read-the-last-crawl-date-first-and-say-what-google-may-ignore)
- [The glue fixer's predicate (fix-glued-text.py)](#the-glue-fixers-predicate-fix-glued-textpy)
- [Site name: Google shows the bare domain unless something corroborates the schema](#site-name-google-shows-the-bare-domain-unless-something-corroborates-the-schema)
- [Ahrefs on the free plan: API fully closed, two settings traps](#ahrefs-on-the-free-plan-api-fully-closed-two-settings-traps)
- [Audit glue with textContent semantics or you cannot see it at all](#audit-glue-with-textcontent-semantics-or-you-cannot-see-it-at-all)
- [Google builds the snippet from the top of the body](#google-builds-the-snippet-from-the-top-of-the-body)
- [Audit every URL in the sitemap](#audit-every-url-in-the-sitemap)
- [Favicon: declare the sizes the file really has](#favicon-declare-the-sizes-the-file-really-has)
- [CORRECTIONS TO THIS FILE, researched 2026-09-05 against primary sources](#corrections-to-this-file-researched-2026-09-05-against-primary-sources)
- [Search Console requests, measured on a 13,758-URL site (2026-09-07)](#search-console-requests-measured-on-a-13758-url-site-2026-09-07)
- [Search Console: "Missing field 'license'" on Dataset, and the fix's own trap](#search-console-missing-field-license-on-dataset-and-the-fixs-own-trap)
- [An AI answer is reading Google's CACHED copy, not your page (2026-09-18)](#an-ai-answer-is-reading-googles-cached-copy-not-your-page-2026-09-18)
- [Site name, favicon and a brand that collides (agency.example, Oct 7 2026)](#site-name-favicon-and-a-brand-that-collides-agencyexample-oct-7-2026)
- [Google quoted the mockups: data-nosnippet on every piece of fake UI (agency.example, Oct 9 2026)](#google-quoted-the-mockups-data-nosnippet-on-every-piece-of-fake-ui-agencyexample-oct-9-2026)

## THE PRIMARY SOURCE BEATS THE VIDEO, AND ON TWO MOVES IT CONTRADICTS IT

Everything below about eligibility, naming and duplicate profiles is quoted from Google's
own Business Profile guidelines (`support.google.com/business/answer/3038177`), fetched
2026-08-16. **Do not restate these from memory or from any SEO blog.** The guidance
changes and the blogs lag it. Re-fetch before advising a client.

| Guideline | Google's own words |
|---|---|
| Eligibility | *"If your business either has a physical location that customers can visit, or travels to customers where they are, you can create a Business Profile on Google."* |
| One per location | *"There should only be one profile per business"* and *"Do not create more than one page for each location of your business, either in a single account or multiple accounts."* |
| Service-area businesses | One profile per location **only if each maintains separate staff and separate service areas**. They **cannot** list multiple profiles to cover different service areas from a single base. |
| Service-area size | *"The boundaries of your profile's overall service area shouldn't extend farther than about 2 hours of driving time from where your business is based."* |
| Mailboxes | *"P.O. boxes or mailboxes located at remote locations aren't acceptable."* |
| Virtual offices | *"If your business rents a physical mailing address but doesn't operate out of that location, also known as a virtual office, that location isn't eligible."* |
| Coworking | Eligible only with *"clear signage, receives customers at the location during business hours, and is staffed during business hours by your business staff."* |
| **Business name** | *"Your name should reflect your business's real-world name, as used consistently on your storefront, website, stationery, and as known to customers."* Prohibited: marketing taglines, **service/product descriptors**, location information, store codes, trademark symbols, all-caps, hours, phone numbers, URLs, and irrelevant legal terms (LLC, LTD, INC). |
| Penalty | *"Including unnecessary information in your business name isn't permitted, and could result in the suspension of your Business Profile."* |

---

## MOVE 1 — The keyword in the Google Business Profile name

**What the giants do.** A1 Garage Door **Service**. Roto-Rooter **Plumbing and Water
Cleanup**. One Hour **Heating and Air Conditioning**. Peterman Brothers **Heating Cooling
Plumbing** (no commas, no dash, just name + keyword + keyword + keyword). Name match is
one of the strongest map-pack signals: Google reads the name as a relevance statement and
pushes the profile above competitors **even with fewer reviews and worse on-page SEO**.
Igler's counter-example is "Switch and Fix", buried on page two for `plumber near me` with
no service word in the name.

Origin story, which is the useful part: Tommy Mello picked "A1" in 2007 so it would sort
first in the **phone book**, and calls it *"the biggest mistake of my career"* because 93
other companies did the same. The half he was not thinking about, `garage door service`,
is the half that prints.

**The correction the video does not make.** Google's guideline forbids service descriptors
in the name outright. The DBA workaround is **not** a loophole that makes stuffing legal.
It is legal only when the DBA genuinely becomes **the real-world name**: the trucks, the
signage, the invoices, the website header, how customers refer to them. Roto-Rooter
Plumbing and Water Cleanup really is how that branch presents itself. A fictitious name
registered purely to game a profile, used nowhere else, is the same violation with
paperwork stapled to it, and the paperwork is not what Google checks against — *"consistently
represented and recognized in the real world across signage, stationery, and other branding"* is.

**Igler's stated procedure**, for completeness: register a DBA (~$50; the state registry's
fictitious-name fee was $50, confirm it on the registry's own site before quoting it), one or two keywords
not five, update the lease on the listed office plus a CRM invoice as proof, update the
citations (Yelp, Angi, Houzz, BBB) **first**, wait about a month, then change the GBP.

**Our rule.** Never execute this for a client. Explain it, name the risk out loud, and let
them decide in writing. A hard suspension removes the profile **and its reviews**, which
for a trade is their entire lead flow. It is also the single most-reported violation there
is, because a competitor filing a Redressal form costs them nothing.

**Where it IS useful to us: it is the best free tip on a cold call.** Costs nothing,
checkable while you are on the phone, specific, and it pairs with the script line *"I'll
give you some tips either way."* Give it with the risk attached.

---

## MOVE 2 — Proximity is physics, so the giants buy more pins

**The mechanic, and it is real.** One profile ranks roughly **2 to 5 miles in a
competitive metro, 5 to 10 in a soft one**. No volume of reviews, backlinks or on-page work
extends that radius. Roto-Rooter spaces four profiles 3 to 5 miles apart in one slice of a
metro so the radii do not overlap. **A1 runs 15 GBPs in Phoenix alone**, doubled up in the
dense and wealthy pockets; Igler estimates ~90% odds they appear in the pack from anywhere
in the city. Peterman Brothers went **$15M (2018) to $100M (2024)** adding branch after
branch, 12 locations today.

**Setting more service areas on a profile does NOT extend its ranking radius.** Listing 20
cities in the service-area field is a display and eligibility setting, not a ranking one.
This is the most common misconception in the whole subject.

**Why it does not transfer.** Every one of those pins is a real leased, signed, staffed
address. A1 has 54 locations. The video presents an **operations expansion** as a marketing
tactic, and that is the load-bearing dishonesty in it. Under the guideline above, a
service-area business working out of one base **cannot** create a second pin for a second
suburb, full stop. Virtual offices, mailbox stores, a registered-agent address, an
employee's house dressed as a branch: all explicitly ineligible, all routinely suspended.

**The honest version for a solo trade**, and it is genuinely useful to say on a call:
*"Your profile realistically reaches about three miles. Everything past that has to come
from the website and from being cited where people and AI look you up."* That reframes
move 2 from something we cannot sell into the reason moves 4 and 6 exist.

**The only legitimate second pin** is a second real location: leased, signed, staffed
during posted hours, with its own phone, its own staff and its own service area.

---

## MOVE 3 — Review velocity, not review count

Owners treat reviews like tips; the giants treat them as production numbers with an owner,
training and a budget line.

- **Parker & Sons: 34,000 reviews on one profile**, newest 50 minutes old at 6:30am
- **A1: 13,000 reviews**, 20-30 landing across a few days, so hundreds a month
- **The rule: 30 fresh reviews a month beats 10,000 old ones earning 10 a month.**
  Consistency is the signal, not the total.

**The system, in his order:**
1. **In-person ask, trained like sales.** Role-play it, give the exact words and the timing.
   *"You do not leave a job site, if you did a good job, without getting that review."*
2. **QR code on the back of every tech's phone**, straight to the review page.
3. Ask the customer to mention **the service and the city**.
4. **Pay techs per review.** At 20-30 jobs a month it compounds into real money.
5. **Weekly leaderboard scored proportionally to jobs run**, not on raw count, with a prize.
6. **Email + SMS at 24, 48 and 72 hours** to anyone who did not leave one on site. Some
   customers find it annoying; he claims it revives **10-15%** of jobs. Unverified.
7. **CSRs mop up between calls** on the same per-review incentive. His argument: a few
   dollars means nothing to a tech on six figures, but it is **10-15% on a CSR's effective pay**.

**The incentive distinction that matters, because we sell this.** Google's ban is on
incentivizing **the reviewer**. Paying your own **employee** to collect reviews is a
different act and is not a policy violation on its face. What it does is create pressure
toward the three things that are: asking for **five stars** rather than a review, **gating**
unhappy customers away, and **writing it for them**. Any incentive scheme we install has
to fence those three off explicitly and in writing. See the reviews reference in
site-prospector for the full deletion-risk list.

**Asking the customer to mention service and city is a prompt, never a script.** Suggesting
they say what the job was is fine. Handing them wording is review manipulation.

---

## MOVE 4 — The website as a machine

His spec, which is almost exactly what site-forge already ships:

- A **location page for every city** in the service area, and a **service page for every service**
- Exactly **one H1** ("not two, not zero") carrying the target keyword
- Title = **keyword + brand**
- Meta description just needs to be clickable. **The keyword in the description is a myth**
- **NAP** (name, address, phone) matching the GBP exactly
- **Sticky call button**
- A location page **links to its matching GBP** and carries genuinely local content:
  weather patterns, building permits, what it costs in that city, plus recent job photos
  pinned to that market
- Conversion claim: average contractor site converts under 1%, his convert 3%+, "three to
  six times the calls off the same traffic." **Unverified vendor numbers. Never repeat them.**

### FLEET AUDIT, measured 2026-08-16 across 30 client sites / 227 pages

| Check | Result |
|---|---|
| Exactly one H1 per page | **every client page passes.** The only two failures in all of `~/money` are `own-site-draft/A-invisible.html` (0) and `call-notes/client.html` (2), neither a client site |
| Meta description present | pass on every page |
| Sticky element containing a `tel:` link | **31 of 33.** The two misses are `salon-demo` and `shop-demo`, both non-trade one-pagers (nail salon, furniture store). Both still expose a `tel:` link, so a phone call is a live conversion path and the bar is still worth adding |
| JSON-LD on the homepage | every client site. `lawn-study` has none and is a **design study**, not a client |
| `robots.txt` | 30/30, **none blocking any AI crawler** |
| `sitemap.xml` | 35 of 38 `dist/` dirs |
| **Per-city location pages** | **only `junkremoval-demo`.** Nine other multipage builds have a single `service-area.html` |
| Two phone numbers on one site | 3 sites: `gutter-demo` (toll-free + local), `landclearing-demo` (two local numbers), `a window-cleaning client` (two local area codes). Not broken, but NAP wants **one canonical number matching the GBP** |

**Final tally across 33 client sites: 19 clean, 12 LOW-only, 2 HIGH** (sticky call bar on
31/33). Every HIGH and every LOW is one of: a missing sticky call bar on the two non-trade one-pagers, a second
phone number to reconcile against the GBP (`gutter-demo`, `barber-demo`,
`landclearing-demo`, `a window-cleaning client`), or no per-city pages.

**So the single genuine structural gap in move 4 is per-city pages.** Two cautions before building them:

1. **Lazy per-city pages ARE doorway pages**, which is the exact defect we benchmarked a
   competitor on (True Social Marketing, 36 pages at 94.6% overlap; WebSmart, 87 pages all
   canonicalising to the homepage). Our own five on `junkremoval-demo` measure **58-72%
   whole-page visible-text overlap**, and a large share of that is the shared nav/footer/CTA
   chrome every page carries, so the unique-body figure is better than the headline number.
   It clears the doorway bar. It does not yet clear Igler's bar of weather, permits, local
   pricing and job photos from that specific city.
2. **NE ST Junk being both the one with city pages and the one that converted is n=1 and
   proves nothing.** Worth watching, not worth believing, and never worth telling a prospect.

---

## MOVE 5 — Buy every slot (OUT OF SCOPE, but know the anatomy)

Tommy Mello: GBP, LSA, organic and PPC, *"all four algorithms right at the top."*

**SERP anatomy, top to bottom:** Local Service Ads (the Google Guaranteed badge, pay per
qualified call) → AI Mode / AI Overview → paid search → **the map pack, top three only** →
a second paid map ad → organic blue links (where Yelp and Reddit live) → more sponsored.
Google is stripping the call button out of some map packs to push traffic into paid.

**The economics.** CPC runs **$60-100** on the highest-intent terms in competitive metros,
putting leads at **$400-700**. Against a $400 drain call you lose on the front end. Against
a **$15,000 replacement or $10,000 install** the same $600 is profit. So the giants bid
**per service on ROAS and LTV:CAC**, not per company on cost-per-lead, and can afford to run
red on cheap tickets because the back end and the LTV cover it.

**Our line does not change: "I don't run paid acquisition."** Understanding the page is not
fluency in buying it. Knowing where LSA sits stops us being caught flat when an owner asks;
it is not permission to advise on bids.

---

## MOVE 6 — AI search. The widest-open one, and the one that fits the retainer

People now ask ChatGPT, Gemini, Perplexity, Claude and Grok for local contractors. Those
answers are assembled from GBPs, websites, **Reddit, Quora, press releases, news, and
directories** (BBB, Expertise, Yelp).

**His two live demos, and the second is the whole point:**
- `best garage door companies in Phoenix` returns **A1 first, sourced from Expertise**, a
  directory listicle
- `best HVAC companies in Phoenix` returns **Benefit above Parker & Sons**, sourced from
  Benefit's **Yelp** profile. Parker & Sons has vastly more authority and still lost, because
  **Yelp feeds AI search and almost nobody prioritises Yelp**

**His 90-day DIY sprint:**
- **1 press release a month.** Topic barely matters (a new service, the 500th job, weather
  prep) as long as brand + service + market appear together. ChatGPT likes pulling these
- **2-3 "best of" listicle articles**, own blog or guest posts
- **Local subreddits.** He flags this himself as against TOS and says *"you don't need to do this"*
- **Day 90: audit which citations actually cite you**
- Underneath all of it, the **baseline citations**: HomeAdvisor, **BBB (he calls it huge)**,
  Angi (the **free** listing, no sponsorship needed), Yelp, Thumbtack. He says 80-100 exist
  nationally and most competitors have none

**Calibration.** Paid press-release syndication is mostly nofollow and near-worthless for
classic SEO. His argument is specifically about **LLM retrieval**, which is plausible and
matches what those models cite, but he offers no data. Label it as a bet, not a mechanism.

**Reddit: do not, for us or for a client.** He says it himself. A ban there is permanent.

### FLEET AUDIT: AI-search readiness, measured 2026-08-16

**On-site we are already ahead of most, and nothing we ship is blocking these crawlers.**

| Check | Result |
|---|---|
| `robots.txt` blocking `GPTBot` / `ClaudeBot` / `PerplexityBot` / `Google-Extended` / `CCBot` / `Applebot-Extended` / `OAI-SearchBot` | **zero sites block any of them.** Every `robots.txt` is `User-agent: * / Allow: /` with at most a `Disallow: /thanks.html` |
| JSON-LD LocalBusiness or a narrower subtype | every client site. The richest carry `OfferCatalog`, `Service`, `GeoCoordinates`, `OpeningHoursSpecification`, `AdministrativeArea`, `City`, `PostalAddress` |
| `FAQPage` schema | 10 of 30 |
| `llms.txt` | 0 of 30 |

**`llms.txt` STAYS AT ZERO ON PURPOSE, AND THE EVIDENCE GOT STRONGER (re-checked 2026-09-04).**
The August call was "optional, unproven". It is now closer to disproven:

- **Ahrefs studied 137,000 sites in May 2026: 97% of `llms.txt` files received zero traffic.**
- **AI bots do not request `llms.txt` on domains where it does not exist**, so they are not even
  probing for it. That is the finding that settles it - absence costs nothing.
- **Google's Gary Illyes said in July 2025 that Google does not support it and is not planning to.**
- No major AI company (OpenAI, Google, Anthropic, Meta, Mistral) has publicly committed to reading
  it in a production system. OpenAI and Anthropic publish one **for their own docs**, which is
  developer convenience, not evidence their crawlers consume it across the web.

**The one thing that changed and is worth tracking: Chrome's Lighthouse 13.3 added an "Agentic
Browsing" audit category in early May 2026 that checks whether a site provides the file.** So a
Lighthouse run may start reporting its absence. **That is an audit item, not a ranking signal** -
do not let a Lighthouse row talk you into shipping a file the crawlers do not fetch. Same
discipline as refusing a PageSpeed "opportunity" that is not a defect.

Re-check this before advising a client; it is the kind of fact that flips.

**The entire real gap is OFF-site: citations, press releases, listicles.** Nothing on the
sites needs fixing to be AI-visible. That is what makes move 6 a clean monthly deliverable
rather than a rebuild.

**A crawler block is the one own-goal to check on every new client**, especially if they
had a prior agency or a Wix/Squarespace/GoDaddy site. Some hosts ship an AI-bot block by
default and it silently removes the client from every model.

---

## THE SITEMAP SHIPS THE TWO FIELDS GOOGLE IGNORES AND OMITS THE ONE IT READS (fleet, 2026-09-05)

Google's own doc, fetched not recalled:

> "Google ignores `<priority>` and `<changefreq>` values."

and it uses `<lastmod>` **"if it's consistently and verifiably accurate."**

Measured across **36 fleet sitemaps**:

| State | Sites |
|---|---|
| **No `<lastmod>` at all** | **28** |
| Hardcoded literal date frozen in the generator | 2 (`gutter-demo` 2026-08-08, `a junk-removal client-junk` 2026-07-28) |
| Stamped `today` at build time | 1 (`screenrepair-demo`) |
| Hand-written sitemap, frozen date | 4 |
| **Content-derived** | **1** (`junkremoval-demo`) |
| Ship `changefreq` | 24 |
| Ship `priority` | 30 |

**A wrong `lastmod` is worse than none.** Both failure modes are live in this fleet: a literal
date frozen in the generator is stale from the next edit on, and `datetime.now()` at build time
claims every page changed on every build. Either teaches Google the field is noise, and the field
is then discounted permanently. **Do not bulk-add `lastmod` to the other 28 sites** unless you add
it the derived way.

The correct shape, implemented in `junkremoval-demo/build/site.py`:

1. SHA-256 each page's rendered HTML after write, **including** the `?v=` cache-busters (they are
   content hashes of the CSS/JS, so a stylesheet change correctly re-dates every page).
2. Persist `{slug: {sig, lastmod}}` in a JSON file committed with the site.
3. Move a page's date only when its own signature changes.
4. Compute the date in the site's timezone, never UTC.
5. Seed from the last real deploy, and verify that is honest by diffing local against live.

```bash
python3 ~/.claude/skills/site-forge/scripts/audit-sitemap.py <site-dir>
python3 ~/.claude/skills/site-forge/scripts/audit-sitemap.py --fleet ~/money
```

**This gate's first fleet run was NOT mostly the gate**, which is the exception worth noting: it
checks presence or absence of a literal XML field and reads the generator to classify the source,
so there is no heuristic to misfire. Five sites were hand-verified against their generators before
the number above was written down.

## THE GATE

```bash
python3 ~/.claude/skills/site-forge/scripts/audit-local-seo.py <site-dir>
python3 ~/.claude/skills/site-forge/scripts/audit-local-seo.py --fleet ~/money
```

Checks one H1, meta description, a sticky element containing a `tel:` link, JSON-LD,
`robots.txt` AI-crawler policy, sitemap, phone-number consistency, and per-city pages.

---

## FOUR DETECTOR BUGS FROM BUILDING THAT GATE, ALL OF WHICH READ AS REAL FINDINGS

Its first fleet run reported **13 findings across 14 sites. Twelve were the detector.**
This is the fourth time a new gate's first run has mostly cried wolf. Sample by
**measurement** before quoting any fleet number.

1. **A class-name regex is not a layout check.** Matching `cta-bar|callbar|call-bar` missed
   `ctabar`, and flagged 10 sites as having no sticky call bar. Every one had one. The
   correct test is structural: **find the classes on elements containing a `tel:` link,
   find the classes carrying `position:fixed|sticky` in the CSS, and intersect them.**
   Result: 30 of 30 pass.
2. **An attribute regex is order-dependent and the markup is not.** Requiring
   `<meta ... name=... content=...` in that order flagged 3 pages as having no description.
   All three had one, written `content=` first. Match the attributes independently.
3. **A JSON-LD parse that falls back to regex reports a subset as the whole.** Two sites
   showed a single `@type` when they actually carry nine. If the structured parse fails,
   say it failed. Do not print the degraded result as the finding.
4. **`grep -i "disallow: /"` matches `Disallow: /thanks.html`.** A substring match on a
   path prefix is not a blanket-block test. Parse the `User-agent` blocks and require the
   disallow line to be exactly `/`.

5. **THE HOUSE CONTRACTIONS RULE BROKE THE ATTRIBUTE READER, AND ONLY ON OUR OWN COPY.**
   `content\s*=\s*["\']([^"\']*)["\']` looks quote-agnostic and is not: the negated class
   excludes the APOSTROPHE, so a double-quoted attribute **truncates at the first
   contraction**. `content="Zones that won't start, heads that won't pop..."` read as
   `Zones that won` (14 chars), failed the 20-char minimum, and landscaping-demo's
   irrigation page was reported as having no meta description. It has a perfectly good one.
   Because contractions are a **mandatory house style** in all our copy, this bug fires on
   our writing specifically and would pass on generic AI-sounding prose. **Capture the
   opening quote and backreference it:** `(["\'])(.*?)\1`. Its milder sibling, a
   double-quote-only reader, MISSES a single-quoted attribute entirely, which reads as "not
   found" rather than "truncated" and is worse. Audit every attribute regex in
   every gate for this; the same class appears in the sitemap, OG-card and link checkers.

And a sixth, from the first pass: **the catastrophic-backtracking regex.**
`([^{}]+)\{([^{}]*)\}` over a large stylesheet ran past a 2-minute timeout. Split on `}`
and `rsplit("{", 1)` instead. A gate that hangs is a gate nobody runs.

---

## Getting a new client site INDEXED: what is free, what is capped, what is off-limits (2026-08-19)

First real run on `junkremoval-demo.example`, a one-day-old domain. **Everything
below is free. None of it needs a paid tier.**

### Ship the site crawl-ready, then notify. Both halves matter.
Verify the crawl-ready half before blaming discovery — all of this was already correct and
took one `curl` each: valid `sitemap.xml` served as `application/xml`, `robots.txt` with
`Allow: /` and a `Sitemap:` line, **no `noindex` meta, no `X-Robots-Tag` header**, and a
self-referential canonical. A site that is not crawl-ready cannot be fixed by submitting it
harder.

### Google: Search Console + sitemap. There is no legitimate API shortcut.
- **Google's Indexing API is restricted to `JobPosting` and `BroadcastEvent`** embedded in a
  `VideoObject`. It is **not** for a trades site. The 200-requests/day quota is widely abused
  for general pages; do not, it is against the stated terms and the property carries the risk.
- <a id="gsc-quota"></a>**Search Console's "Request Indexing" quota: about 11 a day on a rolling 24
  hours, counted from the requests themselves. Probe it, never model it.** Duplicates count; a
  refusal costs nothing and IS the measurement; some days stop early (8 on 2026-09-18 against 11
  on the runs before it). So start early, walk the queue, stop at the wall, and inspect before
  requesting (a page already indexed wastes a slot). Fine for a 16-page site over two days,
  useless at scale. This is the one statement of it in the skill; the measurements behind it are
  in `~/.claude/reference/web-infra-and-seo.md` ("STOP MODELLING THE SEARCH CONSOLE QUOTA").
- The **URL Inspection API** (~2,000 queries/day, 600/min) *reports* index status. It does not
  request indexing. Good for monitoring, not for getting in.
- **Verify with a DNS TXT record and create a Domain property**, not a URL-prefix property:
  one property then covers apex, `www` and every subdomain. The client's Google account owns
  it; we add the TXT at the registrar. Clean split, and nothing to redo if the host changes.

### Bing, Yandex, Seznam, Naver: IndexNow, free and instant. Google does NOT participate.
Four steps, all scriptable:
1. Generate a key, 8-128 chars of letters/digits/hyphens (`secrets.token_hex(16)`).
2. Serve `<key>.txt` at the site root containing exactly the key. **Emit it from the build**,
   or `prune-dist.py` removes it as an unreferenced file.
3. Confirm the key file is live and its body matches **before** submitting, or every URL is
   rejected.
4. POST `{host, key, keyLocation, urlList}` to `https://api.indexnow.org/IndexNow`.
   **200 or 202 means accepted.** Up to **10,000 URLs per request**.

Reference implementation: `build/indexnow.py` in `junkremoval-demo` — reads the URLs from the
built sitemap rather than a hardcoded list, refuses to report success on an empty parse, and
has a `--dry` mode. Run it after every deploy.

### For a LOCAL business, indexing is not the main lever
A trade's customers arrive through the **Google Business Profile** and the map pack far more
than through organic page results. A perfectly indexed 16-page site whose **GBP website field
still points at a squatter** is losing the traffic that matters. Fix the profile first, then
worry about crawl coverage. See `site-prospector/references/operation-context.md`.

### And do not confuse indexing with performance
A one-day-old domain is not slow to appear because of LCP or TTFB. Measured on this site:
DNS **5ms**, TTFB **~200ms**, HTTP/2, brotli (63KB HTML -> 13.3KB on the wire), images
`immutable` for a year. Netlify's caveat that an apex on an ALIAS "can't take advantage of
direct DNS routing" is real but **did not show up in measurement** — the apex matched or beat
`www` across three samples each. Discovery is a separate problem from delivery.

### The free measurement stack, set up end to end 2026-08-19

All four are free forever. Set them up in this order, because each one makes the next easier.

| Tool | What it uniquely gives | Verification |
|---|---|---|
| **Google Search Console** | Google index status, own keywords, sitemap | **DNS TXT, as a DOMAIN property** (covers apex + www + all subdomains) |
| **Bing Webmaster Tools** | **Exact keyword volumes, free** + IndexNow dashboard | **Sign in with GOOGLE** -> import from GSC, no separate verification |
| **IndexNow** | Instant push to Bing/Yandex/Seznam/Naver | key file emitted by the build |
| **Ahrefs Free** | **Backlinks** — the one thing none of the others show | **Import from GSC** -> ownership auto-verified, no DNS record |

**Sign in to Bing with Google, not Microsoft.** It unlocks "import from Google Search Console"
and skips verification entirely. Same trick works for Ahrefs: its onboarding offers **Import
from GSC** with *"Automatic ownership verification"* against *"Add manually — manual ownership
verification required"*. Two DNS records saved.

**Importing a Domain property into Bing (a client site, Oct 26 2026):** it arrives as one site, `https://<apex>/`, which
covers www. The import brought 0 sitemaps, so submit the full sitemap URL by hand, then paste every page into URL
Submission (10,000 a day on that account). Check which account Bing is signed in to first: Adam's Chrome was on his
personal Gmail. Detail: `~/.claude/reference/web-infra-and-seo.md`, "Bing Webmaster Tools".

**BING KEYWORD RESEARCH IS THE FREE TOOL THAT ACTUALLY ANSWERS QUESTIONS.** Bing returns
exact figures. **Google Keyword Planner now REQUIRES A PAYMENT METHOD — the "Expert Mode"
loophole is CLOSED (verified by exhausting every route 2026-08-19).** It settled a real
client decision in two searches: primary GBP category `Debris removal service` vs
`Junk removal service`, measured over the same 3 months —

| term | global | **US** |
|---|---|---|
| junk removal | 11.7K | **9,900** |
| debris removal | 1.1K | **676** |

**14.6x.** Caveat to state every time: **these are BING's volumes, not Google's.** Bing is a
few percent of US search, so use the RATIO, never the absolute.

### GOOGLE KEYWORD PLANNER: THE FREE ROUTE NO LONGER EXISTS (measured 2026-08-19)
Every guide still says "Switch to Expert Mode, create an account without a campaign." **That
link is not in the DOM any more.** Verified exhaustively on a fresh account: the signup is a
hard three-step wizard — `Add business information` -> `Create your campaign` -> **`Enter
payment details`** — and **every direct URL bounces back to the wizard**
(`/aw/keywordplanner/home`, `/ideas/new`, with and without `ocid`/`__c`/`__e` params). The
"Skip" on the goal step does not advance. **Budget the $50-ish initial payment or do not start**;
the client got it refunded on request, but plan for it rather than discovering it.

**Once payment is done, VERIFY THE ACCOUNT CANNOT SPEND, and check four things not one:**
```
/aw/campaigns?campaignStatuses=ALL   -> table EMPTY in every status, not just "no enabled"
/aw/billing/summary                  -> Balance $0.00, "No upcoming payments", net cost $0.00
/aw/billing/settings                 -> read "How you pay" (Automatic vs Manual)
```
**"Automatic payments" only bills for ads that ACTUALLY RAN**, so zero campaigns means zero
exposure — that is the real control. **Account-level budget caps are invoiced-accounts only**,
and **the card cannot be removed** while the account is active. Do not promise either.

**And the UI may still not work: Google Ads breaks under an AD BLOCKER**, which its own page
warns about twice. The symptom is precise and misleading — nav renders, tabs render, and the
tool's form **never enters the DOM at all** (`querySelectorAll('input')` returns only the
global search box). That reads as "locked" or "still loading"; it is neither.

**Skip Keyword Planner unless a decision genuinely needs Google-specific numbers.**

**Ahrefs Free limits**, from their own page: **unlimited verified sites**, Site Explorer **1K
backlinks & keywords visible at once**, Site Audit **5K crawl credits/month per project**.
Turn on **crawl external links** at import.

**"Always-on audit" is Pro-only, not free.** The free substitute is the schedule, which
defaults to **weekly** — change it to **daily** in project settings. Budget the credits first:
~30 URLs per crawl x 30 days = ~900 of the 5,000 free credits, so daily is comfortable on a
small site and would not be on a 500-page one.

**AHREFS COUNTS `alt=""` AS "MISSING ALT TEXT", AND THAT IS THE LOUDEST FALSE POSITIVE IT
PRODUCES.** It reported **16 missing** on a site where **all 99 images carry the attribute**.
62 were deliberately empty and correct: 37 logo instances sitting beside the business name in
text, and the rest card images inside links whose own `<h3>` already names the service. Adding
alt there makes a screen reader announce it twice. **Before touching anything, count three
buckets separately — attribute absent, attribute empty, attribute filled** — because only the
first is a defect.

**Triage every Ahrefs issue before quoting the total.** A 97-health crawl returned 7 issue
types; **2 were real** (a redirect chain, one over-long meta description) and 5 were noise:
the alt-text count above, "pages to submit to IndexNow" (we already push our own), intentional
3XX redirects, correct HTTP->HTTPS redirects, and an orphan page that is the form's thank-you.
The **redirect chain is real but usually unfixable**: `http://www -> https://www -> apex` is
Netlify upgrading the scheme before applying the domain redirect.

**RECORD THE ZERO BASELINE AND DATE IT.** A new client site imports as Domain Rating 0,
referring domains 0, organic traffic 0, organic keywords 0. That is not a failure, it is the
only clean baseline you will ever get, and without it there is nothing to measure growth from.

**Indexing is not the main lever for a local trade** — see the section above. All four of these
together are worth less than fixing a GBP primary category or a website field pointing at a
squatter.

### What a brand-new client domain actually does in its first 24 hours (measured 2026-08-19)

Real timeline on `junkremoval-demo.example`, registered 00:55 and observed to 16:20 the
same day. Useful because "how long until I show up" is the first question every client asks.

- **Indexed in ~11 hours.** A real Google result for a deep city page (`/junk-removal-<city>-st`)
  was live by mid-afternoon. Sitemap + Search Console + 11 manual Request-Indexing submissions.
- **The favicon and the site name do NOT appear that fast.** The result showed a generic globe
  and the bare domain instead of the brand. **That is normal lag, not a defect** — Google
  indexes the page first and processes site-name/favicon signals separately, over days to weeks.
- **Verify the signals before telling a client to wait**, because "wait" is only the right
  answer when everything is actually correct. All four were: `og:site_name`, `WebSite` schema
  with a `name`, `favicon.ico` returning **200 to a Googlebot user-agent** with a **48px**
  variant inside (Google requires a multiple of 48), and no `Disallow` or `X-Robots-Tag`.
- **Sitelinks cannot be requested.** They are Google's call and arrive with trust.
- **Search Console Request Indexing capped out at 11 URLs** on a fresh property (the quota:
  [#gsc-quota](#gsc-quota)).

### A DOMAIN PROPERTY NEEDS THE FULL SITEMAP URL
Submitting a sitemap to a **URL-prefix** property shows a fixed `https://example.com/` prefix and
takes just `sitemap.xml`. A **Domain** property (DNS-TXT verified) covers apex + www + every
subdomain, so **it cannot show a prefix and needs the whole `https://.../sitemap.xml`.** I told
Adam the short form and he caught it from the screenshot — the field read "Enter sitemap URL"
with no prefix, which is the tell. **Read which property type you created before instructing.**

### Google's own site scan is a free read on how Google classifies a business
The Google Ads onboarding auto-scans the URL and lists the services it detects. On this junk
removal company it returned **Demolition Services, Waste Management, Commercial & General
Contracting, Land-Clearing — and NOT "Junk Removal"**, the thing the company is named after.
That is one automated extraction and not proof, but it points the same way as the GBP category
audit, and it is free to look at. **Do not link the client's Google Business Profile during that
onboarding** — it is the client's asset, and on this account it is managed by a third-party
listings platform.

---

## IndexNow is a POST-deploy step, and an orphan script nobody runs (2026-08-26)

the junk-removal client's `build/indexnow.py` was correct — it verified the key file was live before submitting and
refused to report success on an empty sitemap — and had **never been run once**. Ahrefs kept
reporting "16 pages to submit to IndexNow" for weeks.

It legitimately cannot live in the build: the key file and the URLs must be live *before* you
submit, so it has to run after the deploy. Which is exactly why nothing invoked it.

```bash
python3 build/indexnow.py --dry   # verifies the key file is live, submits nothing
python3 build/indexnow.py         # want: "IndexNow: HTTP 200 OK for N url(s)"
```

**Put it in the deploy runbook, not in `site.py`.** Anything that must run after deploy and lives
as a standalone script will be forgotten, and being correct is what makes that invisible in review.

**Send only what changed (a client site, Nov 4 2026):** IndexNow asks for changed pages only. the client's
`site/build/indexnow.py` keeps the lastmod it last sent per URL in `build/indexnow-sent.json` and sends only URLs whose
sitemap lastmod moved (`--all` for a site-wide change), and `deploy.sh` runs it after a live deploy. Copy that one for
the next site.

Covers Bing, Yandex, Seznam, Naver. **Not Google** — Search Console plus the sitemap is the Google
route, and their Indexing API is `JobPosting`/`BroadcastEvent` only.


## A SERP complaint: read the last-crawl date first, and say what Google may ignore
(Sibling field lessons: #299 and #300.)

**A COMPLAINT ABOUT A SEARCH RESULT STARTS WITH THE LAST-CRAWL DATE, NOT THE PAGE.** Adam sent a
SERP screenshot with a mangled description. Two commands settle whether there is anything to fix:
**(1) does the shown text exist on the live page at all?** — search the exact string; here it did
not, the live meta description was clean. **(2) GSC → URL Inspection → Page indexing → Last
crawl** — it read five days stale and predated two deploys. Together that means *you are looking
at a snapshot of a page that no longer exists*. A second screenshot the same day showed a
different description, which proved a recrawl and made that one worth diagnosing. **Hours of page
work can hinge on a date you can read in thirty seconds.** Related: `Sitemaps: Temporary
processing error` in URL Inspection sits under **Discovery**, not Crawl, and is cosmetic — the
Sitemaps report is authoritative and said Success.

**A THIRD-PARTY SYSTEM IS ALLOWED TO IGNORE YOUR INPUT, AND SAYING SO IS THE ANSWER.** Google
built a SERP snippet from four fragments of page text and used **none** of a perfectly good meta
description. Proving it took one pass: strip tags with no separator, then `t.find(fragment)` for
each piece — four fragments, four page offsets, zero from the description. Google's description
is a documented *hint*, not a directive. **The honest deliverable is "here is what you control,
here is what you do not"**, not a promise to fix something the vendor decides. What was
controllable was that the source text was genuinely garbled at crawl time; that got fixed, and
the outcome is still theirs.


## The glue fixer's predicate (fix-glued-text.py)

The predicate's three widenings of 2026-08-30 (`<br>`, punctuation meeting an uppercase
letter, the longer tag list), what it deliberately leaves alone (uppercase meeting uppercase,
`option`, a `+` stat suffix) and the 11 probe fixtures are field lesson #298. The glued-text
rule and the source-side fixes are `quality-checklist.md#glued-text`.

<a id="site-name"></a>
## Site name: Google shows the bare domain unless something corroborates the schema

This is the one home for site-name signals in the skill. `WebSite` structured data is the
primary signal, but Google falls back "if our system is less confident in a name you provided",
checking `og:site_name`, the `<title>`, headings and other homepage text. **Put the business
name in the homepage `<title>`** — for a local trade it already contains the keywords. Ship all
four signals:
```html
<meta name="application-name" content="Brand">
<meta property="og:site_name" content="Brand">
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"WebSite",
 "name":"Brand","alternateName":"Full Legal Business Name","url":"https://example.com/"}
</script>
```
Only one site name per hostname, and it must match how the home page refers to itself. Never
put the bare domain in `alternateName` (agency.example, below). Google takes days to weeks to
process the name, so verify the four signals before saying "wait".

## Ahrefs on the free plan: API fully closed, two settings traps

- **Every API/MCP endpoint returns `Insufficient plan`**, verified across five endpoints in four
  product areas including `public-domain-rating-free`, the one their docs call free. The MCP
  authenticates via OAuth and then refuses every call. Use the UI or its copy-for-AI output.
- **Bot Analytics requires Cloudflare in the request path.** Both methods are Cloudflare-based and
  Logpush is Enterprise-only. Netlify and Vercel sites cannot use it. Check `server:` and the NS
  records before opening that dialog.
- **`Max number of internal pages` above the plan cap silently blocks EVERY settings save.** Both
  projects had `10000` against a 5,000 cap, so changing the crawl schedule appeared to do nothing
  — the validation error was on a different tab of the same form.
- **Ahrefs counts `alt=""` as missing alt text**: the loudest false positive it produces; the
  measurement (62 empty and correct, 16 pages reported) is under "Ahrefs Free limits" above.

## Audit glue with textContent semantics or you cannot see it at all

`re.sub(r"<[^>]+>", " ", html)` **invents the whitespace that is missing**, so
`We handle<br>it all` and `We handle<br> it all` come out identical and a
before/after diff of a real fix reports **every page unchanged**. Real DOM
`textContent` concatenates with nothing — that is what Google reads.

```python
t = re.sub(r"<[^>]+>", "", body)     # NO space -- what a crawler sees
t = re.sub(r"<[^>]+>", " ", body)    # readability checks ONLY
```

## Google builds the snippet from the top of the body

Count the phone number and the primary CTA in the CRAWLABLE text before the H1. **Two is the
ceiling.** the junk-removal client had four and its SERP listing read as three phone numbers in a row while Yelp's
and Facebook's read as sentences. The meta description was never in play, so an hour of trimming
it to 155 characters changed nothing.

```python
t = visible_text(page); h = t.find(first_h1_words)
t[:h].count(phone)          # <= 2
```

Delete the redundant ones rather than restructuring. Where a tap target matters, shorten the
LABEL and keep the `tel:` href. Check what survives at 390px before deleting any `tel:` link.

## Audit every URL in the sitemap

Not the pages you remember. `curl -s https://<host>/sitemap.xml | grep -o "<loc>[^<]*</loc>"`.
A 16-of-31 audit reported "clean" while six descriptions ran 165-208 characters.

## Favicon: declare the sizes the file really has

Moved to `images.md` ("Favicons"), the one home for favicons: declare every frame the `.ico`
holds, verify with `curl -A "Googlebot-Image/1.0"`, keep the URL stable.

---

## CORRECTIONS TO THIS FILE, researched 2026-09-05 against primary sources

Two things recorded above as opportunities are now **dead**, and one widely-repeated
routing claim is **stale**. Everything here is from the vendor's own documentation.

### 1. FAQPage schema is DEPRECATED. Stop counting it.

Google's own documentation changelog, two entries:
- **2026-05-08:** "This feature will no longer appear in Google Search results starting
  **May 7, 2026**."
- **2026-06-15:** "**Removed documentation for the FAQ rich result feature.**"

The structured-data gallery no longer lists FAQ. The audit line above ("`FAQPage` schema |
10 of 30") described a *gap worth closing*; it is now **inert for Google**. Keep the markup
if it is already there (harmless, some AI parsers read it) and keep the FAQ *content*, which
is still genuinely useful, but **never sell it as SEO**. Note `Q&A` and `Education Q&A` are
DIFFERENT types and are still supported.

### 2. llms.txt is NOT a gap. Do not build one.

The audit line "`llms.txt` | 0 of 30" implied a to-do. It is not.
- Google's AI-optimization guide (published 2026-05-15): "**Google Search itself doesn't
  use them.**"
- Ahrefs read server logs across **137,000 domains**: **97% of llms.txt files received zero
  requests** in May 2026. Of ~38,000 valid files, ~1,100 saw any traffic, mostly SEO-audit
  tools and BuiltWith rather than AI bots.

Same guide also kills three adjacent habits: there is **no** requirement to chunk content
for AI, **no** need to write differently for generative search, and "**there's no special
schema.org markup you need to add**".

**Owner's call overrides this (agency.example, Oct 7 2026):** Adam asked for one on his own site. It's generated by
the build from the same page list and prices as the pages (`agency-site/build/site.py` `llms_txt()`), so it can't
drift. Still not a lever; never sell it as one.

### 3. "Get into Bing to get into ChatGPT" is STALE.

Search Engine Land instrumented 1,200 ChatGPT answers / 88,000 results (2026-08-17) by
reading the raw response stream. ChatGPT uses **its own index plus live-scraped Google
SERPs, not Bing**: only **1.5%** of its retrieved URLs appeared in Bing's top 20 for
comparable queries. So IndexNow's value here is Bing/Copilot only, which is small.

**Which index each assistant actually uses:** Google AI Overviews = Googlebot/Google index
(primary doc). ChatGPT = own index + live Google (instrumented study). Perplexity = own
PerplexityBot index (primary doc). **Claude = Brave Search** (strongly corroborated: Brave
on Anthropic's subprocessor list since 2025-03-19; not vendor-confirmed). Copilot = Bing.
**CORRECTED 2026-09-05: there is NOTHING to submit to Brave and no console to open.** Every webmaster URL 404s, and Brave's own help page says the crawler "does not advertise a differentiated user agent because we must avoid discrimination from websites that allow only Google to crawl them", and that "if a domain or page is not crawlable by Googlebot, then Brave Search's bot will not crawl it either". Brave keys its permissions off Googlebot. Being crawlable by Google IS the Brave action.

Same study, useful: a page ChatGPT **opens** is cited **74%** of the time vs **7%** for
retrieved-only. Fast, static, non-JS-gated pages are genuinely advantaged - which is what
we already ship.

### 4. `Google-Extended` does NOT control AI Overviews.

Common and wrong. Google's crawler doc: it governs Gemini training and grounding and "does
not impact a site's inclusion in Google Search nor is it used as a ranking signal." AI
Overviews eligibility is **ordinary indexation plus snippet-eligibility** - governed by
Googlebot and `nosnippet` / `data-nosnippet` / `max-snippet`. Blocking Google-Extended to
"opt out of AI" achieves nothing for AI Overviews.

**The crawler that actually costs visibility if blocked:** `OAI-SearchBot` (ChatGPT search),
`PerplexityBot` (Perplexity), `Claude-SearchBot` (Claude search). `GPTBot` and `ClaudeBot`
are **training only** - blocking them costs no visibility at all.

### 5. Structured data: what Google actually reads

Required: `name`, `address`. Recommended: `aggregateRating`, `department`, `geo` (**5+
decimal places**), `menu`, `openingHoursSpecification`, `priceRange`, `review`,
`servesCuisine`, `telephone`, `url`. The dual-type array is officially blessed:
"If you have multiple types, specify them as an array (`additionalType` isn't supported)."

**`knowsAbout` and `areaServed` are NOT in Google's supported list.** They are harmless and
may help an LLM parsing the JSON-LD, but that is speculative - keep them, do not count them.

**`priceRange` is recommended and we still omit it on shops that publish no pricing.** A
"$$" we invented is a claim we cannot stand behind, and a *recommended* property is not
worth that.

### 6. New domains: Google's own words

"It can take a few weeks for Google to notice a new site." Its named remedy is **links**,
not submission: "See if you can get your site linked to by other sites." There is **no
documented sandbox or new-domain probation** in any Google doc. A sitemap genuinely helps
in exactly one documented case, which is ours: "Your site is new and has few external
links to it."

**Ranking of what actually moves a local trade** (Google's own factors are only relevance,
distance, prominence; everything finer is opinion): the **GBP website field and primary
category** first, Search Console + sitemap second, **3-5 real inbound links** third
(supplier and brand dealer-locator pages are high-relevance and almost nobody has them),
review cadence fourth. The website is roughly a tenth of the map pack. Items below that are
an afternoon of hygiene, not a strategy.

## Search Console requests, measured on a 13,758-URL site (2026-09-07)

- **The request quota: [#gsc-quota](#gsc-quota).** (An earlier note here recorded "4", which
  was where a part-spent day stopped.)
- **A request is a queue entry, not indexing.** Pages requested on one day were indexed
  the next, went from "discovered" to "unknown to Google" in a day, or became indexed with
  nobody asking. Read the trend a week later; do not re-spend the quota on the same page.
- **The long tail is a crawl-budget matter that no request touches.** 12,215 of this
  site's URLs sit in "Discovered, currently not indexed", almost all entity pages Google
  has never spent a crawl on. The letter-index pages (each linking ~150 entities) are
  worth more per request than any single entity page.
- **Bot Protection in Challenge mode must let Google-InspectionTool through.** It does,
  verified by a live test the morning after the flip (Vercel exempts verified bots by IP
  and reverse DNS). Check it before believing any indexing figure after a firewall change.
- **IndexNow covers Bing (and Copilot), never Google, and it accepts a sitemap URL as a
  legal submission.** A script that reads `/sitemap.xml` and submits every `<loc>` submits
  five child sitemaps when the file is an INDEX, returns 200 and goes green for weeks.
  Walk the index one level, batch at 10,000, and refuse to report success under 100 URLs.
- **Entity slugs must be sticky across rebuilds.** Suffixes assigned by volume order
  (`-2`, `-3`) swap URLs between two spellings of one firm whenever the busier one
  changes; every indexed URL then points at the other entity. Keep the slug an entity
  has, give newcomers the first free suffix, alias every slug that vanishes.

## Search Console: "Missing field 'license'" on Dataset, and the fix's own trap

GSC emails this for any `Dataset` item without a `license`. It is a **warning**,
not an error - the item is still eligible - but on a data site the field is
cheap and it is the only place you get to say what someone may do with the
compilation.

- **Point it at a URL that exists**, an anchor on your own terms page
  (`/terms#intellectual-property`), not a bare SPDX id and not a 404.
- **Emit it from ONE helper** that every page's Dataset inherits. On permtracker
  fourteen of sixteen pages went through the shared builder and had it; the two
  that hand-rolled their JSON-LD did not, and only one of those was reported.
  Hand-rolled structured data is where every one of these gaps lives.
- **Do not claim rights you do not have.** Government figures carry no copyright
  (17 U.S.C. §105); the compilation gets thin protection through selection and
  arrangement (Feist). The licence URL should say both.

**And the gate written to catch it skipped the file it was written for**: it
excluded pages containing the string `getDatasetSchema`, and the offending
page's explanatory COMMENT named that helper. Match a call
(`/getDatasetSchema\s*\(/`), not a mention - and probe by mutation, because a
gate that excludes too much reports zero findings and exits 0.

Related, already in this file: Google's Dataset parser matches `@type`
LITERALLY and rejects `GovernmentOrganization` for `creator` even though it IS
an `Organization`. Use the bare type and put the specificity in `name`.


## An AI answer is reading Google's CACHED copy, not your page (2026-09-18)

Google's AI Mode told the owner of permtracker.app that the site "openly incorporates
and mirrors datasets" from a named rival and "shares underlying data infrastructure".
It quoted a real provenance line - which had been **removed from the live page three
weeks earlier**. Every current page was clean; Google's index was not.

Three things follow, and the third is the lever:

1. **Check the live page before believing or denying the claim.** Fetch it and grep. The
   quote can be genuine and the page still correct.
2. **An AI retracting itself is not evidence.** Challenged, it said *"I made it up... a
   string of hallucinations"* and then immediately produced a SECOND version of the same
   false claim. Neither the claim nor the retraction is a source.
3. **The fix is a recrawl, not an edit.** The edit already happened. So in the indexing
   queue, **prefer a stale INDEXED page over one Google has never seen**: an unknown page
   carries no wrong text, an indexed one actively feeds wrong answers. This inverts the
   usual "get new pages discovered" instinct.

It also got the registration order backwards - claiming the rival came first when RDAP
shows permtracker.app at 2025-11-25 and the rival at 2026-03-22. **RDAP is one request
and settles it**: `curl -H 'Accept: application/rdap+json' https://rdap.org/domain/<d>`.

**And the SERP card under a brand query is often NOT your meta description.** Google
discarded the written description for `/about` and lifted body text from the page's
"What it isn't" section instead. That is Google choosing what answers the query; the
lever is where the text sits on the page, not rewriting the description.

## Site name, favicon and a brand that collides (agency.example, Oct 7 2026)

Adam's screenshot of a search for "the agency site": a gray globe for a favicon, "agency.example" as the site name, "Did you
mean: asos", and an AI overview about an indie game called the agency site. What each one actually was:
- **Favicon: Search lagging, not a defect.** Every icon served 200, the `.ico` held 16/32/48 (Google's rule is a
  multiple of 48px) and there was an SVG. **Check what Google holds with its own favicon service:**
  `https://www.google.com/s2/favicons?domain=<host>&sz=64` (redirects to `t0.gstatic.com/faviconV2`). It returned
  our icon two days after launch, so the globe in results was just the results page catching up. Compare against a
  known site as the control.
- **Site name: our own markup partly at fault.** WebSite JSON-LD carried `alternateName: "agency.example"`. Google's
  site-names page: alternateName is for *"a commonly recognized acronym or shorter name"*; *"if our system is less
  confident in a name you provided, it may ... show a domain"*; it weighs *"references to it that appear on the
  web"*; processing takes *"several days to several weeks"*. Never put the bare domain in alternateName. Added
  `disambiguatingDescription` to the Organization (schema.org's field for telling same-named things apart).
- **"Did you mean" and the AI overview: no on-page fix.** A two-day-old brand with zero references loses its own
  name to anything older. The levers are off-site: the brand's Google Business Profile, two or three real profiles
  describing it the same way (then linked as `sameAs`), and mentions over time. Say so instead of adding markup.
- After changing the home page head: one Search Console "Request indexing" for the home page, IndexNow for the
  rest. The sitemap needs no resubmission; its derived lastmod moves on its own.

## Google quoted the mockups: data-nosnippet on every piece of fake UI (agency.example, Oct 9 2026)

Search snippets for agency.example read *"Hi Dana, thanks for choosing your business. If you've got a minute, a quick
Google review helps us a lot: g.page/r/your-review-link"* and *"1 photo. YYour business. Wednesday 4:12 PM"*: Google
had picked text from the phone mockups over the meta description. Fixes, all live the same day:
- **Every mockup (lock screen, story phone, example profile, message thread, sample email, sample report) carries
  `data-nosnippet`.** Google's own list: the attribute works on **`div`, `span` and `section` only**. A `figure` or
  `article` gets wrapped in `<div class="ns" data-nosnippet>` with `.ns{display:contents}`, which keeps layout
  identical (check the critical CSS carries `.ns` too, or the wrapper is a block until the full sheet loads).
  `aria-hidden` does nothing for snippets.
- **"YYour business" was a styled avatar initial** (`<span class="msg-av">Y</span><span>Your business</span>`): CSS
  draws it as a circle, so it looks separate, but the text runs together. **`fix-glued-text.py` and
  `audit-serp-text.py` both reported 0**, because adjacent INLINE spans are a legitimate join to them. Put a space
  after any initial or icon letter, and hide it from screen readers.
- **Mock UI must not carry real headings.** The sample audit's "Free audit: Your business" was an `h2` with `h3`s
  under it, in the page outline Google reads. Make them `p` with the same styles.
- A brand label inside the H1 needs separating text: `the agency site<span class="sr">:</span>` makes the H1 read "the agency site:
  Websites, ..." instead of "the agency site Websites, ...", with no visual change.
- **LocalBusiness needs a public physical address** (Google: `address` is REQUIRED, "the physical location of the
  business"). A service-area business that publishes none stays `Organization` ("no required properties") with
  `areaServed`; its Google Business Profile (address hidden) is the local signal. `sameAs` only lists real profiles
  of the same business; with none, leave it out rather than point it at something else.
- Give every graph node an `@id` (`#org`, `#website`, `<url>#page`, `<url>#breadcrumb`, `<url>#service`, the founder)
  and reference by `@id`; check every reference resolves.
